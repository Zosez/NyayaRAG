# 007 Forced Nepali OCR trial

**Decision — reject both OCR outputs for automatic ingestion.** No sampled
page has been approved. Keep the original PDF as the reference. Do not
publish, index, cite, or build graph edges from these experimental texts.

## Method

Used the Rachana Labs parser revision in Spec 006 and its Dockerfile with
Tesseract 5.5.0, Debian Nepali language data, automatic grayscale contrast,
PSM 3 and OEM 1. Called ocr_page directly, bypassing selectable text.
Validated source SHA-256 against the manifest. No network during extraction.

Before running OCR, transcribed 31 short checks from rendered regions.
Each check requires an exact substring anywhere on its page after NFC and
whitespace normalization only. A match can occur in the wrong location.
Scores are diagnostic counts, not character accuracy or full-page validation.

| Act | PDF pages | Checks | pypdf | 300 DPI | 400 DPI |
|---|---|---:|---:|---:|---:|
| Labour | 1, 2, 9 | 9 | 2 | 7 | 6 |
| Companies | 1, 2 | 7 | 3 | 6 | 6 |
| Income Tax | 1, 3, 149, 157 | 12 | 4 | 10 | 10 |
| Electronic Commerce | 1 | 3 | 0 | 3 | 3 |
| Total | 10 pages | 31 | 9 | 26 | 25 |

## Critical failures

- Labour page 1 recovered मिति and संशोधन at 300 DPI. At 400 DPI
  २०७४।०५।१९ became २०७४।०%५।१९. Page 9 separated section identifiers
  from their headings, breaking the association between text and citation.
- Companies page 1 at 300 DPI changed २०६३।०७।२४ to २०६२३।०७। २४.
- Income Tax page 1 at 300 DPI read an arrow after २०६६ as another
  digit, producing २०६६७. At 400 DPI २०५८।१२।१९ became २०५८०।१२।१९.
  Page 149 also illustrates a less severe dash mismatch in a schedule label.
- Electronic Commerce page 1 at 400 DPI read the title year as २००१
  instead of २०८१. Even though all three snippets matched somewhere on
  the page, the title itself was wrong. Never approve by text presence.
- No whole-page digit sequence agreed with pypdf at either resolution.
  Website headers became spurious digits. Page numbering and reading order
  also changed. This comparison is a warning, not a count of wrong figures.

## Required before release

Keep drafts quarantined. Compare each provision to its rendered source
region, including clause order, amendment links, tables, punctuation,
negations, dates, rates and amounts. Store corrected text separately
with page bounds, source hash, reviewer and revision. Require independent
review of the transcription and resolve disagreements before release.
A missing review, disputed reading or changed source must block release.
These are requirements for future ingestion, not implemented production gates.

## Reproduce

From the project root after Specs 005–006, use PowerShell.

~~~powershell
New-Item -ItemType Directory -Force data/processed/ocr-trial
docker build -t nyaya-nep-ocr:trial data/processed/parser-trial/repo
docker run --rm --network none -e OMP_THREAD_LIMIT=1 -v "${PWD}/data/raw:/data/raw:ro" -v "${PWD}/data/manifests:/data/manifests:ro" -v "${PWD}/data/processed/audit:/data/processed/audit:ro" -v "${PWD}/data/processed/ocr-trial:/output" -v "${PWD}/evaluation/evaluate_forced_ocr.py:/trial.py:ro" --entrypoint python nyaya-nep-ocr:trial /trial.py
~~~

The ignored output folder holds sample.json and 20 UTF-8 transcripts named
by hash prefix, PDF page and DPI. Each report row is REVIEW_REQUIRED.
Upstream Docker dependencies are floating. Retain the local trial image
for exact comparisons.
