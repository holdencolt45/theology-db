"""v2 treatise parser tests (no network, no built DB)."""

import unittest

from theology_db.parse_treatises import extract_refs, split_sections, strip_gutenberg
from theology_db.refs import VerseIndex, resolve_osis


class TreatiseParseTests(unittest.TestCase):
    def test_strip_gutenberg(self):
        raw = (
            "header junk\n"
            "*** START OF THE PROJECT GUTENBERG EBOOK X ***\n"
            "BOOK I.\n\nReal text here.\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK X ***\n"
            "footer junk\n"
        )
        body = strip_gutenberg(raw)
        self.assertIn("Real text here.", body)
        self.assertNotIn("header junk", body)
        self.assertNotIn("footer junk", body)

    def test_split_chapters(self):
        text = (
            "Preface words.\n\n"
            "CHAPTER I.\n\n"
            "First chapter body.\n\n"
            "CHAPTER II.\n\n"
            "Second chapter body.\n"
        )
        secs = split_sections(text, "chapter")
        kinds = [s["unit_kind"] for s in secs]
        self.assertIn("preface", kinds)
        self.assertGreaterEqual(sum(1 for k in kinds if k == "chapter"), 2)
        self.assertTrue(any("First chapter" in s["text"] for s in secs))

    def test_split_theses(self):
        text = "1. The first thesis.\n2. The second thesis.\n"
        secs = split_sections(text, "theses")
        self.assertGreaterEqual(len(secs), 2)

    def test_extract_john_316(self):
        index = VerseIndex(
            [
                (43003016, "JHN.3.16", "JHN", 3, 16),
                (43003017, "JHN.3.17", "JHN", 3, 17),
            ]
        )
        refs = extract_refs("See John 3:16-17 in the Gospel.", index)
        self.assertTrue(refs)
        printed, resolved = refs[0]
        self.assertIn("John 3:16", printed)
        self.assertTrue(resolved.resolved)
        self.assertEqual(resolved.start_ref, "JHN.3.16")
        self.assertEqual(resolved.end_ref, "JHN.3.17")

    def test_osis_still_works(self):
        index = VerseIndex([(45008001, "ROM.8.1", "ROM", 8, 1)])
        r = resolve_osis("Rom.8.1", index)
        self.assertTrue(r.resolved)
