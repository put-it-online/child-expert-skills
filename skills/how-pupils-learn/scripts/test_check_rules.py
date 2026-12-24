import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import check_rules

SCRIPTS = Path(__file__).parent
SOURCE_LINE = (
    "- {id} | Author (2020). A study. https://example.org | type: {type} "
    "| population: {population} | language: en | access: full-text"
)
DEFAULT_FIELDS = {
    "statement": "Does the design ask for recall first?",
    "ages": "6-8",
    "kind": "how-to",
    "warning": "no",
    "origin": "evidence",
    "grade": "strong",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Look for a recall step.",
    "sources": "S001",
}


def rule(rule_id="MEM-01", **overrides):
    fields = {**DEFAULT_FIELDS, **overrides}
    lines = [f"### {rule_id}: Some title"]
    lines += [f"- {k}: {v}" for k, v in fields.items() if v is not None]
    rationale = f"Taken over from how-children-learn:{rule_id}." if rule_id.startswith("WIM-") else "Rationale."
    return "\n".join(lines) + f"\n\n{rationale}\n"


def source(source_id="S001", type="meta-analysis", population="6-12"):
    return SOURCE_LINE.format(id=source_id, type=type, population=population)


class RuleCheckCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "rules").mkdir()

    def build(self, rules=None, sources=None):
        """rules: {filename: [rule text, ...]}, sources: [source line, ...]"""
        rules = {"memory.md": [rule()]} if rules is None else rules
        sources = [source()] if sources is None else sources
        for old in (self.root / "rules").glob("*.md"):
            old.unlink()
        for name, blocks in rules.items():
            heading = f"# {name}\n\n"
            titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
            contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
            (self.root / "rules" / name).write_text(heading + contents + "\n".join(blocks))
        (self.root / "sources.md").write_text("# Sources\n\n" + "\n".join(sources) + "\n")

    def validate(self, other_skills=None):
        """By default the kindergarten skill holds the WIM IDs that decision rules take over."""
        if other_skills is None:
            other_skills = self.other_skills(kindergarten=[f"WIM-{n:02d}" for n in range(1, 11)])
        return check_rules.validate(self.root, other_skills)

    def other_skills(self, kindergarten=(), goals=()):
        """Write sibling skills with the given rule and goal IDs; return their directory map."""
        kg = self.root / "other" / "kg" / "rules"
        gs = self.root / "other" / "gs" / "goals"
        for directory, ids in ((kg, kindergarten), (gs, goals)):
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "ids.md").write_text("".join(f"### {i}: Title\n" for i in ids))
        return {"how-children-learn": [kg], "ready-for-secondary-school": [gs]}

    def assertErrorMentions(self, errors, text):
        self.assertTrue(any(text in e for e in errors), f"{text!r} not in {errors}")


class ValidatorTests(RuleCheckCase):
    def test_valid_set_passes(self):
        self.build()
        errors, warnings = self.validate()
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_error_format_names_file_and_rule(self):
        self.build({"memory.md": [rule(check=None)]})
        errors, _ = self.validate()
        self.assertTrue(errors[0].startswith("rules/memory.md:MEM-01: "), errors)

    def test_missing_field_fails(self):
        self.build({"memory.md": [rule(check=None)]})
        errors, _ = self.validate()
        self.assertEqual(len(errors), 1)
        self.assertErrorMentions(errors, "check")

    def test_invalid_enum_fails(self):
        self.build({"memory.md": [rule(kind="advice", ages="3-5", grade="high")]})
        errors, _ = self.validate()
        self.assertEqual(len(errors), 3, errors)
        for field in ("kind", "ages", "grade"):
            self.assertErrorMentions(errors, field)

    def test_ages_accepts_list_but_not_all_combined(self):
        self.build({"memory.md": [rule(ages="6-8, 8-10")]}, [source(population="6-9")])
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule(ages="all, 6-8")]})
        self.assertErrorMentions(self.validate()[0], "ages")

    def test_trailing_comments_are_stripped(self):
        self.build({"memory.md": [rule(kind="how-to      # judgement | how-to | goal")]})
        self.assertEqual(self.validate()[0], [])

    def test_duplicate_id_fails(self):
        self.build({"memory.md": [rule("MEM-01"), rule("MEM-01")]})
        self.assertErrorMentions(self.validate()[0], "duplicate")

    def test_duplicate_id_across_files_fails(self):
        self.build({"memory.md": [rule("MEM-01")], "motivation.md": [rule("MEM-01")]})
        self.assertErrorMentions(self.validate()[0], "duplicate")

    def test_prefix_must_match_file(self):
        self.build({"memory.md": [rule("MOT-01")]})
        self.assertErrorMentions(self.validate()[0], "prefix")

    def test_each_file_has_its_prefix(self):
        for name, prefix in (("reading.md", "REA"), ("writing.md", "WRI"), ("language.md", "LAN"),
                             ("maths.md", "MAT"), ("other-areas.md", "OTH"), ("myths.md", "MYTH")):
            self.build({name: [rule(f"{prefix}-01")]})
            self.assertEqual(self.validate()[0], [], name)
            self.build({name: [rule("MEM-01")]})
            self.assertErrorMentions(self.validate()[0], "prefix")

    def test_digital_file_uses_scr_prefix(self):
        self.build({"digital.md": [rule("SCR-01")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"digital.md": [rule("DIG-01")]})
        self.assertErrorMentions(self.validate()[0], "ID prefix must be SCR")

    def test_prefix_clash_with_goal_skill_fails(self):
        # a rule file whose prefix is also a goal prefix of ready-for-secondary-school
        self.build({"reading.md": [rule("REA-01")]})
        others = self.other_skills(goals=["REA-07"])
        self.assertErrorMentions(self.validate(others)[0], "clashes with ready-for-secondary-school")

    def test_older_names_rule_with_8_10(self):
        self.build({"memory.md": [rule("MEM-01", older="MEM-02"), rule("MEM-02", ages="8-10")]},
                   [source(population="6-12")])
        self.assertEqual(self.validate()[0], [])

    def test_older_must_name_rule_with_8_10(self):
        self.build({"memory.md": [rule("MEM-01", older="MEM-30")]})
        self.assertErrorMentions(self.validate()[0], "older names unknown rule MEM-30")
        self.build({"memory.md": [rule("MEM-01", older="MEM-03"), rule("MEM-03")]})
        self.assertErrorMentions(self.validate()[0], "older names MEM-03 whose ages lack a band above 6-8")

    def test_older_on_8_10_rule_needs_10_12_successor(self):
        self.build({"memory.md": [rule("MEM-01", ages="6-8, 8-10", older="MEM-02"),
                                  rule("MEM-02", ages="8-10")]}, [source(population="6-12")])
        self.assertErrorMentions(self.validate()[0], "older names MEM-02 whose ages lack a band above 8-10")

    def test_older_on_8_10_rule_names_10_12_rule(self):
        self.build({"memory.md": [rule("MEM-01", ages="6-8, 8-10", older="MEM-02"),
                                  rule("MEM-02", ages="10-12")]}, [source(population="6-12")])
        self.assertEqual(self.validate()[0], [])

    def test_older_may_skip_a_band(self):
        self.build({"memory.md": [rule("MEM-01", older="MEM-02"), rule("MEM-02", ages="10-12")]},
                   [source(population="6-12")])
        self.assertEqual(self.validate()[0], [])

    def test_older_must_name_a_later_band(self):
        self.build({"memory.md": [rule("MEM-01", ages="8-10", older="MEM-03"), rule("MEM-03", ages="8-10")]},
                   [source(population="6-12")])
        self.assertErrorMentions(self.validate()[0], "older names MEM-03 whose ages lack a band above 8-10")

    def test_older_not_on_rule_with_10_12(self):
        self.build({"memory.md": [rule("MEM-01", ages="8-10, 10-12", older="MEM-02"),
                                  rule("MEM-02", ages="10-12")]}, [source(population="6-12")])
        self.assertErrorMentions(self.validate()[0], "older on a rule whose ages include 10-12")

    def test_older_none_on_8_10_rule(self):
        self.build({"memory.md": [rule("MEM-01", ages="6-8, 8-10", older="none — no effect at 11 (S001)")]},
                   [source(population="6-12")])
        self.assertEqual(self.validate()[0], [])

    def test_older_none_from_10_12_on_6_8_rule(self):
        self.build({"memory.md": [rule("MEM-01", older="none from 10-12 — no effect at 11 (S001)")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule("MEM-01", older="none from 10-12 — no effect at 11")]})
        self.assertErrorMentions(self.validate()[0], "older none needs a reason with a source")

    def test_older_from_10_12_names_rule_with_10_12(self):
        self.build({"memory.md": [rule("MEM-01", older="MEM-02 from 10-12"),
                                  rule("MEM-02", ages="6-8, 8-10, 10-12")]}, [source(population="6-12")])
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule("MEM-01", older="MEM-03 from 10-12"), rule("MEM-03", ages="8-10")]},
                   [source(population="6-12")])
        self.assertErrorMentions(self.validate()[0], "older names MEM-03 from 10-12 whose ages lack 10-12")

    def test_older_from_only_10_12_on_6_8_rule(self):
        self.build({"memory.md": [rule("MEM-01", older="none from 8-10 — no effect at 9 (S001)")]})
        self.assertErrorMentions(
            self.validate()[0], "older from 8-10 only as from 10-12 on a rule whose top band is 6-8")
        self.build({"memory.md": [rule("MEM-01", older="MEM-02 from 8-10"), rule("MEM-02", ages="8-10")]},
                   [source(population="6-12")])
        self.assertErrorMentions(
            self.validate()[0], "older from 8-10 only as from 10-12 on a rule whose top band is 6-8")
        for older in ("none from 10-12 — no effect at 11 (S001)", "MEM-02 from 10-12"):
            self.build({"memory.md": [rule("MEM-01", ages="8-10", older=older), rule("MEM-02", ages="10-12")]},
                       [source(population="6-12")])
            self.assertErrorMentions(
                self.validate()[0], "older from 10-12 only as from 10-12 on a rule whose top band is 6-8")

    def test_older_none_not_mixed(self):
        self.build({"memory.md": [rule("MEM-01", older="MEM-02, none — no effect at 11 (S001)"),
                                  rule("MEM-02", ages="10-12")]}, [source(population="6-12")])
        self.assertErrorMentions(self.validate()[0], "older mixes none with rule IDs")

    def test_older_none_reason_may_hold_commas(self):
        for older in ("none — no effect at 11, nor at 12 (S001)", "none — no effect at 11 (S001, S001)",
                      "none from 10-12 — no effect at 11, nor at 12 (S001)"):
            self.build({"memory.md": [rule("MEM-01", older=older)]})
            self.assertEqual(self.validate()[0], [], older)

    def test_ages_without_a_gap(self):
        self.build({"memory.md": [rule("MEM-01", ages="6-8, 10-12")]}, [source(population="6-12")])
        self.assertErrorMentions(self.validate()[0], "ages leave a gap: 6-8, 10-12")

    def test_older_none_needs_source(self):
        self.build({"memory.md": [rule("MEM-01", older="none — no effect at 9")]})
        self.assertErrorMentions(self.validate()[0], "older none needs a reason with a source")
        self.build({"memory.md": [rule("MEM-01", older="none — no effect at 9 (S001)")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule("MEM-01", older="none")]})
        self.assertErrorMentions(self.validate()[0], "older none needs a reason with a source")

    def test_older_lists_several_rules(self):
        self.build({"memory.md": [rule("MEM-01", older="MEM-02, MEM-03"), rule("MEM-02", ages="8-10"),
                                  rule("MEM-03", ages="6-8")]}, [source(population="6-12")])
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "older names MEM-03 whose ages lack a band above 6-8")
        self.assertFalse(any("MEM-02" in e for e in errors), errors)

    def test_older_on_rule_for_all_ages_fails(self):
        self.build({"memory.md": [rule("MEM-01", ages="all", older="MEM-02"), rule("MEM-02", ages="8-10")]},
                   [source(population="6-12")])
        self.assertErrorMentions(self.validate()[0], "older on a rule whose ages include 10-12")

    def test_older_none_source_must_exist(self):
        self.build({"memory.md": [rule("MEM-01", older="none — no effect at 9 (S009)")]})
        self.assertErrorMentions(self.validate()[0], "unknown source 'S009' in older")

    def test_older_must_not_be_empty(self):
        self.build({"memory.md": [rule("MEM-01", older="")]})
        self.assertErrorMentions(self.validate()[0], "older is empty")

    def test_duplicate_rule_keeps_first_copy_for_older(self):
        patched = {**check_rules.PREFIXES, "memory-b.md": "MEM"}
        original = check_rules.PREFIXES
        check_rules.PREFIXES = patched
        self.addCleanup(setattr, check_rules, "PREFIXES", original)
        self.build({"memory-b.md": [rule("MEM-01", older="MEM-02"), rule("MEM-02", ages="8-10")],
                    "memory.md": [rule("MEM-01", older="MEM-03"), rule("MEM-03")]},
                   [source(population="6-12")])
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "rules/memory.md:MEM-01: duplicate rule ID")
        self.assertFalse(any("older names" in e for e in errors), errors)

    def test_split_files_share_prefix(self):
        patched = {**check_rules.PREFIXES, "memory-b.md": "MEM"}
        original = check_rules.PREFIXES
        check_rules.PREFIXES = patched
        self.addCleanup(setattr, check_rules, "PREFIXES", original)
        self.build({"memory.md": [rule("MEM-01")], "memory-b.md": [rule("MEM-02")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule("MEM-01")], "memory-b.md": [rule("MEM-01")]})
        self.assertErrorMentions(self.validate()[0], "duplicate rule ID")

    def test_qualified_reference_must_exist(self):
        others = self.other_skills(kindergarten=["WIM-01"], goals=["RDG-01"])
        self.build({"memory.md": [rule() + "Kindergarten counterpart: how-children-learn:WIM-01.\n"]})
        self.assertEqual(self.validate(others)[0], [])
        self.build({"memory.md": [rule() + "See how-children-learn:WIM-99.\n"]})
        self.assertErrorMentions(self.validate(others)[0], "unknown how-children-learn:WIM-99")
        self.build({"memory.md": [rule() + "See ready-for-secondary-school:RDG-99.\n"]})
        self.assertErrorMentions(self.validate(others)[0], "unknown ready-for-secondary-school:RDG-99")
        self.build({"memory.md": [rule() + "See other-skill:MEM-01.\n"]})
        self.assertErrorMentions(self.validate(others)[0], "unknown skill 'other-skill'")

    def test_unqualified_goal_id_must_exist(self):
        others = self.other_skills(kindergarten=["SND-01"], goals=["RDG-01"])
        self.build({"memory.md": [rule() + "Serves RDG-01.\n"]})
        self.assertEqual(self.validate(others)[0], [])
        self.build({"memory.md": [rule() + "Serves RDG-99.\n"]})
        self.assertErrorMentions(self.validate(others)[0], "unknown ID RDG-99")
        self.build({"memory.md": [rule() + "As SND-01 says.\n"]})
        self.assertErrorMentions(self.validate(others)[0], "cite another skill's ID with its skill name")

    def test_unqualified_own_id_must_exist(self):
        self.build({"memory.md": [rule() + "See MEM-01 and MEM-09.\n"]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "unknown ID MEM-09")
        self.assertFalse(any("MEM-01" in e for e in errors), errors)

    def test_words_per_minute_as_norm_fails(self):
        for statement in ("Does the pupil read 60 words per minute?", "Does she reach 40 wpm?",
                          "Does the screen show the AVI level?", "Is the text at level E3?",
                          "Does the parent screen say AVI-M4?"):
            self.build({"memory.md": [rule(statement=statement)]})
            self.assertErrorMentions(self.validate()[0], "reading level or speed as a norm")
        self.build({"memory.md": [rule(statement="Is a volume of 1 m3 shown?")]})
        self.assertEqual(self.validate()[0], [])

    def test_bands(self):
        self.build({"memory.md": [rule(ages="6-8, 8-10")]}, [source(population="6-10")])
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule(ages="10-12")]}, [source(population="10-12")])
        self.assertEqual(self.validate()[0], [])

    def test_malformed_id_fails(self):
        self.build({"memory.md": [rule("MEM-1")]})
        self.assertErrorMentions(self.validate()[0], "MEM-1")

    def test_unknown_source_fails(self):
        self.build({"memory.md": [rule(sources="S999")]})
        self.assertErrorMentions(self.validate()[0], "S999")

    def test_evidence_rule_needs_grade_and_source(self):
        self.build({"memory.md": [rule(grade=None, sources="")]})
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "grade")
        self.assertErrorMentions(errors, "sources")

    def test_decision_rule_has_no_grade(self):
        self.build({"decisions.md": [rule("WIM-01", origin="decision: owner", sources="")]})
        self.assertErrorMentions(self.validate()[0], "grade")

    def test_decision_rule_without_grade_or_sources_passes(self):
        self.build(
            {"decisions.md": [rule("WIM-01", origin="decision: owner", grade=None, sources="")]}
        )
        self.assertEqual(self.validate()[0], [])

    def test_research_ids_must_exist_and_count_as_used(self):
        decision = dict(origin="decision: owner", grade=None, sources="")
        self.build(
            {"decisions.md": [rule("WIM-01", research="see S001", **decision)]},
            [source("S001")],
        )
        errors, warnings = self.validate()
        self.assertEqual((errors, warnings), ([], []))
        self.build({"decisions.md": [rule("WIM-01", research="see S002", **decision)]})
        self.assertErrorMentions(self.validate()[0], "S002")

    def test_rule_outside_source_population_requires_extrapolated(self):
        sources = [source(population="8-adult")]
        self.build({"memory.md": [rule(ages="6-8", grade="moderate")]}, sources)
        self.assertErrorMentions(self.validate()[0], "extrapolated")
        self.build(
            {"memory.md": [rule(ages="6-8", grade="moderate", extrapolated="adult study")]},
            sources,
        )
        self.assertEqual(self.validate()[0], [])

    def test_population_check_is_per_age_group(self):
        # source 6-8 covers the first group only; "all" includes uncovered groups
        self.build({"memory.md": [rule(ages="all")]}, [source(population="6-8")])
        self.assertErrorMentions(self.validate()[0], "10-12")

    def test_population_boundaries_are_half_open(self):
        # 4-6 covers [4,7): overlaps 6-8 but not 8-10
        self.build({"memory.md": [rule(ages="6-8")]}, [source(population="4-6")])
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule(ages="8-10")]}, [source(population="4-6")])
        self.assertErrorMentions(self.validate()[0], "extrapolated")

    def test_decision_rule_needs_its_taken_over_line(self):
        decision = dict(origin="decision: owner", grade=None, sources="")
        self.build({"decisions.md": [rule("WIM-02", **decision).replace("WIM-02.", "WIM-03.")]})
        self.assertErrorMentions(self.validate()[0], "Taken over from how-children-learn:WIM-02.")

    def test_decision_research_with_a_kindergarten_source_fails(self):
        decision = dict(origin="decision: owner", grade=None, sources="")
        self.build({"decisions.md": [rule("WIM-01", research="how-children-learn S015", **decision)]})
        errors = self.validate()[0]
        self.assertErrorMentions(errors, "cites a how-children-learn source")
        self.assertFalse(any("unknown source" in e for e in errors), errors)

    def test_old_band_label_fails(self):
        self.build({"memory.md": [rule(ages="6-7")]})
        self.assertErrorMentions(self.validate()[0], "invalid ages '6-7'")

    def test_fractional_upper_bound_adds_no_whole_year(self):
        # 5.6-5.75 covers [5.6, 5.83), not [5.6, 6.75): it does not reach 6-8
        self.build({"memory.md": [rule(ages="6-8")]}, [source(population="5.6-5.75")])
        self.assertErrorMentions(self.validate()[0], "extrapolated")
        self.build({"memory.md": [rule(ages="8-10")]}, [source(population="5.5-7.25")])
        self.assertErrorMentions(self.validate()[0], "extrapolated")
        self.build({"memory.md": [rule(ages="6-8")]}, [source(population="5.5-6.5")])
        self.assertEqual(self.validate()[0], [])

    def test_extrapolated_yes_is_not_a_reason(self):
        self.build({"memory.md": [rule(grade="moderate", extrapolated="yes")]})
        self.assertErrorMentions(self.validate()[0], "extrapolated")

    def test_invalid_origin_and_warning_fail(self):
        self.build({"memory.md": [rule(origin="decision: Bob")]})
        self.assertErrorMentions(self.validate()[0], "origin")
        self.build({"memory.md": [rule(warning="maybe")]})
        self.assertErrorMentions(self.validate()[0], "warning")

    def test_strong_needs_a_meta_analysis_or_systematic_review(self):
        sources = [source("S001", type="peer-reviewed"), source("S002", type="systematic-review")]
        self.build({"memory.md": [rule(sources="S001")]}, sources[:1])
        self.assertErrorMentions(self.validate()[0], "meta-analysis")
        self.build({"memory.md": [rule(grade="moderate", sources="S001")]}, sources[:1])
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule(sources="S001, S002")]}, sources)
        self.assertEqual(self.validate()[0], [])

    def test_duplicate_field_fails(self):
        self.build({"memory.md": [rule().replace("- kind: how-to", "- kind: how-to\n- kind: goal")]})
        self.assertErrorMentions(self.validate()[0], "duplicate field 'kind'")

    def test_source_ids_in_research_need_word_boundaries(self):
        decision = dict(origin="decision: owner", grade=None, sources="")
        self.build({"decisions.md": [rule("WIM-01", research="see S001 and XS0029", **decision)]})
        self.assertEqual(self.validate(), ([], []))

    def test_secondary_or_extrapolated_cannot_be_strong(self):
        self.build({"memory.md": [rule(secondary="yes")]})
        self.assertErrorMentions(self.validate()[0], "strong")
        self.build({"memory.md": [rule(extrapolated="older children")]})
        self.assertErrorMentions(self.validate()[0], "strong")

    def test_commercial_only_rule_max_limited(self):
        sources = [source("S001", type="commercial"), source("S002")]
        for grade in ("strong", "moderate", "consensus"):
            self.build({"memory.md": [rule(grade=grade, sources="S001")]}, sources)
            self.assertErrorMentions(self.validate()[0], "commercial")
        self.build({"memory.md": [rule(grade="limited", sources="S001")]}, sources)
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule(grade="strong", sources="S001, S002")]}, sources)
        self.assertEqual(self.validate()[0], [])

    def test_source_line_fields(self):
        bad = "- S001 | Citation | type: blog | population: 2.5-7 | language: en"
        self.build(sources=[bad])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "access")
        self.assertErrorMentions(errors, "type")

    def test_source_population_and_language_formats(self):
        bad = (
            "- S001 | Citation | type: peer-reviewed | population: kids "
            "| language: English | access: full-text"
        )
        self.build(sources=[bad])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "population")
        self.assertErrorMentions(errors, "language")
        good = [
            source("S001", population="adult"),
            source("S002", population="3.5-adult"),
        ]
        self.build({"memory.md": [rule(ages="6-8", sources="S001, S002")]}, good)
        self.assertFalse(any("population" in e for e in self.validate()[0]))

    def test_notes_section_in_sources_is_ignored(self):
        self.build(sources=[source(), "", "## Notes", "", "- S001: population is an estimate."])
        self.assertEqual(self.validate(), ([], []))

    def test_duplicate_source_id_fails(self):
        self.build(sources=[source("S001"), source("S001")])
        self.assertErrorMentions(self.validate()[0], "duplicate")

    def test_unused_source_warns(self):
        self.build(sources=[source("S001"), source("S002")])
        errors, warnings = self.validate()
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("S002", warnings[0])

    def test_large_rule_file_warns(self):
        many = [rule(f"MEM-{i:02d}") for i in range(1, 27)]
        self.build({"memory.md": many})
        errors, warnings = self.validate()
        self.assertEqual(errors, [])
        self.assertTrue(any("26 rules" in w for w in warnings), warnings)

    def test_long_rule_file_warns(self):
        long_rule = rule() + "\n".join(["More rationale."] * 400)
        self.build({"memory.md": [long_rule]})
        errors, warnings = self.validate()
        self.assertEqual(errors, [])
        self.assertTrue(any("lines" in w for w in warnings), warnings)

    def test_empty_skeleton_is_ok(self):
        self.build({"memory.md": []}, [])
        self.assertEqual(self.validate(), ([], []))


class ContentsListTests(RuleCheckCase):
    def build_with_contents(self, bullets):
        """Write rules/memory.md with two rules and, when bullets is not None, a contents list."""
        contents = ""
        if bullets is not None:
            contents = "## Contents\n\n" + "".join(f"- {b}\n" for b in bullets) + "\n"
        text = "# Memory\n\nIntro.\n\n" + contents + rule("MEM-01") + "\n" + rule("MEM-02")
        self.build()
        (self.root / "rules" / "memory.md").write_text(text)

    def test_matching_contents_list_passes(self):
        self.build_with_contents(["MEM-01: Some title", "MEM-02: Some title"])
        errors, _ = self.validate()
        self.assertEqual(errors, [])

    def test_missing_bullet_is_an_error(self):
        self.build_with_contents(["MEM-01: Some title"])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "rules/memory.md:-: contents list differs at MEM-02: Some title")

    def test_extra_bullet_is_an_error(self):
        self.build_with_contents(["MEM-01: Some title", "MEM-02: Some title", "MEM-03: Some title"])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "rules/memory.md:-: contents list differs at MEM-03: Some title")

    def test_reordered_bullets_are_an_error(self):
        self.build_with_contents(["MEM-02: Some title", "MEM-01: Some title"])
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "rules/memory.md:-: contents list differs at MEM-02: Some title")

    def test_file_without_contents_is_an_error(self):
        self.build_with_contents(None)
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "rules/memory.md:-: no ## Contents list")


class WarningIndexTests(RuleCheckCase):
    def build_with_index(self, index_lines):
        """Two warning rules and one plain rule; SKILL.md gets index_lines, or is absent for None."""
        self.build(
            {
                "memory.md": [
                    rule("MEM-01", warning="yes"),
                    rule("MEM-02", warning="yes", ages="6-8, 8-10", grade="moderate",
                         extrapolated="no study over 8"),
                    rule("MEM-03"),
                ]
            }
        )
        if index_lines is not None:
            body = "".join(f"{line}\n" for line in index_lines)
            text = f"# Skill\n\n## Warning rules\n\n{body}\n## Next section\n\n- not an index line\n"
            (self.root / "SKILL.md").write_text(text)

    MATCHING = [
        "- MEM-01: Some title (6-8) — rules/memory.md",
        "- MEM-02: Some title (6-8, 8-10) — rules/memory.md",
    ]

    def test_matching_index_passes(self):
        self.build_with_index(self.MATCHING)
        self.assertEqual(self.validate(), ([], []))

    def test_directory_without_skill_md_is_skipped(self):
        self.build_with_index(None)
        self.assertEqual(self.validate(), ([], []))

    def test_missing_id_is_an_error(self):
        self.build_with_index(self.MATCHING[:1])
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-02: warning rule missing from")

    def test_extra_id_is_an_error(self):
        self.build_with_index(self.MATCHING + ["- MEM-03: Some title (6-8) — rules/memory.md"])
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-03: not a warning rule")

    def test_wrong_ages_is_an_error(self):
        self.build_with_index(
            [self.MATCHING[0], "- MEM-02: Some title (6-8) — rules/memory.md"]
        )
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-02: ages")

    def test_wrong_title_is_an_error(self):
        self.build_with_index(
            ["- MEM-01: Other title (6-8) — rules/memory.md", self.MATCHING[1]]
        )
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-01: title")

    def test_wrong_file_is_an_error(self):
        self.build_with_index(
            ["- MEM-01: Some title (6-8) — rules/motivation.md", self.MATCHING[1]]
        )
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-01: file")

    def test_malformed_index_line_is_an_error(self):
        self.build_with_index(self.MATCHING + ["- MEM-04 Some title"])
        self.assertErrorMentions(self.validate()[0], "SKILL.md:-: malformed warning index line")

    def test_skill_md_without_section_reports_every_warning_rule(self):
        self.build_with_index([])
        (self.root / "SKILL.md").write_text("# Skill\n\nNo index here.\n")
        errors, _ = self.validate()
        self.assertErrorMentions(errors, "SKILL.md:MEM-01: warning rule missing from")
        self.assertErrorMentions(errors, "SKILL.md:MEM-02: warning rule missing from")

    def test_duplicate_index_entry_is_an_error(self):
        self.build_with_index(self.MATCHING + [self.MATCHING[0]])
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-01: duplicate entry in warning index")


class CliTests(unittest.TestCase):
    def run_cli(self, skill_dir):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "check_rules.py"), str(skill_dir)],
            capture_output=True,
            text=True,
        )

    def test_valid_fixture_exits_zero(self):
        result = self.run_cli(SCRIPTS / "fixtures" / "valid")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: 3 rules, 1 sources")

    def test_invalid_fixture_exits_one_with_error_lines(self):
        result = self.run_cli(SCRIPTS / "fixtures" / "invalid")
        self.assertEqual(result.returncode, 1)
        lines = result.stdout.strip().splitlines()
        self.assertTrue(lines and all(l.startswith(("ERROR: ", "WARN: ")) for l in lines))
        self.assertTrue(any("ERROR: rules/memory.md:MEM-01:" in l for l in lines), lines)

    def test_real_skill_directory_passes(self):
        result = self.run_cli(SCRIPTS.parent)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
