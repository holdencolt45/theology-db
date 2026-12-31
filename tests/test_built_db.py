import sqlite3
import unittest
from pathlib import Path

from theology_db.assemble import sqlite_ro_uri
from theology_db.verify import verify_database

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "theology.db"
SCRIPTURE = ROOT.parent / "Scripture-db" / "Scripture.db"


@unittest.skipUnless(DB.is_file(), "theology.db has not been built yet")
class BuiltDatabaseTests(unittest.TestCase):
    def test_verify_with_scripture(self):
        scripture = SCRIPTURE if SCRIPTURE.is_file() else None
        notes = verify_database(DB, scripture, ROOT / "theology.db.sha256")
        self.assertTrue(any("OK" in n or "sha256" in n for n in notes))

    def test_no_empty_commentary_text(self):
        con = sqlite3.connect(sqlite_ro_uri(DB), uri=True)
        try:
            n = con.execute("SELECT COUNT(*) FROM commentaries WHERE text = '' OR text IS NULL").fetchone()[0]
            self.assertEqual(n, 0)
            docs = {r[0] for r in con.execute("SELECT document_id FROM documents")}
            self.assertIn("wcf1646", docs)
            self.assertIn("heidelberg", docs)
            works = {r[0] for r in con.execute("SELECT DISTINCT work_id FROM commentaries")}
            self.assertEqual(
                works,
                {
                    "gill-exposition",
                    "henry-commentary",
                    "calvin-commentaries",
                    "spurgeon-treasury-of-david",
                },
            )
            treatises = {r[0] for r in con.execute("SELECT DISTINCT work_id FROM treatise_sections")}
            self.assertIn("calvin-institutes", treatises)
            self.assertIn("owen-mortification", treatises)
            self.assertIn("luther-95-theses", treatises)
            self.assertIn("clement-1-clement", treatises)
            self.assertIn("didache", treatises)
            self.assertIn("justin-first-apology", treatises)
            self.assertIn("irenaeus-against-heresies", treatises)
            n_cite = con.execute("SELECT COUNT(*) FROM father_citations").fetchone()[0]
            self.assertGreaterEqual(n_cite, 1000)
            n_ante = con.execute("SELECT COUNT(*) FROM v_ante_nicene_section").fetchone()[0]
            self.assertGreaterEqual(n_ante, 20)
            n_fts = con.execute("SELECT COUNT(*) FROM treatise_fts").fetchone()[0]
            n_sec = con.execute("SELECT COUNT(*) FROM treatise_sections").fetchone()[0]
            self.assertEqual(n_fts, n_sec)
            n_empty = con.execute(
                "SELECT COUNT(*) FROM treatise_sections WHERE text = '' OR text IS NULL"
            ).fetchone()[0]
            self.assertEqual(n_empty, 0)
            licenses = {r[0] for r in con.execute("SELECT DISTINCT license FROM works")}
            for lic in licenses:
                low = lic.lower()
                self.assertNotIn("ccel", low)
                self.assertNotIn("by-sa", low)
                self.assertNotIn("non-commercial", low)
                self.assertNotIn("gpl", low)
        finally:
            con.close()

    def test_readonly_open(self):
        con = sqlite3.connect(sqlite_ro_uri(DB), uri=True)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                con.execute("INSERT INTO authors(author_id, name) VALUES ('x','y')")
        finally:
            con.close()
