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
    "statement": "Is the next step open to every child that knows the one before?",
    "ages": "4-6",
    "kind": "how-to",
    "warning": "no",
    "origin": "evidence",
    "grade": "moderate",
    "extrapolated": "no",
    "secondary": "no",
    "check": "Look for what opens the next step.",
    "sources": "S001",
}
SIGNAL_FIELDS = {
    "statement": "Does the pupil have little appetite for all school work in the notes of an adult?",
    "ages": "10-12",
    "school-year": "G6",
    "data": "not measured yet: the adult's dated note, about once a month",
    "persistence": "the same note over most of the school year",
    "false-positives": "most of the pupils were in another profile a year later",
    "parent-message": "Je merkt al lang dat je kind weinig zin heeft in schoolwerk. Praat er eens rustig over.",
    "referral": "de juf, de meester of de zorgcoördinator op school, of meteen zelf het CLB (gratis)",
    "in-care": "Neem dit mee naar het volgende gesprek met wie je kind daarbij helpt.",
    "home-watch": "Let erop bij welke taken je kind wel graag begint.",
    "origin": "evidence",
    "grade": "moderate",
    "sources": "S001",
}


def block(rule_id, defaults, overrides):
    fields = {**defaults, **overrides}
    lines = [f"### {rule_id}: Some title"]
    lines += [f"- {key}: {value}".rstrip() for key, value in fields.items() if value is not None]
    return "\n".join(lines) + "\n\nRationale.\n"


def advice(rule_id="GFA-01", **overrides):
    return block(rule_id, ADVICE_FIELDS, overrides)


def signal(rule_id="GFS-01", **overrides):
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
        self.root = Path(self._tmp.name) / "giftedness-specialist"
        (self.root / "rules").mkdir(parents=True)
        (self.root / "signals").mkdir()
        (self.root / "urgent-notes.md").write_text("# Urgent notes\n", encoding="utf-8")

    def write_rule_file(self, path, blocks):
        titles = [re.match(r"### (.+)", b).group(1) for b in blocks]
        contents = "## Contents\n\n" + "".join(f"- {t}\n" for t in titles) + "\n"
        path.write_text(f"# {path.stem}\n\n" + contents + "\n".join(blocks), encoding="utf-8")

    def build(self, rules=None, signals=None, index=None):
        """rules and signals: [block, ...]; index: the lines of the warning index, or None for no SKILL.md."""
        self.write_rule_file(self.root / "rules" / "level-steps.md", [advice()] if rules is None else rules)
        self.write_rule_file(self.root / "signals" / "motivation.md", signals or [])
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
        for rule_id in ("SPT-01", "OTA-01", "RMA-01", "PMA-01", "DPA-01", "GFS-01", "WIM-01"):
            with self.subTest(rule_id=rule_id):
                self.build([advice(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be GFA")

    def test_foreign_signal_prefix_is_refused(self):
        for rule_id in ("SPS-01", "OTS-01", "RMS-01", "PMS-01", "DPS-01", "GFA-02"):
            with self.subTest(rule_id=rule_id):
                self.build(signals=[signal(rule_id)])
                self.assertErrorMentions(self.errors(), "ID prefix must be GFS")

    def test_unqualified_own_id_must_exist(self):
        self.build([advice() + "See GFA-01 and GFS-09.\n"])
        errors = self.errors()
        self.assertErrorMentions(errors, "unknown ID GFS-09")
        self.assertEqual(len(errors), 1, errors)

    def test_a_rule_of_every_other_skill_is_cited_with_its_skill_name(self):
        cited = {
            "how-children-learn": "SUP-08", "how-pupils-learn": "MOT-17", "ready-for-first-grade": "FIT-06",
            "ready-for-secondary-school": "FIT-04", "speech-therapist": "SPT-116",
            "occupational-therapist": "OTS-05", "remedial-educator": "RMA-53",
            "psychomotor-therapist": "PMS-01", "developmental-psychologist": "DPA-58",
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
        for skill in ("speech-therapist", "occupational-therapist", "remedial-educator", "psychomotor-therapist",
                      "developmental-psychologist"):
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

    def test_giftedness_as_a_fact_or_a_guess(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind is hoogbegaafd.", "JE KIND IS HOOGBEGAAFD.", "Misschien is je kind hoogbegaafd.", "Is je kind hoogbegaafd?",
            "Omdat je kind hoogbegaafd is, gaat rekenen vlot.", "Hoogbegaafd is je kind zeker.", "Je kinderen zijn hoogbegaafd.",
            "Je kind is begaafd.", "Je kind is begaafder dan je denkt.", "Je kind lijkt erg begaafd.", "Je kind kan hoogbegaafd zijn.",
            "Je kind blijkt hoogbegaafd te zijn.", "Hoogbegaafde kinderen vervelen zich.", "Een begaafde leerling vraagt meer.",
            "Je hoogbegaafde kind wil meer.", "Je kind is meerbegaafd.", "Je kind is hoog begaafd.", "Je kind is dubbel bijzonder.",
            "Je kind heeft kenmerken van hoogbegaafdheid.", "Dit wijst op hoogbegaafdheid.", "Dit past bij hoogbegaafdheid.",
            "Verveling is een teken van hoogbegaafdheid.", "Dit kan hoogbegaafdheid zijn.", "Er is een vermoeden van begaafdheid.",
            "Door zijn hoogbegaafdheid verveelt je kind zich.", "De hoogbegaafdheid van je kind valt op.",
            "Hoogbegaafdheid verklaart dit.", "Dit lijkt op hoogbegaafdheid.", "Je kind is een hoogbegaafde.",
            "Je kind is een gifted child.",
        ))

    def test_smart_as_a_fact_a_guess_or_a_compliment(self):
        self.assertForbidden("yardstick word", (
            "Je kind is slim.", "JE KIND IS SLIM.", "Soms is je kind heel slim.", "Omdat je kind zo slim is, gaat het snel.",
            "Slim is je kind zeker.", "Je kinderen zijn slim.", "Je kind is slimmer dan je denkt.", "Een slim kind vraagt meer.",
            "Slimme kinderen vervelen zich.", "Je slimme kleuter wil meer.", "Je kind is superslim.", "Je kind is misschien slim.",
            "Je kind is in rekenen erg slim.", "Je kind is vrolijk en slim.", "Je kind kan heel slim zijn.", "Hij is slim.",
            "Zeg maar: wat ben je slim!", "Jij bent slim.", "Wat ben jij toch knap!", "Dat is slim van je.", "Wat knap van jou.",
            "Je ziet hoe slim je kind is.", "Je kind is een slimme.", "Je kind is een slimme kop.", "Voor slimme koppen.",
            "Oefenen maakt je kind slimmer.", "De slimheid van je kind valt op.", "Je kind is een slimmerik.",
            "Slimmeriken vragen meer.", "Je kind is een slimmerd.",
            "Je kind is knap.", "Je kind is knapper geworden.", "Knappe kinderen vragen meer.", "Je kind is een knappe kop.",
            "Je kind is intelligent.", "Je kind is erg intelligent.", "Intelligente kinderen lezen vroeg.", "Je kind is intelligenter dan je denkt.",
            "Zijn intelligentie valt op.", "De intelligentie van je kind is hoog.", "Je kind heeft een hoge intelligentie.",
            "Je kind is pienter.", "Je kind is briljant.", "Je kind is geniaal.", "Een pientere kleuter vraagt veel.", "Je kind is snugger.",
            "Hoe slim ben jij!", "Je kind is nu eenmaal slim.", "Je kind is de slimste.", "Je kind is superintelligent.",
            "Je kind is cognitief sterk.", "Je kind is een cognitief sterke leerling.", "Je kind is een sterke leerling.",
            "Sterke leerlingen willen meer.", "Je kind is een snelle leerling.",
        ))

    def test_iq_and_test_scores(self):
        self.assertForbidden("yardstick word", (
            "Je kind heeft een hoog IQ.", "Je kind heeft een IQ van 130.", "Het IQ van je kind is hoog.", "Zijn IQ ligt hoog.",
            "Het iq van je kind is hoog.", "Een IQ-score zegt alles.", "Je kind heeft een hoog intelligentiequotiënt.",
            "De IQ's van je kinderen zijn hoog.",
        ))
        self.assertAllowed((
            "Je hebt geen IQ-test nodig om hulp te vragen.", "Meer uitdaging vragen kan zonder IQ-cijfer.",
            "Een IQ-test is niet nodig voor een gesprek op school.", "Je hebt geen test of diagnose nodig.",
            "Neem het verslag van het onderzoek mee.",
        ))

    def test_talent_and_names_for_a_bright_child(self):
        self.assertForbidden("yardstick word", (
            "Je kind is getalenteerd.", "Getalenteerde kinderen oefenen graag.", "Je kind heeft talent.", "Je kind heeft veel talent voor rekenen.",
            "Misschien heeft je kind talent.", "Omdat je kind talent heeft, gaat het vlot.", "De talenten van je kind vallen op.",
            "Haar talent valt op.", "Je kind is talentvol.", "Je kind is een talent.", "Je kind is een rekentalent.", "Je kind heeft aanleg voor wiskunde.",
            "Je kind is een wonderkind.", "WONDERKINDEREN lezen vroeg.", "Je kind is een genie.", "Je kinderen zijn genieën.",
            "Je kind is een klein genie.", "Je kind is een bolleboos.", "Alleen voor bollebozen.", "Je kind is een rekenwonder.",
            "Je kind heeft een wiskundeknobbel.", "Je kind is een whizzkid.", "Je kind is een uitblinker.", "Je kind blinkt uit in rekenen.",
            "Je kind is een kei in rekenen.", "Je kind is een kleine professor.", "Je kind is een hoogvlieger.", "Je kind is een studiebol.",
            "Je kind is een topper.", "Je kind is een kleine Einstein.",
        ))

    def test_ahead_of_others(self):
        self.assertForbidden("yardstick word", (
            "Je kind heeft een voorsprong.", "JE KIND HEEFT EEN VOORSPRONG.", "Een ontwikkelingsvoorsprong kan blijven.",
            "Je kind heeft een leesvoorsprong.", "Zijn voorsprong groeit.", "Voorsprongen verdwijnen soms.",
            "Je kind loopt voor.", "Je kind loopt ver voor op de klas.", "Loopt je kind voor?", "Je kinderen lopen voor in rekenen.",
            "Omdat je kind voorloopt, verveelt het zich.", "Je kind liep al voor.", "Je kind is een voorloper.", "Je kind is een jaar voor.",
            "Je kind ligt twee jaar voor.", "Je kind is ver vooruit.", "Je kind is al een jaar vooruit.", "Je kind is vooruit op de klas.",
            "Je kind is zijn leeftijd ver vooruit.", "Omdat je kind ver vooruit is, wacht het vaak.", "Je kind zit voor op de klas.",
            "Je kind is vroegrijp.", "Je kind is voorlijk.", "Je kind loopt voorop.",
        ))

    def test_underachieving(self):
        self.assertForbidden("yardstick word", (
            "Je kind is een onderpresteerder.", "Onderpresteerders vallen niet op.", "Je kind onderpresteert.", "Onderpresteren komt vaak voor.",
            "ONDERPRESTEREND gedrag valt op.", "Je kind werkt onder zijn niveau.", "Je kind presteert onder zijn kunnen.",
            "Je kind presteert ondermaats.", "Er zit meer in je kind.", "Je kind haalt niet alles uit zijn mogelijkheden.",
            "Je kind kan beter.", "Je kind kan veel meer dan het laat zien.", "Je kind benut zijn potentieel niet.",
        ))

    def test_labels_for_character(self):
        self.assertForbidden("yardstick word", (
            "Je kind is lui.", "Omdat je kind lui is, stopt het.", "Luie kinderen oefenen niet.", "Je kind is een luiaard.", "Soms is je kind lui.",
            "Je kind is luier dan vroeger.", "Zijn luiheid valt op.",
            "Je kind is een perfectionist.", "Perfectionisten stoppen snel.", "Je dochter is een perfectioniste.", "Je kind is perfectionistisch.", "Perfectionistische kinderen gommen veel.",
            "Omdat je kind perfectionistisch is, begint het niet.", "Je kind is erg perfectionistisch.",
            "Je kind is ongemotiveerd.", "Een ongemotiveerde leerling haakt af.", "Je kind is weinig gemotiveerd.", "Je kind is gemakzuchtig.",
            "Je kind is een betweter.", "Je kind is een wijsneus.", "Je kind is eigenwijs.", "Je kind is overgevoelig.",
            "Je kind is een beelddenker.", "Je kind is een buitenbeentje.", "Je kind is slordig.", "Je kind is dom.",
        ))
        self.assertForbidden("diagnosis as a fact", (
            "Je kind is hoogsensitief.", "Je kind is hoogsensitiever dan je denkt.", "Hoogsensitieve kinderen schrikken snel.",
            "Omdat je kind hooggevoelig is, huilt het.", "Je kind heeft last van perfectionisme.", "Door haar perfectionisme stopt je kind.",
            "De hoogsensitiviteit van je kind valt op.", "Je kind is faalangstig.", "Je kind heeft faalangst.",
        ))

    def test_disorders_beside_a_strong_side(self):
        self.assertForbidden("diagnosis as a fact", (
            "Je kind heeft dyslexie.", "Omdat je kind dyslexie heeft, leest het traag.", "Dit wijst op dyscalculie.", "Dit kan ADHD zijn.",
            "Je kind is een autist.", "Je kind is autistisch.", "Je kind heeft een leerstoornis.", "Leerstoornissen verklaren dit.",
            "Dit zijn tekenen van dyslexie.", "De dyslexie van je kind valt niet op.",
        ))
        self.assertAllowed((
            "Je hebt geen diagnose dyslexie nodig om hulp te vragen.", "Het CLB kan je meer vertellen over dyslexie.",
        ))

    def test_comparison_with_the_class_or_a_sibling(self):
        self.assertForbidden("yardstick word", (
            "Je kind leest beter dan de klas.", "BETER DAN DE KLAS leest je kind.", "Je kind leert sneller dan andere kinderen.",
            "Je kind staat verder dan zijn klasgenoten.", "Je kind leest meer dan zijn zus.", "Je kind rekent veel vlotter dan zijn broertje.",
            "Je kind haalt hogere punten dan de rest van de klas.", "Je kind is de beste van de klas.", "Je kind is het sterkste kind van de klas.",
            "Je kind hoort bij de besten.", "Je kind behoort tot de sterkste leerlingen.",
            "Je kind is sterker in rekenen dan de klas.", "Je kind rekent zoals een ouder kind.", "Je kind leest even goed als zijn oudere broer.", "Je kind rekent zo snel als een ouder kind.",
            "Andere kinderen kunnen dit nog niet.", "Zijn broer las later.", "De meeste kinderen kunnen dit nog niet.",
            "Vergeleken met de klas leest je kind veel.", "In vergelijking met zijn zus rekent je kind vlot.",
            "Je kind kan als enige van de klas al lezen.", "Leeftijdsgenootjes lezen nog niet.", "Je kind kan niet mee met de klas.",
        ))
        self.assertAllowed((
            "Je kind speelt graag met andere kinderen.", "Lees samen met een broer of zus.", "Vergelijk je kind niet met zijn broer of zus.",
            "Vraag de juf hoe het in de klas gaat.", "Lezen gaat vlotter dan vorige maand.", "Vraag of er in de klas ander werk kan zijn.",
        ))

    def test_comparison_with_a_norm(self):
        self.assertForbidden("yardstick word", (
            "Je kind leest beter dan gemiddeld.", "Je kind rekent boven het gemiddelde.", "Je kind is bovengemiddeld.", "Bovengemiddelde kinderen vragen meer.",
            "Je kind leest als een kind van acht.", "Je kind leest op het niveau van het derde leerjaar.", "Je kind leest goed voor zijn leeftijd.",
            "Voor zijn leeftijd rekent je kind vlot.", "Je kind rekent boven zijn leeftijd.", "Je kind is verder dan zijn leeftijd.", "Dat is vroeg voor een kind van vier.",
            "Een kind van vier kan dit nog niet.", "Kinderen van vijf kunnen dit nog niet.", "Dat is meer dan verwacht.",
            "Je kind zit boven de norm.", "Je kind zit boven percentiel 90.", "Dat is uitzonderlijk voor een kleuter.",
            "Je kind heeft een leesleeftijd van acht jaar.",
        ))
        self.assertAllowed((
            "Je kind kreeg opgaven van het tweede leerjaar.", "Oefeningen van een later schooljaar mogen altijd.",
            "Op deze leeftijd spelen kinderen graag.",
        ))

    def test_what_a_child_does_or_likes_may_stand(self):
        self.assertAllowed((
            "Je kind wil graag meer weten.", "Je kind leest al graag.", "Je kind kent dit al.", "Je kind kende alle opgaven al.",
            "Je kind vraagt vaak waarom.", "Dat heb je slim aangepakt.", "Je kind heeft dat slim aangepakt.", "Dat heb je knap opgelost.",
            "Je kind is slim te werk gegaan.", "Knap gedaan, je bleef zoeken.", "Je kind verveelt zich soms in de klas.",
            "Je kind begrijpt verhalen vlot, en woorden schrijven gaat moeilijk.", "Je kind gaat vooruit met lezen.",
            "Je kind is goed vooruit gegaan.", "Je kind is mooi vooruitgegaan.", "Je kind heeft weinig zin in schoolwerk.",
            "Je kind wil niet stoppen voor alles juist is.", "Je kind begint opnieuw na een foutje.", "Je kind las dit boek alleen.",
            "Je kind is klaar voor de volgende stap.", "Je kind kreeg extra werk op school.",
        ))

    def test_giftedness_in_other_words_and_word_orders(self):
        self.assertForbidden("diagnosis as a fact", (
            "Zou je kind hoogbegaafd kunnen zijn?", "Je kind zou weleens hoogbegaafd kunnen zijn.", "Je kinderen zijn allebei hoogbegaafd.",
            "Je kind hoort bij de hoogbegaafden.", "HOOGBEGAAFDEN vervelen zich vaak.", "Een kind dat hoogbegaafd is, vraagt meer.",
            "Kinderen die hoogbegaafd zijn, vragen meer.", "Je kind verveelt zich omdat het hoogbegaafd is.", "Je kind werd als hoogbegaafd gezien.",
            "De app denkt aan hoogbegaafdheid.", "Je kind is rekenkundig begaafd.", "Je kind komt begaafd over.", "Je kind is een HB'er.",
            "Je kind is HB.", "Je kind heeft hoogbegaafde trekjes.", "Ons kind is hoogbegaafd.", "Je kind is hoog sensitief.",
            "Je kind is vrolijk, hoogbegaafd en druk.", "Je kind heeft een leerprobleem.",
        ))

    def test_smart_in_other_words_and_word_orders(self):
        self.assertForbidden("yardstick word", (
            "Je kinderen zijn allebei slim.", "Ons kind is slim.", "Mijn kind is slim.", "Je kind komt slim over.", "Je kind oogt slim.",
            "Je kind klinkt slim.", "Je vindt je kind misschien slim.", "Zeg gerust dat het slim is.", "Vertel je kind hoe slim het is.",
            "Omdat het slim is, gaat het snel.", "Je kind mag meer, want het is slim.", "Je kind, slim als het is, verveelt zich.",
            "Je kind is vrolijk, slim en grappig.", "Je kind is vrolijk, nieuwsgierig en slim.", "Een kind dat slim is, wil meer.",
            "Slimme koppies zoeken verder.", "Je kind is een slim baasje.", "Je kind heeft een slim hoofd.", "Word slimmer met rekenen.",
            "Je kind is bijdehand.", "Je kind is een bijdehandje.", "Je kind is een knapperd.", "Je kind is snel van begrip.",
            "Je kind is uitzonderlijk.", "Je kind is een uitzonderlijk kind.", "Je kind is cognitief heel sterk.", "Je kind is een vlotte leerling.",
            "Je kind is een goede leerling.", "Je kind is een vroege lezer.", "Je kind heeft een goed stel hersenen.", "Je kind heeft veel in zijn mars.",
            "Een rekentalent heb je in huis.", "Voor jonge REKENTALENTEN.", "Wat een talent!", "Je kind is talentrijk.", "Je kind heeft veel potentieel.",
            "Je kind heeft een hoog leerpotentieel.", "Je kind heeft een hoge verstandelijke intelligentie.", "Je kind scoorde hoog op de intelligentietest.",
            "Je kind is een topleerling.", "Je kind is een toppresteerder.", "Je kind is een ster in rekenen.", "Je kind schittert in rekenen.",
        ))

    def test_ahead_and_under_in_other_words(self):
        self.assertForbidden("yardstick word", (
            "Je kind ligt voor.", "Je kind is al verder dan het eerste leerjaar.", "Je kind is de rest vooruit.", "Je kind leest op het niveau van groep 5.",
            "Je kind presteert boven zijn niveau.", "Je kind presteert minder dan het kan.", "Er zit meer in.", "Er zit meer in dan eruit komt.",
            "Je kind haalt er niet uit wat erin zit.", "Je kind doet zijn best niet.", "Je kind doet niet zijn best.",
        ))

    def test_character_in_other_words(self):
        self.assertForbidden("yardstick word", (
            "Je kind is niet gemotiveerd.", "Je kind heeft geen motivatie.", "Je kind heeft een luie houding.", "Je kind heeft perfectionistische trekken.",
            "Je kind is prikkelgevoelig.", "Je kind is te gevoelig.", "Je kind heeft een vaste mindset.", "Je kind is een moeilijk kind.",
            "Lastige kinderen vragen aandacht.", "Je kind is een dromer.", "Je kind is een weetal.",
        ))

    def test_others_without_a_comparative(self):
        self.assertForbidden("yardstick word", (
            "Je kind leest al, zijn zus nog niet.", "Je kind kan dat al, de klas niet.", "Je kind is het verst van de klas.",
            "Je kind hoort bij de top van de klas.", "Weinig kinderen van die leeftijd lezen al.", "Niet veel kinderen kunnen dit.",
            "Dit kunnen maar weinig kleuters.", "Kleuters kunnen dit normaal nog niet.", "Normaal kan een kleuter dit nog niet.",
            "Je kind is groot voor zijn leeftijd.", "Je kind leest meer dan je op die leeftijd verwacht.",
        ))

    def test_a_child_that_knows_much_in_plain_words(self):
        self.assertAllowed((
            "Je kind leest al boekjes en wil er graag meer.", "Je kind weet al veel over de ruimte.", "Je kind vindt het werk in de klas gemakkelijk.",
            "Je kind is klaar, knap gedaan!", "Je kind is klaar, knap!", "Knap dat je bleef proberen.", "Wat heb je dat slim opgelost!",
            "Je kind zegt dat het dom is.", "Je kind zegt dat het niet slim genoeg is.", "Zeg niet dat het slim is, maar wat het deed.",
            "Weet dat het slim is om samen te beginnen.", "Begin samen, want het is slim om hulp te vragen.",
            "Je kind is sterk in vertellen, en lezen gaat moeilijk.", "Je kind is verder dan vorige maand.",
            "Deze oefening gaat verder dan het eerste leerjaar.", "Soms gaat het trager dan je verwacht.", "Je kind wil een moeilijk kinderboek lezen.",
            "Kies een boek voor zijn leeftijd.", "Met weinig kinderen in de klas is het rustig.", "Je kinderen lezen dit nog niet.",
            "Neem de uitslag van de intelligentietest mee.", "Een intelligentietest is niet nodig.", "Je kind doet zijn best.",
            "Je kind doet niet mee in de klas.", "Er zit meer in deze doos.", "Vraag ook de klas niet te storen.", "Je kind kreeg een ster.", "De bal ligt voor.",
            "Het gaat vooruit.", "Je kind kan beter werken als het stil is.", "Je kind stopt liever dan een fout te maken.",
        ))

    def test_look_alikes(self):
        self.assertAllowed((
            "Kies een slimme volgorde.", "Een slimme tv heb je niet nodig.", "Het is slim om samen te beginnen.", "Dat was een slim idee van je kind.",
            "Je kind vindt schrijven knap lastig.", "Een lange uitleg maakt dat je kind afknapt.", "Laat je kind genieten van een boek.",
            "Luister rustig naar je kind.", "Een luie zondag mag altijd.", "Je kind is niet lui.",
            "Dat betekent niet dat je kind lui is.", "Dit zegt niets over hoe slim je kind is.", "Noem je kind niet slim, maar zeg wat het deed.",
            "Je kind loopt voor het eerst alleen naar school.", "Je kind loopt voor je uit.", "Je kind loopt voorbij de winkel.",
            "Voorlopig hoef je niets te doen.", "Daar is het CLB voor.", "Oefen stap voor stap.", "Je hoeft niet ver vooruit te plannen.",
            "Je kind zit voor in de auto.", "Dat is een sterke reden om te bellen.", "Een sterk verhaal lezen is fijn.",
            "Je kind hoeft niet alles perfect te doen.", "Het kan beter worden.", "Er zit meer in de doos.",
            "Je kind is het wachten beu.", "Een woord met een i en een q is zeldzaam.",
        ))

    def test_more_degrees_compounds_and_orders(self):
        self.assertForbidden("yardstick word", (
            "Je kind is uitermate slim.", "Je kind is behoorlijk slim.", "Je kind is ontzettend slim.", "Je kind is opvallend slim.",
            "Je kind is volgens ons slim.", "Je kind is zonder twijfel slim.", "Je kind is reuzeslim.", "Je kind is hoogintelligent.",
            "JE KIND IS HOOG INTELLIGENT.", "Slim, dat is je kind.", "Je kind, dat slim is, verveelt zich.", "Wat is het slim!",
            "Je kind moet wel slim zijn.", "Dat maakt je kind slim.", "Oefenen maakt slim.", "Puzzels maken kinderen slimmer.",
            "Je kind heeft een goed verstand.", "Je kind heeft een sterk brein.", "Je kind heeft een uitzonderlijk geheugen.",
            "Je kind heeft een hoog leervermogen.", "Je kind bezit talent.", "Talent heeft je kind genoeg.", "Je kind heeft een gave voor cijfers.",
            "Je kind is een geboren wiskundige.", "Je kind is een vlugge leerling.", "Je kind is een plusleerling.", "Je kind is een plusser.",
            "Je kind is een snelleerder.",
        ))
        self.assertForbidden("yardstick word", (
            "Je kind is al twee jaar verder.", "Je kind is zijn tijd vooruit.", "Je kind zit boven niveau.", "Je kind leest op derdeklasniveau.",
            "Je kind presteert onder.", "Je kind zou beter kunnen.", "Je kind kan zoveel meer.", "Je kind doet te weinig zijn best.",
            "Je kind is aan de luie kant.", "Je kind is een gevoelig kind.", "Je kind is een nieuwetijdskind.", "Je kind is een bijzonder kind.",
            "Je kind haalt betere punten dan zijn vriendjes.", "Je kind steekt boven de klas uit.", "Je kind steekt erbovenuit.",
            "Je kind leest boven gemiddeld.", "Je kind leest als een achtjarige.", "Voor een kleuter is dat heel vroeg.",
            "Voor een vierjarige is dat veel.", "Kinderen lezen pas in het eerste leerjaar.", "Op deze leeftijd lezen kinderen nog niet.",
            "Je kind hoort dit al te kunnen.", "Je kind moet dit al kunnen.",
        ))
        self.assertForbidden("diagnosis as a fact", (
            "Hoogbegaafd, dat is je kind.", "Je kind moet wel hoogbegaafd zijn.", "Je kind is zwakbegaafd.", "Het gaat om hoogbegaafdheid.",
            "Je kind heeft een hoogbegaafdheidsprofiel.", "Je kind is twice exceptional.",
        ))

    def test_plain_sentences_near_the_forbidden_ones(self):
        self.assertAllowed((
            "Je hoeft niet te weten of je kind hoogbegaafd is.", "Je kind voelt zich anders dan de anderen.",
            "Je kind is een stap verder dan vorige maand.", "Je kind zou meer kunnen opschrijven als het typt.", "Je kind kan meer opschrijven als het typt.",
            "Je maakt slim gebruik van de tijd.", "Je kind maakt slimme keuzes.", "Wat is het slim om hulp te vragen!",
            "Je kind maakte een gave tekening.", "Je kind is gevoelig voor geluid.", "Voor een kind is dat leuk.", "Je kind moet dit nog niet kunnen.",
            "Je kind onthoudt veel van wat het leest.", "Je kind rekent graag met grote getallen.", "Je kind verveelt zich in de klas.",
            "Je kind begint niet aan moeilijk werk.", "Je kind mag een stap overslaan als het die al kent.",
            "Je kind vertelt veel, en spelling blijft moeilijk.", "Vraag of je kind iets nieuws kan leren in plaats van herhalen.",
            "Je kind speelt graag met oudere kinderen.", "Je kind krijgt werk op zijn eigen niveau.", "Je kind doet mee met de kangoeroeklas.",
            "Je kind kreeg een bijzonder kinderboek.", "Je kind werkt aan een bijzonder project.",
        ))

    def test_naming_a_professional_may_stand(self):
        self.assertAllowed((
            "Praat met de juf, de meester of de zorgcoördinator.", "Het CLB kan je meer vertellen over hoogbegaafdheid.",
            "Een psycholoog die rond hoogbegaafdheid werkt, kan meekijken.", "De psycholoog heeft ervaring met hoogbegaafdheid.",
            "Een specialist hoogbegaafdheid kan meekijken.", "Het Expertisecentrum TALENT heeft een website voor ouders.",
            "Kijk ook eens op projecttalent.be.", "De psycholoog sprak van hoogbegaafdheid: neem het verslag mee.",
            "Een vraag over een jaar overslaan bespreek je met de school, de klassenraad en het CLB.",
            "Een logopedist kan ook meekijken.",
        ))

    def test_the_shared_words_stay_forbidden(self):
        self.assertForbidden("yardstick word", ("Je kind loopt achter.", "Dat is onder de norm.", "Je kind heeft een achterstand."))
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
    LINE = "GFA-01: Some title (4-6) — rules/level-steps.md"

    def test_matching_index_passes(self):
        self.build([advice(warning="yes")], index=[self.LINE])
        self.assertEqual(self.errors(), [])

    def test_empty_index_without_warning_rules_passes(self):
        self.build(index=[])
        self.assertEqual(self.errors(), [])

    def test_warning_rule_missing_from_the_index_fails(self):
        self.build([advice(warning="yes")], index=[])
        self.assertErrorMentions(self.errors(), "SKILL.md:GFA-01: warning rule missing from the warning index")

    def test_index_line_without_a_warning_rule_fails(self):
        self.build(index=[self.LINE])
        self.assertErrorMentions(self.errors(), "SKILL.md:GFA-01: not a warning rule")


class OtherValidatorTests(RuleCheckCase):
    SETTINGS = ("ADVICE_PREFIX", "SIGNAL_PREFIX", "OTHER_SKILLS", "BANNED_PARENT_PATTERNS",
                "DIAGNOSIS_TERMS", "BANNED_RE", "DIAGNOSIS_RE")
    PREFIXES = {
        "speech-therapist": ("SPT", "SPS"),
        "occupational-therapist": ("OTA", "OTS"),
        "remedial-educator": ("RMA", "RMS"),
        "psychomotor-therapist": ("PMA", "PMS"),
        "developmental-psychologist": ("DPA", "DPS"),
    }

    def settings(self, module):
        return {name: repr(getattr(module, name)) for name in self.SETTINGS}

    def test_loading_this_validator_leaves_the_others_unchanged(self):
        for skill, prefixes in self.PREFIXES.items():
            with self.subTest(skill=skill):
                other = load_validator(skill)
                before = self.settings(other)
                load_validator("giftedness-specialist")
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
        message = "Je kind is een bolleboos."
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
        self.assertIn("ERROR: rules/level-steps.md:SPT-01: ID prefix must be GFA", result.stdout)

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
        self.assertIn("| 4-6 | 1 | 0 |", result.stdout)
        self.assertIn("| 10-12 | 0 | 1 |", result.stdout)


if __name__ == "__main__":
    unittest.main()
