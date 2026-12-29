from unittest import TestCase

from ingestion.audit import inspect_text


class AuditTests(TestCase):
    def test_header_and_structure(self):
        result = inspect_text(
            "www.lawcommission.gov.np\n१२\nपरिच्छेद–२\n३क. विषय\n"
            "(१) दफा ४\n(क) अनुसूची\nसंशोधन\n"
        )
        self.assertEqual(result["printed"], 12)
        for key in (
            "chapter",
            "section_candidate",
            "subsection",
            "clause",
            "reference",
            "schedule",
            "amendment",
        ):
            self.assertEqual(result[key], 1, key)

    def test_unconfirmed_and_corruption(self):
        result = inspect_text("ऐन २०८1\n\uf0ab\ufffd")
        self.assertIsNone(result["printed"])
        for key in ("mixed_digits", "private_use", "replacement"):
            self.assertEqual(result[key], 1)

    def test_image_only(self):
        self.assertEqual(inspect_text("")["devanagari_letters"], 0)
