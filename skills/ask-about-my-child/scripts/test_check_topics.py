"""Tests of check_topics.py on a small made-up repository. Run: python3 test_check_topics.py"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

import check_topics  # noqa: E402

SKILL = """---
name: ask-about-my-child
description: "Use when a parent asks something."
license: CC-BY-SA-4.0
---

# Ask

Read `urgent-notes.md`, then `topics/sleep-and-screens.md`.
"""

TOPIC = """# Sleep and screens

Bedtime and naps.

## Answers

### SLEEP-01: A calm row of steps
- ages: 2-4, 4-6
- answer: Pick a few steps. Keep the order.
- evidence: limited
- caveat: none
- from: psych:DPA-01, psych:DPA-02
- sources: psych:S001

### SLEEP-02: What the goals ask
- ages: 4-6
- answer: The school works towards this.
- evidence: goal
- caveat: none
- from: ready:ELT-01
- sources: ready:G001

## When to talk to someone

### SLEEP-50: The nights stay hard
- ages: 4-6
- pattern: Your child often lies awake.
- period: About six months.
- who: The GP.
- caveat: It often passes.
- from: psych:DPS-01
- sources: psych:S002

## Sources

- psych:S001 | Mindell (2009). A routine | https://doi.org/10.1/a
- psych:S002 | Someone (2010). Nights | no URL
- ready:G001 | Government (2025). Goals | https://example.org/g
"""

RULES = """# Sleep

### DPA-01: A routine
- statement: Is there a routine?
- ages: 2-4
- origin: evidence
- grade: moderate
- sources: S001

Seen in a trial (S001).

### DPA-02: A routine later on
- statement: Is there a routine?
- ages: 4-6
- origin: evidence
- grade: limited
- sources: S001
"""

DECISIONS = """# Decisions

### WIM-01: No advertising
- statement: Is there no advertising?
- ages: 2-4, 4-6
- origin: decision: owner
- sources:
"""

SIGNALS = """# Signals

### DPS-01: Hard nights
- statement: Were the nights hard?
- ages: 4-6, 6-8
- origin: evidence
- grade: limited
- sources: S002
"""

GOALS = """# Goals

### ELT-01: Knows letters
- statement: Names letters.
- ages: 4-6, 6-7
- goal-origin: official-to-reach: MD 1.1
- sources: G001
"""


class Case(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.skill = self.root / "skills" / "ask-about-my-child"
        self.topic = "topics/sleep-and-screens.md"
        self.write(self.skill / "SKILL.md", SKILL)
        self.write(self.skill / "urgent-notes.md", "# Urgent notes\n")
        self.write(self.root / "specialists" / "urgent-notes.md", "# Urgent notes\n")
        self.write(self.skill / self.topic, TOPIC)
        psych, ready = self.root / "skills" / "psych", self.root / "skills" / "ready"
        self.write(psych / "rules" / "sleep.md", RULES)
        self.write(psych / "rules" / "decisions.md", DECISIONS)
        self.write(psych / "signals" / "sleep.md", SIGNALS)
        self.write(psych / "sources.md", "- S001 | Mindell. https://doi.org/10.1/a | type: x\n- S002 | Someone. | type: x\n")
        self.write(ready / "goals" / "letters.md", GOALS)
        self.write(ready / "sources.md", "- G001 | Government. https://example.org/g | type: x\n")

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def change(self, old, new, path=None):
        path = path or self.skill / self.topic
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def errors(self):
        return check_topics.check(self.root).errors

    def assertError(self, part):
        errors = self.errors()
        self.assertTrue(any(part in e for e in errors), f"{part!r} not in {errors}")


class FormatTest(Case):
    def test_valid_skill_has_no_errors(self):
        self.assertEqual(self.errors(), [])

    def test_field_problems(self):
        cases = [
            ("- caveat: none\n", "", "missing field caveat"),
            ("- caveat: none\n", "- caveat:\n", "empty field caveat"),
            ("- caveat: none\n", "- caveat: none\n- caveat: none\n", "field caveat twice"),
            ("- caveat: none\n", "- caveat: none\n- mood: good\n", "unknown field mood"),
            ("Keep the order.\n", "Keep the\norder.\n", "must stand on one line"),
            ("- ages: 2-4, 4-6\n- answer: Pick a few steps. Keep the order.\n",
             "- answer: Pick a few steps. Keep the order.\n- ages: 2-4, 4-6\n", "field order"),
            ("evidence: limited", "evidence: weak", "evidence 'weak'"),
            ("ages: 2-4, 4-6", "ages: 2-5", "ages '2-5'"),
            ("### SLEEP-02:", "### FEEL-02:", "prefix must be SLEEP"),
            ("### SLEEP-02:", "### SLEEP-01:", "ID used twice"),
            ("### SLEEP-02:", "### SLEEP-60:", "from 01 to 49"),
            ("### SLEEP-50:", "### SLEEP-03:", "from 50"),
            ("### SLEEP-02: What", "### SLEEP-2 What", "heading"),
            ("## Sources", "## Links", "unknown section"),
            ("Bedtime and naps.\n", "", "introduction"),
            ("# Sleep and screens\n", "", "title"),
        ]
        for old, new, message in cases:
            with self.subTest(message=message):
                self.write(self.skill / self.topic, TOPIC)
                self.change(old, new)
                self.assertError(message)

    def test_source_list_holds_exactly_the_used_sources(self):
        self.change("- psych:S002 | Someone (2010). Nights | no URL\n", "")
        self.assertError("psych:S002 is not in ## Sources")
        self.write(self.skill / self.topic, TOPIC + "- psych:S009 | Nobody | no URL\n")
        self.assertError("psych:S009 is used by no entry")

    def test_source_line_form(self):
        self.change("| no URL", "| none")
        self.assertError("source line")

    def test_id_is_unique_over_files(self):
        self.write(self.skill / "topics" / "learning-fast.md", TOPIC)
        self.assertError("ID used twice")

    def test_empty_section_may_be_left_out(self):
        head, rest = TOPIC.split("## When to talk to someone")
        sources = "## Sources" + rest.split("## Sources")[1]
        self.write(self.skill / self.topic, (head + sources).replace("- psych:S002 | Someone (2010). Nights | no URL\n", ""))
        self.assertEqual(self.errors(), [])

    def test_long_answer_is_a_warning(self):
        self.change("Keep the order.", "One. Two. Three. Four.")
        report = check_topics.check(self.root)
        self.assertEqual(report.errors, [])
        self.assertTrue(any("sentences" in w for w in report.warnings))


class SkillFolderTest(Case):
    def test_topic_file_not_named_in_skill(self):
        self.write(self.skill / "topics" / "learning-fast.md", TOPIC.replace("SLEEP", "FAST"))
        self.assertError("learning-fast.md is not named in SKILL.md")

    def test_named_topic_file_is_missing(self):
        self.change("then `topics", "then `topics/learning-fast.md` and `topics", self.skill / "SKILL.md")
        self.assertError("topics/learning-fast.md does not exist")

    def test_unknown_topic_file(self):
        self.write(self.skill / "topics" / "other.md", TOPIC)
        self.assertError("no ID prefix is known")

    def test_urgent_list(self):
        self.write(self.skill / "urgent-notes.md", "# Other\n")
        self.assertError("differs from specialists/urgent-notes.md")
        (self.skill / "urgent-notes.md").unlink()
        self.assertError("urgent-notes.md is missing")

    def test_reference_outside_the_folder(self):
        for text in ("`../psych/SKILL.md`", "[x](../psych/sources.md)", "`${CLAUDE_SKILL_DIR}/topics`",
                     "`specialists/urgent-notes.md`", "`skills/psych`", "[x](/Users/me/a.txt)"):
            with self.subTest(text=text):
                self.write(self.skill / "SKILL.md", SKILL + text + "\n")
                self.assertError("leaves the skill folder")

    def test_web_link_and_neighbour_topic_are_fine(self):
        self.write(self.skill / "SKILL.md", SKILL + "[x](https://example.org/skills/a.md)\n")
        self.change("Bedtime and naps.", "Bedtime, see `sleep-and-screens.md`.")
        self.assertEqual(self.errors(), [])

    def test_frontmatter(self):
        self.write(self.skill / "SKILL.md", SKILL.replace("Use when", "Helps when"))
        self.assertError("starts with 'Use when'")
        self.write(self.skill / "SKILL.md", SKILL.replace("asks something", "x" * 1025))
        self.assertError("1024")

    def test_name_must_be_the_folder_name(self):
        for name in ("name: ask-about-my-kid\n", "name: ask-about-my-child-2\n", ""):
            with self.subTest(name=name):
                self.write(self.skill / "SKILL.md", SKILL.replace("name: ask-about-my-child\n", name))
                self.assertError("name must be 'ask-about-my-child'")
        self.write(self.skill / "SKILL.md", SKILL.replace("name: ask-about-my-child", 'name: "ask-about-my-child"'))
        self.assertEqual(self.errors(), [])


class SiblingTest(Case):
    def test_unknown_ids(self):
        self.change("from: psych:DPA-01,", "from: psych:DPA-77,")
        self.assertError("psych:DPA-77 does not exist")
        self.write(self.skill / self.topic, TOPIC.replace("psych:S001", "psych:S077"))
        self.assertError("psych:S077 does not exist")
        self.write(self.skill / self.topic, TOPIC.replace("ready:", "gone:"))
        self.assertError("gone:ELT-01 does not exist")

    def test_ages_may_use_the_union_but_not_more(self):
        self.change("ages: 2-4, 4-6", "ages: 2-4, 4-6, 6-8")
        self.assertError("wider than the cited rules (6, 7)")

    def test_all_means_every_age_of_that_skill(self):
        self.change("ages: 4-6, 6-7", "ages: all", self.root / "skills/ready/goals/letters.md")
        self.assertEqual(self.errors(), [])
        self.assertEqual(max(check_topics.years("all", "how-children-learn")), 7)
        self.assertEqual(min(check_topics.years("all", "how-pupils-learn")), 6)

    def test_evidence_not_stronger_than_weakest(self):
        self.change("evidence: limited", "evidence: moderate")
        self.assertError("stronger than the weakest cited grade (limited)")

    def test_weaker_evidence_is_allowed(self):
        self.change("evidence: limited", "evidence: consensus")
        self.assertEqual(self.errors(), [])

    def test_goal_needs_a_cited_goal(self):
        self.change("evidence: limited", "evidence: goal")
        self.assertError("no cited goal")
        self.write(self.skill / self.topic, TOPIC.replace("evidence: goal", "evidence: limited"))
        self.assertError("evidence must be goal")

    def test_owner_decision_is_no_evidence(self):
        self.change("psych:DPA-02", "psych:WIM-01")
        self.assertError("decision of the owner")

    def test_source_must_be_named_by_a_cited_rule(self):
        self.change("sources: psych:S001", "sources: psych:S001, psych:S002")
        self.assertError("psych:S002 is named by no cited rule")

    def test_url_must_be_the_one_of_the_skill(self):
        self.change("10.1/a", "10.1/b")
        self.assertError("URL is not in")

    def test_part_of_a_url_is_not_the_url(self):
        for url in ("https://doi.org/10.1/", "https://doi.org", "https://doi.org/10.1/a/more"):
            with self.subTest(url=url):
                self.write(self.skill / self.topic, TOPIC.replace("https://doi.org/10.1/a", url))
                self.assertError("URL is not in")

    def test_punctuation_around_a_url_is_not_part_of_it(self):
        sources = self.root / "skills" / "psych" / "sources.md"
        for url, written in (("https://doi.org/10.1/a", "(see https://doi.org/10.1/a)."),
                             ("https://doi.org/10.1/a", "https://doi.org/10.1/a; https://example.org/b"),
                             ("https://example.org/b", "https://doi.org/10.1/a, https://example.org/b"),
                             ("https://doi.org/10.1/a(09)1", "https://doi.org/10.1/a(09)1")):
            with self.subTest(written=written):
                self.write(sources, f"- S001 | Mindell. {written} | type: x\n- S002 | Someone. | type: x\n")
                self.write(self.skill / self.topic, TOPIC.replace("https://doi.org/10.1/a", url))
                self.assertEqual(self.errors(), [])


class CliTest(Case):
    def run_cli(self, root):
        return subprocess.run([sys.executable, str(SCRIPTS / "check_topics.py"), "--repo", str(root)],
                              capture_output=True, text=True)

    def test_exit_codes(self):
        result = self.run_cli(self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.change("evidence: limited", "evidence: strong")
        result = self.run_cli(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("ERROR: topics/sleep-and-screens.md: SLEEP-01:", result.stdout)

    def test_without_siblings_it_says_what_it_skipped(self):
        alone = self.root / "unzipped" / "ask-about-my-child"
        shutil.copytree(self.skill, alone)
        self.change("psych:DPA-01", "psych:DPA-77", alone / self.topic)
        for root in (alone, alone.parent):
            with self.subTest(root=root.name):
                result = self.run_cli(root)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("SKIPPED", result.stdout)

    def test_no_skill_is_an_error(self):
        self.assertEqual(self.run_cli(self.root / "specialists").returncode, 1)


if __name__ == "__main__":
    unittest.main()
