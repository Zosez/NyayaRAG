"""Run in the isolated Spec 007 Docker image with /data read-only."""

import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import fitz
from nepali_pdf_parser.ocr import ocr_page

ROOT = Path("/output")


def extract(task):
    path, digest, number = task
    folder = ROOT / digest
    folder.mkdir(exist_ok=True)
    record = folder / f"{number}.json"
    image = folder / f"{number}.png"
    if record.exists() and image.exists():
        existing = json.loads(record.read_text("utf8"))
        if (
            existing["sha256"] == digest
            and existing["page"] == number
            and existing["image_sha256"]
            == hashlib.sha256(image.read_bytes()).hexdigest()
        ):
            return
    with fitz.open(path) as doc:
        page = doc[number - 1]
        text = ocr_page(page, lang="nep", dpi=300, preprocess="auto")
        page.get_pixmap(dpi=150, colorspace=fitz.csGRAY).save(image)
    data = {
        "sha256": digest,
        "page": number,
        "ocr": text,
        "image_sha256": hashlib.sha256(image.read_bytes()).hexdigest(),
        "method": "Tesseract nep 300dpi auto psm3",
    }
    temp = record.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")
    temp.replace(record)


if __name__ == "__main__":
    tasks = []
    for source in sorted(Path("/data").glob("*.pdf")):
        key = hashlib.sha256(source.read_bytes()).hexdigest()
        with fitz.open(source) as doc:
            tasks.extend((source, key, i) for i in range(1, len(doc) + 1))
    if not tasks:
        raise SystemExit("No raw PDFs")
    with ProcessPoolExecutor(max_workers=int(os.getenv("WORKERS", "4"))) as pool:
        for i, _ in enumerate(pool.map(extract, tasks), 1):
            if i % 10 == 0 or i == len(tasks):
                print(f"{i}/{len(tasks)}", flush=True)
