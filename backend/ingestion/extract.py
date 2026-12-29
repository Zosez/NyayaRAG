"""Join OCR with a fresh PDF audit without automatically rewriting legal text."""

import hashlib
import json
import re
from collections import Counter
from difflib import SequenceMatcher
from unicodedata import decimal, normalize

from .audit import DATA

HYBRID = DATA / "processed" / "hybrid"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tokens(text):
    return re.findall(r"\d+|[\u0900-\u0963\u200c\u200d]+|[a-zA-Z]+|\S", text)


def missing_numbers(original, ocr):
    """Extra header noise must not hide the loss of a distinct PDF number."""

    def numbers(text):
        return Counter(
            "".join(str(decimal(c)) for c in s) for s in re.findall(r"\d+", text)
        )

    return list((numbers(original) - numbers(ocr)).elements())


def differences(left, right):
    a, b = tokens(left), tokens(right)
    return [
        (op, " ".join(a[i:j]), " ".join(b[k:l]))
        for op, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        if op != "equal"
    ]


def build_page(old, scan, key, number):
    if old["pdf_page"] != number or scan["page"] != number or scan["sha256"] != key:
        raise ValueError(f"Page mismatch at {key}:{number}")
    original, ocr = old["text"], scan["ocr"]
    if not original.strip() and not ocr.strip():
        raise ValueError(f"No text on {key}:{number}")
    flags = []
    if not original.strip() or not ocr.strip():
        flags.append("Missing candidate")
    if old["printed"] != number:
        flags.append("Check printed page")
    if re.findall(r"\d+", original) != re.findall(r"\d+", ocr):
        flags.append("Numbers differ")
    if missing_numbers(original, ocr):
        flags.append("PDF numbers missing in OCR")
    if old["private_use"] or old["replacement"]:
        flags.append("Check symbols")
    if old["mixed_digits"]:
        flags.append("Mixed numerals")
    if normalize("NFC", original).split() != normalize("NFC", ocr).split():
        flags.append("Text differs")
    return {
        "number": number,
        "printed": old["printed"],
        "original": original,
        "ocr": ocr,
        "flags": flags,
        "image_hash": scan["image_sha256"],
    }


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_corpus():
    manifest = read_json(DATA / "manifests/pdf-audit.json")
    raw = {item.name: item for item in (DATA / "raw").glob("*.pdf")}
    docs = manifest["documents"]
    if not docs or len(raw) != len(docs) or set(raw) != {d["file"] for d in docs}:
        raise ValueError("Raw PDF inventory differs from audit")
    if len({d["sha256"] for d in docs}) != len(docs):
        raise ValueError("Duplicate PDF edition")
    for doc in docs:
        key = doc["sha256"]
        if digest(raw[doc["file"]]) != key:
            raise ValueError("Source changed since audit")
        audit = read_json(DATA / "processed/audit" / f"{key}.json")
        if len(audit) != doc["pages"] or not audit:
            raise ValueError("Incomplete audit")
        pages = []
        method = None
        for n, old in enumerate(audit, 1):
            scan = read_json(HYBRID / key / f"{n}.json")
            if method and method != scan["method"]:
                raise ValueError("Mixed OCR methods")
            method = scan["method"]
            if digest(HYBRID / key / f"{n}.png") != scan["image_sha256"]:
                raise ValueError(f"Invalid page image {key}:{n}")
            pages.append(build_page(old, scan, key, n))
        yield (
            {
                "sha256": key,
                "filename": doc["file"],
                "page_count": len(pages),
                "source": manifest["source_reported_by_project_owner"],
                "extractor": manifest["extractor"] + " / " + method,
            },
            pages,
        )
