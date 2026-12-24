"""Tests of build_parent_zip.py in a temporary folder. Run: python3 test_build_parent_zip.py"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "build_parent_zip.py"


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.zip = self.root / "downloads" / "ask-about-my-child.zip"
        self.skill = self.root / "skills" / "ask-about-my-child"
        for name in ("SKILL.md", "urgent-notes.md", "topics/b.md", "topics/a.md", "topics/.DS_Store",
                     "goals/kindergarten.md", "goals/.DS_Store",
                     "scripts/check_topics.py", "scripts/__pycache__/x.pyc"):
            path = self.skill / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name, encoding="utf-8")
        (self.root / "LICENSE").write_text("licence", encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--repo", str(self.root), *args],
                              capture_output=True, text=True)

    def test_holds_only_the_files_for_parents(self):
        self.assertEqual(self.run_cli().returncode, 0)
        with zipfile.ZipFile(self.zip) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.namelist(), [
                "ask-about-my-child/LICENSE", "ask-about-my-child/SKILL.md", "ask-about-my-child/goals/kindergarten.md",
                "ask-about-my-child/topics/a.md", "ask-about-my-child/topics/b.md", "ask-about-my-child/urgent-notes.md"])
            self.assertEqual(archive.read("ask-about-my-child/topics/a.md"), b"topics/a.md")

    def test_same_bytes_whatever_the_file_times_and_modes(self):
        self.run_cli()
        first = self.zip.read_bytes()
        os.utime(self.skill / "SKILL.md", (1, 1))
        (self.skill / "SKILL.md").chmod(0o600)
        self.run_cli()
        self.assertEqual(self.zip.read_bytes(), first)

    def test_check(self):
        self.assertEqual(self.run_cli("--check").returncode, 1)
        self.assertFalse(self.zip.exists())
        self.run_cli()
        self.assertEqual(self.run_cli("--check").returncode, 0)
        built = self.zip.read_bytes()
        (self.skill / "topics" / "a.md").write_text("new", encoding="utf-8")
        self.assertEqual(self.run_cli("--check").returncode, 1)
        self.assertEqual(self.zip.read_bytes(), built)

    def test_missing_input_builds_nothing(self):
        (self.skill / "urgent-notes.md").unlink()
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("urgent-notes.md", result.stdout)
        self.assertFalse(self.zip.exists())

    def test_without_goals_builds_nothing(self):
        (self.skill / "goals" / "kindergarten.md").unlink()
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no goals files", result.stdout)
        self.assertFalse(self.zip.exists())


if __name__ == "__main__":
    unittest.main()
