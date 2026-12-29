import hashlib
import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.urls import reverse

from ingestion.audit import inspect_text
from ingestion.extract import differences, missing_numbers

from .models import LegalPage
from .review import record, verified_pages


class HybridTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.key = hashlib.sha256(b"source").hexdigest()
        self.hybrid = self.root / "processed/hybrid"
        for module in ("ingestion.extract", "apps.legislation.review"):
            for attr, path in (("DATA", self.root), ("HYBRID", self.hybrid)):
                mock = patch(f"{module}.{attr}", path)
                mock.start()
                self.addCleanup(mock.stop)
        self.raw = self.root / "raw/test.pdf"
        self.raw.parent.mkdir()
        self.raw.write_bytes(b"source")
        self.write(
            "manifests/pdf-audit.json",
            {
                "extractor": "fixture",
                "source_reported_by_project_owner": "test",
                "documents": [{"file": "test.pdf", "sha256": self.key, "pages": 1}],
            },
        )
        text = "1\nमममत २०८1"
        self.write(
            f"processed/audit/{self.key}.json",
            [{"text": text, "pdf_page": 1, **inspect_text(text)}],
        )
        self.scan = {
            "ocr": "मिति २०८१",
            "page": 1,
            "sha256": self.key,
            "method": "test",
            "image_sha256": hashlib.sha256(b"image").hexdigest(),
        }
        self.file = f"processed/hybrid/{self.key}/1.json"
        self.write(self.file, self.scan)
        self.image = self.hybrid / self.key / "1.png"
        self.image.write_bytes(b"image")
        report_root = patch(
            "apps.legislation.management.commands.ingest_laws.DATA", self.root
        )
        report_root.start()
        self.addCleanup(report_root.stop)
        self.ingest()
        self.page = LegalPage.objects.get()
        self.a, self.b = [
            get_user_model().objects.create(
                username=u, is_staff=True, is_superuser=True
            )
            for u in ("first", "second")
        ]

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(data), encoding="utf8")

    def ingest(self):
        call_command("ingest_laws", stdout=StringIO())

    def test_evidence_and_repeat(self):
        p = self.page
        self.assertEqual(p.draft, p.original)
        self.assertIn("Numbers differ", p.flags)
        self.assertTrue(differences(p.original, p.ocr))
        record(p.pk, self.a, "0", "draft", "corrected", False)
        self.ingest()
        self.assertEqual(LegalPage.objects.get().draft, "corrected")
        self.write(self.file, self.scan | {"ocr": "changed"})
        with self.assertRaises(CommandError):
            self.ingest()
        self.assertEqual(p.reviews.count(), 1)

    def test_numbers(self):
        self.assertEqual(
            missing_numbers("२०६३ ०७ २४", "site 888 २०६२३ 07 २४"), ["2063"]
        )
        self.assertEqual(missing_numbers("12 12", "१२"), ["12"])

    def test_gates(self):
        p = self.page
        with self.assertRaises(ValidationError):
            verified_pages(p.edition)
        with self.assertRaises(ValidationError):
            record(p.pk, self.a, "0", "checked", "text", False)
        record(p.pk, self.a, "0", "checked", "text", True)
        for user, rev, text in [
            (self.a, "1", "text"),
            (self.b, "0", "text"),
            (self.b, "1", "changed"),
        ]:
            with self.assertRaises(ValidationError):
                record(p.pk, user, rev, "verified", text, True)
        record(p.pk, self.b, "1", "verified", "text", True)
        self.assertEqual(verified_pages(p.edition), [(1, "text")])
        record(p.pk, self.a, "2", "draft", "edit", False)
        with self.assertRaises(ValidationError):
            verified_pages(p.edition)

    def test_missing_and_changed_sources(self):
        self.write(self.file, self.scan | {"page": 2})
        with self.assertRaises(CommandError):
            self.ingest()
        self.write(self.file, self.scan)
        self.image.write_bytes(b"changed")
        with self.assertRaises(CommandError):
            self.ingest()
        self.image.write_bytes(b"image")
        self.raw.write_bytes(b"other")
        with self.assertRaises(CommandError):
            self.ingest()
        with self.assertRaises(ValidationError):
            record(self.page.pk, self.a, "0", "checked", "draft", True)

    def test_admin(self):
        args = [self.page.pk]
        view = reverse("admin:legislation_legalpage_change", args=args)
        image = reverse("admin:legislation_page_image", args=args)
        self.assertEqual(self.client.get(image).status_code, 302)
        self.client.force_login(self.a)
        listing = reverse("admin:legislation_legalpage_changelist")
        self.assertContains(self.client.get(listing, {"flag": "mixed"}), "test.pdf")
        self.assertEqual(
            self.client.get(listing, {"flag": "symbols"}).context["cl"].result_count, 0
        )
        self.assertContains(self.client.get(view), "मिति")
        self.assertContains(self.client.get(view), "Use Nepali OCR")
        self.assertContains(self.client.get(view), "Starting from PDF text")
        self.assertEqual(self.client.get(image).content, b"image")
        response = self.client.post(
            view, {"draft": "मिति", "revision": "0", "action": "draft"}
        )
        self.assertRedirects(response, view)
        self.page.refresh_from_db()
        self.assertEqual(self.page.draft, "मिति")
