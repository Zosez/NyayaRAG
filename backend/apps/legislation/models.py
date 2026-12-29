from django.conf import settings
from django.db import models


class Edition(models.Model):
    sha256 = models.CharField(max_length=64, unique=True)
    filename = models.CharField(max_length=255)
    page_count = models.PositiveIntegerField()
    source = models.CharField(max_length=200)
    extractor = models.CharField(max_length=200)
    current = models.BooleanField(default=False)

    def __str__(self):
        return self.filename


class LegalPage(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Needs review"
        CHECKED = "checked", "Awaiting independent check"
        VERIFIED = "verified", "Verified"

    edition = models.ForeignKey(Edition, on_delete=models.PROTECT, related_name="pages")
    number = models.PositiveIntegerField()
    printed = models.PositiveIntegerField(null=True)
    original = models.TextField()
    ocr = models.TextField()
    image_hash = models.CharField(max_length=64)
    flags = models.JSONField(default=list)
    draft = models.TextField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.DRAFT
    )
    revision = models.PositiveIntegerField(default=0)
    checked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
    )

    class Meta:
        ordering = ("edition_id", "number")
        constraints = (
            models.UniqueConstraint(
                fields=("edition", "number"), name="unique_edition_page"
            ),
        )

    def __str__(self):
        return f"{self.edition} · {self.number}"


class Review(models.Model):
    page = models.ForeignKey(
        LegalPage, on_delete=models.PROTECT, related_name="reviews"
    )
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)
    revision = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=LegalPage.Status.choices)
    text = models.TextField()

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=("page", "revision"), name="unique_page_revision"
            ),
        )


class GlyphCorrection(models.Model):
    """Machine provenance kept separate from signed staff reviews."""

    page = models.OneToOneField(
        LegalPage, on_delete=models.PROTECT, related_name="correction"
    )
    created = models.DateTimeField(auto_now_add=True)
    revision = models.PositiveIntegerField()
    text = models.TextField()
    warnings = models.JSONField(default=dict)
    agreement_before = models.FloatField()
    agreement_after = models.FloatField()
