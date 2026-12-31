"""Ante-Nicene slice and citation parser tests (no network)."""

import json
import tempfile
import unittest
from pathlib import Path

from theology_db.parse_ante_nicene import _slice, collapse_ocr
from theology_db.parse_citations import parse_jennica_citations
from theology_db.refs import VerseIndex
import re


class AnteNiceneSliceTests(unittest.TestCase):
    def test_slice_clement_stops_before_second_epistle(self):
        text = (
            "junk\n"
            "THE FIRST EPISTLE OF CLEMENT TO THE CORINTHIANS.[1]\n"
            "CHAP. I.—Salutation.\n"
            "Body of Clement.\n"
            "THE SECOND EPISTLE OF CLEMENT.[259]\n"
            "Should not appear.\n"
        )
        start = re.compile(r"^THE FIRST EPISTLE OF CLEMENT TO THE CORINTHIANS\.\[[0-9]+\]", re.M)
        end = re.compile(r"^THE SECOND EPISTLE OF CLEMENT", re.M)
        body = _slice(text, start, end)
        self.assertIn("Body of Clement.", body)
        self.assertNotIn("Should not appear.", body)

    def test_collapse_ocr_squeezes_spaces(self):
        self.assertEqual(collapse_ocr("THE     INCARNATION."), "THE INCARNATION.")


class JennicaCitationTests(unittest.TestCase):
    def test_authors_json_resolves_john_1_1(self):
        authors = {
            "id_to_author": {"IGN": "Ignatius", "JUS": "Justin Martyr"},
            "verses": {
                "JHN-1-1": {"IGN": ["schaff/ANF-01/anf01-16.htm#P1"], "JUS": ["schaff/ANF-01/anf01-44.htm#P2"]},
            },
        }
        aggregations = {
            "ANF-01": [["Ignatius", 14, 38, {"John": 55}]],
        }
        index = VerseIndex([(43001001, "JHN.1.1", "JHN", 1, 1)])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ap = root / "authors.json"
            gp = root / "aggregations.json"
            ap.write_text(json.dumps(authors), encoding="utf-8")
            gp.write_text(json.dumps(aggregations), encoding="utf-8")
            rows, stats, warns = parse_jennica_citations(ap, gp, index)
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["resolved"] == 1 for r in rows))
        self.assertEqual(rows[0]["start_ref"], "JHN.1.1")
        self.assertEqual(rows[0]["start_verse_id"], 43001001)
        self.assertEqual(len(stats), 1)
        self.assertEqual(stats[0]["citation_count"], 55)
        self.assertFalse(any("ccel prose" in (w["detail"] or "").lower() for w in warns))
