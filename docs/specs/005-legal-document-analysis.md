# 005 Legal document analysis

Status — baseline extraction audited. Text fidelity still needs visual validation.

## Reproduce

From the repository root run `python backend/ingestion/audit.py` with the
project environment. Run `python -m unittest tests.test_pdf_audit` from
backend. The audit reads PDFs from data/raw without modifying them. It
replaces data/manifests/pdf-audit.json and writes one local UTF-8 JSON array
per SHA-256 in data/processed/audit. Each array preserves page order,
one-based PDF page, printed number candidate, original pypdf text and metrics.
The digest identifies these bytes, not legal currency or official provenance.

## Baseline with pypdf 7.2.0

| Document | Pages | Minimum letters per page | Private-use characters | Mixed digit transitions | Chapter hits | Section candidates |
|---|---:|---:|---:|---:|---:|---:|
| Labour 2074 | 92 | 254 | 29 | 0 | 27 | 187 |
| Companies 2063 | 151 | 511 | 139 | 4 | 23 | 190 |
| Income Tax 2058 | 162 | 81 | 678 | 105 | 25 | 159 |
| Electronic Commerce 2081 | 17 | 609 | 0 | 3 | 5 | 39 |

All 422 pages had extractable Devanagari and matching printed and PDF
numbers. No replacement characters appeared. The letter metric counts the
अ–ह range. Counts are regex signals only. Amendment lists, notes and numbered
items can look like sections, and split headings can be missed.

The project owner reports downloading all four from Nepal Law Commission.
The e-commerce filename contains विधेयक, but page 1 says ऐन, २०८1 with
mixed digits and a nonstandard www.lawcommission.com.gov.np header.
The [Commission listing](https://lawcommission.gov.np/content/13517/)
identifies the E-Commerce Act 2081. Compare the original download against
the local hash before treating this as a verified edition. Record exact
download links and acquisition dates when available for all four.

## Parsing implications

- Unicode output can still contain substitutions. Inspect मममत on Labour
  page 1 and पररषद् on page 2. Font resources include Kalimati subsets with
  and without ToUnicode mappings. Resource presence alone cannot identify
  the failing glyphs. Compare page renderings before choosing a correction.
- Keep page headers and footnotes in raw extraction. Suppress verified
  repeating headers only in a separate search layer. Preserve private-use
  markers and link amendment notes before cleaning. Normalize numeral scripts
  for lookup separately from displayed text.
- Track chapter, section, subsection and lettered clause as distinct levels.
  Preserve suffixes and page spans. Test cross-reference detection on
  Companies page 2 (दफा २३) and Labour page 2 (दफा १०२).
- Income Tax pages 149 and 157 contain schedule headings. Page 146 contains
  a schedule mention. Distinguish headings from references and preserve
  rate tables, nested numbering and schedule-specific context.

## Next acceptance checks

1. Compare PDF renderings and extracted text on each first page, a definitions
   page, a middle page and the last page, plus the Income Tax schedule pages.
   Record discrepancies in numbers, negations, dates and provision labels.
2. Compare targeted Nepali OCR or font-aware correction on failing samples.
   No page met the low-text threshold of fewer than 50 letters. There is no
   evidence yet for applying OCR to every page.
3. Build reviewed fixtures for the above structural cases and verify every
   parsed span resolves to its document hash and original PDF pages. Keep
   ambiguous spans flagged for review before citation display or embedding.
4. Use the same versioned corpus for both retrieval experiments. Limit graph
   construction to Companies Act as specified in the research scope.
