import unittest

from theology_db.textutil import clean_text, sha256_stream


class TextUtilTests(unittest.TestCase):
    def test_blank_becomes_none(self):
        self.assertIsNone(clean_text(""))
        self.assertIsNone(clean_text("   \n"))
        self.assertIsNone(clean_text(None))

    def test_strips_trailing_whitespace(self):
        self.assertEqual(clean_text("  grace  \n"), "grace")
        self.assertEqual(clean_text("line  \nline2  "), "line\nline2")

    def test_checksum_stable(self):
        a = sha256_stream(["a\n", "b\n"])
        b = sha256_stream(["a\n", "b\n"])
        self.assertEqual(a, b)
        self.assertEqual(len(a), 64)
