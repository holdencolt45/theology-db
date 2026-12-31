import json
import tempfile
import unittest
from pathlib import Path

from theology_db.parse_commentaries import parse_gill
from theology_db.parse_sword import osis_to_text
from theology_db.parse_symbolics import parse_symbolics_document
from theology_db.refs import VerseIndex


class ParseTests(unittest.TestCase):
    def test_symbolics_question_and_proofs(self):
        data = {
            "id": "wsc",
            "kind": "catechism",
            "title": "Westminster Shorter Catechism",
            "short": "WSC",
            "aliases": ["Shorter Catechism"],
            "tradition": ["reformed"],
            "year": 1647,
            "edition": "1649",
            "questions": [
                {
                    "number": 1,
                    "question": "What is the chief end of man?",
                    "answer": "Man's chief end is to glorify God, and to enjoy him for ever.",
                    "section": None,
                    "segments": [
                        {
                            "text": "Man's chief end is to glorify God,",
                            "proofs": ["1 Corinthians 10:31"],
                            "refs": [{"printed": "1 Corinthians 10:31", "osis": ["1Cor.10.31"]}],
                        }
                    ],
                }
            ],
            "chapters": [],
            "clauses": [],
            "prose": [],
            "sections": [],
        }
        parsed = parse_symbolics_document(data)
        self.assertEqual(len(parsed["units"]), 1)
        unit = parsed["units"][0]
        self.assertEqual(unit["unit_kind"], "question")
        self.assertIn("chief end", unit["text"])
        self.assertEqual(unit["proofs"], [("1 Corinthians 10:31", "1Cor.10.31")])

    def test_empty_unit_omitted(self):
        data = {
            "id": "x",
            "kind": "creed",
            "title": "X",
            "clauses": [{"number": 1, "text": "   ", "segments": []}],
            "text": None,
        }
        parsed = parse_symbolics_document(data)
        self.assertEqual(parsed["units"], [])

    def test_gill_parser(self):
        payload = {
            "books": [
                {
                    "id": "GEN",
                    "introduction": "INTRODUCTION TO GENESIS",
                    "chapters": [
                        {
                            "chapter": {
                                "number": 1,
                                "content": [
                                    {"type": "verse", "number": 1, "content": ["In the beginning."]},
                                    {"type": "verse", "number": 2, "content": ["And the earth."]},
                                ],
                            }
                        }
                    ],
                }
            ]
        }
        index = VerseIndex(
            [
                (1001001, "GEN.1.1", "GEN", 1, 1),
                (1001002, "GEN.1.2", "GEN", 1, 2),
            ]
        )
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "gill.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            rows, _warnings, books = parse_gill(path, index, lean=False)
        self.assertEqual(books, {"GEN"})
        kinds = [r["unit_kind"] for r in rows]
        self.assertIn("book", kinds)
        self.assertEqual(sum(1 for r in rows if r["unit_kind"] == "verse"), 2)
        self.assertEqual(rows[1]["start_ref"], "GEN.1.1")

    def test_osis_to_text_strips_tags_and_keeps_title(self):
        raw = (
            '<title type="x-s3">The Creation.</title> '
            '<div sID="x" type="x-p"/>And God said, Let there be light.<lb/>'
            "And there was light.<div eID=\"x\" type=\"x-p\"/>"
        )
        heading, body = osis_to_text(raw)
        self.assertEqual(heading, "The Creation.")
        self.assertIn("Let there be light.", body)
        self.assertNotIn("<div", body)
        self.assertIsNone(osis_to_text("   ")[1])
