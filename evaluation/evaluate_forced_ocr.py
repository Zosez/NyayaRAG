"""Offline sample only. Every result requires review against the original PDF."""

import hashlib
import json
import re
import unicodedata
from pathlib import Path

import fitz
import pytesseract
from nepali_pdf_parser.ocr import ocr_page

# Transcribed from rendered page regions before running OCR. Fixed PDF editions.
SAMPLES = {
    "c4df3f79": {
        1: ["श्रम ऐन, २०७४", "प्रमाणीकरण तथा प्रकाशित मिति", "२०७४।०५।१९", "संशोधन गर्ने ऐन"],
        2: ["कार्यकारी प्रमुख", "कार्यस्थल", "श्रम तथा रोजगार कार्यालय"],
        9: [
            "१३. परीक्षणकाल सम्बन्धी व्यवस्था",
            "१४. स्वामित्व परिवर्तन भएमा पनि रोजगार सम्बन्ध कायम रहने",
        ],
    },
    "c3e733ca": {
        1: ["कम्पनी ऐन, २०६३", "प्रमाणीकरण मिति", "२०६३।०७।२४"],
        2: ["पब्लिक कम्पनी", "मुख्य कम्पनी", "सहायक कम्पनी", "विदेशी कम्पनी"],
    },
    "276daf50": {
        1: ["आयकर ऐन, २०५८", "लालमोहर र प्रकाशन मिति", "२०५८।१२।१९"],
        3: ["अवकाश योगदान रकम", "असक्षम व्यक्ति", "सक्षम नभएको व्यक्ति"],
        149: ["अनुसूची–१", "दफा ४ सँग सम्बन्धित", "न्याय प्रशासन ऐन, २०७३"],
        157: ["पन्ध्र प्रतिशत", "बीस प्रतिशत", "सार्वजनिक गुठी"],
    },
    "ca899521": {
        1: [
            "विद्युतीय व्यापार (इ-कमर्स) ऐन, २०८१",
            "नेपाल राजपत्रमा प्रकाशित मिति",
            "२०८१।१२।०३",
        ],
    },
}


def normalize(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def evaluate():
    data = Path("/data")
    output = Path("/output")
    docs = json.loads((data / "manifests/pdf-audit.json").read_text("utf8"))[
        "documents"
    ]
    rows = []
    for prefix, samples in SAMPLES.items():
        (doc,) = [d for d in docs if d["sha256"].startswith(prefix)]
        digest = doc["sha256"]
        path = data / "raw" / doc["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("PDF hash mismatch")
        baseline = json.loads(
            (data / "processed/audit" / f"{digest}.json").read_text("utf8")
        )
        with fitz.open(path) as pdf:
            for number, expected in samples.items():
                page = pdf[number - 1]
                old = baseline[number - 1]
                if old["pdf_page"] != number:
                    raise ValueError("Page mismatch")
                texts = {"baseline": old["text"]}
                for dpi in (300, 400):
                    text = ocr_page(page, lang="nep", dpi=dpi, preprocess="auto")
                    texts[str(dpi)] = text
                    (output / f"{prefix}-{number}-{dpi}.txt").write_text(
                        text, encoding="utf8"
                    )
                row = {
                    "sha256": digest,
                    "page": number,
                    "status": "REVIEW_REQUIRED",
                    "expected": expected,
                }
                for method, text in texts.items():
                    row[method] = {
                        "matches": [normalize(s) in normalize(text) for s in expected],
                        "digits": "".join(re.findall(r"\d", text)),
                    }
                rows.append(row)
                print(
                    prefix,
                    number,
                    len(expected),
                    *(sum(row[m]["matches"]) for m in texts),
                    flush=True,
                )
    report = {"tesseract": str(pytesseract.get_tesseract_version()), "pages": rows}
    (output / "sample.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), "utf8"
    )


if __name__ == "__main__":
    evaluate()
