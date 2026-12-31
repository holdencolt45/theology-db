import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class CliTests(unittest.TestCase):
    def test_build_help_does_not_build(self):
        db = ROOT / "theology.db"
        existed = db.exists()
        proc = subprocess.run(
            [sys.executable, str(ROOT / "build_theology_db.py"), "--help"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("--root", proc.stdout)
        self.assertIn("--build-date", proc.stdout)
        self.assertIn("--lean", proc.stdout)
        self.assertEqual(db.exists(), existed)

    def test_verify_help(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "verify_theology_db.py"), "--help"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("--scripture-db", proc.stdout)
