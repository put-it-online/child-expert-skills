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
    "statement": "Does the feelings item start with happy, angry and sad?",
    "ages": "4-6",
    "kind": "how-to",
    "warning": "no",
    "origin": "evidence",
    "grade": "moderate",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Read the feeling words of the item.",
    "sources": "S001",
}
SIGNAL_FIELDS = {
    "statement": "Does falling asleep stay hard for the child in the notes of an adult?",
    "ages": "4-6",
    "school-year": "K2, K3",
    "data": "not measured yet: the adult's dated note, about once a month",
    "persistence": "the same note over at least a year",
    "false-positives": "most of the children slept well again two years later",
    "parent-message": "Je merkt al lang dat slapen moeilijk gaat. Bespreek het eens rustig.",
    "referral": "de huisarts of het CLB, die je kunnen doorverwijzen naar een eerstelijnspsycholoog",
    "in-care": "Neem dit mee naar het volgende gesprek met de psycholoog.",
    "home-watch": "Let erop op welke avonden inslapen vlot gaat.",
    "origin": "evidence",
    "grade": "moderate",
    "sources": "S001",
}


def block(rule_id, defaults, overrides):
    fields = {**defaults, **overrides}
    lines = [f"### {rule_id}: Some title"]
    lines += [f"- {key}: {value}".rstrip() for key, value in fields.items() if value is not None]
    return "\n".join(lines) + "\n\nRationale.\n"


def advice(rule_id="DPA-01", **overrides):
    return block(rule_id, ADVICE_FIELDS, overrides)


def signal(rule_id="DPS-01", **overrides):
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
        self.root = Path(self._tmp.name) / "developmental-psychologist"
        (self.root / "rules").mkdir(parents=True)
        (self.root / "signals").mkdir()
        (self.root / "urgent-notes.md").write_text("# Urgent notes\n", encoding="utf-8")

    def write_rule_file(self, path, blocks):
        titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
        contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
        path.write_text(f"# {path.stem}\n\n" + contents + "\n".join(blocks), encoding="utf-8")

    def build(self, rules=None, signals=None, index=None):
        """rules and signals: [block, ...]; index: the lines of the warning index, or None for no SKILL.md."""
        self.write_rule_file(self.root / "rules" / "emotions.md", [advice()] if rules is None else rules)
        self.write_rule_file(self.root / "signals" / "sleep.md", signals or [])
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
        for rule_id in ("SPT-01", "OTA-01", "RMA-01", "PMA-01", "DPS-01", "WIM-01"):
            with self.subTest(rule_id=rule_id):
                self.build([advice(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be DPA")

    def test_foreign_signal_prefix_is_refused(self):
        for rule_id in ("SPS-01", "OTS-01", "RMS-01", "PMS-01", "DPA-02"):
            with self.subTest(rule_id=rule_id):
                self.build(signals=[signal(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be DPS")

    def test_unqualified_own_id_must_exist(self):
        self.build([advice() + "See DPA-01 and DPS-09.\n"])
        errors = self.errors()
        self.assertErrorMentions(errors, "unknown ID DPS-09")
        self.assertEqual(len(errors), 1, errors)

    def test_a_rule_of_every_other_skill_is_cited_with_its_skill_name(self):
        cited = {
            "how-children-learn": "SUP-03", "how-pupils-learn": "OTH-20", "ready-for-first-grade": "SEW-02",
            "ready-for-secondary-school": "SEW-14", "speech-therapist": "SPT-116",
            "occupational-therapist": "OTS-05", "remedial-educator": "RMA-216",
            "psychomotor-therapist": "PMS-01", "giftedness-specialist": "GFA-20",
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
        for skill in ("speech-therapist", "occupational-therapist", "remedial-educator", "psychomotor-therapist"):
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

    def test_disorders_as_a_fact(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft ADHD.", "je kind heeft adhd.", "Omdat je kind ADHD heeft, duurt een taak langer.",
            "ADHD is wat je kind heeft.", "Dit kan ADHD zijn.", "Dit wijst op ADHD.", "Dit past bij ADHD.",
            "Dit zijn tekenen van ADHD.", "Wij vermoeden ADHD.", "Er is een groter risico op ADHD.",
            "Je kind is een ADHD'er.", "Een ADHD-kind heeft meer tijd nodig.", "Je kind met ADHD oefent best kort.",
            "Je kinderen hebben allebei ADHD.", "De ADHD van je kind valt op.", "Je kind heeft ADD.",
            "Je kind heeft ODD.", "Dit kan ODD zijn.", "Je kind heeft een vorm van autisme.", "Dit lijkt op autisme.",
            "Je kind heeft een autismespectrumstoornis.", "Je kind heeft een angststoornis.",
            "ANGSTSTOORNIS is wat je kind heeft.", "Je kind heeft angststoornissen.", "Dit wijst op een gedragsstoornis.",
            "Je kind heeft misschien een hechtingsstoornis.", "Je kind blijkt een slaapstoornis te hebben.",
            "Je kind heeft een depressie.", "Dit kan een depressie zijn.", "Je kind heeft een trauma.",
            "Door een trauma slaapt je kind slecht.", "Dit wijst op trauma's.", "Je kind heeft PTSS.",
            "Je kind heeft faalangst.", "Door zijn faalangst stopt je kind.", "Je kind heeft een fobie.",
            "Je kind heeft een hondenfobie.", "Je kind heeft een gameverslaving.", "Dit lijkt op een schermverslaving.",
            "Je kind heeft gedragsproblemen.", "Je kind heeft een gedragsprobleem.", "Je kind heeft een aandachtsprobleem.",
            "Je kind heeft een burn-out.", "Dit kan duiden op ADHD.",
            "Je kind vertoont ADHD-gedrag.", "Je kind had vroeger faalangst.", "Je kind heeft verlatingsangst.", "Door haar scheidingsangst huilt je kind.",
            "Je kind heeft anorexia.",
        ))

    def test_disorders_as_a_word_for_the_child(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind is autistisch.", "Je kind is een autist.", "Autistische kinderen spelen anders.",
            "Je kind is depressief.", "JE KIND IS DEPRESSIEF.", "Misschien is je kind depressief.",
            "Omdat je kind depressief is, speelt het minder.", "Depressief is je kind zeker.", "Een depressieve kleuter lacht weinig.",
            "Je kind is faalangstig.", "Je kinderen zijn wat faalangstig.", "Faalangstige leerlingen stoppen sneller.",
            "Je kind is getraumatiseerd.", "Een getraumatiseerd kind schrikt vaak.", "Je kind is hoogsensitief.",
            "Hooggevoelige kinderen slapen licht.", "Je kind is gameverslaafd.", "Je kind is verslaafd aan games.",
            "Omdat je kind schermverslaafd is, wordt het boos.", "Je kind is op school faalangstig.",
            "Je kind is suïcidaal.", "Je kind is hyperactief.", "Hyperactieve kleuters bewegen veel.",
            "Soms is je kind hyperactief.", "Omdat hij hyperactief is, slaapt hij weinig.",
            "Je kind vertoont hyperactief gedrag.", "De hyperactiviteit van je kind valt op.",
            "Je kind blijkt autistisch te zijn.", "Je kind is hoogsensitiever dan je denkt.", "Je kind heeft selectief mutisme.",
            "Je kind vertoont autistische trekken.", "Je kind is hypergevoelig.", "Je kind is hyper.", "Je kind is bipolair.",
            "Je kind is psychisch ziek.", "Soms kan je kind hyperactief zijn.",
        ))

    def test_disorder_words_that_may_stand(self):
        self.assertAllowed((
            "Het CLB kan je meer vertellen over ADHD.", "Je kind heeft een psycholoog die rond trauma werkt.",
            "Je hebt geen diagnose ADHD nodig om hulp te vragen.", "Als iemand in de familie ADHD heeft, vertel dat dan ook.",
            "Een traumatherapeut kan mee kijken.", "Een psycholoog is iemand die angststoornissen behandelt.",
            "Is een ouder depressief? Vertel dat dan ook.", "Je kind maakte iets ingrijpends mee.",
            "Dat was een deprimerende film.", "Een storing in de app heeft niets te betekenen.",
            "Voeg een extra lampje toe.", "Een kinderpsychiater kan ook helpen bij een depressie.",
        ))

    def test_labels_for_behaviour(self):
        self.assertForbidden("yardstick word", (
            "Je kind is agressief.", "JE KIND IS AGRESSIEF.", "Soms is je kind agressief.", "Agressief is je kind zeker.",
            "Omdat je kind agressief is, speelt het alleen.", "Agressieve kinderen botsen vaak.", "Een agressief kind botst vaak.",
            "Je kind reageert agressief.", "Je kind toont agressief gedrag.", "Je kind is boos en agressief.",
            "De agressiviteit van je kind valt op.", "De agressie van je kind valt op.", "Je kind is agressiever dan vroeger.",
            "Je kind is thuis vaak agressief.", "Je kind heeft agressieproblemen.",
            "Je kind is verwend.", "Verwende kinderen worden snel boos.", "Je kind is een verwend nest.", "Wat is je kind toch verwend!",
            "Je kind is manipulatief.", "Je kind manipuleert je.", "Manipulatieve kinderen huilen vaak.",
            "Je kind is stout.", "Je kind doet stout.", "Stoute kleuters slapen slecht.", "Je kind is een stouterik.",
            "Je kinderen zijn stouteriken.", "Je kind is stouter dan vroeger.", "Omdat je kind stout was, huilde het.",
            "Je kind is lui.", "Luie kinderen oefenen niet.", "Je kind is een luiaard.", "Omdat je kind lui is, stopt het.",
            "Je kind is ongehoorzaam.", "Je kind is onhandelbaar.", "Je kind is brutaal.", "Je kind is asociaal.",
            "Je kind is een angsthaas.", "Je kinderen zijn bangeriken.", "Je kind is een huilebalk.", "Je kind stelt zich aan.",
            "Je kind is een aandachtszoeker.", "Je kind is een driftkop.", "Je kind is een probleemkind.",
            "Zorgenkinderen vragen tijd.", "Je kind vertoont probleemgedrag.", "Je kind is een pestkop.",
            "Je kind is overgevoelig.", "Je kind is emotioneel zwak.", "Je kind is niet normaal.",
            "Je kind is manipulatiever dan vroeger.", "Je kind heeft een agressieve bui.", "Je kind is koppig.",
            "Een ondeugend kind luistert niet.", "Je kind is egoïstisch.", "Gemene kinderen pesten.", "Je kind blijkt agressief te zijn.",
            "Je kind is emotioneel onvolwassen.", "Je kind is ongeconcentreerd.", "Je kind is een angstig kind.",
            "Je kind kan agressief zijn.", "Soms kan je kind heel agressief worden.", "Je kind kan agressief uit de hoek komen.",
            "Je kind was gisteren agressief.", "Je kind werd agressief.",
            "Je kind is thuis rustig maar op school agressief.", "Je kind is de laatste tijd agressief.", "Je kind is regelmatig stout.",
            "Je kind is een lastpak.", "Je kinderen zijn lastposten.", "Je kind is een zeurpot.", "Je kind is een treuzelaar.",
            "Je kind is een wildebras.", "Je kind is een watje.", "Je kind is een aandachttrekker.", "Je kind heeft een kort lontje.",
            "Je kind is hysterisch.", "Je kind is kleinzerig.", "Je kind is dom.",
            "Je kind zoekt negatieve aandacht.", "Je kind doet het om aandacht te krijgen.", "Je kind huilt voor de aandacht.",
        ))

    def test_a_difficult_or_busy_child(self):
        self.assertForbidden("yardstick word", (
            "Je kind is een moeilijk kind.", "Moeilijke kinderen vragen tijd.", "Een LASTIG KIND vraagt tijd.",
            "Lastige kleuters worden snel boos.", "Je kind is moeilijk.", "Soms is je kind lastig.", "Omdat je kind lastig is, stop je.",
            "Lastig is je kind zeker.", "Je kind doet moeilijk.", "Je kind doet vaak lastig.", "Je kind heeft een moeilijk karakter.",
            "Je kind is een moeilijke slaper.", "Je kind is een slechte slaper.",
            "Je kind is een druk kind.", "Drukke kinderen bewegen veel.", "Je kind is druk.", "Je kind is heel druk in de klas.",
            "Soms is je kind te druk.", "Omdat je kind zo druk is, wordt iedereen moe.", "Je kinderen zijn druk.",
            "Je kind is een drukke kleuter.", "Ze is erg druk.", "Je kind is een druktemaker.",
            "Je kind kan lastig zijn.", "Je kind kan heel druk zijn.", "Je kind kan moeilijk doen.", "Je kind is een druk ventje.",
            "Je kind is snel boos en druk.", "Je kind is vervelend.", "Je kind is raar.", "Je kind is gek.", "Je kind is zwak.",
        ))
        self.assertAllowed((
            "Slapen gaat moeilijk.", "Slapen gaat al lang moeilijk voor je kind.", "Het was druk.", "Het was druk vandaag.",
            "Je kind is vaak boos of bang.", "Je kind had een moeilijke dag.", "Je kind heeft het moeilijk.",
            "Je kind vindt wachten moeilijk.", "Voor je kind is wachten moeilijk.", "Weet je wat voor je kind lastig is?",
            "Na een drukke dag slaapt je kind soms slecht.", "Een drukke klas kan veel vragen.", "Druk op de knop.",
            "Je kind is druk bezig met de blokken.", "Je kind is moeilijk te troosten.", "Je kind is 's avonds moeilijk in slaap te krijgen.",
            "Overgangen zijn lastig, ook als ze moeilijk uit te leggen zijn.", "Een drukke kinderopvang maakt moe.",
            "Zet je kind niet onder druk.", "Is het vaak druk in huis?",
            "Je kind kan moeilijk stoppen met een spel.", "Je kind kan moeilijk wachten.", "Je kind is gek op dieren.",
            "Nare dromen komen voor, ook al zijn ze vervelend.", "Wachten is vervelend voor je kind.",
            "Wachten kan lastig zijn.", "Afscheid nemen kan moeilijk zijn voor je kind.",
        ))

    def test_look_alikes_of_the_behaviour_labels(self):
        self.assertAllowed((
            "Luister rustig naar je kind.", "Is de luier nat?", "Heeft je kind een natte luier?", "Een luie zondag mag altijd.",
            "Trek samen de stoute schoenen aan.", "Je kind is niet stout: wachten is gewoon moeilijk.", "Je kind is niet lui.",
            "Verwen jezelf ook eens.", "Kies geen agressieve games.", "Een film met veel agressie is niets voor het slapengaan.",
            "Je kind is boos, bang of verdrietig.", "Je kind is verlegen bij nieuwe mensen.", "Boos zijn mag.",
            "Een driftbui gaat voorbij.", "Je kind en jij hebben veel gemeen.", "Trek een koppige knoop samen los.",
            "Je kind is vaak angstig als het donker wordt.", "Dat je kind soms slaat, betekent niet dat het stout is.",
            "Blaas samen een watje weg.", "Je kind zoekt troost.", "Geef je kind aandacht als het iets vertelt.",
            "Je kind blijft bij het afscheid achter je staan.", "Je kind loopt achter mama aan.",
            "Dit zegt niets over jou als ouder, en het is geen diagnose.", "Je kind is snel afgeleid.", "Praat met je kind over wat het voelt.",
        ))

    def test_blame_of_the_parent_or_the_upbringing(self):
        self.assertForbidden("yardstick word", (
            "Dit komt door je opvoeding.", "DOOR JOUW OPVOEDING slaapt je kind slecht.", "De opvoeding is de oorzaak.",
            "Het ligt aan de opvoeding.", "Dat is een opvoedingsprobleem.", "Je maakt opvoedingsfouten.", "Je opvoeding is te streng.",
            "Dit is jouw schuld.", "Het is je eigen schuld.", "Het ligt aan jou.", "Dat komt door jou.", "Je bent te streng.",
            "Je bent te toegeeflijk.", "Omdat je te toegeeflijk bent, wordt je kind boos.", "Je bent niet consequent genoeg.",
            "Je geeft te snel toe.", "Je verwent je kind.", "Je hebt je kind verwend.", "Je geeft je kind te weinig aandacht.",
            "Je had dit eerder moeten zien.", "Je moet strenger zijn.", "Door jullie scheiding slaapt je kind slecht.",
            "Je bent te bezorgd.", "Jullie maken te veel ruzie.", "Je kind zit te veel op een scherm.", "Je laat je kind te lang gamen.",
            "De schuld ligt bij jou.", "De schuld ligt bij de ouders.", "Je voedt je kind verkeerd op.", "Je voedt je kind te streng op.",
            "Omdat je je kind te streng opvoedt, is het bang.", "Je hebt je kind altijd te veel verwend.", "Je bent als ouder te streng.",
            "Ouders die te streng zijn, maken hun kind bang.", "Je pakt het verkeerd aan.", "Je doet het verkeerd.",
            "Dat heb je zelf veroorzaakt.", "Je geeft altijd toe.", "Je stelt geen grenzen.", "Je kind mist thuis structuur.",
        ))
        self.assertAllowed((
            "Dit is niet jouw schuld.", "Het is niemands schuld.", "Het ligt niet aan jou.", "Dit komt niet door je opvoeding.",
            "Met een vraag over opvoeding kan je bij het Huis van het Kind terecht.", "De Opvoedingslijn luistert ook.",
            "Een scheiding is voor elk kind iets groots.", "Je bent niet te streng.", "Je bent bezorgd: praat er gerust over.",
            "Ga je mee naar het gesprek?", "Geef je kind even tijd.",
            "De schuld ligt niet bij jou.", "Je doet niets verkeerd.", "Je hebt niets verkeerd gedaan.", "Je doet het goed.",
            "Je bent als ouder soms ook moe.", "Je kind mist zijn papa.", "Je kind mist de warmte van oma.",
            "Na de scheiding slaapt je kind slechter.",
        ))

    def test_comparison_with_the_class_or_a_sibling(self):
        self.assertForbidden("yardstick word", (
            "Je kind is banger dan andere kinderen.", "BANGER DAN ANDERE KINDEREN is je kind.", "Je kind is vaker boos dan de klas.",
            "Je kind huilt meer dan zijn zus.", "Je kind slaapt minder goed dan zijn broertje.", "Je kind is drukker dan zijn klasgenoten.",
            "Andere kinderen slapen langer.", "De klas zit beter stil.", "Zijn broer sliep al door.", "Zijn zus kon dit al.",
            "Vergeleken met de klas is je kind snel boos.", "In vergelijking met zijn zus slaapt je kind weinig.",
            "Je kind slaapt niet zo goed als de andere kinderen.", "Je kind is even bang als zijn broer.",
            "Je kind is de bangste van de klas.", "Je kind is het drukste kind van de klas.", "De meeste kinderen kunnen dit al.", "De meeste kleuters slapen al door.",
            "Leeftijdsgenootjes wachten al vlot.", "Iedereen in de klas kan dit al.", "Je kind huilt vaker dan je andere kind.",
            "Je kind kan niet mee met de rest van de klas.",
            "Zijn broer is minder bang.", "Zijn zusje was niet zo bang.", "Andere kinderen zijn rustiger.",
            "Je kind is minder zelfstandig dan leeftijdgenoten.",
        ))
        self.assertAllowed((
            "Je kind speelt graag met andere kinderen.", "Speel samen met een broer of zus.", "Je kind is vaak bang van andere kinderen.",
            "Slapen gaat vlotter dan vorige maand.", "Vergelijk je kind niet met zijn broer of zus.",
            "Vraag de juf hoe het in de klas gaat.", "De meeste kinderen hebben al eens een moeilijke week.",
            "Kinderen slapen soms langer in het weekend.",
        ))

    def test_comparison_with_a_norm(self):
        self.assertForbidden("yardstick word", (
            "Je kind slaapt minder dan gemiddeld.", "Je kind slaapt onder het gemiddelde.", "Dit is abnormaal.",
            "Dat is ongewoon voor een kind van vijf.", "Je kind slaapt weinig voor zijn leeftijd.",
            "Voor zijn leeftijd is je kind vaak bang.", "Op deze leeftijd kunnen kinderen al wachten.",
            "Je kind zou al moeten doorslapen.", "Je kind hoort al door te slapen.", "Een kind van vijf hoort elf uur te slapen.",
            "Kinderen van vijf kunnen al wachten.", "Je kind gedraagt zich als een kleuter van drie.",
            "Je kind gedraagt zich als een jonger kind.", "Je kind is kinderachtig.", "Je kind slaapt te weinig.",
            "Je kind is onrijp.", "Je kind loopt emotioneel achter.", "Je kind heeft een sociale achterstand.",
            "Je kind is te laat met praten over gevoelens.", "Je kind zit boven de norm.", "Je kind is jong voor zijn leeftijd.",
            "Je kind huilt vaak voor een kind van vijf.", "Je kind is te oud om nog te huilen.", "Op zijn leeftijd huilt een kind niet meer.",
            "Een kind van zes huilt niet meer bij het afscheid.", "Een kind van vijf slaapt elf uur.", "Een kind van zes moet kunnen wachten.",
            "Je kind is niet leeftijdsadequaat.", "Je kind is emotioneel jonger.", "De ontwikkeling van je kind verloopt traag.",
            "Je kind ontwikkelt zich trager.", "Je kind heeft een ontwikkelingsvertraging.", "Je kind huilt te vaak.",
            "Je kind is te gevoelig.", "Je kind is veel te bang.",
        ))
        self.assertAllowed((
            "Ga niet te laat naar bed.", "Ging je kind te laat slapen? Dan is het sneller moe.", "Het was al te laat op de avond.",
            "Kinderen van alle leeftijden zijn wel eens bang.", "Op deze leeftijd zijn kinderen snel moe na school.",
            "Je kind slaapt anders dan vorige week.", "Boos zijn is normaal.",
            "Je kind is te bang om alleen te slapen.", "Op deze leeftijd zijn kinderen al eens bang.",
            "Je kind is te moe om te oefenen.", "Is een kind van zes bang, blijf dan dichtbij.",
        ))

    def test_professionals_and_plain_descriptions(self):
        self.assertAllowed((
            "Ga langs bij de huisarts, de kinderarts of het CLB.", "Een psycholoog kan met jullie meekijken.",
            "Een eerstelijnspsycholoog is gratis voor je kind.", "Het CGG of een kinderpsychiater kan verder helpen.",
            "Je kind wordt vaak wakker en is overdag moe.", "Je kind wil niet naar school en huilt aan de poort.",
            "Stilzitten en wachten kosten je kind veel moeite.", "Schrijf op wanneer je kind bang is en sinds wanneer.",
            "Je kind slaat of schopt soms als het boos is.",
        ))

    def test_the_shared_words_stay_forbidden(self):
        self.assertForbidden("yardstick word", ("Je kind loopt achter.", "Dat is onder de norm.", "Je kind is te laat."))
        self.assertForbidden("diagnosis as a fact", ("Je kind heeft DCD.", "Je kind is dyslectisch."))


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
    LINE = "DPA-01: Some title (4-6) — rules/emotions.md"

    def test_matching_index_passes(self):
        self.build([advice(warning="yes")], index=[self.LINE])
        self.assertEqual(self.errors(), [])

    def test_empty_index_without_warning_rules_passes(self):
        self.build(index=[])
        self.assertEqual(self.errors(), [])

    def test_warning_rule_missing_from_the_index_fails(self):
        self.build([advice(warning="yes")], index=[])
        self.assertErrorMentions(self.errors(), "SKILL.md:DPA-01: warning rule missing from the warning index")

    def test_index_line_without_a_warning_rule_fails(self):
        self.build(index=[self.LINE])
        self.assertErrorMentions(self.errors(), "SKILL.md:DPA-01: not a warning rule")


class OtherValidatorTests(RuleCheckCase):
    SETTINGS = ("ADVICE_PREFIX", "SIGNAL_PREFIX", "OTHER_SKILLS", "BANNED_PARENT_PATTERNS",
                "DIAGNOSIS_TERMS", "BANNED_RE", "DIAGNOSIS_RE")
    PREFIXES = {
        "speech-therapist": ("SPT", "SPS"),
        "occupational-therapist": ("OTA", "OTS"),
        "remedial-educator": ("RMA", "RMS"),
        "psychomotor-therapist": ("PMA", "PMS"),
    }

    def settings(self, module):
        return {name: repr(getattr(module, name)) for name in self.SETTINGS}

    def test_loading_this_validator_leaves_the_others_unchanged(self):
        for skill, prefixes in self.PREFIXES.items():
            with self.subTest(skill=skill):
                other = load_validator(skill)
                before = self.settings(other)
                load_validator("developmental-psychologist")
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
        message = "Je kind is manipulatief."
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
        self.assertIn("ERROR: rules/emotions.md:SPT-01: ID prefix must be DPA", result.stdout)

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
