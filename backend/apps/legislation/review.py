import hashlib

from django.core.exceptions import ValidationError
from django.db import transaction

from ingestion.extract import DATA, HYBRID, digest

from .models import LegalPage, Review


def evidence(page):
    edition = page.edition
    path = HYBRID / edition.sha256 / f"{page.number}.png"
    try:
        image = path.read_bytes()
        if (
            edition.current
            and hashlib.sha256(image).hexdigest() == page.image_hash
            and digest(DATA / "raw" / edition.filename) == edition.sha256
        ):
            return image
    except OSError:
        pass
    raise ValidationError(
        "Missing, superseded or changed source. Recheck the PDF and page image."
    )


@transaction.atomic
def record(pk, user, revision, action, text, confirmed):
    page = LegalPage.objects.select_for_update().select_related("edition").get(pk=pk)
    if not user.is_staff or not user.has_perm("legislation.change_legalpage"):
        raise ValidationError("Reviewer permission required.")
    if str(page.revision) != revision:
        raise ValidationError("This page changed. Reload before editing.")
    if action not in LegalPage.Status.values or not text.strip():
        raise ValidationError(
            "Choose a review action and provide the complete transcription."
        )
    evidence(page)
    if action != LegalPage.Status.DRAFT and not confirmed:
        raise ValidationError("Confirm comparison with the entire source page.")
    if action == LegalPage.Status.VERIFIED:
        if page.status != LegalPage.Status.CHECKED or page.checked_by_id == user.pk:
            raise ValidationError("A different reviewer must verify a checked draft.")
        if page.draft != text:
            raise ValidationError("Save changes for a new independent check first.")
    else:
        page.checked_by = user if action == LegalPage.Status.CHECKED else None
    page.status = action
    page.draft = text
    page.revision += 1
    page.save(update_fields=["draft", "revision", "status", "checked_by"])
    Review.objects.create(
        page=page, reviewer=user, revision=page.revision, status=action, text=text
    )
    return page


def verified_pages(edition):
    """All-or-nothing handoff for a future parser. Never expose candidates."""
    edition.refresh_from_db()
    pages = list(edition.pages.order_by("number").select_related("edition"))
    if not edition.current or len(pages) != edition.page_count or not pages:
        raise ValidationError("Inactive or incomplete edition.")
    for n, page in enumerate(pages, 1):
        if (
            page.number != n
            or page.status != LegalPage.Status.VERIFIED
            or not page.checked_by_id
        ):
            raise ValidationError(f"Unverified page {n}")
        if (
            not page.reviews.filter(
                revision=page.revision, status=page.status, text=page.draft
            )
            .exclude(reviewer_id=page.checked_by_id)
            .exists()
        ):
            raise ValidationError(f"Missing independent verification on page {n}")
        evidence(page)
    return [(page.number, page.draft) for page in pages]
