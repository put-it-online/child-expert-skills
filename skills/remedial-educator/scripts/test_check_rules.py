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
SKILLS = SCRIPTS.parent.parent
PARENT_FIELDS = ("parent-message", "referral", "in-care", "home-watch")
SOURCE = (
    "- S001 | Author (2020). A study. https://example.org | type: peer-reviewed "
    "| population: 2-12 | language: nl | access: full-text"
)
ADVICE_FIELDS = {
    "statement": "Does the reading item count a slow correct answer as correct?",
    "ages": "6-8",
    "kind": "how-to",
    "warning": "no",
    "origin": "evidence",
    "grade": "moderate",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Read how the reading item decides on a slow answer.",
    "sources": "S001",
}
SIGNAL_FIELDS = {
    "statement": "Does reading words stay hard for the child in the notes of an adult?",
    "ages": "8-10",
    "school-year": "G3, G4",
    "data": "not measured yet: the adult's dated note, about once a month",
    "persistence": "the same note over at least a year",
    "false-positives": "four in ten children read without trouble four years later",
    "parent-message": "Je merkt al lang dat lezen moeilijk gaat. Bespreek het eens rustig.",
    "referral": "de klasleraar of de zorgcoördinator, of meteen het CLB (gratis)",
    "in-care": "Neem dit mee naar het volgende gesprek met de zorgleerkracht.",
    "home-watch": "Let erop welke woorden vlot gaan en bij welke je kind stopt.",
    "origin": "evidence",
    "grade": "moderate",
    "sources": "S001",
}


def block(rule_id, defaults, overrides):
    fields = {**defaults, **overrides}
    lines = [f"### {rule_id}: Some title"]
    lines += [f"- {key}: {value}".rstrip() for key, value in fields.items() if value is not None]
    return "\n".join(lines) + "\n\nRationale.\n"


def advice(rule_id="RMA-01", **overrides):
    return block(rule_id, ADVICE_FIELDS, overrides)


def signal(rule_id="RMS-01", **overrides):
    return block(rule_id, SIGNAL_FIELDS, overrides)


def load_validator(skill):
    """Load the validator of a skill as a module of its own, as its own tests see it."""
    path = SKILLS / skill / "scripts" / "check_rules.py"
    spec = importlib.util.spec_from_file_location(f"{skill.replace('-', '_')}_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RuleCheckCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "remedial-educator"
        (self.root / "rules").mkdir(parents=True)
        (self.root / "signals").mkdir()
        (self.root / "urgent-notes.md").write_text("# Urgent notes\n", encoding="utf-8")

    def write_rule_file(self, path, blocks):
        titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
        contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
        path.write_text(f"# {path.stem}\n\n" + contents + "\n".join(blocks), encoding="utf-8")

    def build(self, rules=None, signals=None, index=None):
        """rules and signals: [block, ...]; index: the lines of the warning index, or None for no SKILL.md."""
        self.write_rule_file(self.root / "rules" / "reading-fluency.md", [advice()] if rules is None else rules)
        self.write_rule_file(self.root / "signals" / "reading.md", signals or [])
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
        for rule_id in ("SPT-01", "OTA-01", "RMS-01", "WIM-01"):
            with self.subTest(rule_id=rule_id):
                self.build([advice(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be RMA")

    def test_foreign_signal_prefix_is_refused(self):
        for rule_id in ("SPS-01", "OTS-01", "RMA-02"):
            with self.subTest(rule_id=rule_id):
                self.build(signals=[signal(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be RMS")

    def test_unqualified_own_id_must_exist(self):
        self.build([advice() + "See RMA-01 and RMS-09.\n"])
        errors = self.errors()
        self.assertErrorMentions(errors, "unknown ID RMS-09")
        self.assertEqual(len(errors), 1, errors)

    def test_a_rule_of_every_other_skill_is_cited_with_its_skill_name(self):
        cited = {
            "how-children-learn": "SUP-03", "how-pupils-learn": "REA-01", "ready-for-first-grade": "ELT-10",
            "ready-for-secondary-school": "RDG-01", "speech-therapist": "SPT-116", "occupational-therapist": "OTS-02",
            "psychomotor-therapist": "PMS-01", "developmental-psychologist": "DPA-14", "giftedness-specialist": "GFA-20",
        }
        self.assertEqual(set(check_rules.OTHER_SKILLS), set(cited))
        ids = {skill: [rule_id] for skill, rule_id in cited.items()}
        for skill, rule_id in cited.items():
            with self.subTest(skill=skill):
                self.build([advice() + f"Overlaps {skill}:{rule_id}.\n"])
                self.assertEqual(self.errors(ids), [])
                self.build([advice() + f"Overlaps {skill}:ZZZ-99.\n"])
                self.assertErrorMentions(self.errors(ids), f"unknown rule {skill}:ZZZ-99")
                self.build([advice() + f"As {rule_id} says.\n"])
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

    def test_dyslexia(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft dyslexie.", "JE KIND HEEFT DYSLEXIE.", "Je kind is dyslectisch.",
            "Omdat je kind dyslexie heeft, gaat lezen traag.", "Dit past bij dyslexie.",
            "Dit zijn tekenen van dyslexie.", "Je kind loopt een groter risico op dyslexie.",
            "Je kind heeft misschien wel een lichte vorm van dyslexie.", "Voor je kind met dyslexie helpt voorlezen.",
            "Dyslectische kinderen lezen trager.", "Een dyslectisch kind heeft meer tijd nodig.",
            "Er is sprake van dyslexie.", "Je kind krijgt de diagnose dyslexie.", "De dyslexie van je kind valt op.",
            "Je kind is een dyslecticus.", "Het gaat hier om dyslexie.", "Dit doet denken aan dyslexie.",
        ))
        self.assertAllowed((
            "Het CLB kan je meer vertellen over dyslexie.", "Komt dyslexie in de familie voor? Vertel dat ook.",
            "Heeft iemand in de familie dyslexie? Vertel dat ook.",
            "Je hebt geen diagnose dyslexie nodig om hulp te vragen.",
        ))

    def test_dyscalculia(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft dyscalculie.", "DYSCALCULIE is wat je kind heeft.", "Dit wijst op dyscalculie.",
            "Omdat je kind dyscalculie heeft, duurt rekenen langer.", "Dyscalculische kinderen tellen langer.",
            "Dit kan een teken van dyscalculie zijn.", "Door haar dyscalculie duurt rekenen langer.",
        ))
        self.assertAllowed(("Op de site van het CLB lees je meer over dyscalculie.",))

    def test_learning_disorder(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft een leerstoornis.", "Leerstoornissen heeft je kind niet alleen.",
            "Dit wijst op een leerstoornis.", "Je kind heeft een LEESSTOORNIS.", "Je kind heeft een rekenstoornis.",
            "Je kind heeft een lees- en rekenstoornis.", "Dit zijn signalen van een spellingstoornis.",
            "Je kinderen hebben leerstoornissen.", "Je kind heeft een leerprobleem.", "Je kind heeft leesproblemen.",
            "Je kind heeft rekenproblemen.",
        ))
        self.assertAllowed((
            "Een orthopedagoog is iemand die leerstoornissen onderzoekt.",
            "Je kind heeft een logopedist die rond leerstoornissen werkt.",
            "Je kind heeft drie rekenproblemen opgelost.", "Een storing in de app heeft niets met je kind te maken.",
        ))

    def test_learning_delay(self):
        self.assertForbidden("yardstick word", (
            "Je kind heeft een leerachterstand.", "LEERACHTERSTAND is geen ramp.", "Leesachterstanden zijn in te halen.",
            "Een achterstand met rekenen heeft je kind al lang.", "Als het lezen achterblijft, helpt oefenen.",
            "Je kind blijft wat achter.",
        ))
        self.assertAllowed(("Het antwoord staat achteraan in het boek.",))

    def test_weak_reader_or_calculator(self):
        self.assertForbidden("yardstick word", (
            "Je kind is een zwakke lezer.", "ZWAKKE LEZERS oefenen beter elke dag.", "Een zwakke rekenaar is je kind.",
            "Voor zwakkere rekenaars is dit fijn.", "Je kind is een trage lezer.", "Je kind is een zwakke speller.",
            "Je zoon is een zwak lezertje.", "Zwakke leerlingen krijgen meer tijd.", "Je kind is zwak in rekenen.",
            "In rekenen is je kind zwak.", "Omdat je kind zwak is in lezen, oefen je best kort.",
            "Je kind leest zwak.", "Je kind is rekenzwak.", "Je kind is slecht in spelling.", "Je kind is lui.",
            "Je kind is een zorgenkind.", "Je kind is een lezer die zwak is.",
        ))
        self.assertAllowed((
            "Je kind heeft een zwak voor lezen.", "Lees niet bij een zwakke lamp.", "Je kind leest traag en stopt vaak.",
            "Je kind is een trotse lezer.", "Je kind is niet lui: lezen kost gewoon veel moeite.",
        ))

    def test_persistent(self):
        self.assertForbidden("yardstick word", (
            "Je kind heeft hardnekkige moeilijkheden met lezen.", "HARDNEKKIG is het probleem zeker.",
            "Het probleem van je kind is hardnekkig.", "De hardnekkigheid valt op.",
        ))
        self.assertAllowed(("Dat vingers tellen slecht is, is een hardnekkig misverstand.",))

    def test_repeating_a_year_as_a_label(self):
        self.assertForbidden("yardstick word", (
            "Je kind is een zittenblijver.", "ZITTENBLIJVERS lezen niet beter.", "Een zittenblijver is je kind niet.",
        ))
        self.assertAllowed(("Laat je kind niet te lang blijven zitten aan tafel.",))

    def test_comparison_with_the_class(self):
        self.assertForbidden("yardstick word", (
            "Je kind leest trager dan de klas.", "TRAGER DAN DE KLAS leest je kind.",
            "Je kind leest minder vlot dan zijn klasgenoten.", "Je kind rekent zwakker dan andere kinderen.",
            "Vergeleken met de klas leest je kind traag.", "In vergelijking met andere leerlingen gaat het traag.",
            "Je kind leest niet zo vlot als de andere kinderen.", "Je kind kan niet mee met de rest van de klas.",
            "Je kind kan de klas niet volgen.", "De meeste kinderen kunnen dit al.", "Je kind is bij de zwakste van de klas.",
            "Je kind rekent slechter dan zijn zus.", "Je kind is de zwakste.",
            "Je kind is niet zo goed in rekenen als zijn klasgenootjes.", "Je kind kan niet volgen in de klas.",
            "Andere kinderen van die leeftijd lezen al vlot.", "Je kind leest als een kind van zes.",
        ))
        self.assertAllowed((
            "De lessen gaan sneller dan je kind aankan.", "Thuis is het rustiger dan in de klas.", "Lezen gaat vlotter dan vorige maand.",
            "Later kan je dan de klas eens bezoeken.", "Vraag de juf hoe het in de klas gaat.",
            "Je kind leest graag samen met andere kinderen.", "De meeste kinderen hebben al eens een moeilijke week.",
        ))

    def test_comparison_with_a_norm(self):
        self.assertForbidden("yardstick word", (
            "Je kind leest onder het gemiddelde.", "ONDER HET KLASGEMIDDELDE zit je kind.",
            "Je kind leest trager dan gemiddeld.", "Je kind leest niet op niveau.", "Je kind rekent onder zijn niveau.",
            "Dat is onder de norm.", "Je kind zit onder percentiel 10.", "Je kind zou dit al moeten kunnen.",
            "Je kind hoort de letters al te kennen.", "Een kind van acht hoort dit te kunnen.",
            "Je kind leest op het niveau van het eerste leerjaar.",
        ))
        self.assertAllowed(("Kies een boek op het niveau van je kind.", "Je kind moet niet alle woorden lezen."))

    def test_other_word_orders_of_a_diagnosis(self):
        self.assertForbidden("diagnosis as a fact", (
            "Jullie kinderen zijn dyslectisch.", "Je kind blijkt DYSLECTISCH.", "Je kind lijkt dyscalculisch.",
            "Je kind is een dyslect.", "Dit zijn kenmerken van dyslexie.", "Dat zijn symptomen van dyscalculie.",
            "Dit is een aanwijzing voor een leerstoornis.", "Wij vermoeden dyslexie.", "Je kind leest traag door dyslexie.",
            "Mogelijk speelt dyslexie een rol.", "Dyscalculie kan de oorzaak zijn.", "Dat is typisch dyslexie.",
            "Dit past bij een kind met dyscalculie.", "Je kind heeft net als zijn broer dyslexie.",
            "Je kind heeft een leerbeperking.",
        ))

    def test_a_family_member_may_have_it(self):
        self.assertAllowed((
            "Heeft een ouder of broer dyslexie? Vertel dat ook.", "Je kind heeft een broer met dyslexie: vertel dat ook.",
            "Als een broer of zus dyslexie heeft, vertel dat dan ook.",
            "Als iemand in de familie dyscalculie heeft, vertel dat dan ook.",
        ))

    def test_other_word_orders_of_a_delay(self):
        self.assertForbidden("yardstick word", (
            "Je kind raakt achter.", "Je kind raakt met rekenen achterop.", "Omdat je kind achter loopt, oefen je meer.",
            "Omdat het met lezen achter blijft, oefen je meer.", "Het is een hardnekkigere moeilijkheid.",
            "Je kind is een zitten-blijver.", "Je dochter is een zittenblijfster.", "Je kind is een dubbelaar.",
        ))
        self.assertAllowed((
            "Zet de kaartjes achter elkaar.", "De kinderen lopen achter elkaar.", "Je kind loopt achter de bal aan.",
        ))

    def test_other_word_orders_of_a_weak_learner(self):
        self.assertForbidden("yardstick word", (
            "Je dochter is een zwakke lezeres.", "Je dochter is een ZWAKKE REKENAARSTER.", "Je kind is een zwak kind.",
            "Je kind is als lezer zwak.", "Je kind is erg zwak.", "Daarin is je kind zwak.", "Je kind kan slecht lezen.",
            "Je kind is niet goed in rekenen.", "Je kind is niet zo sterk in spelling.", "Je kind is niet slim genoeg.",
            "Lezen is een zwak punt van je kind.", "Rekenen is zwak bij je kind.", "Je kind scoort laag.",
            "Je kind presteert zwak.", "Lui is je kind ook.", "Je kind is een zorgleerling.", "Je kind is een zorgkind.",
        ))
        self.assertAllowed((
            "Het licht is zwak, zet een lamp bij.", "Het verhaal gaat over een zwakke reus.",
            "De zorgleerkracht en de zorgcoördinator kijken mee.", "Hij slaapt slecht en leest daardoor minder.",
            "Je kind kan nog niet alle woorden lezen.", "Maak je je zorgen? Kinderen mogen dat weten.",
        ))

    def test_other_word_orders_of_a_comparison(self):
        self.assertForbidden("yardstick word", (
            "De klas leest vlotter dan je kind.", "Andere kinderen lezen vlotter dan je kind.",
            "De rest van de klas rekent sneller.", "Zijn klasgenoten lezen al vlot.", "Alle klasgenoten kunnen dit al.",
            "Je kind leest trager dan anderen.", "Je kind leest trager dan de rest.", "Je kind leest trager dan zijn vrienden.",
            "Je kind leest trager dan een andere leerling.", "Je kind leest trager dan zijn grote broer.",
            "Je kind leest trager dan je andere kind.",
            "Ten opzichte van de klas gaat het traag.", "In tegenstelling tot de andere kinderen telt je kind nog.",
            "Je kind leest anders dan de andere kinderen.", "Je kind is de laatste van de klas.", "Je kind volgt de klas niet.",
            "Je kind kan niet mee in de klas.", "Je kind leest zoals een kind van zes.",
        ))
        self.assertAllowed((
            "Alle kinderen in de klas lezen elke dag.", "Je kind doet niet mee in de klas als het moet voorlezen.",
            "Je hoeft je kind niet met andere kinderen te vergelijken.", "Lees samen met een grote broer of zus.",
            "Dit duurt al langer dan een jaar.", "De meester ziet andere dingen dan jij.", "De school ziet meer dan de app.",
        ))

    def test_other_word_orders_of_a_norm(self):
        self.assertForbidden("yardstick word", (
            "Je kind leest onder zijn leeftijd.", "Voor zijn leeftijd leest je kind traag.", "Dat is traag voor haar leeftijd.",
            "Op deze leeftijd kunnen kinderen dit al.", "Je kind leest op het niveau van een eersteklasser.",
            "Je kind leest benedengemiddeld.", "Dat is ondermaats.", "Dit is niet normaal.", "Dit is abnormaal traag.",
            "Je kind zou dit moeten kunnen.",
        ))
        self.assertAllowed((
            "Je zou altijd hulp moeten kunnen vragen.", "Kies samen een boek voor zijn leeftijd.",
            "Op deze leeftijd zijn kinderen snel moe na school.",
        ))

    def test_professionals_and_plain_descriptions(self):
        self.assertAllowed((
            "Lezen gaat moeilijk.", "Lezen gaat al lang moeilijk voor je kind.", "Rekenen kost je kind veel moeite.",
            "Praat met de klasleraar, de zorgleerkracht of de zorgcoördinator.", "Een orthopedagoog kan meekijken.",
            "Het CLB kan je doorverwijzen naar een logopedist of een revalidatiecentrum.",
            "Schrijf op welke woorden moeilijk blijven en sinds wanneer.",
            "Je hoeft niet te wachten op een onderzoek of een diagnose.",
        ))

    def test_the_shared_words_stay_forbidden(self):
        self.assertForbidden("yardstick word", ("Je kind loopt achter.", "Je kind is te laat met lezen."))
        self.assertForbidden("diagnosis as a fact", ("Je kind heeft ADHD.",))


class SignalFieldTests(RuleCheckCase):
    def test_every_signal_field_is_required(self):
        for field in check_rules.SIGNAL_FIELDS:
            with self.subTest(field=field):
                self.assertErrorMentions(self.signal_errors(**{field: None}), f"missing field '{field}'")

    def test_an_empty_signal_field_fails(self):
        for field in ("persistence", "false-positives", "in-care"):
            with self.subTest(field=field):
                self.assertErrorMentions(self.signal_errors(**{field: ""}), f"empty field '{field}'")

    def test_an_advice_field_missing_or_empty_fails(self):
        for value in (None, ""):
            with self.subTest(value=value):
                self.build([advice(check=value)])
                self.assertErrorMentions(self.errors(), "missing field 'check'")


class WarningIndexTests(RuleCheckCase):
    LINE = "RMA-01: Some title (6-8) — rules/reading-fluency.md"

    def test_matching_index_passes(self):
        self.build([advice(warning="yes")], index=[self.LINE])
        self.assertEqual(self.errors(), [])

    def test_empty_index_without_warning_rules_passes(self):
        self.build(index=[])
        self.assertEqual(self.errors(), [])

    def test_warning_rule_missing_from_the_index_fails(self):
        self.build([advice(warning="yes")], index=[])
        self.assertErrorMentions(self.errors(), "SKILL.md:RMA-01: warning rule missing from the warning index")

    def test_index_line_without_a_warning_rule_fails(self):
        self.build(index=[self.LINE])
        self.assertErrorMentions(self.errors(), "SKILL.md:RMA-01: not a warning rule")


class OtherValidatorTests(RuleCheckCase):
    SETTINGS = ("ADVICE_PREFIX", "SIGNAL_PREFIX", "OTHER_SKILLS", "BANNED_PARENT_PATTERNS",
                "DIAGNOSIS_TERMS", "BANNED_RE", "DIAGNOSIS_RE")
    PREFIXES = {"speech-therapist": ("SPT", "SPS"), "occupational-therapist": ("OTA", "OTS")}

    def settings(self, module):
        return {name: repr(getattr(module, name)) for name in self.SETTINGS}

    def test_loading_this_validator_leaves_the_others_unchanged(self):
        for skill, prefixes in self.PREFIXES.items():
            with self.subTest(skill=skill):
                other = load_validator(skill)
                before = self.settings(other)
                load_validator("remedial-educator")
                self.assertEqual(self.settings(other), before)
                self.assertEqual(self.settings(load_validator(skill)), before)
                self.assertEqual((other.ADVICE_PREFIX, other.SIGNAL_PREFIX), prefixes)

    def test_the_other_validators_still_refuse_this_skills_ids(self):
        for skill, prefixes in self.PREFIXES.items():
            with self.subTest(skill=skill):
                self.build(signals=[signal()])
                errors, _ = load_validator(skill).validate(self.root, {})
                for prefix in prefixes:
                    self.assertErrorMentions(errors, f"ID prefix must be {prefix}")

    def test_this_skills_words_stay_out_of_the_others(self):
        message = "Je kind is een zittenblijver."
        self.assertErrorMentions(self.signal_errors(**{"parent-message": message}), "yardstick word")
        for skill in self.PREFIXES:
            with self.subTest(skill=skill):
                self.assertIsNone(load_validator(skill).BANNED_RE.search(message))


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
        self.assertIn("ERROR: rules/reading-fluency.md:SPT-01: ID prefix must be RMA", result.stdout)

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
        self.assertIn("| 6-8 | 1 | 0 |", result.stdout)
        self.assertIn("| 8-10 | 0 | 1 |", result.stdout)


if __name__ == "__main__":
    unittest.main()
