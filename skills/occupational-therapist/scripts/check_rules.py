#!/usr/bin/env python3
"""Validate the advice rules, signal rules and sources of the occupational-therapist skill.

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
# "voor je kind is een grote schaar onhandig" is about the scissors, "elk kind" is about no one child
_THIS_CHILD = rf"(?:(?<!\bvoor )(?:je|jouw|uw|jullie|het|dit)\s+(?:\w+\s+)?{_CHILD}|hij|zij|ze)"
_SEEMS = r"(?:is|was|zijn|waren|lijkt|lijken|blijft|blijven|wordt|oogt|doet|beweegt)"
_DEGREE = (
    r"(?:(?:een\s+beetje|wat|iets|erg|heel|zeer|zo|te|nogal|vrij|best|wel|echt|ook|nog|nu|al|altijd|"
    r"vaak|soms|eens|meestal|gewoon|misschien|motorisch)\s+){0,4}"
)
_CLUMSY = r"(?:onhandig|lomp|klungelig|klunzig|stuntelig|houterig)"
# clumsy is a label only when it is said of the child: "een te grote schaar is onhandig" may stand
CLUMSY_PATTERNS = (
    rf"{_THIS_CHILD}\s+{_SEEMS}\s+(?:(?:met|bij|in|tijdens)\s+(?:\w+\s+){{1,3}})?{_DEGREE}{_CLUMSY}(?:er)?",
    rf"{_CHILD}\s+{_SEEMS}\s+{_DEGREE}\w+\s+en\s+{_DEGREE}{_CLUMSY}",
    rf"{_SEEMS}\s+{_THIS_CHILD}\s+{_DEGREE}{_CLUMSY}(?:er)?",
    rf"(?:{_THIS_CHILD}|{_CHILD}\s+(?:dat|die))\s+{_DEGREE}{_CLUMSY}(?:er)?\s+{_SEEMS}",
    rf"{_CLUMSY}e?\s+(?:{_CHILD}|handen|handjes|vingers|vingertjes)",
    rf"(?:zijn|haar|hun)\s+{_CLUMSY}heid",
    rf"{_CLUMSY}heid\s+(?:van|bij)\s+(?:je|jouw|uw|het|dit)\s+{_CHILD}",
    r"klungels?", r"kluns", r"klunzen", r"stuntels?", r"brokken(?:maker|piloot|piloten)\w*",
)
DELAY_PATTERNS = (
    r"\w*achterblij(?:ft|ven|vend|vende)",
    r"(?:vertraagde|zwakke)\s+(?:\w+\s+)?(?:\w*motoriek|ontwikkeling)",
    r"(?:\w*motoriek|ontwikkeling)\s+(?:is|lijkt|verloopt)\s+(?:\w+\s+){0,2}(?:vertraagd|zwak)",
    r"(?:motorische\s+|ontwikkelings)vertraging\w*", r"motorisch\s+(?:zwak|vertraagd)\w*",
)

_DISORDER = (
    r"(?:[\w-]*dyspraxie|dyspra[ck]tisch\w*|dysgrafie|dysgrafisch\w*|[\w-]*stoornis(?:sen)?|SPD|"
    r"developmental\s+coordination\s+disorder|"
    r"(?:sensorische\s+integratie-?|\w*verwerkings-?)(?:probleem|problemen))"
)
# "over" makes it information: "een les over DCD"
_WORDS = r"(?:(?!over\b)\w+\s+)"


def _diagnosis_pattern(shared_terms):
    """Return the word orders the shared pattern does not know, for its terms and those of this field."""
    term = rf"(?:{_DISORDER}|" + "|".join(re.escape(t) for t in shared_terms) + ")"
    return "|".join((
        rf"\b(?:heeft|hebben)\s+{_WORDS}{{0,6}}{term}\b",
        rf"\b(?:is|kan|zou|lijdt aan|wijst op|wijzen op|duidt op|lijkt op|past bij)\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?:teken|tekenen|signaal|signalen|vermoeden)\s+van\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?<!\bmet )(?<!\bover ){term}\s+(?:heeft|hebben)\b",
        rf"\b{term}\s+is\s+wat\s+(?:\w+\s+){{1,3}}heeft\b",
        rf"\b(?:dyspra[ck]tische?|dysgrafische?)\s+{_CHILD}\b",
    ))


def _load_shared():
    """Return a fresh instance of the shared validator, set up for this skill."""
    spec = importlib.util.spec_from_file_location("occupational_therapist_shared_rules", SHARED_VALIDATOR)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)

    shared.set_skill("occupational-therapist")

    # both shared patterns stay whole; this skill only adds alternatives
    own_words = "|".join(CLUMSY_PATTERNS + DELAY_PATTERNS)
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
