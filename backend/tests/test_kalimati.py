from unittest import TestCase

from ingestion.kalimati import decode, numbers


class GlyphTests(TestCase):
    def test_visual_order(self):
        self.assertEqual(
            decode([(467, "म"), (152, "म"), (467, "म"), (143, "ि")])[0], "मिति"
        )
        self.assertEqual(decode([(130, "ग"), (147, "न"), (566, "े")])[0], "गर्ने")
        self.assertEqual(
            decode([(157, "व"), (473, "ृ"), (466, "ह"), (424, "ि")])[0], "वृद्धि"
        )

    def test_numbers(self):
        self.assertEqual(numbers("२०६३।0७।२४"), ["2063", "07", "24"])
        self.assertNotEqual(numbers("२०६३"), numbers("२०६२३"))

    def test_orphan(self):
        with self.assertRaises(ValueError):
            decode([(467, "म")])
