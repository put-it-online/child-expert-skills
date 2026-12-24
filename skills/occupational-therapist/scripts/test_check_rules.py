"""Tests of what this validator adds to the shared one it loads.

The shared checks are tested in the speech-therapist skill (bands, grades, sources, contents list) and in
specialists (what holds between the six specialist skills).
"""
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import check_rules

SCRIPTS = Path(__file__).resolve().parent
SPEECH_SCRIPT = SCRIPTS.parent.parent / "speech-therapist" / "scripts" / "check_rules.py"
PARENT_FIELDS = ("parent-message", "referral", "in-care", "home-watch")
SOURCE = (
    "- S001 | Author (2020). A study. https://example.org | type: peer-reviewed "
    "| population: 2-12 | language: nl | access: full-text"
)
ADVICE_FIELDS = {
    "statement": "Does the drawing item judge the result, not the grip?",
    "ages": "4-6",
    "kind": "how-to",
    "warning": "no",
    "origin": "evidence",
    "grade": "moderate",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Read the adult prompt of the drawing item.",
    "sources": "S001",
}
SIGNAL_FIELDS = {
    "statement": "Do daily tasks with the hands stay hard for the child?",
    "ages": "4-6",
    "school-year": "K2, K3",
    "data": "not measured yet: the adult's dated note, about once a month",
    "persistence": "the same note over at least a year",
    "false-positives": "half of the children caught up within a year",
    "parent-message": "Je merkt al lang dat knippen en knopen moeilijk blijven. Bespreek het eens.",
    "referral": "de huisarts of het CLB, daarna een ergotherapeut",
    "in-care": "Neem dit mee naar de volgende sessie bij de ergotherapeut.",
    "home-watch": "Let erop hoe je kind zich aankleedt als er tijd genoeg is.",
    "origin": "evidence",
    "grade": "moderate",
    "sources": "S001",
}


def block(rule_id, defaults, overrides):
    fields = {**defaults, **overrides}
    lines = [f"### {rule_id}: Some title"]
    lines += [f"- {key}: {value}".rstrip() for key, value in fields.items() if value is not None]
    return "\n".join(lines) + "\n\nRationale.\n"


def advice(rule_id="OTA-01", **overrides):
    return block(rule_id, ADVICE_FIELDS, overrides)


def signal(rule_id="OTS-01", **overrides):
    return block(rule_id, SIGNAL_FIELDS, overrides)


def load_speech():
    """Load the speech-therapist validator as a module of its own, as its own tests see it."""
    spec = importlib.util.spec_from_file_location("speech_check_rules_under_test", SPEECH_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RuleCheckCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "occupational-therapist"
        (self.root / "rules").mkdir(parents=True)
        (self.root / "signals").mkdir()
        (self.root / "urgent-notes.md").write_text("# Urgent notes\n", encoding="utf-8")

    def write_rule_file(self, path, blocks):
        titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
        contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
        path.write_text(f"# {path.stem}\n\n" + contents + "\n".join(blocks), encoding="utf-8")

    def build(self, rules=None, signals=None, index=None):
        """rules and signals: [block, ...]; index: the lines of the warning index, or None for no SKILL.md."""
        self.write_rule_file(self.root / "rules" / "hand-skills.md", [advice()] if rules is None else rules)
        self.write_rule_file(self.root / "signals" / "hand-skills.md", signals or [])
        (self.root / "sources.md").write_text(f"# Sources\n\n{SOURCE}\n", encoding="utf-8")
        if index is not None:
            text = "# Skill\n\n`${CLAUDE_SKILL_DIR}/urgent-notes.md`\n\n## Warning rules\n\n" + "".join(f"- {line}\n" for line in index)
            (self.root / "SKILL.md").write_text(text + "\n## Reading a rule\n", encoding="utf-8")

    def errors(self, ids=None):
        """Validate against sibling skills that hold the given IDs: {skill name: [id, ...]}."""
        skills = {}
        for name in check_rules.OTHER_SKILLS:
            directory = Path(self._tmp.name) / "others" / name / "rules"
            directory.mkdir(parents=True, exist_ok=True)
            text = "".join(f"### {i}: Title\n" for i in (ids or {}).get(name, ()))
            (directory / "ids.md").write_text(text, encoding="utf-8")
            skills[name] = [directory]
        return check_rules.validate(self.root, skills)[0]

    def signal_errors(self, **overrides):
        self.build(signals=[signal(**overrides)])
        return self.errors()

    def assertErrorMentions(self, errors, text):
        self.assertTrue(any(text in e for e in errors), f"{text!r} not in {errors}")


class PrefixTests(RuleCheckCase):
    def test_own_prefixes_pass(self):
        self.build(signals=[signal()])
        self.assertEqual(self.errors(), [])

    def test_foreign_advice_prefix_is_refused(self):
        for rule_id in ("SPT-01", "OTS-01", "WIM-01"):
            with self.subTest(rule_id=rule_id):
                self.build([advice(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be OTA")

    def test_foreign_signal_prefix_is_refused(self):
        for rule_id in ("SPS-01", "OTA-02"):
            with self.subTest(rule_id=rule_id):
                self.build(signals=[signal(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be OTS")

    def test_unqualified_own_id_must_exist(self):
        self.build([advice() + "See OTA-01 and OTS-09.\n"])
        errors = self.errors()
        self.assertErrorMentions(errors, "unknown ID OTS-09")
        self.assertEqual(len(errors), 1, errors)

    def test_a_speech_rule_is_cited_with_its_skill_name(self):
        ids = {"speech-therapist": ["SPT-01"]}
        self.build([advice() + "Overlaps speech-therapist:SPT-01.\n"])
        self.assertEqual(self.errors(ids), [])
        self.build([advice() + "Overlaps speech-therapist:SPT-99.\n"])
        self.assertErrorMentions(self.errors(ids), "unknown rule speech-therapist:SPT-99")
        self.build([advice() + "As SPT-01 says.\n"])
        self.assertErrorMentions(self.errors(ids), "cite another skill's ID with its skill name")


class ForbiddenWordTests(RuleCheckCase):
    def assertForbidden(self, error, messages):
        for message in messages:
            for field in PARENT_FIELDS:
                with self.subTest(field=field, message=message):
                    self.assertErrorMentions(self.signal_errors(**{field: message}), f"{error} in {field}")

    def assertAllowed(self, messages):
        for message in messages:
            for field in PARENT_FIELDS:
                with self.subTest(field=field, message=message):
                    self.assertEqual(self.signal_errors(**{field: message}), [])

    def test_dcd(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft DCD.", "Dit kan DCD zijn.", "Dit wijst op DCD.",
            "Je kind heeft een coördinatieontwikkelingsstoornis.",
        ))
        self.assertAllowed(("Het CLB kan je meer vertellen over DCD.",))

    def test_dyspraxia(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft dyspraxie.", "Je kind is dyspractisch.", "Dit wijst op ontwikkelingsdyspraxie.",
        ))
        self.assertAllowed(("Heeft je kind praktische hulp nodig? Toon het dan rustig voor.",))

    def test_dysgraphia(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft dysgrafie.", "Je kind is dysgrafisch.", "Dit kan wijzen op dysgrafie.",
        ))
        self.assertAllowed(("Je kind heeft graag een grafisch patroon om na te tekenen.",))

    def test_sensory_processing_disorder(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft een prikkelverwerkingsstoornis.",
            "Dit wijst op een sensorische verwerkingsstoornis.",
            "Je kind heeft een sensorische informatieverwerkingsstoornis.",
        ))
        self.assertAllowed(("Je kind heeft veel prikkels te verwerken op een drukke dag.",))

    def test_motor_delay(self):
        self.assertForbidden("yardstick word", (
            "Je kind heeft een motorische achterstand.", "Er is een motoriekachterstand.",
        ))
        self.assertAllowed(("De jas zit achterstevoren.", "Motorische spelletjes mogen altijd."))

    def test_clumsy_as_a_label(self):
        self.assertForbidden("yardstick word", (
            "Je kind is onhandig.", "Je kind is nogal onhandig met een schaar.", "Hij is wat onhandig.",
            "Soms is je kind onhandig.", "Een onhandig kind heeft meer tijd nodig.",
            "Je kind beweegt erg onhandig.", "Je kleuter lijkt lomp.", "Je kind is een kluns.",
        ))
        self.assertAllowed((
            "Een te grote schaar is onhandig.", "Je kind vindt een dik potlood onhandig.",
            "Voor je kind is een te grote schaar onhandig.",
        ))

    def test_diagnosis_in_other_word_orders_and_forms(self):
        self.assertForbidden("diagnosis as a fact", (
            "JE KIND HEEFT DYSPRAXIE.", "Omdat je kind DCD heeft, duurt aankleden langer.",
            "DCD is wat je kind heeft.", "Dit zou DCD kunnen zijn.", "Dit past bij dyspraxie.",
            "Dit zijn tekenen van dysgrafie.", "Je kind heeft misschien wel een lichte vorm van dyspraxie.",
            "Een dyspractisch kind heeft meer tijd nodig.", "Dyspractische kinderen hebben meer tijd nodig.",
            "Je kind heeft een coordinatieontwikkelingsstoornis.", "Je kind heeft een motorische stoornis.",
            "Je kind heeft een schrijfstoornis.", "Je kind heeft een sensorische-integratiestoornis.",
            "Je kind heeft een stoornis in de prikkelverwerking.", "Je kind heeft sensorische integratieproblemen.",
        ))
        self.assertAllowed((
            "Je kind heeft op school een les over DCD gehad.", "Je zou meer over DCD kunnen lezen.",
            "Je kind heeft een ergotherapeut.",
        ))

    def test_motor_delay_in_other_forms(self):
        self.assertForbidden("yardstick word", (
            "Motorische achterstanden komen vaker voor.", "Je kind loopt motorisch achter.",
            "Als de motoriek achterblijft, helpt oefenen.", "Je kind heeft een vertraagde motoriek.",
            "De motorische ontwikkeling is wat vertraagd.", "Je kind heeft een motorische vertraging.",
            "Je kind is motorisch zwak.", "Je kind heeft een zwakke fijne motoriek.",
        ))
        self.assertAllowed((
            "De knoop zit achter een flap.", "Je kind trekt de jas achterstevoren aan.", "De bus is vertraagd.",
        ))

    def test_clumsy_label_in_other_word_orders_and_forms(self):
        self.assertForbidden("yardstick word", (
            "JE KIND IS ONHANDIG.", "Je zoontje is onhandig.", "Je kinderen zijn onhandig.",
            "Je kind was altijd al onhandig.", "Je kind is best wel onhandig.", "Je jongste kind is onhandig.",
            "Je kind is met een schaar onhandig.", "Je kind is traag en onhandig.",
            "Omdat je kind onhandig is, valt er veel.", "Een kind dat onhandig is, heeft tijd nodig.",
            "Onhandige kinderen hebben meer tijd nodig.", "Je kind heeft onhandige handen.",
            "Je kind is lomper dan zijn zus.", "Je kind is stuntelig.", "Je kinderen zijn klunzen.",
            "Je kind is een echte brokkenpiloot.", "De onhandigheid van je kind valt op.",
            "Door zijn onhandigheid valt er veel.",
        ))

    def test_plain_sentences_about_clumsy_moments_and_handwriting(self):
        self.assertAllowed((
            "Iedereen is wel eens onhandig.", "Elk kind is wel eens onhandig.", "Je kind is niet onhandig.",
            "Je kind had een onhandig moment.", "Je kind laat vaak iets vallen of stoot zich.",
            "Je kind morst nog vaak bij het eten.", "Je kind doet een onhandige jas aan.",
            "Je kind heeft een onhandig potlood.", "Het is voor je kind onhandig als de tafel te hoog is.",
            "Kies een kleiner blad als een groot blad voor je kind onhandig is.",
            "Je kind zegt dat het potlood onhandig is.", "Het handschrift van je kind is moeilijk te lezen.",
            "Je kind schrijft traag en krijgt een moe hand.", "Schrijven kost je kind al maanden veel moeite.",
        ))

    def test_the_shared_words_stay_forbidden(self):
        self.assertForbidden("yardstick word", ("Je kind loopt achter.", "Dat is onder de norm."))
        self.assertForbidden("diagnosis as a fact", ("Je kind heeft ADHD.",))


class SignalFieldTests(RuleCheckCase):
    def test_every_signal_field_is_required(self):
        for field in check_rules.SIGNAL_FIELDS:
            with self.subTest(field=field):
                self.assertErrorMentions(self.signal_errors(**{field: None}), f"missing field '{field}'")

    def test_empty_persistence_fails(self):
        self.assertErrorMentions(self.signal_errors(persistence=""), "empty field 'persistence'")


class WarningIndexTests(RuleCheckCase):
    LINE = "OTA-01: Some title (4-6) — rules/hand-skills.md"

    def test_matching_index_passes(self):
        self.build([advice(warning="yes")], index=[self.LINE])
        self.assertEqual(self.errors(), [])

    def test_empty_index_without_warning_rules_passes(self):
        self.build(index=[])
        self.assertEqual(self.errors(), [])

    def test_warning_rule_missing_from_the_index_fails(self):
        self.build([advice(warning="yes")], index=[])
        self.assertErrorMentions(self.errors(), "SKILL.md:OTA-01: warning rule missing from the warning index")

    def test_index_line_without_a_warning_rule_fails(self):
        self.build(index=[self.LINE])
        self.assertErrorMentions(self.errors(), "SKILL.md:OTA-01: not a warning rule")


class SpeechValidatorTests(RuleCheckCase):
    SETTINGS = ("ADVICE_PREFIX", "SIGNAL_PREFIX", "OTHER_SKILLS", "BANNED_PARENT_PATTERNS",
                "DIAGNOSIS_TERMS", "BANNED_RE", "DIAGNOSIS_RE")

    def test_loading_this_validator_leaves_the_speech_one_unchanged(self):
        speech = load_speech()
        before = {name: repr(getattr(speech, name)) for name in self.SETTINGS}
        spec = importlib.util.spec_from_file_location("occupational_again", SCRIPTS / "check_rules.py")
        spec.loader.exec_module(importlib.util.module_from_spec(spec))
        self.assertEqual({name: repr(getattr(speech, name)) for name in self.SETTINGS}, before)
        self.assertEqual({name: repr(getattr(load_speech(), name)) for name in self.SETTINGS}, before)
        self.assertEqual((speech.ADVICE_PREFIX, speech.SIGNAL_PREFIX), ("SPT", "SPS"))

    def test_the_speech_validator_still_refuses_this_skills_ids(self):
        self.build(signals=[signal()])
        errors, _ = load_speech().validate(self.root, {})
        self.assertErrorMentions(errors, "ID prefix must be SPT")
        self.assertErrorMentions(errors, "ID prefix must be SPS")


class CliTests(RuleCheckCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "check_rules.py"), *map(str, args)],
            capture_output=True, text=True, encoding="utf-8",
        )

    def test_valid_skill_exits_zero(self):
        self.build(signals=[signal()])
        result = self.run_cli(self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip().splitlines()[-1], "OK: 1 rules, 1 signals, 1 sources")

    def test_invalid_skill_exits_one(self):
        self.build([advice("SPT-01")])
        result = self.run_cli(self.root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("ERROR: rules/hand-skills.md:SPT-01: ID prefix must be OTA", result.stdout)

    def test_skill_dir_defaults_to_this_skill(self):
        for args in ((), ("--coverage",)):
            with self.subTest(args=args):
                own, named = self.run_cli(*args), self.run_cli(*args, SCRIPTS.parent)
                self.assertEqual(own.returncode, 0, own.stdout + own.stderr)
                self.assertEqual(own.stdout, named.stdout)

    def test_coverage_prints_the_table(self):
        self.build(signals=[signal()])
        result = self.run_cli("--coverage", self.root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("| 4-6 | 1 | 1 |", result.stdout)


if __name__ == "__main__":
    unittest.main()
