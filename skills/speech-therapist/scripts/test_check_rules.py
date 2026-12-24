import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import check_rules

SCRIPTS = Path(__file__).parent
PARENT_FIELDS = ("parent-message", "referral", "in-care", "home-watch")
SOURCE_LINE = (
    "- {id} | Author (2020). A study. https://example.org | type: {type} "
    "| population: {population} | language: nl | access: full-text"
)
ADVICE_FIELDS = {
    "statement": "Does the exercise say the sound, not the letter name?",
    "ages": "4-6",
    "kind": "how-to",
    "warning": "no",
    "origin": "evidence",
    "grade": "moderate",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Listen to the instruction audio.",
    "sources": "S001",
}
SIGNAL_FIELDS = {
    "statement": "Does the child still drop the first sound of most words?",
    "ages": "4-6",
    "school-year": "K2, K3",
    "data": "the answers of the first-sound task per session",
    "persistence": "in at least four sessions spread over three weeks",
    "false-positives": "a new letter set that week, a cold, a tired day",
    "parent-message": "We zien dit al enkele weken. Bespreek het eens met de juf of een logopedist.",
    "referral": "de huisarts of het CLB, daarna een logopedist",
    "in-care": "Neem dit mee naar de volgende sessie bij de logopedist.",
    "home-watch": "Let erop of het ook gebeurt als je kind vrij vertelt.",
    "origin": "evidence",
    "grade": "moderate",
    "sources": "S001",
}


def block(rule_id, defaults, overrides):
    fields = {**defaults, **overrides}
    lines = [f"### {rule_id}: Some title"]
    lines += [f"- {k}: {v}".rstrip() if v == "" else f"- {k}: {v}" for k, v in fields.items() if v is not None]
    return "\n".join(lines) + "\n\nRationale.\n"


def advice(rule_id="SPT-01", **overrides):
    return block(rule_id, ADVICE_FIELDS, overrides)


def signal(rule_id="SPS-01", **overrides):
    return block(rule_id, SIGNAL_FIELDS, overrides)


def decision(rule_id="WIM-01", **overrides):
    return block(rule_id, ADVICE_FIELDS, {"origin": "decision: owner", "grade": None, "sources": "", **overrides})


def source(source_id="S001", type="peer-reviewed", population="2-12"):
    return SOURCE_LINE.format(id=source_id, type=type, population=population)


class RuleCheckCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "speech-therapist"
        (self.root / "rules").mkdir(parents=True)
        (self.root / "signals").mkdir()
        (self.root / "urgent-notes.md").write_text("# Urgent notes\n", encoding="utf-8")

    def write_rule_file(self, path, blocks):
        titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
        contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
        path.write_text(f"# {path.stem}\n\n" + contents + "\n".join(blocks))

    def build(self, rules=None, signals=None, sources=None):
        """rules and signals: {filename: [block, ...]}, sources: [source line, ...]"""
        rules = {"speech-sounds.md": [advice()]} if rules is None else rules
        signals = {} if signals is None else signals
        sources = [source()] if sources is None else sources
        for folder, files in (("rules", rules), ("signals", signals)):
            for old in (self.root / folder).glob("*.md"):
                old.unlink()
            for name, blocks in files.items():
                self.write_rule_file(self.root / folder / name, blocks)
        (self.root / "sources.md").write_text("# Sources\n\n" + "\n".join(sources) + "\n")

    def other_skills(self, ids=None):
        """Write the four child skills with the given IDs per skill; return their directory map."""
        ids = ids or {}
        skills = {}
        for name in check_rules.OTHER_SKILLS:
            directory = Path(self._tmp.name) / "others" / name / "rules"
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "ids.md").write_text("".join(f"### {i}: Title\n" for i in ids.get(name, ())))
            skills[name] = [directory]
        return skills

    def validate(self, ids=None):
        return check_rules.validate(self.root, self.other_skills(ids))

    def assertErrorMentions(self, errors, text):
        self.assertTrue(any(text in e for e in errors), f"{text!r} not in {errors}")


class AdviceRuleTests(RuleCheckCase):
    def test_valid_set_passes(self):
        self.build(signals={"speech-sounds.md": [signal()]})
        self.assertEqual(self.validate(), ([], []))

    def test_error_format_names_file_and_rule(self):
        self.build({"speech-sounds.md": [advice(check=None)]})
        errors, _ = self.validate()
        self.assertTrue(errors[0].startswith("rules/speech-sounds.md:SPT-01: "), errors)

    def test_missing_field_fails(self):
        self.build({"speech-sounds.md": [advice(check=None)]})
        errors, _ = self.validate()
        self.assertEqual(len(errors), 1, errors)
        self.assertErrorMentions(errors, "missing field 'check'")

    def test_every_rule_file_uses_spt_except_decisions(self):
        for name in ("speech-sounds.md", "stuttering.md", "myths.md"):
            self.build({name: [advice("SPT-01")]})
            self.assertEqual(self.validate()[0], [], name)
            self.build({name: [advice("WIM-01")]})
            self.assertErrorMentions(self.validate()[0], "ID prefix must be SPT")
        self.build({"decisions.md": [decision("SPT-01")]})
        self.assertErrorMentions(self.validate()[0], "ID prefix must be WIM")

    def test_decision_rule_without_grade_or_sources_passes(self):
        self.build({"decisions.md": [decision()]})
        self.assertEqual(self.validate()[0], [])

    def test_decision_rule_has_no_grade(self):
        self.build({"decisions.md": [decision(grade="moderate")]})
        self.assertErrorMentions(self.validate()[0], "grade")

    def test_duplicate_id_across_files_fails(self):
        self.build({"speech-sounds.md": [advice()], "stuttering.md": [advice()]})
        self.assertErrorMentions(self.validate()[0], "duplicate rule ID")

    def test_invalid_enum_fails(self):
        self.build({"speech-sounds.md": [advice(kind="advice", grade="high")]})
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "invalid kind")
        self.assertErrorMentions(errors, "invalid grade")

    def test_bands(self):
        self.build({"speech-sounds.md": [advice(ages="2-4, 4-6")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"speech-sounds.md": [advice(ages="10-12")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"speech-sounds.md": [advice(ages="6-7")]})
        self.assertErrorMentions(self.validate()[0], "invalid ages '6-7'")

    def test_rule_outside_source_population_requires_extrapolated(self):
        self.build({"speech-sounds.md": [advice(ages="2-4")]}, sources=[source(population="5-8")])
        self.assertErrorMentions(self.validate()[0], "extrapolated")
        self.build({"speech-sounds.md": [advice(ages="2-4", extrapolated="older children only")]},
                   sources=[source(population="5-8")])
        self.assertEqual(self.validate()[0], [])

    def test_unknown_source_fails(self):
        self.build({"speech-sounds.md": [advice(sources="S999")]})
        self.assertErrorMentions(self.validate()[0], "unknown source 'S999'")

    def test_strong_needs_a_meta_analysis_or_systematic_review(self):
        self.build({"speech-sounds.md": [advice(grade="strong")]})
        self.assertErrorMentions(self.validate()[0], "meta-analysis")
        self.build({"speech-sounds.md": [advice(grade="strong")]}, sources=[source(type="systematic-review")])
        self.assertEqual(self.validate()[0], [])

    def test_commercial_only_rule_max_limited(self):
        self.build({"speech-sounds.md": [advice(grade="moderate")]}, sources=[source(type="commercial")])
        self.assertErrorMentions(self.validate()[0], "commercial")

    def test_file_without_contents_is_an_error(self):
        self.build()
        (self.root / "rules" / "speech-sounds.md").write_text("# Speech sounds\n\n" + advice())
        self.assertErrorMentions(self.validate()[0], "rules/speech-sounds.md:-: no ## Contents list")

    def test_unused_source_warns(self):
        self.build(sources=[source("S001"), source("S002")])
        errors, warnings = self.validate()
        self.assertEqual(errors, [])
        self.assertTrue(any("S002" in w for w in warnings), warnings)

    def test_empty_skeleton_is_ok(self):
        self.build({"speech-sounds.md": []}, {"speech-sounds.md": []}, [])
        self.assertEqual(self.validate(), ([], []))


class SignalRuleTests(RuleCheckCase):
    def build_signal(self, **overrides):
        self.build(signals={"speech-sounds.md": [signal(**overrides)]})
        return self.validate()[0]

    def test_valid_signal_passes(self):
        self.assertEqual(self.build_signal(), [])

    def test_signal_prefix_is_sps(self):
        self.build(signals={"speech-sounds.md": [signal("SPT-02")]})
        self.assertErrorMentions(self.validate()[0], "ID prefix must be SPS")

    def test_signal_fields_required(self):
        errors = self.build_signal(**{"in-care": None})
        self.assertErrorMentions(errors, "signals/speech-sounds.md:SPS-01: missing field 'in-care'")
        for field in check_rules.SIGNAL_FIELDS:
            self.assertErrorMentions(self.build_signal(**{field: None}), f"missing field '{field}'")

    def test_signal_needs_persistence_and_false_positives(self):
        self.assertErrorMentions(self.build_signal(persistence=""), "empty field 'persistence'")
        self.assertErrorMentions(self.build_signal(**{"false-positives": ""}), "empty field 'false-positives'")

    def test_not_measured_yet_names_the_need(self):
        self.assertErrorMentions(self.build_signal(data="not measured yet:"), "data names no measurement")
        self.assertEqual(self.build_signal(data="not measured yet: a recording of free speech per week"), [])

    def test_banned_parent_word_fails(self):
        for message in ("Er is een achterstand.", "Je kind loopt achter.", "Je kind loopt wat achter.",
                        "Je kind hinkt achterop.", "Je kind zit achter op de klas.", "Dit komt te laat.",
                        "Dat is onder het 10de percentiel.", "Dat is onder de norm.", "Dat valt onder de normen.",
                        "Dat is onder de leeftijdsnorm.", "Je kind heeft een taalachterstand.",
                        "Er zijn achterstanden.", "Dit zou al moeten lukken.", "ER IS EEN ACHTERSTAND.",
                        "Het lijkt dat je kind achterloopt.", "Je kind is achter met taal.",
                        "Je kind zegt minder dan leeftijdsgenoten.", "Dit kan een taalstoornis zijn.",
                        "Je kind stottert."):
            for field in PARENT_FIELDS:
                with self.subTest(field=field, message=message):
                    self.assertErrorMentions(self.build_signal(**{field: message}), f"yardstick word in {field}")

    def test_everyday_words_near_a_banned_word_pass(self):
        for message in ("Dat is normaal. Kijk achteraf samen.", "Kijk of je kind achter de tablet blijft zitten.",
                        "Je kind praat enorm graag.", "Je kind zit graag achter de computer."):
            for field in PARENT_FIELDS:
                with self.subTest(field=field, message=message):
                    self.assertEqual(self.build_signal(**{field: message}), [])

    def test_field_continued_on_a_second_line_fails(self):
        errors = self.build_signal(**{"parent-message": "Praat er eens over.\nJe kind heeft een achterstand."})
        self.assertErrorMentions(errors, "text after field 'parent-message' on a new line")

    def test_diagnosis_as_fact_fails(self):
        for message in ("Je kind heeft TOS.", "Ze is dyslectisch.", "Hij heeft ADHD.",
                        "Je kind is hoogbegaafd.", "Hij is een stotteraar.", "Ze heeft dyslexie.",
                        "Je kind heeft waarschijnlijk TOS.", "Je kind heeft misschien wel dyslexie.",
                        "Je kind lijdt aan TOS.", "Dit wijst op dyslexie.", "Dit kan wijzen op dyslexie.",
                        "Dit kan TOS zijn."):
            for field in PARENT_FIELDS:
                with self.subTest(field=field, message=message):
                    self.assertErrorMentions(self.build_signal(**{field: message}), f"diagnosis as a fact in {field}")

    def test_three_digit_rule_id_is_valid(self):
        self.build({"speech-sounds.md": [advice("SPT-101", warning="yes")]})
        (self.root / "SKILL.md").write_text(
            "`${CLAUDE_SKILL_DIR}/urgent-notes.md`\n\n## Warning rules\n\n- SPT-101: Some title (4-6) — rules/speech-sounds.md\n")
        self.assertEqual(self.validate(), ([], []))

    def test_naming_the_professional_passes(self):
        self.assertEqual(self.build_signal(**{"parent-message": "Bespreek dit eens met een logopedist."}), [])

    def test_school_year_values(self):
        self.assertEqual(self.build_signal(**{"school-year": "K3, G1"}), [])
        self.assertEqual(self.build_signal(**{"school-year": "all"}), [])
        self.assertErrorMentions(self.build_signal(**{"school-year": "G7"}), "invalid school-year 'G7'")

    def test_signal_ages_and_sources_are_checked(self):
        self.assertErrorMentions(self.build_signal(ages="6-7"), "invalid ages '6-7'")
        self.assertErrorMentions(self.build_signal(sources="S999"), "unknown source 'S999'")
        self.assertErrorMentions(self.build_signal(grade="high"), "invalid grade 'high'")

    def test_signal_counts_its_sources_as_used(self):
        self.build({"speech-sounds.md": []}, {"speech-sounds.md": [signal()]})
        self.assertEqual(self.validate(), ([], []))

    def test_signal_and_rule_ids_share_one_namespace(self):
        self.build(signals={"speech-sounds.md": [signal(), signal()]})
        self.assertErrorMentions(self.validate()[0], "duplicate rule ID")


class ReferenceTests(RuleCheckCase):
    def test_qualified_citation_must_exist(self):
        ids = {"how-children-learn": ["SUP-03"]}
        self.build({"speech-sounds.md": [advice() + "Overlaps how-children-learn:SUP-03.\n"]})
        self.assertEqual(self.validate(ids)[0], [])
        self.build({"speech-sounds.md": [advice() + "Overlaps how-children-learn:SUP-99.\n"]})
        self.assertErrorMentions(self.validate(ids)[0], "unknown rule how-children-learn:SUP-99")
        self.build({"speech-sounds.md": [advice() + "See other-skill:SUP-03.\n"]})
        self.assertErrorMentions(self.validate(ids)[0], "unknown skill 'other-skill'")

    def test_every_child_skill_can_be_cited(self):
        ids = {name: ["ABC-01"] for name in check_rules.CHILD_SKILLS}
        text = "".join(f"See {name}:ABC-01.\n" for name in check_rules.CHILD_SKILLS)
        self.build({"speech-sounds.md": [advice() + text]})
        self.assertEqual(self.validate(ids)[0], [])

    def test_another_skills_id_needs_its_skill_name(self):
        self.build({"speech-sounds.md": [advice() + "As SUP-03 says.\n"]})
        self.assertErrorMentions(self.validate({"how-children-learn": ["SUP-03"]})[0],
                                 "cite another skill's ID with its skill name")

    def test_unqualified_own_id_must_exist(self):
        self.build({"speech-sounds.md": [advice() + "See SPT-01 and SPS-09.\n"]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "unknown ID SPS-09")
        self.assertFalse(any("SPT-01" in e for e in errors), errors)

    def test_citations_in_signal_files_are_checked(self):
        self.build(signals={"speech-sounds.md": [signal() + "See how-pupils-learn:SUP-99.\n"]})
        self.assertErrorMentions(self.validate({"how-pupils-learn": ["SUP-02"]})[0],
                                 "unknown rule how-pupils-learn:SUP-99")


class WarningIndexTests(RuleCheckCase):
    def test_matching_index_passes(self):
        self.build({"speech-sounds.md": [advice(warning="yes")]})
        (self.root / "SKILL.md").write_text(
            "# Skill\n\n`${CLAUDE_SKILL_DIR}/urgent-notes.md`\n\n## Warning rules\n\n- SPT-01: Some title (4-6) — rules/speech-sounds.md\n"
        )
        self.assertEqual(self.validate(), ([], []))

    def test_missing_id_is_an_error(self):
        self.build({"speech-sounds.md": [advice(warning="yes")]})
        (self.root / "SKILL.md").write_text("# Skill\n\n## Warning rules\n\n")
        self.assertErrorMentions(self.validate()[0], "SKILL.md:SPT-01: warning rule missing from")


class CoverageTests(RuleCheckCase):
    def test_coverage_counts_per_band(self):
        self.build(
            {"speech-sounds.md": [advice("SPT-01", ages="2-4"), advice("SPT-02", ages="all")]},
            {"speech-sounds.md": [signal("SPS-01", ages="4-6, 6-8")]},
        )
        report = check_rules.coverage_report(self.root)
        rows = {line.split("|")[1].strip(): [c.strip() for c in line.split("|")[2:4]]
                for line in report.splitlines() if re.match(r"^\| \d", line)}
        self.assertEqual(rows, {
            "2-4": ["2", "0"], "4-6": ["1", "1"], "6-8": ["1", "1"], "8-10": ["1", "0"], "10-12": ["1", "0"],
        })


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "check_rules.py"), *map(str, args)],
            capture_output=True,
            text=True,
        )

    def test_valid_fixture_exits_zero(self):
        result = self.run_cli(SCRIPTS / "fixtures" / "valid")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[-1], "OK: 2 rules, 1 signals, 1 sources")

    def test_invalid_fixture_exits_one_with_one_error_per_check(self):
        result = self.run_cli(SCRIPTS / "fixtures" / "invalid")
        self.assertEqual(result.returncode, 1)
        lines = result.stdout.strip().splitlines()
        self.assertTrue(lines and all(l.startswith(("ERROR: ", "WARN: ")) for l in lines), lines)
        for text in ("missing field 'in-care'", "empty field 'persistence'", "data names no measurement",
                     "yardstick word in parent-message", "invalid school-year 'G7'", "invalid ages '6-7'",
                     "unknown rule how-children-learn:SUP-99"):
            self.assertTrue(any(text in l for l in lines), f"{text!r} not in {lines}")

    def test_diagnosis_fixture_fails(self):
        result = self.run_cli(SCRIPTS / "fixtures" / "invalid-diagnosis")
        self.assertEqual(result.returncode, 1)
        self.assertIn("diagnosis as a fact in parent-message", result.stdout)

    def test_real_skill_directory_passes(self):
        result = self.run_cli(SCRIPTS.parent)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_coverage_flag_prints_the_table(self):
        result = self.run_cli("--coverage", SCRIPTS / "fixtures" / "valid")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("| band | advice | signals |", result.stdout)


if __name__ == "__main__":
    unittest.main()
