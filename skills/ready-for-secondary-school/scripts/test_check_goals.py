import re
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import check_goals

SCRIPTS = Path(__file__).parent
TODAY = date(2026, 11, 28)
FILE_FOR_DOMAIN = {
    "dutch-reading": "dutch-reading.md",
    "physical": "physical.md",
    "maths-number": "maths-number.md",
}
GOAL_DEFAULTS = {
    "statement": "When shown a short word, the pupil taps the matching picture.",
    "domain": "dutch-reading",
    "ages": "6-8",
    "school-year": "G1",
    "goal-origin": "research",
    "prerequisites": "none",
    "practised": "app",
    "measure": "tap",
    "predicts": "unknown",
    "trainable": "unknown",
    "extrapolated": "no",
    "secondary": "no",
    "sources": "G001",
    "practise": "Practises reading a short word.",
}
RULE_DEFAULTS = {
    "statement": "Does the exercise name the goal it serves?",
    "ages": "all",
    "kind": "judgement",
    "warning": "no",
    "origin": "decision: owner",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Look for a goal ID in the exercise description.",
    "sources": "",
}


def goal(goal_id="RDG-01", rationale="Rationale.", **overrides):
    fields = {**GOAL_DEFAULTS, **{k.replace("_", "-"): v for k, v in overrides.items()}}
    lines = [f"### {goal_id}: Some goal"]
    lines += [f"- {k}: {v}" for k, v in fields.items() if v is not None]
    return "\n".join(lines) + f"\n\n{rationale}\n"


def rule(rule_id="FIT-01", **overrides):
    fields = {**RULE_DEFAULTS, **overrides}
    lines = [f"### {rule_id}: Some rule"]
    lines += [f"- {k}: {v}" for k, v in fields.items() if v is not None]
    return "\n".join(lines) + "\n\nRationale.\n"


def source(source_id="G001", type="peer-reviewed", population="6-8", language="nl",
           access="full-text", jurisdiction="other", **extra):
    parts = [f"- {source_id}", "Author (2020). A study. https://example.org",
             f"type: {type}", f"population: {population}", f"language: {language}",
             f"access: {access}", f"jurisdiction: {jurisdiction}"]
    parts += [f"{k.replace('_', '-')}: {v}" for k, v in extra.items() if v is not None]
    return " | ".join(parts)


def official_source(source_id="G002", type="official-goals", jurisdiction="BE-VL", **overrides):
    extra = {"framework": "MD-BAO-2025", "version": "2025", "in_force": "2026-27+",
             "checked": "2026-11-01", **overrides}
    return source(source_id, type=type, population="n/a", jurisdiction=jurisdiction, **extra)


class GoalCheckCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.root = base / "skill"
        self.step1 = base / "step1"
        (self.root / "goals").mkdir(parents=True)
        (self.root / "rules").mkdir()
        self.step1.mkdir()
        (self.step1 / "literacy.md").write_text("# Literacy\n\n### LIT-14: Letter order\n- statement: x\n")
        self.kindergarten = base / "kindergarten-goals"
        self.kindergarten.mkdir()
        (self.kindergarten / "numeracy.md").write_text("# Numeracy\n\n### NUM-06: Reads digits to ten\n- statement: x\n")
        (self.kindergarten / "early-literacy.md").write_text("# Early literacy\n\n### ELT-11: Hears a sound, taps its letter\n- statement: x\n")

    def build(self, goals=None, sources=None, order=None, rules=None):
        """goals: {filename: [goal text]}, sources/order/rules: lists of lines or rule texts."""
        goals = {"dutch-reading.md": [goal()]} if goals is None else goals
        sources = [source()] if sources is None else sources
        order = ["1. RDG-01 | Starts the letter work | G001"] if order is None else order
        for old in (self.root / "goals").glob("*.md"):
            old.unlink()
        for name, blocks in goals.items():
            titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
            contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
            (self.root / "goals" / name).write_text(f"# {name}\n\n" + contents + "\n".join(blocks))
        (self.root / "sources.md").write_text("# Sources\n\n" + "\n".join(sources) + "\n")
        (self.root / "build-order.md").write_text("# Build order\n\n## Contents\n\n" + "\n".join(order) + "\n")
        (self.root / "rules" / "fit.md").write_text("# Fit\n\n" + "\n".join(rules or []))

    def validate(self, today=TODAY, **kwargs):
        kwargs.setdefault("other_skills", {"ready-for-first-grade": self.kindergarten})
        return check_goals.validate(self.root, today, step1_dir=self.step1, **kwargs)

    def assertErrorMentions(self, errors, text):
        self.assertTrue(any(text in e for e in errors), f"{text!r} not in {errors}")

    def assertValid(self):
        errors, _ = self.validate()
        self.assertEqual(errors, [])


class TestGoalFields(GoalCheckCase):
    def test_valid_set_passes(self):
        self.build(rules=[rule()])
        errors, warnings = self.validate()
        self.assertEqual(errors, [])

    def test_missing_goal_field_fails(self):
        self.build(goals={"dutch-reading.md": [goal(statement=None)]})
        self.assertErrorMentions(self.validate()[0], "missing field 'statement'")

    def test_invalid_enum_fails(self):
        for field, bad in (("domain", "music"), ("school-year", "K9"), ("practised", "school"),
                           ("predicts", "huge"), ("trainable", "forever")):
            with self.subTest(field=field):
                self.build(goals={"dutch-reading.md": [goal(**{field: bad})]})
                self.assertErrorMentions(self.validate()[0], f"invalid {field}")

    def test_prefix_must_match_file(self):
        self.build(goals={"dutch-reading.md": [goal("NUM-01")]},
                   order=["1. NUM-01 | Starts | G001"])
        self.assertErrorMentions(self.validate()[0], "ID prefix must be RDG")

    def test_duplicate_id_fails(self):
        self.build(goals={"dutch-reading.md": [goal(), goal()]})
        self.assertErrorMentions(self.validate()[0], "duplicate goal ID")

    def test_unknown_source_fails(self):
        self.build(goals={"dutch-reading.md": [goal(sources="G001, G999")]})
        self.assertErrorMentions(self.validate()[0], "unknown source 'G999'")

    def test_predicts_unknown_has_no_grade_or_sources(self):
        self.build(goals={"dutch-reading.md": [goal(predicts_grade="strong", predicts_sources="G001")]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "predicts-grade not allowed")
        self.assertErrorMentions(errors, "predicts-sources not allowed")

    def test_predicts_known_needs_grade_and_sources(self):
        self.build(goals={"dutch-reading.md": [goal(predicts="strong")]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "missing field 'predicts-grade'")
        self.assertErrorMentions(errors, "missing field 'predicts-sources'")
        self.build(goals={"dutch-reading.md": [
            goal(predicts="strong", predicts_grade="moderate", predicts_sources="G001")]})
        self.assertValid()
        self.build(goals={"dutch-reading.md": [
            goal(predicts="strong", predicts_grade="huge", predicts_sources="G404")]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "invalid predicts-grade")
        self.assertErrorMentions(errors, "unknown source 'G404'")

    def test_trainable_unknown_has_no_grade_or_sources(self):
        self.build(goals={"dutch-reading.md": [goal(trainable_grade="moderate", trainable_sources="G001")]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "trainable-grade not allowed")
        self.assertErrorMentions(errors, "trainable-sources not allowed")

    def test_trainable_known_needs_grade_and_sources(self):
        self.build(goals={"dutch-reading.md": [goal(trainable="lasting")]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "missing field 'trainable-grade'")
        self.assertErrorMentions(errors, "missing field 'trainable-sources'")
        self.build(goals={"dutch-reading.md": [
            goal(trainable="lasting", trainable_grade="moderate", trainable_sources="G001")]})
        self.assertValid()

    def test_banned_verbs_in_statement(self):
        for statement in ("The child understands letters.", "Knows about numbers.",
                          "The child is ready to read.", "Has knowledge of shapes."):
            with self.subTest(statement=statement):
                self.build(goals={"dutch-reading.md": [goal(statement=statement)]})
                self.assertErrorMentions(self.validate()[0], "vague verb")

    def test_goal_origin_format(self):
        self.build(goals={"dutch-reading.md": [goal(goal_origin="somewhere")]})
        self.assertErrorMentions(self.validate()[0], "invalid goal-origin")

    def test_measure_is_required(self):
        self.build(goals={"dutch-reading.md": [goal(measure=None)]})
        self.assertErrorMentions(self.validate()[0], "missing field 'measure'")

    def test_measure_values(self):
        self.build(goals={"dutch-reading.md": [goal(measure="tap, adult")]})
        self.assertValid()
        self.build(goals={"dutch-reading.md": [goal(measure="ear")]})
        self.assertErrorMentions(self.validate()[0], "invalid measure 'ear'")
        self.build(goals={"dutch-reading.md": [goal(measure="none, tap")]})
        self.assertErrorMentions(self.validate()[0], "measure 'none' cannot be combined")

    def test_bands(self):
        self.build(goals={"dutch-reading.md": [goal(ages="6-8, 8-10")]}, sources=[source(population="6-10")])
        self.assertValid()
        self.build(goals={"dutch-reading.md": [goal(ages="all", extrapolated="only 6-8 studied")]})
        self.assertValid()
        for label in ("6-7", "4-6", "2-4"):
            with self.subTest(label=label):
                self.build(goals={"dutch-reading.md": [goal(ages=label)]})
                self.assertErrorMentions(self.validate()[0], f"invalid ages '{label}'")

    def test_oldest_band_reaches_twelve(self):
        self.build(goals={"dutch-reading.md": [goal(ages="10-12", school_year="G6")]},
                   sources=[source(population="12-13")])
        self.assertValid()

    def test_extrapolated_no_needs_covering_population(self):
        self.build(goals={"dutch-reading.md": [goal(ages="10-12")]})
        self.assertErrorMentions(self.validate()[0], "outside the cited source populations")
        self.build(goals={"dutch-reading.md": [goal(ages="10-12", extrapolated="only 6-8-year-olds studied")]})
        self.assertValid()

    def test_kindergarten_school_year_fails(self):
        for year in ("K3", "K0"):
            with self.subTest(year=year):
                self.build(goals={"dutch-reading.md": [goal(school_year=year)]})
                self.assertErrorMentions(self.validate()[0], f"invalid school-year '{year}'")
        self.build(goals={"dutch-reading.md": [goal(school_year="G1, G2, G3, G4, G5, G6")]})
        self.assertValid()

    def test_reading_level_as_norm_fails(self):
        for statement in ("The pupil reads a text at AVI level 3.",
                          "The pupil reads a text of level E3 without errors.",
                          "Reads 40 words a minute on the DMT.",
                          "The pupil reaches reading level M4."):
            with self.subTest(statement=statement):
                self.build(goals={"dutch-reading.md": [goal(statement=statement)]})
                self.assertErrorMentions(self.validate()[0], "reading level as a norm")
        self.build(goals={"dutch-reading.md": [goal(practise="Practises up to AVI-E3 texts.")]})
        self.assertErrorMentions(self.validate()[0], "reading level as a norm")
        self.build(goals={"dutch-reading.md": [goal(statement="The pupil reads aloud a short text of known words.")]})
        self.assertValid()

    def test_level_codes_are_case_sensitive(self):
        for statement in ("The pupil computes the volume of a box of 1 m3.",
                          "The pupil reads the label e3 on a map grid."):
            with self.subTest(statement=statement):
                self.build(goals={"dutch-reading.md": [goal(statement=statement)]})
                self.assertValid()

    def test_words_per_minute_as_norm_fails(self):
        for statement in ("The pupil reads 60 words per minute.",
                          "The pupil reads 60 woorden per minuut.",
                          "The pupil reads at 60 wpm."):
            with self.subTest(statement=statement):
                self.build(goals={"dutch-reading.md": [goal(statement=statement)]})
                self.assertErrorMentions(self.validate()[0], "reading level as a norm")


class TestPrerequisites(GoalCheckCase):
    def test_prerequisites_field_is_required(self):
        self.build(goals={"dutch-reading.md": [goal(prerequisites=None)]})
        self.assertErrorMentions(self.validate()[0], "missing field 'prerequisites'")

    def test_prerequisite_must_exist(self):
        self.build(goals={"dutch-reading.md": [goal(prerequisites="RDG-09")]})
        self.assertErrorMentions(self.validate()[0], "unknown prerequisite 'RDG-09'")

    def test_unqualified_kindergarten_prerequisite_fails(self):
        self.build(goals={"dutch-reading.md": [goal(prerequisites="ELT-11")]})
        self.assertErrorMentions(self.validate()[0], "unknown prerequisite 'ELT-11'")

    def test_prerequisite_cycle_fails(self):
        self.build(goals={"dutch-reading.md": [goal("RDG-01", prerequisites="RDG-02"),
                                                goal("RDG-02", prerequisites="RDG-01")]},
                   order=["1. RDG-01 | a | G001", "2. RDG-02 | b | G001"])
        self.assertErrorMentions(self.validate()[0], "prerequisite cycle")


class TestOtherSkill(GoalCheckCase):
    def test_qualified_prerequisite_must_exist_in_other_skill(self):
        self.build(goals={"dutch-reading.md": [goal(prerequisites="ready-for-first-grade:NUM-06")]})
        self.assertValid()
        self.build(goals={"dutch-reading.md": [goal(prerequisites="ready-for-first-grade:NUM-99")]})
        self.assertErrorMentions(self.validate()[0], "unknown goal ready-for-first-grade:NUM-99")
        self.build(goals={"dutch-reading.md": [goal(prerequisites="unknown-skill:NUM-06")]})
        self.assertErrorMentions(self.validate()[0], "unknown skill 'unknown-skill'")

    def test_qualified_prerequisite_mixes_with_own(self):
        goals = {"dutch-reading.md": [goal("RDG-01"),
                                      goal("RDG-02", prerequisites="RDG-01, ready-for-first-grade:ELT-11")]}
        self.build(goals=goals, order=["1. RDG-01 | a | G001", "2. RDG-02 | b | G001"])
        self.assertValid()

    def test_qualified_reference_in_text_must_exist(self):
        self.build(goals={"dutch-reading.md": [goal(rationale="Builds on ready-for-first-grade:ELT-11.")]})
        self.assertValid()
        self.build(goals={"dutch-reading.md": [goal(practise="After ready-for-first-grade:ELT-99.")]})
        self.assertErrorMentions(self.validate()[0], "unknown goal ready-for-first-grade:ELT-99")

    def test_self_qualified_id_fails(self):
        self.build(goals={"dutch-reading.md": [goal(rationale="See ready-for-secondary-school:RDG-01.")]})
        self.assertErrorMentions(self.validate()[0], "unknown skill 'ready-for-secondary-school'")

    def test_qualified_id_in_build_order_reason_must_exist(self):
        self.build(order=["1. RDG-01 | after ready-for-first-grade:ELT-11 | G001"])
        self.assertValid()
        self.build(order=["1. RDG-01 | after ready-for-first-grade:ELT-99 and RDG-99 | G001"])
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "unknown goal ready-for-first-grade:ELT-99")
        self.assertErrorMentions(errors, "cites unknown ID 'RDG-99'")

    def test_qualified_id_in_goal_file_intro_must_exist(self):
        self.build()
        path = self.root / "goals" / "dutch-reading.md"
        intro = "Retired goals moved to ready-for-first-grade:ELT-99; see also RDG-99.\n\n"
        path.write_text(path.read_text().replace("## Contents", intro + "## Contents", 1))
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "unknown goal ready-for-first-grade:ELT-99")
        self.assertErrorMentions(errors, "cites unknown ID 'RDG-99'")

    def test_unqualified_kindergarten_id_fails(self):
        self.build(goals={"dutch-reading.md": [goal(rationale="Builds on ELT-11.")]})
        self.assertErrorMentions(self.validate()[0], "unknown ID 'ELT-11'")

    def test_unqualified_kindergarten_id_fails_without_how_pupils_learn(self):
        self.build(goals={"dutch-reading.md": [goal(rationale="Builds on ELT-11.")]})
        errors, _ = check_goals.validate(self.root, TODAY, step1_dir=self.root.parent / "absent",
                                         other_skills={"ready-for-first-grade": self.kindergarten})
        self.assertErrorMentions(errors, "unknown ID 'ELT-11'")

    def test_own_id_equal_to_kindergarten_id_is_own(self):
        goals = {"maths-number.md": [goal("NUM-06", domain="maths-number")],
                 "dutch-reading.md": [goal("RDG-01", rationale="Uses NUM-06 of this skill.")]}
        self.build(goals=goals, order=["1. NUM-06 | a | G001", "2. RDG-01 | b | G001"])
        self.assertValid()

    def test_missing_other_skill_warns(self):
        self.build(goals={"dutch-reading.md": [goal(prerequisites="ready-for-first-grade:NUM-06")]})
        errors, warnings = self.validate(other_skills={"ready-for-first-grade": self.root.parent / "absent"})
        self.assertEqual(errors, [])
        self.assertTrue(any("ready-for-first-grade goals not found" in w for w in warnings), warnings)


class TestBuildOrder(GoalCheckCase):
    def two_goals(self, **second):
        return {"dutch-reading.md": [goal("RDG-01"), goal("RDG-02", **second)]}

    def test_build_order_lists_every_goal_once(self):
        self.build(goals=self.two_goals(), order=["1. RDG-01 | a | G001"])
        self.assertErrorMentions(self.validate()[0], "RDG-02 is not in the build order")
        self.build(goals=self.two_goals(), order=[
            "1. RDG-01 | a | G001", "2. RDG-02 | b | G001", "3. RDG-01 | c | G001"])
        self.assertErrorMentions(self.validate()[0], "RDG-01 is listed more than once")

    def test_group_counts_its_members(self):
        goals = {"dutch-reading.md": [goal("RDG-01", group="letter-sounds"),
                                       goal("RDG-02", group="letter-sounds")]}
        self.build(goals=goals, order=["1. group:letter-sounds | One ordered group | G001"])
        self.assertValid()
        self.build(goals=goals, order=["1. group:letter-sounds | a | G001", "2. RDG-01 | b | G001"])
        self.assertErrorMentions(self.validate()[0], "member of group")
        self.build(goals=goals, order=["1. group:nope | a | G001"])
        self.assertErrorMentions(self.validate()[0], "unknown group 'nope'")

    def test_build_order_respects_prerequisites(self):
        self.build(goals=self.two_goals(prerequisites="RDG-01"),
                   order=["1. RDG-02 | a | G001", "2. RDG-01 | b | G001"])
        self.assertErrorMentions(self.validate()[0], "listed after")

    def test_prerequisites_inside_a_group_are_not_checked(self):
        goals = {"dutch-reading.md": [goal("RDG-01", group="g", prerequisites="RDG-02"),
                                       goal("RDG-02", group="g")]}
        self.build(goals=goals, order=["1. group:g | a | G001"])
        self.assertValid()

    def test_build_order_reason_needs_valid_source(self):
        cases = (("1. RDG-01 | a reason", "entry must be"),
                 ("1. RDG-01 | a reason | G999", "unknown source 'G999'"),
                 ("1. RDG-01 | a reason | ", "reason needs a source ID"),
                 ("1. RDG-01 |  | G001", "missing reason"))
        for line, message in cases:
            with self.subTest(line=line):
                self.build(order=[line])
                self.assertErrorMentions(self.validate()[0], message)

    def test_build_order_unknown_goal_fails(self):
        self.build(order=["1. RDG-01 | a | G001", "2. RDG-77 | b | G001"])
        self.assertErrorMentions(self.validate()[0], "unknown goal 'RDG-77'")


class TestSources(GoalCheckCase):
    def official_goal(self, domain="dutch-reading", prefix="RDG", **overrides):
        overrides.setdefault("school_year", "G1, G2, G3, G4")
        return {FILE_FOR_DOMAIN[domain]: [goal(
            f"{prefix}-01", domain=domain, goal_origin="official-to-pursue: MD-BAO-2025 3.1",
            sources="G002", **overrides)]}, [f"1. {prefix}-01 | Official | G002"]

    def test_official_goal_needs_flemish_source(self):
        goals, order = self.official_goal()
        self.build(goals=goals, order=order, sources=[official_source(jurisdiction="NL")])
        self.assertErrorMentions(self.validate()[0], "needs a BE-VL source")
        self.build(goals=goals, order=order, sources=[official_source()])
        self.assertValid()

    def test_non_flemish_source_requires_mapped_and_extrapolated(self):
        sources = [official_source(jurisdiction="NL")]
        self.build(goals={"dutch-reading.md": [goal(sources="G002")]},
                   order=["1. RDG-01 | a | G002"], sources=sources)
        self.assertErrorMentions(self.validate()[0], "must be 'mapped")
        self.build(goals={"dutch-reading.md": [goal(sources="G002", goal_origin="mapped: SLO-TULE lezen")]},
                   order=["1. RDG-01 | a | G002"], sources=sources)
        self.assertErrorMentions(self.validate()[0], "must not be 'no'")
        self.build(goals={"dutch-reading.md": [goal(
            sources="G002", goal_origin="mapped: SLO-TULE lezen", extrapolated="Dutch goal, not Flemish")]},
            order=["1. RDG-01 | a | G002"], sources=sources)
        self.assertValid()

    def test_official_goal_in_force_per_domain(self):
        sources = [official_source(in_force="nl=2026-27+; other=2027-28+")]
        goals, order = self.official_goal("physical", "PHY")
        self.build(goals=goals, order=order, sources=sources)
        self.assertErrorMentions(self.validate()[0], "not in force")
        goals, order = self.official_goal("dutch-reading", "RDG")
        self.build(goals=goals, order=order, sources=sources)
        self.assertValid()

    def test_official_goal_needs_legislation_or_official_goals_source(self):
        goals, order = self.official_goal()
        for source_type in ("method", "curriculum"):
            self.build(goals=goals, order=order, sources=[official_source(type=source_type)])
            self.assertErrorMentions(self.validate()[0], "legislation or official-goals")

    def test_official_goal_school_year_includes_a_milestone_year(self):
        goals, order = self.official_goal(school_year="G1, G2")
        self.build(goals=goals, order=order, sources=[official_source()])
        self.assertErrorMentions(self.validate()[0], "must include G4 or G6")
        for years in ("G1, G2, G3, G4", "G5, G6"):
            with self.subTest(years=years):
                goals, order = self.official_goal(school_year=years)
                self.build(goals=goals, order=order, sources=[official_source()])
                self.assertValid()

    def test_official_goal_framework_must_match_a_source_in_force(self):
        goals, order = self.official_goal()
        self.build(goals=goals, order=order, sources=[official_source(framework="OD-KO-LO-1998")])
        self.assertErrorMentions(self.validate()[0], "framework 'MD-BAO-2025' matches no cited")
        self.build(goals=goals, order=order, sources=[official_source(framework=None)])
        self.assertErrorMentions(self.validate()[0], "framework 'MD-BAO-2025' matches no cited")
        sources = [official_source(framework="OD-KO-LO-1998"),
                   official_source("G003", framework="MD-BAO-2025", in_force="2025-26..2025-26")]
        goals = {"dutch-reading.md": [goal(
            "RDG-01", goal_origin="official-to-pursue: MD-BAO-2025 3.1", sources="G002, G003",
            school_year="G1, G2, G3, G4")]}
        self.build(goals=goals, order=order, sources=sources)
        self.assertErrorMentions(self.validate()[0], "matches no cited")
        sources[1] = official_source("G003", framework="MD-BAO-2025")
        self.build(goals=goals, order=order, sources=sources)
        self.assertValid()

    def test_official_goal_on_unknown_in_force_fails(self):
        goals, order = self.official_goal()
        self.build(goals=goals, order=order, sources=[official_source(in_force="unknown")])
        self.assertErrorMentions(self.validate()[0], "in-force is unknown")

    def test_in_force_range_and_new_school_year_in_september(self):
        goals, order = self.official_goal()
        self.build(goals=goals, order=order, sources=[official_source(in_force="2025-26..2025-26")])
        self.assertErrorMentions(self.validate()[0], "not in force")
        self.build(goals=goals, order=order, sources=[official_source(in_force="2026-27+")])
        self.assertTrue(self.validate(today=date(2026, 8, 31))[0])
        self.assertEqual(self.validate(today=date(2026, 9, 1))[0], [])

    def test_invalid_in_force_fails(self):
        self.build(sources=[source(), official_source(in_force="soon")])
        self.assertErrorMentions(self.validate()[0], "invalid in-force")

    def test_stale_source_fails(self):
        self.build(sources=[source(), official_source(checked="2026-01-01")])
        self.assertErrorMentions(self.validate()[0], "stale")
        self.build(sources=[source(), official_source(checked="2026-09-01")])
        self.assertValid()

    def test_official_types_need_version_in_force_checked(self):
        for missing in ("version", "in_force", "checked"):
            with self.subTest(missing=missing):
                self.build(sources=[source(), official_source(**{missing: ""})])
                self.assertErrorMentions(self.validate()[0], f"missing field '{missing.replace('_', '-')}'")

    def test_population_na_only_for_official_types(self):
        self.build(sources=[source(population="n/a")])
        self.assertErrorMentions(self.validate()[0], "population 'n/a'")
        self.build(sources=[source(), official_source(type="method", jurisdiction="BE-VL")])
        self.assertValid()

    def test_source_enums(self):
        for field, bad in (("type", "blog"), ("access", "paywall"), ("jurisdiction", "XX")):
            with self.subTest(field=field):
                self.build(sources=[source(**{field: bad})])
                self.assertErrorMentions(self.validate()[0], f"invalid {field}")

    def test_public_pages_access_is_valid(self):
        self.build(sources=[source(), official_source(type="curriculum", access="public-pages")])
        self.assertValid()

    def test_duplicate_source_id_fails(self):
        self.build(sources=[source(), source()])
        self.assertErrorMentions(self.validate()[0], "duplicate source ID")


class TestStep1Link(GoalCheckCase):
    def test_step1_id_reference_must_exist(self):
        self.build(goals={"dutch-reading.md": [goal(practise="Practises the sound (LIT-99).")]})
        self.assertErrorMentions(self.validate()[0], "unknown ID 'LIT-99'")
        self.build(goals={"dutch-reading.md": [goal(rationale="Order follows LIT-99.")]})
        self.assertErrorMentions(self.validate()[0], "unknown ID 'LIT-99'")
        self.build(goals={"dutch-reading.md": [goal(practise="Follows LIT-14.", rationale="See LIT-14.")]})
        self.assertValid()

    def test_id_clash_with_step1_fails(self):
        self.build(goals={"dutch-reading.md": [goal("LIT-01")]}, order=["1. LIT-01 | a | G001"])
        self.assertErrorMentions(self.validate()[0], "clashes with how-pupils-learn")

    def test_skill_md_id_reference_must_exist(self):
        self.build(rules=[rule("FIT-01")])
        (self.root / "SKILL.md").write_text("# Skill\n\nCite LIT-99 for the order; RDG-01 and FIT-01 are own.\n")
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "SKILL.md:-: text cites unknown ID 'LIT-99'")
        self.assertEqual(len(errors), 1, errors)
        (self.root / "SKILL.md").write_text("# Skill\n\nCite LIT-14 for the order; RDG-01 and FIT-01 are own.\n")
        self.assertValid()

    def test_skill_md_own_id_reference_must_exist(self):
        self.build(rules=[rule("FIT-01")])
        (self.root / "SKILL.md").write_text("# Skill\n\nRDG-99 is missing; RDG-01, FIT-01 and G001 exist.\n")
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "SKILL.md:-: cites unknown ID 'RDG-99'")
        self.assertEqual(len(errors), 1, errors)
        (self.root / "SKILL.md").write_text("# Skill\n\nRDG-01, FIT-01 and G001 exist; G099 does not.\n")
        self.assertErrorMentions(self.validate()[0], "SKILL.md:-: cites unknown ID 'G099'")


class TestGradeStrength(GoalCheckCase):
    SOURCES = [source("G001", type="meta-analysis", population="6-12"),
               source("G003", type="peer-reviewed", population="6-12"),
               source("G004", type="commercial", population="6-12"),
               source("G005", type="peer-reviewed", population="6-8")]

    def fit(self, **overrides):
        return rule(origin="evidence", grade="strong", sources="G001", **overrides)

    def test_strong_rule_is_valid_with_a_synthesis_source(self):
        self.build(rules=[self.fit()], sources=self.SOURCES)
        self.assertValid()

    def test_strong_needs_synthesis_source(self):
        self.build(rules=[rule(origin="evidence", grade="strong", sources="G003")], sources=self.SOURCES)
        self.assertErrorMentions(self.validate()[0], "needs at least one meta-analysis")

    def test_strong_not_on_secondary_or_extrapolated(self):
        self.build(rules=[self.fit(secondary="yes")], sources=self.SOURCES)
        self.assertErrorMentions(self.validate()[0], "not allowed on a secondary or extrapolated")
        self.build(rules=[self.fit(extrapolated="adults only")], sources=self.SOURCES)
        self.assertErrorMentions(self.validate()[0], "not allowed on a secondary or extrapolated")

    def test_commercial_only_sources_cap_the_grade(self):
        self.build(rules=[rule(origin="evidence", grade="moderate", sources="G004")], sources=self.SOURCES)
        self.assertErrorMentions(self.validate()[0], "all sources are commercial")
        self.build(rules=[rule(origin="evidence", grade="limited", sources="G004")], sources=self.SOURCES)
        self.assertValid()

    def test_method_counts_as_commercial(self):
        self.build(rules=[rule(origin="evidence", grade="moderate", sources="G006")],
                   sources=self.SOURCES + [official_source("G006", type="method")])
        self.assertErrorMentions(self.validate()[0], "all sources are commercial")

    def test_rule_extrapolation_check(self):
        self.build(rules=[rule(origin="evidence", grade="limited", sources="G005", ages="6-8, 10-12")],
                   sources=self.SOURCES)
        self.assertErrorMentions(self.validate()[0], "outside the cited source populations")

    def test_population_checks_skip_na_sources(self):
        self.build(rules=[rule(origin="official", grade="consensus", sources="G002", ages="all")],
                   sources=[source(), official_source()])
        self.assertValid()

    def test_predicts_and_trainable_grades_are_checked(self):
        for name in ("predicts", "trainable"):
            value = "strong" if name == "predicts" else "lasting"
            with self.subTest(name=name):
                fields = {name: value, f"{name}_grade": "strong", f"{name}_sources": "G003"}
                self.build(goals={"dutch-reading.md": [goal(**fields)]},
                           sources=self.SOURCES, order=["1. RDG-01 | a | G001"])
                self.assertErrorMentions(self.validate()[0], f"{name}-grade 'strong' needs at least one meta")
                fields[f"{name}_grade"], fields[f"{name}_sources"] = "moderate", "G004"
                self.build(goals={"dutch-reading.md": [goal(**fields)]},
                           sources=self.SOURCES, order=["1. RDG-01 | a | G001"])
                self.assertErrorMentions(self.validate()[0], "all sources are commercial")


class TestFitRules(GoalCheckCase):
    def test_fit_rule_step1_references(self):
        self.build(rules=[rule(check="Compare with LIT-99.")])
        self.assertErrorMentions(self.validate()[0], "unknown ID 'LIT-99'")
        self.build(rules=[rule(check="Compare with LIT-14 and RDG-01.")])
        self.assertValid()


    def test_fit_rules_use_step1_format(self):
        self.build(rules=[rule(check=None)])
        self.assertErrorMentions(self.validate()[0], "missing field 'check'")
        self.build(rules=[rule(origin="official", grade="strong", sources="G002")],
                   sources=[source(), official_source()])
        self.assertErrorMentions(self.validate()[0], "grade 'consensus'")
        self.build(rules=[rule(origin="official", grade="consensus", sources="G002")],
                   sources=[source(), official_source()])
        self.assertValid()

    def test_fit_rule_origins(self):
        self.build(rules=[rule(origin="invented")])
        self.assertErrorMentions(self.validate()[0], "invalid origin")
        self.build(rules=[rule(origin="decision: owner", grade="strong")])
        self.assertErrorMentions(self.validate()[0], "not allowed on a decision rule")
        self.build(rules=[rule(origin="evidence", grade="limited", sources="G001", ages="6-8")])
        self.assertValid()
        self.build(rules=[rule(origin="evidence", grade="limited", sources="")])
        self.assertErrorMentions(self.validate()[0], "needs at least one source")

    def test_fit_rule_prefix_and_duplicates(self):
        self.build(rules=[rule("MEM-01")])
        self.assertErrorMentions(self.validate()[0], "ID prefix must be FIT")
        self.build(rules=[rule(), rule()])
        self.assertErrorMentions(self.validate()[0], "duplicate rule ID")
        self.build(rules=[rule("LIT-14")])
        self.assertErrorMentions(self.validate()[0], "LIT-14: ID clashes with how-pupils-learn")


class TestMirrorTable(GoalCheckCase):
    """how-pupils-learn's SKILL.md (next to its rules/ directory) may only name existing FIT rules."""

    def write_step1_skill(self, ids):
        rows = "".join(f"| Some subject | ready-for-first-grade | {i} |\n" for i in ids)
        text = "# How children learn\n\n| Question | Skill | IDs |\n|---|---|---|\n" + rows
        (self.step1.parent / "SKILL.md").write_text(text)

    def test_known_fit_id_passes(self):
        self.build(rules=[rule("FIT-01")])
        self.write_step1_skill(["FIT-01"])
        self.assertValid()

    def test_unknown_fit_id_is_an_error(self):
        self.build(rules=[rule("FIT-01")])
        self.write_step1_skill(["FIT-01", "FIT-09"])
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "SKILL.md:FIT-09: names a FIT rule that is not in rules/fit.md")
        self.assertFalse(any("FIT-01" in e for e in errors), errors)

    def test_missing_step1_skill_md_is_skipped(self):
        self.build(rules=[rule("FIT-01")])
        self.assertValid()


class TestCoverage(GoalCheckCase):
    def test_coverage_warns_on_empty_cell(self):
        self.build(goals={"dutch-reading.md": [goal(ages="6-8, 8-10", school_year="G1, G2", extrapolated="x")]})
        goals = check_goals.run_checks(self.root, TODAY, step1_dir=self.step1)[5]
        lines, warnings = check_goals.coverage_report(goals)
        self.assertTrue(any("dutch-reading" in line for line in lines))
        self.assertEqual(len(warnings), 12 * 3 - 2 + 12 * 6 - 2)
        self.assertTrue(any("maths-number" in w and "6-8" in w for w in warnings))
        self.assertTrue(any("maths-number" in w and "G1" in w for w in warnings))
        self.assertFalse(any("dutch-reading" in w and "6-8" in w for w in warnings))
        self.assertFalse(any("dutch-reading" in w and "G2" in w for w in warnings))

    def test_coverage_has_school_year_table(self):
        self.build()
        goals = check_goals.run_checks(self.root, TODAY, step1_dir=self.step1)[5]
        lines, _ = check_goals.coverage_report(goals)
        header = [line for line in lines if "G1" in line and "G6" in line]
        self.assertEqual(len(header), 1, lines)
        self.assertTrue(all(f"G{n}" in header[0] for n in range(1, 7)))


class TestStep1Dir(GoalCheckCase):
    def test_missing_step1_dir_warns(self):
        self.build()
        errors, warnings = check_goals.validate(self.root, TODAY, step1_dir=self.root.parent / "absent")
        self.assertEqual(errors, [])
        self.assertTrue(any("how-pupils-learn rules not found" in w for w in warnings), warnings)


class TestContentsList(GoalCheckCase):
    def contents(self, bullets, heading="## Contents"):
        return heading + "\n\n" + "".join(f"- {b}\n" for b in bullets) + "\n"

    def write_goals(self, bullets):
        self.build(goals={"dutch-reading.md": [goal("RDG-01"), goal("RDG-02")]},
                   order=["1. RDG-01 | Starts | G001", "2. RDG-02 | Next | G001"])
        text = "# Early literacy\n\nIntro.\n\n"
        if bullets is not None:
            text += self.contents(bullets)
        (self.root / "goals" / "dutch-reading.md").write_text(text + goal("RDG-01") + "\n" + goal("RDG-02"))

    def test_matching_contents_list_passes(self):
        self.write_goals(["RDG-01: Some goal", "RDG-02: Some goal"])
        self.assertValid()

    def test_missing_bullet_is_an_error(self):
        self.write_goals(["RDG-01: Some goal"])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "goals/dutch-reading.md:-: contents list differs at RDG-02: Some goal")

    def test_extra_bullet_is_an_error(self):
        self.write_goals(["RDG-01: Some goal", "RDG-02: Some goal", "RDG-03: Some goal"])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "goals/dutch-reading.md:-: contents list differs at RDG-03: Some goal")

    def test_reordered_bullets_are_an_error(self):
        self.write_goals(["RDG-02: Some goal", "RDG-01: Some goal"])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "goals/dutch-reading.md:-: contents list differs at RDG-02: Some goal")

    def test_file_without_contents_is_an_error(self):
        self.write_goals(None)
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "goals/dutch-reading.md:-: no ## Contents list")

    def test_fit_rules_file_without_contents_is_skipped(self):
        self.build(rules=[rule("FIT-01")])
        self.assertValid()

    def test_fit_rules_file_is_checked(self):
        self.build(rules=[self.contents(["FIT-01: Some rule"]), rule("FIT-01"), "\n", rule("FIT-02")])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "rules/fit.md:-: contents list differs at FIT-02: Some rule")

    def test_build_order_contents_must_list_its_sections(self):
        self.build()
        order = self.root / "build-order.md"
        sections = "## How\n\ntext\n\n## Order\n\n1. RDG-01 | Starts the letter work | G001\n"
        order.write_text("# Build order\n\nIntro.\n\n" + self.contents(["How", "Order"]) + sections)
        self.assertValid()
        order.write_text("# Build order\n\nIntro.\n\n" + self.contents(["Order", "How"]) + sections)
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "build-order.md:-: contents list differs at Order")

    def test_build_order_without_contents_is_an_error(self):
        self.build()
        (self.root / "build-order.md").write_text("# Build order\n\n1. RDG-01 | Starts the letter work | G001\n")
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "build-order.md:-: no ## Contents list")


class TestCli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / "check_goals.py"), *args],
                              capture_output=True, text=True)

    def test_valid_fixture_exits_zero(self):
        result = self.run_cli(str(SCRIPTS / "fixtures" / "valid"))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("OK: 2 goals, 1 rules, 2 sources", result.stdout)

    def test_invalid_fixture_exits_one(self):
        result = self.run_cli(str(SCRIPTS / "fixtures" / "invalid"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("ERROR: goals/dutch-reading.md:RDG-01: missing field 'statement'", result.stdout)
        self.assertIn("ERROR: goals/dutch-reading.md:RDG-02: invalid school-year 'K3'", result.stdout)
        self.assertIn("unknown goal ready-for-first-grade:ELT-99", result.stdout)
        self.assertIn("reading level as a norm", result.stdout)

    def test_coverage_flag_prints_table_and_warnings(self):
        result = self.run_cli("--coverage", str(SCRIPTS / "fixtures" / "valid"))
        self.assertEqual(result.returncode, 0)
        self.assertIn("WARN: coverage:", result.stdout)


if __name__ == "__main__":
    unittest.main()
