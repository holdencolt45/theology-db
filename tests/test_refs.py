import unittest

from theology_db.refs import VerseIndex, resolve_osis, resolve_usfm_range


def sample_index() -> VerseIndex:
    rows = [
        (1001001, "GEN.1.1", "GEN", 1, 1),
        (1001002, "GEN.1.2", "GEN", 1, 2),
        (1002001, "GEN.2.1", "GEN", 2, 1),
        (45003025, "ROM.3.25", "ROM", 3, 25),
        (45008001, "ROM.8.1", "ROM", 8, 1),
        (19092001, "PSA.92.1", "PSA", 92, 1),
        (19092015, "PSA.92.15", "PSA", 92, 15),
        (43003016, "JHN.3.16", "JHN", 3, 16),
        (43003017, "JHN.3.17", "JHN", 3, 17),
        (43003021, "JHN.3.21", "JHN", 3, 21),
    ]
    return VerseIndex(rows)


class RefTests(unittest.TestCase):
    def setUp(self):
        self.index = sample_index()

    def test_osis_single(self):
        r = resolve_osis("Rom.3.25", self.index)
        self.assertTrue(r.resolved)
        self.assertEqual(r.start_ref, "ROM.3.25")
        self.assertEqual(r.start_verse_id, 45003025)

    def test_osis_range(self):
        r = resolve_osis("John.3.16-John.3.17", self.index)
        self.assertTrue(r.resolved)
        self.assertEqual(r.start_ref, "JHN.3.16")
        self.assertEqual(r.end_ref, "JHN.3.17")

    def test_osis_chapter_only(self):
        r = resolve_osis("Ps.92", self.index)
        self.assertTrue(r.resolved)
        self.assertEqual(r.start_ref, "PSA.92.1")
        self.assertEqual(r.end_ref, "PSA.92.15")

    def test_usfm_range(self):
        r = resolve_usfm_range("JHN.3.16-21", self.index)
        self.assertTrue(r.resolved)
        self.assertEqual(r.end_ref, "JHN.3.21")

    def test_usfm_book(self):
        r = resolve_usfm_range("GEN", self.index)
        self.assertTrue(r.resolved)
        self.assertEqual(r.start_ref, "GEN.1.1")
        self.assertEqual(r.end_ref, "GEN.2.1")

    def test_unresolved(self):
        r = resolve_osis("Rom.3.99", self.index)
        self.assertFalse(r.resolved)
