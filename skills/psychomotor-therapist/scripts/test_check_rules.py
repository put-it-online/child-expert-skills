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
    "statement": "Does the jumping item name one thing the adult can see?",
    "ages": "4-6",
    "kind": "how-to",
    "warning": "no",
    "origin": "evidence",
    "grade": "moderate",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Read the adult prompt of the jumping item.",
    "sources": "S001",
}
SIGNAL_FIELDS = {
    "statement": "Do several big movements stay hard for the child in the notes of an adult?",
    "ages": "4-6",
    "school-year": "K2, K3",
    "data": "not measured yet: the adult's dated note, about once a month",
    "persistence": "the same note over at least a year",
    "false-positives": "half of the children caught up within a year",
    "parent-message": "Je merkt al lang dat springen en klimmen moeilijk gaan. Bespreek het eens rustig.",
    "referral": "de huisarts, de kinderarts of het CLB, die je kunnen doorverwijzen naar een kinesitherapeut",
    "in-care": "Neem dit mee naar de volgende sessie bij de kinesitherapeut.",
    "home-watch": "Let erop welke bewegingen je kind graag doet als er tijd genoeg is.",
    "origin": "evidence",
    "grade": "moderate",
    "sources": "S001",
}


def block(rule_id, defaults, overrides):
    fields = {**defaults, **overrides}
    lines = [f"### {rule_id}: Some title"]
    lines += [f"- {key}: {value}".rstrip() for key, value in fields.items() if value is not None]
    return "\n".join(lines) + "\n\nRationale.\n"


def advice(rule_id="PMA-01", **overrides):
    return block(rule_id, ADVICE_FIELDS, overrides)


def signal(rule_id="PMS-01", **overrides):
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
        self.root = Path(self._tmp.name) / "psychomotor-therapist"
        (self.root / "rules").mkdir(parents=True)
        (self.root / "signals").mkdir()
        (self.root / "urgent-notes.md").write_text("# Urgent notes\n", encoding="utf-8")

    def write_rule_file(self, path, blocks):
        titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
        contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
        path.write_text(f"# {path.stem}\n\n" + contents + "\n".join(blocks), encoding="utf-8")

    def build(self, rules=None, signals=None, index=None):
        """rules and signals: [block, ...]; index: the lines of the warning index, or None for no SKILL.md."""
        self.write_rule_file(self.root / "rules" / "locomotion.md", [advice()] if rules is None else rules)
        self.write_rule_file(self.root / "signals" / "movement.md", signals or [])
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
        for rule_id in ("SPT-01", "OTA-01", "RMA-01", "PMS-01", "WIM-01"):
            with self.subTest(rule_id=rule_id):
                self.build([advice(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be PMA")

    def test_foreign_signal_prefix_is_refused(self):
        for rule_id in ("SPS-01", "OTS-01", "RMS-01", "PMA-02"):
            with self.subTest(rule_id=rule_id):
                self.build(signals=[signal(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be PMS")

    def test_unqualified_own_id_must_exist(self):
        self.build([advice() + "See PMA-01 and PMS-09.\n"])
        errors = self.errors()
        self.assertErrorMentions(errors, "unknown ID PMS-09")
        self.assertEqual(len(errors), 1, errors)

    def test_a_rule_of_every_other_skill_is_cited_with_its_skill_name(self):
        cited = {
            "how-children-learn": "SUP-03", "how-pupils-learn": "OTH-16", "ready-for-first-grade": "ELT-10",
            "ready-for-secondary-school": "PHY-03", "speech-therapist": "SPT-116",
            "occupational-therapist": "OTS-02", "remedial-educator": "RMA-51",
            "developmental-psychologist": "DPA-14", "giftedness-specialist": "GFA-20",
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

    def test_signals_of_the_specialist_skills_are_read(self):
        for skill in ("speech-therapist", "occupational-therapist", "remedial-educator"):
            self.assertEqual(check_rules.OTHER_SKILLS[skill], ("rules", "signals"))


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
            "Je kind heeft DCD.", "je kind heeft dcd.", "Omdat je kind DCD heeft, duurt springen leren langer.",
            "DCD is wat je kind heeft.", "Dit kan DCD zijn.", "Dit zou DCD kunnen zijn.", "Dit wijst op DCD.",
            "Dit past bij DCD.", "Dit zijn tekenen van DCD.", "Dit zijn kenmerken van DCD.", "Wij vermoeden DCD.",
            "Je kind valt vaak door DCD.", "Er is een groter risico op DCD.", "Je kind krijgt de diagnose DCD.",
            "Je kind heeft misschien wel een lichte vorm van DCD.", "Je kind is een DCD'er.",
            "Je kind met DCD oefent best kort.", "De DCD van je kind valt op.", "Door zijn DCD valt je kind vaak.",
            "Je kinderen hebben allebei DCD.", "Een DCD-kind heeft meer tijd nodig.",
            "Je kind blijkt DCD te hebben.", "Je kind lijkt wel DCD te hebben.", "Het gaat om DCD.",
            "DCD verklaart waarom je kind vaak valt.",
        ))
        self.assertAllowed((
            "Het CLB kan je meer vertellen over DCD.", "Je kind heeft een kinesitherapeut die rond DCD werkt.",
            "Je kind heeft op school een les over DCD gehad.", "Je hebt geen diagnose DCD nodig om hulp te vragen.",
            "Heeft een ouder of broer DCD? Vertel dat ook.", "Als iemand in de familie DCD heeft, vertel dat dan ook.",
        ))

    def test_dyspraxia_and_other_disorders(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft dyspraxie.", "JE KIND HEEFT DYSPRAXIE.", "Je kind is dyspractisch.",
            "Je kind lijkt dyspraktisch.", "Dyspractische kinderen vallen vaker.", "Dit wijst op ontwikkelingsdyspraxie.",
            "Je kind heeft een coördinatieontwikkelingsstoornis.", "Je kind heeft een coordinatieontwikkelingsstoornis.",
            "Je kind heeft een motorische stoornis.", "Je kind heeft bewegingsstoornissen.",
            "Je kind heeft een coördinatieprobleem.", "Je kind heeft motorische problemen.",
            "Je kind is hypermobiel.", "Dat komt door hypermobiliteit.", "Je kind heeft een motorische beperking.",
            "Je kind heeft een motorisch probleem.", "Je kind heeft evenwichtsproblemen.",
            "Je kind heeft hypermobiele gewrichten.", "Je kind heeft hypotonie.",
        ))
        self.assertAllowed((
            "Heeft je kind praktische hulp nodig? Doe het dan rustig voor.", "Een storing in de app heeft niets te betekenen.",
            "Een kinesitherapeut is iemand die bewegingsstoornissen behandelt.",
        ))

    def test_motor_delay(self):
        self.assertForbidden("yardstick word", (
            "Je kind heeft een motorische achterstand.", "MOTORISCHE ACHTERSTAND is geen ramp.",
            "Motorische achterstanden komen vaker voor.", "Er is een motoriekachterstand.",
            "Je kind heeft een bewegingsachterstand.", "Een achterstand met springen heeft je kind al lang.",
            "Je kind loopt motorisch achter.", "Je kind raakt met bewegen achterop.", "Als de motoriek achterblijft, helpt oefenen.",
            "Je kind heeft een vertraagde motoriek.", "De motorische ontwikkeling is wat vertraagd.",
            "Je kind heeft een motorische vertraging.", "Je kind is motorisch zwak.", "Je kind is motorisch minder sterk.",
            "De motorische ontwikkeling van je kind verloopt traag.", "Je kind ontwikkelt zich trager.",
            "Je kind is laat met fietsen.", "Je kind was vrij laat met lopen.",
        ))
        self.assertAllowed((
            "Loop samen achter de bal aan.", "Zet de kussens achter elkaar.", "De kinderen lopen achter elkaar.",
            "Stap samen achteruit.", "Motorische spelletjes mogen altijd.", "De bus heeft vertraging.",
            "De hond loopt achter je kind.", "Je kind loopt achter jou aan.", "Jij staat achter je kind op de trap.",
            "Je kind zit achter jou op de fiets.", "Je kind zit achterop de fiets.", "Je kind zit achter op je fiets.",
        ))

    def test_clumsy(self):
        self.assertForbidden("yardstick word", (
            "Je kind is onhandig.", "JE KIND IS ONHANDIG.", "Soms is je kind onhandig.", "Onhandig is je kind zeker.",
            "Omdat je kind onhandig is, valt het vaak.", "Onhandige kinderen vallen vaker.", "Een onhandig kind valt vaker.",
            "Je kinderen zijn wat onhandig.", "De onhandigheid van je kind valt op.", "Door zijn onhandigheid valt er veel.",
            "Je kind is met een bal onhandig.", "Je kind is traag en onhandig.", "Je kind gooit de bal onhandig.",
            "Je kind is houterig.", "Je kind loopt houterig.", "Je kind beweegt nogal HOUTERIG.", "Houterig is je kind ook.",
            "Bewegen gaat houterig.", "De bewegingen van je kind zijn houterig.", "Je kind heeft een houterige manier van lopen.",
            "Je kind maakt houterige bewegingen.", "De houterigheid van je kind valt op.",
            "Je kind is stuntelig.", "Je kind springt stuntelig.", "Een stuntelige kleuter oefent best kort.", "Je kind stuntelt.",
            "Je kind is lomp.", "Je kleuter lijkt lomp.", "Je kind is lomper dan vroeger.", "Lompe kinderen botsen vaker.",
            "Je kind is een lomperik.", "Je kind is klungelig.", "Je kinderen zijn klunzen.", "Je kind is een echte brokkenpiloot.",
            "Je kind is een houten klaas.", "Je kind heeft twee linkervoeten.",
            "Wat is je kind toch onhandig!", "Je kind komt onhandig over.", "Je kind ziet er houterig uit.",
            "Je kind is een onhandigaard.", "Je kind is een stoethaspel.",
        ))
        self.assertAllowed((
            "Een te grote bal is onhandig.", "Voor je kind is een te grote fiets onhandig.", "Je kind vindt een zware bal onhandig.",
            "Iedereen is wel eens onhandig.", "Elk kind is wel eens onhandig.", "Je kind is niet onhandig.",
            "Je kind had een onhandig moment.", "Loop samen over een houten balk.", "Stap op klompen door de gang.",
            "Je kind valt vaak of botst tegen de deur.", "Dit is een onhandige plek om te springen.",
        ))

    def test_sporty_or_not(self):
        self.assertForbidden("yardstick word", (
            "Je kind is sportief.", "Je kind is niet sportief.", "Je kind is NIET SPORTIEF.", "Je kind is niet zo sportief.",
            "Sportief is je kind niet.", "Soms is je kind niet sportief.", "Omdat je kind niet sportief is, oefen je kort.",
            "Je kind is een sportief kind.", "Niet-sportieve kinderen bewegen minder.", "Je kind is onsportief.",
            "Je kinderen zijn weinig sportief.", "Je kind is minder sportief.", "Je kind is geen sportief type.",
            "Je kind is geen sporter.", "Je kind is een echte atleet.", "Je kind is een sporttalent.",
            "Je kind heeft geen talent voor bewegen.", "Je kind heeft weinig aanleg voor sport.",
            "Je kind is van nature niet sportief.", "Je kind is allesbehalve sportief.", "Je kind is geen sportieveling.",
            "Je kinderen zijn echte SPORTIEVELINGEN.", "Je kind is een bewegingstalent.", "Je kind heeft aanleg voor sport.",
            "Je kind heeft geen balgevoel.", "Je kind heeft weinig gevoel voor ritme.",
        ))
        self.assertAllowed((
            "Trek sportieve schoenen aan.", "Zoek samen een sportclub die je kind leuk vindt.", "Kies een sport die je kind graag doet.",
            "Een sportieve namiddag met het gezin mag altijd.", "Dat was sportief van de andere ploeg.",
        ))

    def test_weak_muscles_and_weak_movers(self):
        self.assertForbidden("yardstick word", (
            "Je kind heeft zwakke spieren.", "ZWAKKE SPIEREN heeft je kind zeker.", "De spieren van je kind zijn zwak.",
            "Omdat zijn spieren zwak zijn, valt je kind.", "Je kind heeft een zwakke buikspier.", "Je kind heeft slappe spieren.",
            "Je kind heeft zwakke rompspieren.", "Je kind heeft weinig spierkracht.", "Je kind heeft een lage spierspanning.",
            "Je kind heeft een lage spiertonus.", "Dat is spierzwakte.", "Je kind heeft slappe benen.",
            "Je kind is zwak.", "Je kind is fysiek zwak.", "Daarin is je kind zwak.", "Een zwak kind oefent best kort.",
            "Je kind is niet sterk genoeg.", "Je kind is niet lenig.",
            "Je kind heeft een zwakke motoriek.", "De grove motoriek van je kind is zwak.", "Je kind heeft een slecht evenwicht.",
            "Het evenwicht van je kind is slecht.", "Je kind heeft een slechte coördinatie.", "Je kind heeft een slechte conditie.",
            "Je kind heeft weinig conditie.", "Je kind is slecht in springen.", "In springen is je kind zwak.",
            "Je kind kan slecht springen.", "Je kind springt slecht.", "Springen is een zwak punt van je kind.",
            "Je kind is een slechte loper.", "Je kind is lui.", "Omdat je kind lui is, beweegt het niet.", "Je kind is een bangerik.",
            "Je kind heeft weinig kracht in de benen.", "Je kind heeft geen kracht in zijn armen.", "Je kind is krachteloos.",
            "Je kind is een watje.",
        ))
        self.assertAllowed((
            "Je spieren worden warm van het lopen.", "Gooi met weinig kracht.", "Speel niet buiten bij slecht weer.",
            "Span samen een slap touw.", "De lamp in de gang is zwak.", "Zijn benen zijn moe na het lopen.",
            "Je kind is niet snel moe.", "Je kind slaapt slecht en beweegt daardoor minder.",
            "Je kind is niet lui: springen kost gewoon veel moeite.", "Stop als je kind bang is.",
            "Blaas samen een watje over de tafel.", "Je kind heeft minder kracht in één arm: bel de huisarts.",
        ))

    def test_body_weight(self):
        self.assertForbidden("yardstick word", (
            "Je kind is te dik.", "JE KIND IS TE DIK.", "Je kind is wat dik.", "Omdat je kind te dik is, wordt het snel moe.",
            "Te dik is je kind niet.", "Misschien is je kind te dik.", "Dikke kinderen bewegen minder.", "Je kind is een dik kind.",
            "Je kind is dikker geworden.", "Je kinderen zijn te zwaar.", "Je kind weegt te veel.", "Je kind is te mager.",
            "Je kind is mollig.", "Je kind heeft overgewicht.", "Overgewicht maakt springen lastig.", "Door zijn OVERGEWICHT valt je kind.",
            "Je kind heeft ondergewicht.", "Je kind heeft obesitas.", "Je kind is obees.", "Je kind is zwaarlijvig.",
            "Zwaarlijvige kinderen worden sneller moe.", "Het BMI van je kind is hoog.", "Je kind heeft een te hoog gewicht.",
            "Je kind moet wat vermageren.", "Springen is lastig omdat je kind te veel weegt.",
            "Je kleuter is wat aan de dikke kant.", "Je kind heeft een paar kilo te veel.", "Je kind is te licht.",
            "Je kind is fors.", "Je kind is graatmager.", "Door zijn gewicht is springen lastig.",
        ))
        self.assertAllowed((
            "Leg een dikke mat op de grond.", "De mat is te dik om op te rollen.", "Trek een dikke trui aan.",
            "Voor je kind is die bal te zwaar.", "Neem een lichtere bal als hij te zwaar is.",
            "Breng het gewicht op beide benen.", "Til niets zwaars op.", "Verliest je kind gewicht? Bel de huisarts.",
            "Je kind is te licht gekleed voor de sneeuw.", "Neem een zwaardere bal als hij te licht is.",
        ))

    def test_comparison_with_the_class_or_a_sibling(self):
        self.assertForbidden("yardstick word", (
            "Je kind springt minder ver dan de klas.", "MINDER VER DAN DE KLAS springt je kind.", "Je kind loopt trager dan zijn klasgenoten.",
            "Je kind valt vaker dan andere kinderen.", "Je kind klimt slechter dan zijn zus.", "Je kind springt minder hoog dan zijn broertje.",
            "Je kind loopt trager dan je andere kind.", "Je kind loopt trager dan de rest.", "De klas springt verder.",
            "Andere kinderen springen hoger dan je kind.", "Zijn klasgenootjes hinkelen al vlot.", "Zijn broer kon dit al vroeger.",
            "Vergeleken met de klas loopt je kind traag.", "In vergelijking met zijn broer valt je kind vaak.",
            "Je kind springt niet zo ver als de andere kinderen.", "Je kind loopt even snel als zijn zus.",
            "Je kind kan niet mee met de rest van de klas.", "Je kind is de traagste van de klas.",
            "De meeste kinderen kunnen dit al.", "De meeste kleuters kunnen dit.",
            "Iedereen in de klas kan dit al.", "In de klas kan iedereen dit al.", "Leeftijdsgenootjes springen al ver.",
            "Je kind is de zwakste turner.", "Je kind is de snelste van de klas.",
            "Zijn zus sprong op die leeftijd al veel verder.",
        ))
        self.assertAllowed((
            "Je kind speelt graag met andere kinderen.", "Speel samen met een broer of zus.", "Alle kinderen mogen meespelen.",
            "Springen gaat vlotter dan vorige maand.", "Gooi de bal niet verder dan je kind kan lopen.",
            "Speel even mee als andere kinderen willen stoppen.", "Vergelijk je kind niet met zijn broer of zus.",
            "Vraag de juf hoe het in de turnles gaat.", "De meeste kinderen hebben al eens een moeilijke week.",
            "Iedereen kan meedoen.", "Wie is de snelste van de twee ballen?",
        ))

    def test_comparison_with_a_norm(self):
        self.assertForbidden("yardstick word", (
            "Je kind springt onder het gemiddelde.", "ONDER DE NORM springt je kind.", "Je kind loopt trager dan gemiddeld.",
            "Je kind zit onder percentiel 15.", "Je kind beweegt niet op niveau.", "Dit is niet normaal.",
            "Voor zijn leeftijd springt je kind weinig.", "Dat is traag voor haar leeftijd.", "Op deze leeftijd kunnen kinderen al hinkelen.",
            "Je kind zou al moeten kunnen hinkelen.", "Je kind hoort dit al te kunnen.", "Een kind van vijf hoort te kunnen hinkelen.",
            "Vanaf vier jaar kan een kind hinkelen.", "Je kind beweegt te weinig.", "Je kind is te laat met lopen.",
            "Je kind springt als een kleuter van drie.", "Een kleuter van vier moet kunnen hinkelen.",
            "Een kind van vier jaar kan al hinkelen.",
            "Kinderen van vijf kunnen al hinkelen.", "De meeste vijfjarigen kunnen dit al.", "Je kind had dit al moeten kunnen.",
            "Je kind haalt het gemiddelde niet.", "Je kind zit onder P15.", "Je kind beweegt anders dan normaal.",
            "Dat is ongewoon voor een kind van vijf.", "Je kind is jong voor zijn leeftijd.",
            "Je kind beweegt als een jonger kind.",
        ))
        self.assertAllowed((
            "Een kind van twee kan nog niet op de trampoline.", "Kies een spel op het niveau van je kind.", "Je kind moet dit niet kunnen.", "Je zou altijd hulp moeten kunnen vragen.",
            "Hou de bal boven het hoofd.", "Op deze leeftijd zijn kinderen snel moe na school.",
            "Kinderen van alle leeftijden kunnen meedoen.", "Je kind beweegt vandaag anders dan gisteren.",
        ))

    def test_professionals_and_plain_descriptions(self):
        self.assertAllowed((
            "Springen gaat moeilijk.", "Springen gaat al lang moeilijk voor je kind.", "Trappen lopen kost je kind veel moeite.",
            "Je kind valt vaak en wordt snel moe.", "Je kind mankt of heeft pijn: bel de huisarts.",
            "De huisarts, de kinderarts of het CLB kan je doorverwijzen naar een kinesitherapeut.",
            "Een kinesitherapeut kan meekijken hoe je kind beweegt.", "Een revalidatiecentrum is ook mogelijk.",
            "Schrijf op welke bewegingen moeilijk blijven en sinds wanneer.", "Je kind klimt nog niet graag.",
        ))

    def test_the_shared_words_stay_forbidden(self):
        self.assertForbidden("yardstick word", ("Je kind loopt achter.", "Dat is onder de norm."))
        self.assertForbidden("diagnosis as a fact", ("Je kind heeft ADHD.",))


class SignalFieldTests(RuleCheckCase):
    def test_every_signal_field_is_required(self):
        for field in check_rules.SIGNAL_FIELDS:
            with self.subTest(field=field):
                self.assertErrorMentions(self.signal_errors(**{field: None}), f"missing field '{field}'")

    def test_an_empty_signal_field_fails(self):
        for field in ("persistence", "false-positives", "parent-message", "referral", "in-care"):
            with self.subTest(field=field):
                self.assertErrorMentions(self.signal_errors(**{field: ""}), f"empty field '{field}'")

    def test_an_advice_field_missing_or_empty_fails(self):
        for value in (None, ""):
            with self.subTest(value=value):
                self.build([advice(check=value)])
                self.assertErrorMentions(self.errors(), "missing field 'check'")


class WarningIndexTests(RuleCheckCase):
    LINE = "PMA-01: Some title (4-6) — rules/locomotion.md"

    def test_matching_index_passes(self):
        self.build([advice(warning="yes")], index=[self.LINE])
        self.assertEqual(self.errors(), [])

    def test_empty_index_without_warning_rules_passes(self):
        self.build(index=[])
        self.assertEqual(self.errors(), [])

    def test_warning_rule_missing_from_the_index_fails(self):
        self.build([advice(warning="yes")], index=[])
        self.assertErrorMentions(self.errors(), "SKILL.md:PMA-01: warning rule missing from the warning index")

    def test_index_line_without_a_warning_rule_fails(self):
        self.build(index=[self.LINE])
        self.assertErrorMentions(self.errors(), "SKILL.md:PMA-01: not a warning rule")


class OtherValidatorTests(RuleCheckCase):
    SETTINGS = ("ADVICE_PREFIX", "SIGNAL_PREFIX", "OTHER_SKILLS", "BANNED_PARENT_PATTERNS",
                "DIAGNOSIS_TERMS", "BANNED_RE", "DIAGNOSIS_RE")
    PREFIXES = {
        "speech-therapist": ("SPT", "SPS"),
        "occupational-therapist": ("OTA", "OTS"),
        "remedial-educator": ("RMA", "RMS"),
    }

    def settings(self, module):
        return {name: repr(getattr(module, name)) for name in self.SETTINGS}

    def test_loading_this_validator_leaves_the_others_unchanged(self):
        for skill, prefixes in self.PREFIXES.items():
            with self.subTest(skill=skill):
                other = load_validator(skill)
                before = self.settings(other)
                load_validator("psychomotor-therapist")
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
        message = "Je kind is niet sportief."
        self.assertErrorMentions(self.signal_errors(**{"parent-message": message}), "yardstick word")
        for skill in self.PREFIXES:
            with self.subTest(skill=skill):
                self.assertIsNone(load_validator(skill).BANNED_RE.search(message))

    def test_the_shared_patterns_this_skill_replaces_still_exist(self):
        shared = load_validator("speech-therapist").BANNED_PARENT_PATTERNS
        for pattern in check_rules.PLACE_WORDS:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, shared)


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
        self.assertIn("ERROR: rules/locomotion.md:SPT-01: ID prefix must be PMA", result.stdout)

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
