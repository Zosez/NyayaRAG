# 009 Kalimati draft reconstruction

Scope is restricted to the four exact PDF hashes in backend/ingestion/kalimati.py.
Each page was rendered again with PyMuPDF 2.3 at 150 DPI and compared by
pixel digest with the stored image. The visible text stream was aligned to
the pypdf baseline ignoring whitespace. This checks the source alignment,
not the semantic correctness of the transcription.

The mapping is based on inspecting the actual embedded Kalimati glyphs.
Reorder short i and reph, reconstruct ligatures and remove inferred spaces
inside glyph runs. Map Kalimati digit shapes to Nepali numerals only if
decimal values and boundaries are preserved. Reject changed numeric tokens
or private-use markers. Preserve the initial text, OCR and review history.

Run from the root in the Spec 006 environment.

~~~powershell
data/processed/parser-trial/env/Scripts/python.exe backend/ingestion/kalimati.py
.venv/Scripts/python.exe backend/manage.py migrate legislation
.venv/Scripts/python.exe backend/manage.py reconstruct_drafts
.venv/Scripts/python.exe backend/manage.py reconstruct_drafts --apply
~~~

The last command touches only untouched draft pages whose candidate improves
Devanagari token sequence agreement with OCR. All machine revisions remain
drafts. See data/processed/glyph-review/comparison.json for per-page
diagnostics. Agreement is a SequenceMatcher ratio on Devanagari word tokens,
excluding digits and most punctuation. It is not transcription accuracy.

Initial run compared 422 pages. Labour page 1 retained its human edit.
421 drafts were updated. Check the unusual glyphs filter first, especially
the dotted circles on Labour 16, 41, 56 and 74. Check Companies 4, 24,
25, 48, 51, 54, 55 and 137, plus Income Tax 21, 51, 61 and 91 for unusual
conjuncts and marks. All pages still require full visual review under Spec
008, including OCR disagreements, amendment symbols and cross-references.
The admin differences panel compares original extraction with OCR. The
machine reconstruction panel preserves the candidate after later edits.
