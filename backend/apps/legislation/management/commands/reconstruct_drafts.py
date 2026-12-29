"""Apply only the edition-specific results from ingestion/kalimati.py."""

import json

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.legislation.models import Edition, GlyphCorrection, LegalPage
from apps.legislation.review import evidence
from ingestion.kalimati import EDITIONS, OUTPUT, agreement, numbers


def prepare(page, row):
    if (
        page.number != row["page"]
        or page.original != row["original"]
        or page.ocr != row["ocr"]
    ):
        raise CommandError(f"Different evidence at {page}")
    if (
        page.revision
        or page.status != LegalPage.Status.DRAFT
        or page.draft != page.original
    ):
        return None
    text = row["draft"]
    before = agreement(page.original, page.ocr)
    after = agreement(text, page.ocr)
    if not text.strip() or numbers(text) != numbers(page.original) or after <= before:
        raise CommandError(f"Unsafe candidate at {page}")
    page.draft = text
    page.revision = 1
    return GlyphCorrection(
        page=page,
        revision=1,
        text=text,
        warnings=row["warnings"],
        agreement_before=before,
        agreement_after=after,
    )


class Command(BaseCommand):
    help = "Check candidate glyph reconstructions. Pass --apply to replace untouched drafts."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        editions = list(Edition.objects.select_for_update().filter(current=True))
        if {e.sha256 for e in editions} != EDITIONS:
            raise CommandError("Unexpected set of editions")
        corrections = []
        protected = []
        for edition in editions:
            rows = json.loads((OUTPUT / f"{edition.sha256}.json").read_text("utf8"))
            pages = list(edition.pages.select_for_update().order_by("number"))
            if len(rows) != edition.page_count or len(pages) != edition.page_count:
                raise CommandError("Incomplete source")
            for page, row in zip(pages, rows, strict=True):
                evidence(page)
                candidate = prepare(page, row)
                if candidate is None:
                    protected.append(page.pk)
                else:
                    corrections.append(candidate)
        if options["apply"] and corrections:
            GlyphCorrection.objects.bulk_create(corrections, batch_size=30)
            LegalPage.objects.bulk_update(
                [c.page for c in corrections], ["draft", "revision"], batch_size=30
            )
        self.stdout.write(
            f"Candidates {len(corrections)}, protected {len(protected)}, apply={options['apply']}"
        )
