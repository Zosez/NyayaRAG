"""Decode the inspected Kalimati glyphs of the four pinned PDF editions only."""

import difflib
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from unicodedata import decimal

DATA = Path(__file__).resolve().parents[2] / "data"
OUTPUT = DATA / "processed/glyph-review"
EDITIONS = {
    "c4df3f79b31c1cbf90717e5e4969d18bde43f67e2eeab71dfa405f9fadaf8e92",
    "c3e733ca4ce5cbeede9b4508370b32361f38e3b5010b7b480a20cef6685831da",
    "276daf507ae1f76384ea3028b038dc3d3c41996ad9581062036fe1d7732b2a47",
    "ca8995210382d1df45349d8b3ac06ff2a96f0a326d56d887f20f283518243c9c",
}
BASE = dict(enumerate("कखगघङचछजझञटठडढणतथदधनपफबभमयरलळवशषसह", 128))
HALF = {i + 72: c + "्" for i, c in BASE.items()}
RA = {i + 144: c + "्र" for i, c in BASE.items()}
GLYPHS = {
    **BASE,
    **HALF,
    **RA,
    **{i: chr(0x966 + i - 18) for i in range(18, 28)},
    89: "्र",
    616: "ङ्",
    617: "छ्",
    668: "◌",
    681: "ड्ढ",
    94: "इ",
    162: "क्ष",
    163: "ज्ञ",
    416: "क्त",
    419: "त्त",
    420: "त्न",
    422: "द्ध",
    424: "द्ध",
    431: "प्त",
    433: "श्च",
    436: "ष्ट",
    437: "ष्ठ",
    438: "ष्ट्र",
    461: "ङ्ग",
    556: "ः",
    561: "ँ",
    683: "ट्य",
}
# Reph is drawn after the syllable. Short i is drawn before the base.
REPH = {91: "", 566: "े", 567: "ै", 568: "ी", 573: "ी", 574: "ो", 575: "ौ", 589: "ं"}
PRE_I = set(range(464, 469))


def numbers(text):
    return ["".join(str(decimal(c)) for c in part) for part in re.findall(r"\d+", text)]


def decode(glyphs):
    result = []
    unresolved = Counter()
    syllable = None
    short_i = False
    for gid, raw in glyphs:
        if gid in PRE_I:
            if short_i:
                raise ValueError("Consecutive preposed marks")
            short_i = True
            continue
        if gid in REPH:
            if syllable is None:
                unresolved[gid] += 1
                result.append(raw)
            else:
                result[syllable] = (
                    "ई" if result[syllable] == "इ" else "र्" + result[syllable]
                )
                result.append(REPH[gid])
            continue
        text = GLYPHS.get(gid, raw)
        if gid in {89, 668, 681, 617}:
            unresolved[gid] += 1
        if re.match("[अ-ह]", text):
            if not result or not result[-1].endswith("्") or syllable is None:
                syllable = len(result)
            if short_i and not text.endswith("्"):
                text += "ि"
                short_i = False
        elif raw.isspace():
            syllable = None
        result.append(text)
    if short_i:
        raise ValueError(f"Orphan vowel {glyphs}")
    return "".join(result), unresolved


def reconstruct(page, original):
    # Map visible glyphs to offsets in pypdf, retaining its layout and other fonts.
    stream = []
    for span in page.get_texttrace():
        if span["type"] != 0:
            continue
        joined = False
        for code, gid, *_ in span["chars"]:
            c = chr(code)
            if c.isspace():
                joined = False
                continue
            if gid == -1:
                stream[-1][1] += c
            else:
                stream.append([gid if span["font"] == "Kalimati" else None, c, joined])
                joined = span["font"] == "Kalimati"
    if "".join(t for _, t, _ in stream) != "".join(original.split()):
        raise ValueError("Unaligned text")
    pos = 0
    output = []
    word = []
    warnings = Counter()

    def flush():
        if word:
            decoded, flags = decode(word)
            output.append(decoded)
            warnings.update(flags)
            word.clear()

    for gid, raw, joined in stream:
        while original[pos].isspace():
            if not (
                original[pos] == " "
                and word
                and (
                    joined
                    or word[-1][0] in HALF
                    or (word[-1][0] == 616 and gid in {128, 130, 131})
                )
            ):
                flush()
                output.append(original[pos])
            pos += 1
        if not original.startswith(raw, pos):
            raise ValueError("Split glyph")
        if gid is None:
            flush()
            output.append(raw)
        else:
            word.append((gid, raw))
        pos += len(raw)
    flush()
    output.append(original[pos:])
    text = "".join(output)
    if numbers(text) != numbers(original) or re.findall(
        "[\ue000-\uf8ff]", original
    ) != re.findall("[\ue000-\uf8ff]", text):
        raise ValueError("Number or symbol changed")
    return text, warnings


def agreement(left, right):
    # Matching tokens are diagnostic evidence, not a measure of legal accuracy.
    a, b = (re.findall(r"[अ-हाि-ौ्ँंः]+", s) for s in (left, right))
    return round(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), 4)


def run():
    import pymupdf

    OUTPUT.mkdir(exist_ok=True)
    report = []
    for src in sorted((DATA / "raw").glob("*.pdf")):
        key = hashlib.sha256(src.read_bytes()).hexdigest()
        if key not in EDITIONS:
            raise ValueError("Unknown edition")
        old = json.loads((DATA / "processed/audit" / f"{key}.json").read_text("utf8"))
        rows = []
        with pymupdf.open(src) as pdf:
            for page, row in zip(pdf, old, strict=True):
                num = page.number + 1
                if num != row["pdf_page"]:
                    raise ValueError("Page order")
                text, warnings = reconstruct(page, row["text"])
                folder = DATA / "processed/hybrid" / key
                evidence = json.loads((folder / f"{num}.json").read_text("utf8"))
                img = hashlib.sha256(
                    page.get_pixmap(dpi=150, colorspace=pymupdf.csGRAY).samples
                ).digest()
                if (
                    img
                    != hashlib.sha256(
                        pymupdf.Pixmap(str(folder / f"{num}.png")).samples
                    ).digest()
                ):
                    raise ValueError(f"Render mismatch {key}:{num}")
                report.append(
                    {
                        "edition": key,
                        "page": num,
                        "glyph_warnings": dict(warnings),
                        "before": agreement(row["text"], evidence["ocr"]),
                        "after": agreement(text, evidence["ocr"]),
                    }
                )
                rows.append(
                    {
                        "page": num,
                        "draft": text,
                        "warnings": warnings,
                        "original": row["text"],
                        "ocr": evidence["ocr"],
                    }
                )
        (OUTPUT / f"{key}.json").write_text(
            json.dumps(rows, ensure_ascii=False), "utf8"
        )
        print(
            len(rows),
            sum(r["draft"] != r["original"] for r in rows),
            sum((r["warnings"] for r in rows), Counter()),
            flush=True,
        )

    (OUTPUT / "comparison.json").write_text(json.dumps(report, indent=2), "utf8")


if __name__ == "__main__":
    run()
