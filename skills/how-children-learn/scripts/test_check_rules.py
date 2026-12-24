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
    "ages": "all",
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
    return "\n".join(lines) + "\n\nRationale.\n"


def source(source_id="S001", type="meta-analysis", population="2-7"):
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
        for name, blocks in rules.items():
            heading = f"# {name}\n\n"
            titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
            contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
            (self.root / "rules" / name).write_text(heading + contents + "\n".join(blocks))
        (self.root / "sources.md").write_text("# Sources\n\n" + "\n".join(sources) + "\n")

    def validate(self):
        return check_rules.validate(self.root)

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
        self.build({"memory.md": [rule(ages="2-4, 6-7")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule(ages="all, 6-7")]})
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

    def test_initial_sound_file_uses_snd_prefix(self):
        self.build({"initial-sound.md": [rule("SND-01")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"initial-sound.md": [rule("LIT-01")]})
        self.assertErrorMentions(self.validate()[0], "prefix")

    def test_numeracy_file_uses_cnt_prefix(self):
        self.build({"numeracy.md": [rule("CNT-01")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"numeracy.md": [rule("MEA-01")]})
        self.assertErrorMentions(self.validate()[0], "prefix")

    def test_language_file_uses_lan_prefix(self):
        self.build({"language.md": [rule("LAN-01")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"language.md": [rule("DEV-01")]})
        self.assertErrorMentions(self.validate()[0], "prefix")

    def test_fine_motor_file_uses_hnd_prefix(self):
        self.build({"fine-motor.md": [rule("HND-01")]})
        self.assertEqual(self.validate()[0], [])
        self.build({"fine-motor.md": [rule("DIG-01")]})
        self.assertErrorMentions(self.validate()[0], "prefix")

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
        self.build({"memory.md": [rule(ages="2-4", grade="moderate")]}, sources)
        self.assertErrorMentions(self.validate()[0], "extrapolated")
        self.build(
            {"memory.md": [rule(ages="2-4", grade="moderate", extrapolated="adult study")]},
            sources,
        )
        self.assertEqual(self.validate()[0], [])

    def test_population_check_is_per_age_group(self):
        # source 2-4 covers the first group only; "all" includes uncovered groups
        self.build({"memory.md": [rule(ages="all")]}, [source(population="2-4")])
        self.assertErrorMentions(self.validate()[0], "6-7")

    def test_population_boundaries_are_half_open(self):
        # 4-6 covers [4,7): overlaps 4-6 and 6-7 but not 2-4
        self.build({"memory.md": [rule(ages="6-7")]}, [source(population="4-6")])
        self.assertEqual(self.validate()[0], [])
        self.build({"memory.md": [rule(ages="2-4")]}, [source(population="4-6")])
        self.assertErrorMentions(self.validate()[0], "extrapolated")

    def test_youngest_band_needs_source_under_two_and_a_half(self):
        # 3-5 overlaps 2-4 but leaves 2-2.5 uncovered
        self.build({"memory.md": [rule(ages="2-4")]}, [source(population="3-5")])
        self.assertErrorMentions(self.validate()[0], "2-2.5")
        self.build({"memory.md": [rule(ages="2-4")]}, [source(population="2.5-5")])
        self.assertErrorMentions(self.validate()[0], "2-2.5")
        self.build({"memory.md": [rule(ages="2-4")]}, [source(population="2-5")])
        self.assertEqual(self.validate()[0], [])
        self.build(
            {"memory.md": [rule(ages="2-4", grade="moderate", extrapolated="no study under 3")]},
            [source(population="3-5")],
        )
        self.assertEqual(self.validate()[0], [])

    def test_old_band_label_fails(self):
        self.build({"memory.md": [rule(ages="2.5-4")]})
        self.assertErrorMentions(self.validate()[0], "invalid ages '2.5-4'")

    def test_fractional_upper_bound_adds_no_whole_year(self):
        # 1.6-1.75 covers [1.6, 1.83), not [1.6, 2.75): it does not reach 2-4
        self.build({"memory.md": [rule(ages="2-4")]}, [source(population="1.6-1.75")])
        self.assertErrorMentions(self.validate()[0], "extrapolated")
        self.build({"memory.md": [rule(ages="4-6")]}, [source(population="1.5-3.25")])
        self.assertErrorMentions(self.validate()[0], "extrapolated")
        self.build({"memory.md": [rule(ages="4-6")]}, [source(population="3.5-4.5")])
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
        self.build({"memory.md": [rule(ages="6-7", sources="S001, S002")]}, good)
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
                    rule("MEM-02", warning="yes", ages="2-4, 4-6", grade="moderate",
                         extrapolated="no study under 3"),
                    rule("MEM-03"),
                ]
            }
        )
        if index_lines is not None:
            body = "".join(f"{line}\n" for line in index_lines)
            text = f"# Skill\n\n## Warning rules\n\n{body}\n## Next section\n\n- not an index line\n"
            (self.root / "SKILL.md").write_text(text)

    MATCHING = [
        "- MEM-01: Some title (all) — rules/memory.md",
        "- MEM-02: Some title (2-4, 4-6) — rules/memory.md",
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
        self.build_with_index(self.MATCHING + ["- MEM-03: Some title (all) — rules/memory.md"])
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-03: not a warning rule")

    def test_wrong_ages_is_an_error(self):
        self.build_with_index(
            [self.MATCHING[0], "- MEM-02: Some title (all) — rules/memory.md"]
        )
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-02: ages")

    def test_wrong_title_is_an_error(self):
        self.build_with_index(
            ["- MEM-01: Other title (all) — rules/memory.md", self.MATCHING[1]]
        )
        self.assertErrorMentions(self.validate()[0], "SKILL.md:MEM-01: title")

    def test_wrong_file_is_an_error(self):
        self.build_with_index(
            ["- MEM-01: Some title (all) — rules/motivation.md", self.MATCHING[1]]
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
        self.assertEqual(result.stdout.strip(), "OK: 1 rules, 1 sources")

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
