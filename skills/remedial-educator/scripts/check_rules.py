#!/usr/bin/env python3
"""Validate the advice rules, signal rules and sources of the remedial-educator skill.

Usage: check_rules.py [--coverage] [skill_dir]
Prints one ERROR/WARN line per problem; exits 1 when there is any error. With --coverage it also
prints the number of advice and signal rules per age band.

The checks are the shared ones of the six specialist skills: this file loads
specialists/check_rules.py as a module of its own, sets it up for this skill and adds the words
a parent text may not use. Every other name (validate, run_checks, coverage_report, ...) is the loaded
module's.
"""
import importlib.util
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SHARED_VALIDATOR = SKILL_DIR.parent.parent / "specialists" / "check_rules.py"

_CHILD = (
    r"(?:kind(?:je|jes|eren)?|kleuter(?:s|tje)?|peuter(?:s|tje)?|leerling(?:en)?|zoon(?:tje)?|"
    r"dochter(?:tje)?|jongen|meisje)"
)
_THIS_CHILD = rf"(?:(?:je|jouw|uw|jullie|het|dit)\s+(?:\w+\s+)?{_CHILD}|hij|zij|ze)"
_SEEMS = r"(?:is|was|zijn|waren|lijkt|lijken|blijft|blijven|wordt|oogt)"
_DEGREE = (
    r"(?:(?:een\s+beetje|wat|iets|erg|heel|zeer|zo|te|nogal|vrij|best|wel|echt|ook|nog|nu|al|altijd|"
    r"vaak|soms|gewoon|misschien)\s+){0,4}"
)
_SUBJECT = (
    r"(?:(?:het|de)\s+)?(?:(?:begrijpend|technisch|vlot)\s+)?(?:\w*lezen|\w*rekenen|spelling|spellen|"
    r"schrijven|wiskunde|taal|tafels|leren|school)"
)
_WEAK = r"(?:zwak|zwakker|slecht|slechter)"
# a label is about the child: "een zwakke lamp" and "een zwak voor lezen" may stand
WEAK_LEARNER_PATTERNS = (
    r"(?:zwak|zwakke|zwakkere|zwakste|slechte|slechtere|slechtste|trage|tragere|traagste|matige)\s+"
    r"(?:\w+\s+)?(?:\w*lezer(?:s|es|essen)?|\w*lezertjes?|\w*rekenaar(?:s|sters?)?|\w*rekenaartjes?|\w*spellers?|"
    r"leerling(?:en)?|leerders?|kind(?:je|jes|eren)?)",
    rf"als\s+(?:lezer|rekenaar|speller|leerling)\s+{_DEGREE}zwak",
    rf"{_THIS_CHILD}\s+{_SEEMS}\s+{_DEGREE}zwak",
    rf"{_SEEMS}\s+{_THIS_CHILD}\s+{_DEGREE}zwak",
    rf"{_SUBJECT}\s+{_SEEMS}\s+{_DEGREE}zwak",
    r"zwakk?e?\s+(?:punt|punten|kant|kanten)",
    rf"(?:kan|kunnen)\s+{_DEGREE}slecht\s+(?:\w*lezen|\w*rekenen|spellen|schrijven|leren)",
    rf"niet\s+{_DEGREE}(?:goed|sterk)\s+in\s+{_SUBJECT}", r"niet\s+slim\s+genoeg",
    rf"(?:scoort|scoren|presteert|presteren)\s+{_DEGREE}(?:zwak|zwakker|slecht|slechter|laag|lager|minder)",
    rf"(?:lezer|rekenaar|speller|leerling|kind)s?\s+die\s+{_DEGREE}(?:zwak|traag|slecht)",
    r"(?:zwak|traag|probleem|risico)(?:lezer|rekenaar|speller|leerling)\w*",
    r"(?:lees|reken|leer|taal|spelling)zwakk?e?",
    r"(?:zorg(?:en)?|risico|probleem)(?:kind|kindje|kinderen|leerling|leerlingen)",
    rf"(?<!\been ){_WEAK}\s+(?:(?:{_SEEMS})\s+)?(?:in|met|op|voor|bij)\s+{_SUBJECT}",
    rf"(?:in|met|op|voor|bij)\s+{_SUBJECT}\s+{_SEEMS}\s+{_THIS_CHILD}\s+{_DEGREE}{_WEAK}",
    rf"{_THIS_CHILD}\s+{_SEEMS}\s+(?:in|met|op|voor|bij)\s+{_SUBJECT}\s+{_DEGREE}{_WEAK}",
    rf"(?:leest|lezen|rekent|rekenen|spelt|spellen)\s+{_DEGREE}{_WEAK}",
    rf"{_THIS_CHILD}\s+{_SEEMS}\s+{_DEGREE}(?:lui|dom)",
    rf"{_SEEMS}\s+{_THIS_CHILD}\s+{_DEGREE}(?:lui|dom)",
    rf"{_THIS_CHILD}\s+{_DEGREE}(?:lui|dom)\s+{_SEEMS}",
    rf"(?:lui|dom)\s+{_SEEMS}\s+{_THIS_CHILD}",
)
DELAY_PATTERNS = (
    r"\w*achterblij(?:ft|ven|vend|vende|ver|vers)",
    r"(?:raakt|raken|hinkt|hinken|loopt|lopen)\s+(?:\w+\s+){0,3}achter(?:op)?"
    r"(?!\s+(?:de|het|een|je|zijn|haar|hun|elkaar)\b)",
    r"achter\s+(?:loopt|lopen|blijft|blijven|raakt|raken)",
    r"hardnekkig(?:e|er|ere|ste|heid)?(?!\s+(?:misverstand|mythe|fabel|idee)\b)",
    r"(?:zitten-?blij(?:ver|fster)|overzitter|bisser|dubbelaar)s?",
)

_PEERS = (
    r"(?:(?:de|het|zijn|haar|hun|je|jouw|een|alle|veel)\s+)?"
    r"(?:(?:rest|meerderheid|helft)\s+van\s+(?:de|zijn|haar|hun)\s+)?(?:(?:meeste|andere|gemiddelde|overige)\s+)?"
    r"(?:klas|klasgeno(?:ot|ten|otje|otjes)|kinderen|leerling(?:en)?|lezers|vrienden|vriendjes|"
    r"(?:(?:grote|kleine|oudere|jongere)\s+)?(?:broers?|broertjes?|zus|zussen|zusjes?)|"
    r"(?:(?:een|elk|je|jouw)\s+ander|(?:een|het)\s+gemiddeld)e?\s+kind|anderen|rest)"
)
# the others as the subject: "de klas leest vlotter"
_OTHERS = (
    r"(?:(?:de\s+)?(?:rest\s+van\s+de\s+)?klas|\w*klasgeno(?:ten|otjes)|"
    r"(?:meeste|andere|alle)\s+(?:kinderen|leerlingen))"
)
_COMPARED = r"(?:trager|zwakker|slechter|moeilijker|minder|meer|beter|sneller|vlotter|lager|hoger)"
COMPARISON_PATTERNS = (
    rf"\w+er\s+dan\s+{_PEERS}",
    # with words in between only after a comparative: "later kan je dan de klas bezoeken" may stand
    rf"{_COMPARED}\s+(?:[\w-]+\s+){{1,3}}dan\s+{_PEERS}",
    rf"(?:(?:vergeleken|in\s+vergelijking)\s+met|ten\s+opzichte\s+van|in\s+tegenstelling\s+tot|anders\s+dan)\s+{_PEERS}",
    rf"{_OTHERS}\s+(?:lees|leest|lezen|rekent|rekenen|spelt|spellen|schrijft|schrijven|telt|tellen|scoort|scoren)\s+"
    r"(?:\w+\s+){0,3}(?:vlotter|sneller|beter|verder|hoger)",
    r"klasgeno(?:ten|otjes)\s+(?!die\b|dat\b)(?:\w+\s+){1,5}al(?!\s+(?:eens|de|het|hun|wat|doende)\b)",
    rf"(?:zo|even)\s+\w+\s+(?:\w+\s+){{0,3}}als\s+{_PEERS}",
    r"(?:als|zoals)\s+een\s+(?:kind|kleuter|leerling)\s+van\s+\w+",
    r"kan\s+(?:\w+\s+){0,2}niet\s+mee\s+(?:met|in)\s+de\s+klas", r"volgt\s+de\s+klas\s+niet",
    r"niet\s+mee\s+(?:kan\s+)?met\s+de\s+(?:rest\s+van\s+de\s+)?klas",
    r"de\s+klas\s+niet\s+(?:kan\s+)?(?:volgen|volgt|bijhouden)", r"niet\s+(?:kan\s+)?volgen\s+in\s+de\s+klas",
    r"de\s+zwakste", r"(?:zwakste|traagste|slechtste|laagste)\s+(?:van|procent|kinderen|\d+)",
    r"laatste\s+van\s+de\s+klas",
    r"(?:meeste|andere|alle)\s+(?:kinderen|leerlingen)\s+(?!die\b|dat\b)(?:\w+\s+){1,5}al"
    r"(?!\s+(?:eens|de|het|hun|wat|doende)\b)",
    r"(?:onder|boven|beneden)\s+(?:het|de)\s+(?:\w+\s+)?\w*gemiddelde?", r"klasgemiddelde",
    r"\w+er(?:\s+\w+){0,2}\s+dan\s+(?:het\s+)?(?:gemiddelde?|normaal|verwacht)",
    r"(?:onder|boven|beneden|niet\s+op)\s+(?:(?:het|zijn|haar|hun)\s+)?(?:\w+\s+)?\w*niveau",
    r"niveau\s+van\s+(?:het|de|een)\s+(?:\w+\s+)?(?:leerjaar|klas|kleuterklas|kleuter|\w+klasser)",
    r"(?:beneden|onder)gemiddelde?", r"ondermaatse?", r"abnorma(?:al|le)", r"niet\s+normaal",
    r"(?:onder|beneden)\s+(?:zijn|haar|hun|de)\s+leeftijd",
    r"voor\s+(?:zijn|haar|hun|deze|die)\s+leeftijd\s+(?:leest|rekent|spelt|schrijft|telt|kan|kent|gaat|is)",
    r"(?:traag|laag|zwak|slecht|weinig)\s+voor\s+(?:zijn|haar|hun|deze|die)\s+leeftijd",
    r"op\s+(?:zijn|haar|hun|deze|die)\s+leeftijd\s+(?:\w+\s+){1,5}al",
    r"(?:zou|zouden)\s+(?:\w+\s+){0,3}moeten\s+(?:kunnen|kennen)(?!\s+\w)",
    r"(?:hoort|horen)\s+(?:\w+\s+){0,4}te\s+(?:kunnen|kennen)",
    r"(?:zou|zouden)\s+(?:\w+\s+){0,3}al\s+(?:lang\s+)?moeten\s+(?:kunnen|kennen|lezen|rekenen|tellen|schrijven)",
)

_FIELD_TERM = (
    r"(?:dyslect\w*|dyscalculi\w+|dysorthografie|[\w-]*stoornis(?:sen)?|(?:leer|lees|reken)beperking(?:en)?|"
    r"(?:leer|lees|spellings?)(?:probleem|problemen)|rekenproblemen(?!\s+(?:opgelost|gemaakt)))"
)
# "over" makes it information, "iemand" and "familie" make it about somebody else, "rond" and "die"
# belong to a professional: "een logopedist die rond leerstoornissen werkt"
_WORDS = r"(?:(?!(?:over|iemand|familie|gezin|geen|zonder|rond|die|recht)\b)[\w-]+\s+)"
_FAMILY = r"(?:ouders?|broers?|broertje|zus|zusje|vader|moeder|papa|mama)"


def _diagnosis_pattern(shared_terms):
    """Return the word orders the shared pattern does not know, for its terms and those of this field."""
    term = rf"(?:{_FIELD_TERM}|" + "|".join(re.escape(t) for t in shared_terms) + ")"
    return "|".join((
        # "heeft een ouder of broer dyslexie" asks about the family
        rf"\b(?:heeft|hebben)\s+(?!(?:een|je|jouw|zijn|haar)\s+{_FAMILY}\b){_WORDS}{{0,6}}{term}\b",
        rf"\b(?:zijn|was|waren|blijkt|blijken|lijkt|lijken)\s+{_WORDS}{{0,2}}(?:dyslectisch|dyscalculisch)\b",
        rf"\b(?:door|wegens|vanwege)\s+(?:(?:de|een|zijn|haar)\s+)?{term}\b",
        rf"\bspeelt\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b{term}\s+(?:is|kan|kunnen)\s+(?:\w+\s+){{0,2}}(?:oorzaak|reden|verklaring)\b",
        rf"\b(?:typisch|(?:we|wij|ik)\s+vermoeden?)\s+{_WORDS}{{0,2}}{term}\b",
        rf"\bpast\s+bij\s+{_WORDS}{{0,3}}{term}\b",
        rf"\b(?:is|kan|zou|lijdt aan|wijst op|wijzen op|duidt op|lijkt op|denken aan|"
        rf"gaat\s+(?:\w+\s+)?om)\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?:teken|tekenen|signaal|signalen|vermoeden|sprake|kenmerk|kenmerken|symptoom|symptomen|"
        rf"aanwijzing|aanwijzingen)\s+(?:van|voor)\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?:risico|kans)\s+op\s+{_WORDS}{{0,2}}{term}\b",
        rf"\baanleg\s+voor\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?<!\bgeen )diagnose\s+(?:van\s+)?{term}\b",
        rf"\b(?<!\bmet )(?<!\bover )(?<!\bfamilie )(?<!\bouder )(?<!\bbroer )(?<!\bzus )(?<!\biemand )"
        rf"{term}\s+(?:heeft|hebben)\b",
        rf"\b{term}\s+is\s+wat\s+(?:\w+\s+){{1,3}}heeft\b",
        rf"\b(?:je|jouw|uw)\s+{_CHILD}\s+met\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?:haar|hun|(?:door|met|ondanks)\s+zijn)\s+{term}\b",
        rf"\b{term}\s+(?:van|bij)\s+(?:je|jouw|uw|dit)\s+{_CHILD}\b",
        rf"\b(?:dyslectische?|dyscalculische?)\s+(?:{_CHILD}|lezers?)\b",
    ))


def _load_shared():
    """Return a fresh instance of the shared validator, set up for this skill."""
    spec = importlib.util.spec_from_file_location("remedial_educator_shared_rules", SHARED_VALIDATOR)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)

    shared.set_skill("remedial-educator")

    # both shared patterns stay whole; this skill only adds alternatives
    own_words = "|".join(WEAK_LEARNER_PATTERNS + DELAY_PATTERNS + COMPARISON_PATTERNS)
    shared.BANNED_RE = re.compile(rf"{shared.BANNED_RE.pattern}|\b(?:{own_words})\b")
    shared.DIAGNOSIS_RE = re.compile(
        f"{shared.DIAGNOSIS_RE.pattern}|{_diagnosis_pattern(shared.DIAGNOSIS_TERMS)}"
    )
    return shared


_shared = _load_shared()


def __getattr__(name):
    return getattr(_shared, name)


def main(argv):
    return _shared.main(argv, SKILL_DIR)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
