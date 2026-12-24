"""Tests of what the shared validator checks for the six specialist skills together.

The checks on one rule (bands, grades, sources, contents list) are tested in the speech-therapist
skill, the forbidden words of each field in the skill itself.
"""
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SPECIALISTS = Path(__file__).resolve().parent
SKILLS = SPECIALISTS.parent / "skills"
PREFIXES = {
    "speech-therapist": ("SPT", "SPS"),
    "occupational-therapist": ("OTA", "OTS"),
    "remedial-educator": ("RMA", "RMS"),
    "psychomotor-therapist": ("PMA", "PMS"),
    "developmental-psychologist": ("DPA", "DPS"),
    "giftedness-specialist": ("GFA", "GFS"),
}
CHILD_SKILLS = {"how-children-learn", "how-pupils-learn", "ready-for-first-grade", "ready-for-secondary-school"}
NOTES_PATH = "${CLAUDE_SKILL_DIR}/urgent-notes.md"
OUTSIDE = 'stands outside a sentence that starts with "Overlaps"'
SOURCE = (
    "- S001 | Author (2020). A study. https://example.org | type: peer-reviewed "
    "| population: 2-12 | language: nl | access: full-text"
)
SHARED_FIELDS = {"ages": "4-6", "origin": "evidence", "grade": "moderate", "sources": "S001"}
ADVICE_FIELDS = {
    "statement": "Is the task said in one sentence?", "kind": "how-to", "warning": "no", "extrapolated": "no",
    "secondary": "no", "check": "Read the task.", **SHARED_FIELDS,
}
SIGNAL_FIELDS = {
    "statement": "Does the pattern stay in the notes?", "school-year": "K2, K3", "data": "the adult's dated note",
    "persistence": "over half a year", "false-positives": "a tired week",
    "parent-message": "Je merkt dit al lang. Bespreek het eens rustig.", "referral": "de huisarts of het CLB",
    "in-care": "Neem dit mee naar de volgende afspraak.", "home-watch": "Let erop wanneer het vlot gaat.",
    **SHARED_FIELDS,
}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validator(skill):
    """Return a fresh shared validator, set up for the skill."""
    module = load(SPECIALISTS / "check_rules.py", "shared_check_rules_under_test")
    module.set_skill(skill)
    return module


def rule(rule_id, fields, rationale, **overrides):
    lines = [f"- {key}: {value}" for key, value in {**fields, **overrides}.items()]
    return f"### {rule_id}: Some title\n" + "\n".join(lines) + f"\n\n{rationale}\n"


class SkillCase(unittest.TestCase):
    """A skill in <tmp>/skills/<skill>, with its own copy of the urgent list."""
    skill = "occupational-therapist"

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.claude = Path(self._tmp.name).resolve() / ".claude"
        self.root = self.claude / "skills" / self.skill
        self.notes = self.root / "urgent-notes.md"
        self.write(self.notes, "# Urgent notes\n")

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def write_rules(self, folder, text, rule_id):
        contents = f"## Contents\n\n- {rule_id}: Some title\n\n"
        self.write(self.root / folder / "topic.md", f"# Topic\n\n{contents}{text}")

    def build(self, rationale="Rationale.", signal_rationale="Rationale.", skill_md=None, **overrides):
        """Write one advice rule, one signal rule and a SKILL.md; return the errors."""
        advice_prefix, signal_prefix = PREFIXES[self.skill]
        self.write_rules("rules", rule(f"{advice_prefix}-01", ADVICE_FIELDS, rationale, **overrides), f"{advice_prefix}-01")
        self.write_rules("signals", rule(f"{signal_prefix}-01", SIGNAL_FIELDS, signal_rationale), f"{signal_prefix}-01")
        self.write(self.root / "sources.md", f"# Sources\n\n{SOURCE}\n")
        if skill_md is None:
            skill_md = f"An urgent note: `{NOTES_PATH}`."
        self.write(self.root / "SKILL.md", f"# Skill\n\n{skill_md}\n")
        return self.errors()

    def errors(self):
        module = validator(self.skill)
        skills = {}
        for name in module.OTHER_SKILLS:
            directory = Path(self._tmp.name) / "others" / name / "rules"
            ids = [f"{prefix}-{n}" for prefix in PREFIXES.get(name, ("SUP",)) for n in ("01", "02")]
            self.write(directory / "ids.md", "".join(f"### {i}: Title\n" for i in ids))
            skills[name] = [directory]
        return module.validate(self.root, skills)[0]

    def assertOneError(self, errors, *texts):
        self.assertEqual(len(errors), 1, errors)
        for text in texts:
            self.assertIn(text, errors[0])


class SetSkillTests(unittest.TestCase):
    def test_each_skill_gets_its_prefixes_and_may_cite_every_other_skill(self):
        for skill, prefixes in PREFIXES.items():
            with self.subTest(skill=skill):
                module = validator(skill)
                self.assertEqual((module.ADVICE_PREFIX, module.SIGNAL_PREFIX), prefixes)
                self.assertEqual(set(module.OTHER_SKILLS), CHILD_SKILLS | set(PREFIXES) - {skill})

    def test_the_rules_and_signals_of_another_specialist_skill_are_read(self):
        for skill in set(PREFIXES) - {"speech-therapist"}:
            self.assertEqual(validator("speech-therapist").OTHER_SKILLS[skill], ("rules", "signals"))


class OverlapsTests(SkillCase):
    def test_an_id_after_overlaps_passes(self):
        for text in (
            "Overlaps speech-therapist:SPT-01.",
            "An inference. Overlaps speech-therapist:SPT-01, remedial-educator:RMA-02.",
            "An inference. Overlaps\nspeech-therapist:SPT-01 (4 to 6) and\npsychomotor-therapist:PMS-01.",
            "It says \"wacht niet\". Overlaps developmental-psychologist:DPA-01.",
            "Real harm (inference). Overlaps how-children-learn:SUP-01, giftedness-specialist:GFA-01.",
        ):
            with self.subTest(text=text):
                self.assertEqual(self.build(text, text), [])

    def test_an_id_outside_an_overlaps_sentence_fails_in_a_rationale(self):
        for text in (
            "As speech-therapist:SPT-01 says.",
            "The route is speech-therapist:SPT-01 (4 to 6).",
            "This overlaps speech-therapist:SPT-01.",
            "Overlaps how-children-learn:SUP-01. For older pupils see speech-therapist:SPT-01.",
            "Overlaps\nhow-children-learn:SUP-01.\nspeech-therapist:SPT-01 has the rest.",
            "Overlaps how-children-learn:SUP-01\n\nspeech-therapist:SPT-01",
        ):
            with self.subTest(text=text):
                self.assertOneError(self.build(text), "rules/topic.md:OTA-01: speech-therapist:SPT-01", OUTSIDE)

    def test_a_signal_file_is_read_too(self):
        errors = self.build(signal_rationale="When speech-therapist:SPS-01 holds, that one is given.")
        self.assertOneError(errors, "signals/topic.md:OTS-01: speech-therapist:SPS-01", OUTSIDE)

    def test_a_field_and_the_text_above_the_rules_are_read_too(self):
        self.assertOneError(self.build(check="Read it. The hands are speech-therapist:SPT-01."), "OTA-01", OUTSIDE)
        self.build()
        path = self.root / "rules" / "topic.md"
        self.write(path, path.read_text(encoding="utf-8").replace("# Topic\n", "# Topic\n\nSee speech-therapist:SPT-01.\n"))
        self.assertOneError(self.errors(), "rules/topic.md:-: speech-therapist:SPT-01 (line 3)", OUTSIDE)

    def test_skill_md_is_read_too(self):
        errors = self.build(skill_md=f"`{NOTES_PATH}`\n\n| Topic | `speech-therapist:SPT-01` |")
        self.assertOneError(errors, "SKILL.md:-: speech-therapist:SPT-01 (line 5)", OUTSIDE)

    def test_every_id_counts_with_its_line(self):
        errors = self.build("As speech-therapist:SPT-01\nand remedial-educator:RMA-01 say.")
        self.assertEqual(len(errors), 2, errors)
        lines = [int(re.search(r"\(line (\d+)\)", e).group(1)) for e in errors]
        self.assertEqual(lines[1] - lines[0], 1)

    def test_a_child_skill_and_an_own_id_may_stand_anywhere(self):
        self.assertEqual(self.build("As how-children-learn:SUP-01 and OTS-01 say, how-pupils-learn:SUP-02 too."), [])

    def test_an_id_without_its_skill_name_fails_also_after_overlaps(self):
        for text in ("As GFA-01 says.", "Overlaps GFA-01."):
            with self.subTest(text=text):
                self.assertOneError(self.build(text), "unknown ID GFA-01; cite another skill's ID with its skill name")

    def test_it_holds_for_every_specialist_skill(self):
        for skill in PREFIXES:
            other = "remedial-educator" if skill == "speech-therapist" else "speech-therapist"
            ref = f"{other}:{PREFIXES[other][0]}-01"
            with self.subTest(skill=skill):
                self.skill = skill
                self.root = self.claude / "skills" / skill
                self.write(self.root / "urgent-notes.md", "# Urgent notes\n")
                self.assertEqual(self.build(f"Overlaps {ref}."), [])
                self.assertOneError(self.build(f"See {ref}."), ref, OUTSIDE)


class UrgentNotesTests(SkillCase):
    def test_a_skill_md_that_does_not_name_its_list_fails(self):
        self.assertOneError(self.build(skill_md="No list."), f"SKILL.md:-: does not name {NOTES_PATH}")

    def test_a_missing_list_fails(self):
        self.notes.unlink()
        self.assertOneError(self.build(), f"SKILL.md:-: {NOTES_PATH} not found")

    def test_a_list_next_to_the_validator_does_not_count(self):
        self.notes.unlink()
        self.write(self.claude / "specialists" / "urgent-notes.md", "# Urgent notes\n")
        self.assertOneError(self.build(), f"SKILL.md:-: {NOTES_PATH} not found")


class OtherSkillFileTests(SkillCase):
    MESSAGE = "names a file of another specialist skill"

    def errors_for(self, text):
        return self.build(skill_md=f"`{NOTES_PATH}`\n\n{text}")

    def test_a_file_of_another_specialist_skill_fails(self):
        for path in (
            "skills/speech-therapist/SKILL.md", "speech-therapist/scripts/check_rules.py",
            "${CLAUDE_SKILL_DIR}/../remedial-educator/signals/reading.md", "skills/speech-therapist",
        ):
            with self.subTest(path=path):
                self.assertOneError(self.errors_for(f"Read `{path}`."), f"SKILL.md:-: {self.MESSAGE}", "(line 5)")

    def test_own_files_child_skills_and_a_bare_name_pass(self):
        for text in (
            "`skills/occupational-therapist/rules/topic.md`", "`skills/how-children-learn/SKILL.md`",
            "Speech is `speech-therapist`.", "`specialists/check_rules.py`",
        ):
            with self.subTest(text=text):
                self.assertEqual(self.errors_for(text), [])


class UrgentListTests(unittest.TestCase):
    def setUp(self):
        self.text = (SPECIALISTS / "urgent-notes.md").read_text(encoding="utf-8")

    def test_the_list_stays_short(self):
        self.assertLessEqual(len(self.text.splitlines()), 200)

    def test_no_line_or_route_holds_a_word_a_skill_bans(self):
        quotes = re.findall(r'"([^"]+)"', " ".join(self.text.split()))
        self.assertTrue(any("Bel nu meteen 112" in quote for quote in quotes))
        for skill in PREFIXES:
            module = load(SKILLS / skill / "scripts" / "check_rules.py", "check_rules_of_a_skill")
            for quote in quotes:
                with self.subTest(skill=skill, quote=quote):
                    self.assertIsNone(module.BANNED_RE.search(quote))
                    self.assertIsNone(module.DIAGNOSIS_RE.search(quote))


class CopyTests(unittest.TestCase):
    """The check of each skill runs in a copy of skills next to a copy of specialists."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.claude = Path(self._tmp.name) / ".claude"
        shutil.copytree(SKILLS, self.claude / "skills", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SPECIALISTS, self.claude / "specialists", ignore=shutil.ignore_patterns("__pycache__"))

    def run_cli(self, skill, *args):
        script = self.claude / "skills" / skill / "scripts" / "check_rules.py"
        return subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8")

    def test_every_skill_runs_with_and_without_its_folder_named(self):
        for skill in PREFIXES:
            with self.subTest(skill=skill):
                own = self.run_cli(skill, "--coverage")
                named = self.run_cli(skill, "--coverage", self.claude / "skills" / skill)
                self.assertEqual(own.stderr, "")
                self.assertIn("| band | advice | signals |", own.stdout)
                self.assertEqual(own.stdout, named.stdout)

    def test_the_copy_uses_its_own_list_and_the_shared_validator_of_the_copy(self):
        for skill in PREFIXES:
            with self.subTest(skill=skill):
                (self.claude / "skills" / skill / "urgent-notes.md").unlink(missing_ok=True)
                self.assertIn(f"{NOTES_PATH} not found", self.run_cli(skill).stdout)
        (self.claude / "specialists" / "check_rules.py").unlink()
        for skill in PREFIXES:
            with self.subTest(skill=skill):
                self.assertNotEqual(self.run_cli(skill).stderr, "")


class SharedCliTests(unittest.TestCase):
    def test_the_shared_file_by_itself_points_to_the_skills(self):
        result = subprocess.run([sys.executable, str(SPECIALISTS / "check_rules.py")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("scripts/check_rules.py", result.stderr)


if __name__ == "__main__":
    unittest.main()
