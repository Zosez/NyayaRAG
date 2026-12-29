"""Read-only PDF audit. Run from the repository root with python backend/ingestion/audit.py."""

import hashlib
import json
import re
from pathlib import Path

import pypdf

DATA = Path(__file__).resolve().parents[2] / "data"
PATTERNS = {
    "chapter": r"^\s*परर?च्छेद|^\s*परिच्छेद",
    "section_candidate": r"^\s*\d+[क-ह]?\s*[.।]",
    "subsection": r"^\s*\(\d+\)",
    "clause": r"^\s*\([क-ह]\)",
    "schedule": r"अनु\S{1,5}ची",
    "reference": r"दफा\s*\d",
    "amendment": r"सं\S{0,3}ोधन|संशोधन",
}


def inspect_text(text):
    body = re.sub(r"^\s*www\.\S+", "", text, flags=re.IGNORECASE)
    number = re.match(r"\s*(\d+)\s*\n", body)
    return {
        "printed": int(number[1]) if number else None,
        "devanagari_letters": len(re.findall("[अ-ह]", body)),
        "private_use": len(re.findall("[\ue000-\uf8ff]", body)),
        "replacement": body.count("\ufffd"),
        "mixed_digits": len(re.findall(r"[०-९][0-9]|[0-9][०-९]", body)),
        **{
            key: len(re.findall(pattern, body, re.MULTILINE))
            for key, pattern in PATTERNS.items()
        },
    }


def audit(path, output):
    reader = pypdf.PdfReader(path)
    pages = []
    fonts = set()
    for index, page in enumerate(reader.pages, 1):
        resources = page["/Resources"]
        if "/Font" in resources:
            for ref in resources["/Font"].values():
                font = ref.get_object()
                fonts.add(
                    (str(font.get("/BaseFont")).split("+")[-1], "/ToUnicode" in font)
                )
        text = page.extract_text() or ""
        pages.append({"pdf_page": index, **inspect_text(text), "text": text})
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    report = output / (digest + ".json")
    report.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "file": path.name,
        "sha256": digest,
        "bytes": path.stat().st_size,
        "pages": len(pages),
        "title_candidate": next(
            (s.strip() for s in pages[0]["text"].splitlines() if "ऐन" in s), None
        ),
        "fonts_by_ToUnicode": {
            str(flag): sorted(name for name, mapped in fonts if mapped == flag)
            for flag in (True, False)
        },
        "low_text_pages": [
            p["pdf_page"] for p in pages if p["devanagari_letters"] < 50
        ],
        "printed_number_unconfirmed": [
            p["pdf_page"] for p in pages if p["printed"] != p["pdf_page"]
        ],
        "counts": {
            key: sum(p[key] for p in pages)
            for key in (
                "devanagari_letters",
                "private_use",
                "replacement",
                "mixed_digits",
                *PATTERNS,
            )
        },
    }


if __name__ == "__main__":
    output = DATA / "processed" / "audit"
    output.mkdir(exist_ok=True, parents=True)
    paths = sorted((DATA / "raw").glob("*.pdf"))
    if not paths:
        raise SystemExit("No PDF files in data/raw")
    documents = []
    for path in paths:
        document = audit(path, output)
        documents.append(document)
        print(document["pages"], document["counts"], flush=True)
    manifest = DATA / "manifests" / "pdf-audit.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(
        json.dumps(
            {
                "source_reported_by_project_owner": "Nepal Law Commission",
                "source_urls_verified": False,
                "extractor": "pypdf " + pypdf.__version__,
                "documents": documents,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
