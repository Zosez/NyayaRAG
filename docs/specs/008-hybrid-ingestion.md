# 008 Hybrid extraction and review

1. Re-audit raw files and check SHA-256 and page order. Run forced Nepali
   OCR at 300 DPI offline and preserve both candidates and a page image.
2. Align candidates by edition and PDF page. Highlight discrepancies and
   numeric differences. Never silently substitute dates, words or symbols.
3. Stage every page for human review. Preserve corrections on repeat runs.
   Keep a review trail and require independent verification before release.
4. Verify completeness and fail closed on missing evidence, changed source
   or unreviewed pages. No embeddings or public legal responses in this step.

## Reviewing a page

Start the project database and Django from the repository root.

~~~powershell
docker compose up -d --wait postgres
.venv/Scripts/python.exe backend/manage.py runserver 127.0.0.1:8000
~~~

Open [Legal pages](http://127.0.0.1:8000/admin/legislation/legalpage/)
using a Django staff account with the legislation change permission.
The React email login and admin username login are separate flows.

1. Filter by edition and status. Use the review flag filter to prioritize
   pages. Click a page number. Compare the full-size image to both text
   panels. Refer to the raw PDF for fine print or unclear details.
2. The draft begins with the PDF text when available to preserve order.
   OCR is an alternative reading. The difference list uses a sequence
   alignment of tokens, so separated clause labels and tables may align
   poorly. Do not copy a whole OCR page without checking its reading order.
3. Correct the draft from the image. Keep printed numbering, headings,
   cross-references, schedules, symbols and footnotes traceable. Save draft
   before navigating. An unresolved issue should remain a draft.
4. After checking the entire page, tick the confirmation and submit for
   independent review. A different staff account with change permission
   can verify the unchanged text. If a correction is needed, save it as
   a draft instead. Previous revisions are kept in PostgreSQL.
5. The verified_pages function only returns corrected text from a complete
   independently checked edition with intact source files. Nothing in this
   workflow publishes or embeds pages. Verification covers transcription,
   not whether an edition is the latest authoritative text.

The PDF number warning compares token counts after converting digit scripts
to ASCII for comparison only. It includes printed pages, dates and headers.
Extra OCR digits can mask an omission. Check every number manually, even
on pages without a warning. The raw sequence flag also catches reordered
tokens and noisy website headers. Neither flag measures accuracy.

## Rebuilding

Use the project virtual environment and Docker Desktop. Run migrations
before first use. The script reuses the local Spec 007 image when available.
OCR runs without network access. It stores 300 DPI OCR results and 150 DPI
grayscale review images under data/processed/hybrid by PDF SHA-256. The
unmodified pypdf output is in data/processed/audit. Keep these directories
available to reviewers. Back up PostgreSQL independently for corrections.

~~~powershell
.venv/Scripts/python.exe backend/manage.py migrate
./backend/ingestion/rebuild.ps1
~~~

The rebuild repeats the PDF audit, resumes completed OCR pages and imports
the complete inventory. To validate existing outputs and rerun only staging,
run the following command.

~~~powershell
.venv/Scripts/python.exe backend/manage.py ingest_laws
~~~

The command rejects changed evidence under an existing edition key. New PDF
bytes create a new edition. Earlier editions remain stored but inactive when
absent from the current inventory. Do not edit raw files or cached candidates
to make corrections. An interrupted OCR run can be resumed with the script.
The extraction reports in data/manifests are snapshots of ingestion, not
live review status. See Django admin for review progress.
