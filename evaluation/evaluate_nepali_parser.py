"""Compare the pinned parser's text path with the page-aligned Spec 005 audit."""

import hashlib
import json
import re
from pathlib import Path
from time import perf_counter

import fitz
from nepali_pdf_parser import _resolve_map_path
from nepali_pdf_parser.cli import _process_text_page
from nepali_pdf_parser.extractor import page_has_text
from nepali_pdf_parser.mapper import AutoresearchMapper, match_font_key

DATA = Path(__file__).resolve().parents[1] / "data"
OUTPUT = DATA / "processed" / "parser-trial"
PROBES = ("मममत", "मिति", "पररषद्", "परिषद्", "संिोधन", "संशोधन", "२०८1", "२०८१")


def compact(text):
    return "".join(text.split())


def compare(document, mapper):
    digest = document["sha256"]
    path = DATA / "raw" / document["file"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("PDF differs from audit")
    baseline = json.loads(
        (DATA / "processed" / "audit" / f"{digest}.json").read_text("utf8")
    )
    known = mapper.get_known_fonts()
    fonts = {}

    def match(name):
        if name not in fonts:
            fonts[name] = match_font_key(name, known)
        return fonts[name]

    pages = []
    start = perf_counter()
    with fitz.open(path) as pdf:
        for page, old in zip(pdf, baseline, strict=True):
            if page.number + 1 != old["pdf_page"]:
                raise ValueError("Misaligned page")
            text, _ = _process_text_page(page, mapper, match)
            before = old["text"]
            pages.append(
                {
                    "page": page.number + 1,
                    "selectable": page_has_text(page),
                    "empty": not text.strip(),
                    "same_without_spaces": compact(before) == compact(text),
                    "same_digits": re.findall(r"\d", before) == re.findall(r"\d", text),
                    "same_letters": re.findall("[ऀ-ॿ]", before)
                    == re.findall("[ऀ-ॿ]", text),
                    "text": text,
                }
            )
    seconds = round(perf_counter() - start, 2)
    (OUTPUT / f"{digest}.json").write_text(
        json.dumps(pages, ensure_ascii=False, indent=2), "utf8"
    )
    return {
        "sha256": digest,
        "seconds": seconds,
        "pages": len(pages),
        **{
            key: sum(p[key] for p in pages)
            for key in (
                "selectable",
                "empty",
                "same_without_spaces",
                "same_digits",
                "same_letters",
            )
        },
        "fonts": fonts,
        "probes_before_after": {
            word: [
                sum(page["text"].count(word) for page in group)
                for group in (baseline, pages)
            ]
            for word in PROBES
        },
    }


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    mapping = AutoresearchMapper(_resolve_map_path(None))
    manifest = json.loads((DATA / "manifests/pdf-audit.json").read_text("utf8"))
    results = [compare(doc, mapping) for doc in manifest["documents"]]
    (OUTPUT / "comparison.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), "utf8"
    )
    for result in results:
        print(
            result["pages"],
            result["seconds"],
            result["selectable"],
            result["empty"],
            result["same_without_spaces"],
            result["same_digits"],
            result["same_letters"],
            [name for name, key in result["fonts"].items() if key],
        )
