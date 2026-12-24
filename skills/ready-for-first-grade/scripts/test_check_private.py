import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from check_private import find_private, git_env


class FindPrivateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.skill = self.root / "skill"
        self.skill.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def deny(self, text):
        path = self.root / "terms.txt"
        path.write_text(text, encoding="utf-8")
        return path

    def test_absent_deny_list_skips(self):
        self.assertIsNone(find_private(self.root / "missing.txt", [self.skill]))

    def test_term_hit_reports_file_and_line(self):
        (self.skill / "a.md").write_text("fine\nabout Lotte here\n", encoding="utf-8")
        errors = find_private(self.deny("Lotte\n"), [self.skill])
        self.assertEqual(len(errors), 1)
        self.assertIn("a.md:2", errors[0])
        self.assertIn("private term 'Lotte'", errors[0])

    def test_term_is_whole_word_case_insensitive(self):
        (self.skill / "a.md").write_text("LOTTE\nLotter\n", encoding="utf-8")
        errors = find_private(self.deny("Lotte\n"), [self.skill])
        self.assertEqual(len(errors), 1)
        self.assertIn("a.md:1", errors[0])

    def test_phrase_matches_whole_words(self):
        (self.skill / "a.md").write_text("A Big Red Fox\n", encoding="utf-8")
        self.assertEqual(len(find_private(self.deny("a big red fox\n"), [self.skill])), 1)

    def test_comments_and_blank_lines_ignored(self):
        (self.skill / "a.md").write_text("# note\nplain\n", encoding="utf-8")
        self.assertEqual(find_private(self.deny("# note\n\n"), [self.skill]), [])

    def test_letter_set_any_order(self):
        (self.skill / "a.md").write_text("letters (w, q, e, z)\nonly q, z\nx/y\n", encoding="utf-8")
        errors = find_private(self.deny("letters: q w e z\n"), [self.skill])
        self.assertEqual(len(errors), 1)
        self.assertIn("a.md:1", errors[0])

    def test_letter_set_slash_separated(self):
        (self.skill / "a.md").write_text("Q/W/E/Z\n", encoding="utf-8")
        self.assertEqual(len(find_private(self.deny("letters: q w e z\n"), [self.skill])), 1)

    def hits(self, text):
        (self.skill / "a.md").write_text(text + "\n", encoding="utf-8")
        return len(find_private(self.deny("letters: q w e z\n"), [self.skill]))

    def test_letter_list_with_and_hits(self):
        self.assertEqual(self.hits("q, w, e and z"), 1)

    def test_partial_letter_list_with_en_hits(self):
        self.assertEqual(self.hits("z, q en w"), 1)

    def test_two_letters_alone_do_not_hit(self):
        self.assertEqual(self.hits("q and w"), 0)

    def test_list_with_letter_outside_set_does_not_hit(self):
        self.assertEqual(self.hits("q, w, c"), 0)

    def test_clean_dir_passes(self):
        (self.skill / "a.md").write_text("nothing here\n", encoding="utf-8")
        self.assertEqual(find_private(self.deny("Lotte\n"), [self.skill]), [])


class IgnoredFilesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        self.docs = self.repo / "docs"
        (self.docs / "loop").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True, env=git_env())
        (self.repo / ".gitignore").write_text("/docs/loop\n", encoding="utf-8")
        self.deny = Path(self.tmp.name) / "terms.txt"
        self.deny.write_text("Lotte\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_ignored_file_with_a_term_does_not_hit(self):
        (self.docs / "loop" / "run.jsonl").write_text("Lotte\n", encoding="utf-8")
        self.assertEqual(find_private(self.deny, [self.docs]), [])

    def test_tracked_file_with_a_term_still_hits(self):
        (self.docs / "plan.md").write_text("Lotte\n", encoding="utf-8")
        errors = find_private(self.deny, [self.docs])
        self.assertEqual(len(errors), 1)
        self.assertIn("plan.md:1", errors[0])

    def test_tracked_file_under_an_ignored_pattern_still_hits(self):
        forced = self.docs / "loop" / "kept.md"
        forced.write_text("Lotte\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "-f", str(forced)], check=True, env=git_env())
        self.assertEqual(len(find_private(self.deny, [self.docs])), 1)


class GitEnvTest(unittest.TestCase):
    def test_every_git_variable_is_dropped_and_the_others_stay(self):
        hook = {"GIT_DIR": "/repo/.git", "GIT_CONFIG_GLOBAL": "/dev/null", "SCHOOL_KEPT": "1"}
        with mock.patch.dict(os.environ, hook):
            env = git_env()
        self.assertEqual([key for key in env if key.startswith("GIT_")], [])
        self.assertEqual(env["SCHOOL_KEPT"], "1")


if __name__ == "__main__":
    unittest.main()
