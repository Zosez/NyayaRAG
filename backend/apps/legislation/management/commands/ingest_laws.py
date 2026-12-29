import json
from collections import Counter

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.legislation.models import Edition, LegalPage
from ingestion.extract import DATA, load_corpus, missing_numbers


@transaction.atomic
def stage(corpus):
    active = []
    created = 0
    for metadata, pages in corpus:
        edition, _ = Edition.objects.select_for_update().get_or_create(
            sha256=metadata["sha256"], defaults=metadata
        )
        if (
            edition.page_count != len(pages)
            or edition.extractor != metadata["extractor"]
        ):
            raise CommandError(
                "Edition metadata changed. Inspect extraction before reimport."
            )
        existing = {p.number: p for p in edition.pages.all()}
        new = []
        for page in pages:
            previous = existing.pop(page["number"], None)
            if previous:
                if any(
                    getattr(previous, field) != value for field, value in page.items()
                ):
                    raise CommandError(
                        f"Evidence changed on {previous}. Preserving existing reviews."
                    )
            else:
                new.append(
                    LegalPage(
                        edition=edition, draft=page["original"] or page["ocr"], **page
                    )
                )
        if existing:
            raise CommandError("Unexpected stored pages")
        LegalPage.objects.bulk_create(new, batch_size=50)
        created += len(new)
        active.append(edition.pk)
    if not active:
        raise CommandError("Empty corpus")
    Edition.objects.exclude(pk__in=active).update(current=False)
    Edition.objects.filter(pk__in=active).update(current=True)
    return created


class Command(BaseCommand):
    help = "Stage a complete PDF audit and offline OCR for manual review."

    def handle(self, *args, **options):
        try:
            corpus = list(load_corpus())
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise CommandError(f"Incomplete or inconsistent input: {exc}") from exc
        created = stage(corpus)
        flags = Counter(
            f for _, pages in corpus for page in pages for f in page["flags"]
        )
        self.stdout.write(
            f"{len(corpus)} editions, {sum(len(p) for _, p in corpus)} pages, {created} new"
        )
        report = []
        for edition, pages in corpus:
            report.append(
                {
                    **edition,
                    "flag_counts": dict(Counter(f for p in pages for f in p["flags"])),
                    "pages": [
                        {
                            "number": p["number"],
                            "printed": p["printed"],
                            "flags": p["flags"],
                            "missing_number_tokens": missing_numbers(
                                p["original"], p["ocr"]
                            ),
                        }
                        for p in pages
                    ],
                }
            )
        target = DATA / "manifests/hybrid-audit.json"
        temporary = target.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
        )
        temporary.replace(target)
        self.stdout.write(str(dict(flags)))
