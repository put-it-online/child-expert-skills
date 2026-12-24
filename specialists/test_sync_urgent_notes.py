"""Tests of the script that copies the urgent list into each skill that reads it."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SPECIALISTS = Path(__file__).resolve().parent
SKILLS = SPECIALISTS.parent / "skills"
SCRIPT = "sync_urgent_notes.py"
READERS = (
    "speech-therapist", "occupational-therapist", "remedial-educator", "psychomotor-therapist",
    "developmental-psychologist", "giftedness-specialist", "ask-about-my-child",
)


class CopiesTests(unittest.TestCase):
    def test_every_copy_equals_the_master(self):
        master = (SPECIALISTS / "urgent-notes.md").read_bytes()
        for skill in READERS:
            with self.subTest(skill=skill):
                copy = SKILLS / skill / "urgent-notes.md"
                self.assertTrue(copy.is_file(), f"{copy} is missing")
                self.assertEqual(copy.read_bytes(), master, f"{copy} differs: run specialists/{SCRIPT}")


class SyncTests(unittest.TestCase):
    """The script runs in <tmp>/specialists/, next to an empty <tmp>/skills/."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "specialists").mkdir()
        (self.root / "skills").mkdir()
        shutil.copy(SPECIALISTS / SCRIPT, self.root / "specialists")
        self.master = self.root / "specialists" / "urgent-notes.md"
        self.master.write_bytes("# Urgent notes\n\nEén lijst.\n".encode("utf-8"))

    def copy(self, skill):
        return self.root / "skills" / skill / "urgent-notes.md"

    def run_script(self, *args):
        script = self.root / "specialists" / SCRIPT
        return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8")

    def test_it_writes_every_copy(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        for skill in READERS:
            with self.subTest(skill=skill):
                self.assertEqual(self.copy(skill).read_bytes(), self.master.read_bytes())
        self.assertEqual(self.run_script("--check").returncode, 0)

    def test_it_replaces_a_different_copy(self):
        self.run_script()
        self.copy(READERS[0]).write_text("old", encoding="utf-8")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(self.copy(READERS[0]).read_bytes(), self.master.read_bytes())

    def test_check_names_each_missing_or_different_copy_and_writes_nothing(self):
        self.run_script()
        missing, different = self.copy(READERS[0]), self.copy(READERS[1])
        missing.unlink()
        different.write_text("old", encoding="utf-8")
        result = self.run_script("--check")
        self.assertEqual(result.returncode, 1)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 2, result.stdout)
        self.assertIn(f"skills/{READERS[0]}/urgent-notes.md: missing", lines[0])
        self.assertIn(f"skills/{READERS[1]}/urgent-notes.md: differs", lines[1])
        self.assertFalse(missing.exists())
        self.assertEqual(different.read_text(encoding="utf-8"), "old")

    def test_an_unknown_argument_fails_and_writes_nothing(self):
        self.assertEqual(self.run_script("--chekc").returncode, 2)
        self.assertFalse(self.copy(READERS[0]).exists())


if __name__ == "__main__":
    unittest.main()
