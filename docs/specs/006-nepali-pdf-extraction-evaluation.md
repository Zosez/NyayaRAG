# 006 Nepali PDF parser evaluation

Decision — keep the baseline for now. Test targeted OCR against manually
checked page images before indexing. Neither text extraction is verified
for legal citations.

## Method

[Rachana Labs parser](https://github.com/Rachana-Labs/nepali_pdf_parser/tree/cff790d0b23df7ae50bdf8b305cb9364b6ff5648)
0.2.0, GPL-3.0-or-later. Run its internal per-page text function with its
bundled mapping and font matcher to keep page boundaries. Compare to the
Spec 005 pypdf audit by SHA-256 and one-based page. Its automatic mode
selects text on every page in this corpus. No Tesseract engine was used.

| Act | Pages | Equal ignoring whitespace | Equal Devanagari sequence | Equal digit sequence | Matched fonts |
|---|---:|---:|---:|---:|---|
| Labour | 92 | 88 | 89 | 92 | None |
| Companies | 151 | 125 | 125 | 151 | Preeti |
| Income Tax | 162 | 97 | 102 | 162 | Preeti |
| Electronic Commerce | 17 | 17 | 17 | 17 | None |
| Total | 422 | 327 | 333 | 422 | |

All pages produced text. Equal sequences mean agreement with pypdf, not
accuracy. The Devanagari comparison includes all U+0900–U+097F characters.
Removing whitespace can mask word breaks. No audited ground truth exists
for a corpus-wide character or word error rate.

Kalimati was not matched by the bundled mapping. On Labour page 1, visual
inspection of the rendered page confirms मिति and संशोधन, while both text
paths emit मममत and संिोधन. The latter strings occur 85 and 22 times
respectively throughout Labour in both outputs. The mixed numeral २०८1
remains twice in Electronic Commerce. Changes on other pages include
dropped repeated characters, e.g. Labour page 9. Review those visually
before treating them as improvements. Do not apply global replacements.

## Reproduce in PowerShell from the repository root

First generate the Spec 005 audit. The clone and environment already exist
in this workspace. On a fresh machine run the following setup once.

~~~powershell
$trial = "data/processed/parser-trial"
git clone https://github.com/Rachana-Labs/nepali_pdf_parser.git "$trial/repo"
git -C "$trial/repo" checkout cff790d0b23df7ae50bdf8b305cb9364b6ff5648
python -m venv "$trial/env"
& "$trial/env/Scripts/python.exe" -m pip install PyMuPDF==2.3 Pillow==13.0.0 pytesseract==0.3.13
~~~

Run the comparison without changing the application environment.

~~~powershell
$env:PYTHONPATH = (Resolve-Path data/processed/parser-trial/repo).Path
data/processed/parser-trial/env/Scripts/python.exe evaluation/evaluate_nepali_parser.py
~~~

The ignored trial directory holds comparison.json and one JSON file per
PDF digest. Each contains ordered page records. The baseline is unchanged.
For the next test include Labour 1, 2 and 9, Companies 2, Income Tax 3,
149 and 157, and Electronic Commerce 1. Score numbers, amendment marks and
negations separately from overall transcription accuracy.
