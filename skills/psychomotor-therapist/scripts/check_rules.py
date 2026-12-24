#!/usr/bin/env python3
"""Validate the advice rules, signal rules and sources of the psychomotor-therapist skill.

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
    r"(?:kind(?:je|jes|eren)?|kleuter(?:s|tjes?)?|peuter(?:s|tjes?)?|leerling(?:en)?|zoon(?:tjes?)?|zonen|"
    r"dochter(?:s|tjes?)?|jongens?|meisjes?)"
)
# "voor je kind is een grote bal onhandig" is about the ball, "elk kind" is about no one child
_CHILD_NAMED = rf"(?:(?<!\bvoor )(?:je|jouw|uw|jullie|het|dit)\s+(?:\w+\s+)?{_CHILD})"
_THIS_CHILD = rf"(?:{_CHILD_NAMED}|hij|zij|ze)"
_IS = r"(?:is|was|zijn|waren|lijkt|lijken|blijft|blijven|wordt|worden|oogt|ogen)"
_MOVES = (
    r"(?:doet|doen|beweegt|bewegen|loopt|lopen|stapt|stappen|rent|rennen|springt|springen|gooit|gooien|"
    r"vangt|vangen|klimt|klimmen|danst|dansen|fietst|fietsen|hinkelt|hinkelen|huppelt|huppelen|"
    r"zwemt|zwemmen|turnt|turnen|sport|sporten)"
)
_DEGREE = (
    r"(?:(?:een\s+beetje|wat|iets|erg|heel|zeer|zo|te|nogal|vrij|best|wel|echt|ook|nog|nu|al|altijd|"
    r"vaak|soms|eens|meestal|gewoon|misschien|toch|van\s+nature|allesbehalve|motorisch|fysiek|lichamelijk)\s+){0,4}"
)
_SKILL = r"(?:\w*motoriek|co[öo]rdinatie|evenwicht|balans|conditie|uithouding|\w*houding)"
_MOVEMENT = rf"(?:(?:het\s+)?{_MOVES}|bewegingen?|gym|turnles|{_SKILL})"


def _said_of_child(word, child=_THIS_CHILD):
    """Return the word orders in which a word is said of the child: main, inverted and subordinate clause."""
    return (
        rf"{child}\s+{_IS}\s+{_DEGREE}{word}",
        rf"{_IS}\s+{child}\s+{_DEGREE}{word}",
        rf"{child}\s+{_DEGREE}{word}\s+{_IS}",
        rf"{word}\s+{_IS}\s+{child}",
    )


_CLUMSY = r"(?:onhandig|lomp|klungelig|klunzig|stuntelig|houterig)"
# a label only when it is said of the child or its movements: "een te grote bal is onhandig" may stand
CLUMSY_PATTERNS = (
    *_said_of_child(rf"{_CLUMSY}(?:er)?"),
    rf"{_THIS_CHILD}\s+(?:{_IS}|{_MOVES})\s+(?:(?:met|bij|in|tijdens|de|het|een)\s+(?:\w+\s+){{1,3}})?"
    rf"{_DEGREE}{_CLUMSY}(?:er)?",
    rf"{_CHILD}\s+(?:{_IS}|{_MOVES})\s+{_DEGREE}\w+\s+en\s+{_DEGREE}{_CLUMSY}",
    rf"{_CHILD}\s+(?:dat|die)\s+{_DEGREE}{_CLUMSY}(?:er)?\s+{_IS}",
    rf"{_CLUMSY}e?\s+(?:{_CHILD}|handen|handjes|voeten|benen|bewegingen?|sprong(?:en)?|stap(?:pen)?|"
    r"motoriek|manier\s+van\s+\w+)",
    rf"{_MOVEMENT}\s+(?:van\s+(?:je|jouw|uw|het|dit)\s+{_CHILD}\s+)?(?:{_IS}|gaat|gaan)\s+{_DEGREE}{_CLUMSY}",
    rf"{_THIS_CHILD}\s+(?:komt|komen|ziet\s+er|zien\s+er)\s+{_DEGREE}{_CLUMSY}\s+(?:over|uit)",
    rf"(?:zijn|haar|hun)\s+{_CLUMSY}heid",
    rf"{_CLUMSY}heid\s+(?:van|bij)\s+(?:je|jouw|uw|het|dit)\s+{_CHILD}",
    r"klungel(?:s|t|en|aars?)?", r"kluns", r"klunzen", r"stuntel(?:s|t|en|aars?)?", r"lomperik(?:en)?",
    r"onhandigaards?", r"stoethaspels?",
    r"brokken(?:maker|piloot|piloten)\w*", r"(?:houten|stijve)\s+(?:klaas|klazen|hark|harken)",
    r"twee\s+linker(?:voeten|benen|handen)",
)

_SPORTY = r"(?:(?:niet|geen|een|weinig|minder|meer)\s+)?" + _DEGREE + r"(?:on|a)?sportie(?:f|ver|fst)"
SPORTY_PATTERNS = (
    *_said_of_child(_SPORTY),
    rf"(?:on)?sportie(?:f|ve|vere)\s+(?:{_CHILD}|types?|aanleg|persoon)",
    rf"{_THIS_CHILD}\s+{_IS}\s+{_DEGREE}(?:geen|een)\s+(?:\w+\s+){{0,2}}(?:sporter|sportman|sportvrouw|atleet)",
    r"sportieveling(?:en)?", r"(?:sport|natuur|beweeg|bewegings|turn|dans|bal)talent(?:en)?",
    r"(?:talent|aanleg)\s+voor", r"(?:geen|weinig|veel|een)\s+(?:\w+\s+)?(?:talent|aanleg)\s+om",
    r"(?:geen|weinig|veel|een)\s+(?:\w+\s+)?(?:balgevoel|ritmegevoel|gevoel\s+voor\s+ritme)",
)

_WEAK = r"(?:zwak|zwakker|slap|slapper)"
_BAD = r"(?:zwak|zwakker|slap|slapper|slecht|slechter)"
_BAD_ADJECTIVE = r"(?:zwak|zwakke|zwakkere|slap|slappe|slappere|slecht|slechte|slechtere|matige|gebrekkige)"
_BODY = r"(?:\w*spier(?:en|tjes)?|benen|beentjes|armen|armpjes|enkels|romp|rug)"
WEAK_PATTERNS = (
    *_said_of_child(_WEAK),
    *_said_of_child(rf"niet\s+{_DEGREE}(?:sterk|lenig|soepel|atletisch|behendig|handig)"),
    *_said_of_child(r"(?:lui|dom)"),
    # "blaas een watje over de tafel" may stand
    *_said_of_child(r"een\s+watje"),
    rf"(?:zwakk?e?|slappe?)\s+(?:\w+\s+)?{_CHILD}",
    r"zwakk?e?\s+(?:punt|punten|kant|kanten)",
    # "een slap touw" and "slecht weer" may stand
    rf"{_BAD_ADJECTIVE}\s+(?:\w+\s+)?(?:{_BODY}|{_SKILL}|lopers?|springers?|klimmers?|zwemmers?|turners?)",
    rf"{_BODY}\s+(?:van\s+(?:je|jouw|uw|het|dit)\s+{_CHILD}\s+)?{_IS}\s+{_DEGREE}{_BAD}",
    rf"{_BODY}\s+{_DEGREE}{_BAD}\s+{_IS}",
    r"(?:lage|hoge|weinig|onvoldoende|zwakke|slappe|verminderde|verhoogde)\s+(?:\w+\s+)?"
    r"spier(?:kracht|spanning|tonus|massa)", r"spierzwakte", r"krachteloos",
    # "gooi met weinig kracht" may stand
    r"(?:geen|weinig|onvoldoende)\s+kracht\s+in\s+(?:de|zijn|haar|hun)",
    r"(?:geen|weinig|onvoldoende)\s+(?:conditie|uithouding|co[öo]rdinatie|evenwicht|evenwichtsgevoel)",
    # "springen is slecht voor de vloer" may stand
    rf"{_MOVEMENT}\s+(?:van\s+(?:je|jouw|uw|het|dit)\s+{_CHILD}\s+)?{_IS}\s+{_DEGREE}{_BAD}(?!\s+voor\b)",
    rf"{_BAD}\s+(?:{_IS}\s+)?(?:in|met|op|bij)\s+{_MOVEMENT}",
    rf"(?:in|met|op|bij)\s+{_MOVEMENT}\s+{_IS}\s+{_THIS_CHILD}\s+{_DEGREE}{_BAD}",
    rf"{_THIS_CHILD}\s+{_IS}\s+(?:in|met|op|bij)\s+{_MOVEMENT}\s+{_DEGREE}{_BAD}",
    rf"(?:kan|kunnen)\s+{_DEGREE}slecht\s+{_MOVES}", rf"{_THIS_CHILD}\s+{_MOVES}\s+{_DEGREE}{_BAD}",
    r"(?:bangerik|luierik|slapjanus)(?:ken|en|sen)?", r"luiaards?", r"lafaards?", r"angstha(?:as|zen)",
)

_FAT = r"(?:niet\s+)?(?:te\s+)?(?:dik|dikker|(?:graat|brood)?mager|magerder|mollig|molliger|gezet|fors|corpulent)"
# the words for body weight as such never belong in a parent text of this skill; "een dikke mat" may stand
WEIGHT_PATTERNS = (
    *_said_of_child(_FAT),
    # "neem een lichtere bal als hij te zwaar is" may stand
    *_said_of_child(r"(?:te\s+)?(?:zwaar|zwaarder)", _CHILD_NAMED),
    rf"{_CHILD_NAMED}\s+{_IS}\s+{_DEGREE}te\s+licht(?!\s+gekleed\b)",
    r"aan\s+de\s+(?:dikke|zware|magere)\s+kant", r"kilo(?:'s)?\s+te\s+(?:veel|weinig)",
    r"(?:door|wegens|vanwege)\s+(?:zijn|haar|hun)\s+gewicht",
    rf"(?:dik|dikke|dikkere|zwaar|zware|mager|magere|mollig|mollige|corpulente?)\s+{_CHILD}",
    r"\w*(?:over|onder)gewicht\w*", r"obesitas", r"obees", r"obese", r"zwaarlijvig\w*", r"BMI",
    r"(?:te\s+(?:hoog|laag)|ongezond)\s+(?:lichaams)?gewicht",
    rf"{_THIS_CHILD}\s+weeg(?:t|en)\s+{_DEGREE}(?:veel|weinig|meer|minder|zwaar)",
    rf"{_THIS_CHILD}\s+te\s+(?:veel|weinig|zwaar)\s+weeg(?:t|en)",
    rf"{_CHILD_NAMED}\s+moet(?:en)?\s+(?:\w+\s+){{0,3}}(?:vermageren|afvallen)",
)

DELAY_PATTERNS = (
    r"\w*achterblij(?:ft|ven|vend|vende|vers?)",
    r"(?:raakt|raken|hinkt|hinken|loopt|lopen)\s+(?:\w+\s+){0,3}achter(?:op)?"
    r"(?!\s+(?:de|het|een|je|jou|jullie|zijn|haar|hun|elkaar)\b)",
    r"achter\s+(?:loopt|lopen|blijft|blijven|raakt|raken)",
    r"(?:vertraagde|trage)\s+(?:\w+\s+)?(?:\w*motoriek|ontwikkeling)",
    r"(?:\w*motoriek|ontwikkeling)\s+(?:van\s+(?:\w+\s+){1,3})?(?:is|lijkt|verloopt|gaat)\s+(?:\w+\s+){0,2}"
    r"(?:vertraagd|zwak|traag|trager)",
    r"ontwikkel(?:t|en)\s+zich\s+(?:\w+\s+){0,2}(?:traag|trager|laat|later|minder)",
    rf"{_THIS_CHILD}\s+(?:is|was|zijn|waren)\s+{_DEGREE}laat\s+(?:met|in)\s+{_MOVEMENT}",
    r"(?:motorische\s+|ontwikkelings)vertraging\w*",
    r"motorisch\s+(?:zwak|vertraagd|onrijp|minder|jonger)\w*",
)

# the shared "achter" patterns, with the places a text on moving names: "de hond loopt achter je kind",
# "je kind zit achterop de fiets"
_SEAT = r"\s+(?:(?:de|het|een|je|jouw|zijn|haar)\s+)?(?:\w+\s+)?(?:\w*fiets|bank|step|slee)\b"
_BEHIND_YOU = r"(?!\s+(?:de|het|een|jou|jullie|elkaar|je(?!\s+ander))\b)"
_AT_THE_BACK = rf"(?!\s+op{_SEAT})"
PLACE_WORDS = {
    r"achterop": rf"achterop(?!{_SEAT})",
    r"achter\s+op": rf"achter\s+op(?!{_SEAT})",
    r"(?:loopt|is|blijft|ligt|zit|staat)\s+(?:\w+\s+){0,3}achter(?!\s+(?:de|het|een)\b)":
        rf"(?:loopt|is|blijft|ligt|zit|staat)\s+(?:\w+\s+){{0,3}}achter{_BEHIND_YOU}{_AT_THE_BACK}",
}

_PEERS = (
    r"(?:(?:de|het|zijn|haar|hun|je|jouw|een|alle|veel)\s+)?"
    r"(?:(?:rest|meerderheid|helft)\s+van\s+(?:de|zijn|haar|hun)\s+)?(?:(?:meeste|andere|gemiddelde|overige)\s+)?"
    r"(?:klas|klasgeno(?:ot|ten|otje|otjes)|kinderen|kleuters|leerling(?:en)?|vrienden|vriendjes|"
    r"(?:(?:grote|kleine|oudere|jongere)\s+)?(?:broers?|broertjes?|zus|zussen|zusjes?)|"
    r"(?:(?:een|elk|je|jouw)\s+ander|(?:een|het)\s+gemiddeld)e?\s+kind|anderen|rest)"
)
# the others as the subject: "de klas springt verder"
_OTHERS = (
    r"(?:(?:de\s+)?(?:rest\s+van\s+de\s+)?klas|\w*klasgeno(?:ten|otjes)|broer(?:tje)?|zus(?:je)?|"
    r"(?:meeste|andere|alle)\s+(?:kinderen|kleuters|leerlingen))"
)
_COMPARED = (
    r"(?:trager|zwakker|slechter|moeilijker|minder|meer|beter|sneller|vlotter|lager|hoger|verder|vroeger|"
    r"eerder|later)"
)
_AS_MUCH = r"(?:ver|hoog|snel|traag|goed|vlot|vaak|lang|sterk|lenig|soepel|stevig|handig|behendig|veel|weinig|graag)"
COMPARISON_PATTERNS = (
    rf"\w+er\s+dan\s+{_PEERS}", rf"{_COMPARED}\s+(?:[\w-]+\s+){{1,3}}dan\s+{_PEERS}",
    rf"(?:(?:vergeleken|in\s+vergelijking)\s+met|ten\s+opzichte\s+van|in\s+tegenstelling\s+tot|anders\s+dan)\s+{_PEERS}",
    rf"{_OTHERS}\s+(?:{_MOVES}|kan|kon|kunnen|konden)\s+(?:\w+\s+){{0,3}}{_COMPARED}",
    r"(?:broer(?:tje)?|zus(?:je)?)\s+kon(?:den)?\s+(?:dit|dat|het)\s+al",
    r"klasgeno(?:ten|otjes)\s+(?!die\b|dat\b)(?:\w+\s+){1,5}al(?!\s+(?:eens|de|het|hun|wat|doende)\b)",
    # "speel even mee als andere kinderen willen stoppen" may stand
    rf"(?:zo|even)\s+{_AS_MUCH}\s+(?:\w+\s+){{0,3}}als\s+{_PEERS}",
    r"(?:als|zoals)\s+een\s+(?:kind|kleuter|peuter|leerling)\s+van\s+\w+",
    r"niet\s+mee\s+(?:kan\s+)?(?:met|in)\s+de\s+(?:rest\s+van\s+de\s+)?klas", r"volgt\s+de\s+klas\s+niet",
    r"de\s+klas\s+niet\s+(?:kan\s+)?(?:volgen|volgt|bijhouden)",
    r"(?:zwakste|traagste|slechtste|laagste|laatste|onhandigste)\s+van\s+(?:de|zijn|haar)",
    r"(?:zwakste|traagste|slechtste|onhandigste)\s+(?:\w+er|kind|kleuter|leerling)",
    r"(?:beste|snelste|sterkste|lenigste|sportiefste)\s+van\s+de\s+(?:klas|groep|ploeg|school)",
    r"leeftijdsgenootjes?", r"iedereen\s+(?:in\s+(?:de|zijn|haar)\s+klas\s+)?(?:kan|kon)\s+(?:dit|dat|het)\s+al",
    r"(?:kan|kon)\s+iedereen\s+(?:dit|dat|het)\s+al",
    r"(?:meeste|andere|alle)\s+(?:kinderen|kleuters|leerlingen)\s+(?!die\b|dat\b)(?:\w+\s+){1,5}al"
    r"(?!\s+(?:eens|de|het|hun|wat|doende)\b)",
    r"(?:meeste|andere|alle)\s+(?:kinderen|kleuters|leerlingen)\s+(?:\w+\s+){0,2}kunnen\s+(?:dit|dat)",
)
NORM_PATTERNS = (
    r"(?:onder|boven|beneden)\s+(?:het|de)\s+(?:\w+\s+)?\w*gemiddelde?", r"klasgemiddelde",
    r"\w+er(?:\s+\w+){0,2}\s+dan\s+(?:het\s+)?(?:gemiddelde?|normaal|verwacht)",
    r"(?:onder|boven|beneden|niet\s+op)\s+(?:(?:het|zijn|haar|hun)\s+)?(?:\w+\s+)?\w*niveau",
    r"(?:beneden|onder)gemiddelde?", r"ondermaatse?", r"abnorma(?:al|le)", r"niet\s+normaal",
    r"(?:onder|beneden)\s+(?:zijn|haar|hun|de)\s+leeftijd",
    rf"voor\s+(?:zijn|haar|hun|deze|die)\s+leeftijd\s+(?:{_IS}|{_MOVES}|kan|kunnen|gaat|valt)",
    r"(?:haalt|halen)\s+(?:het|de)\s+(?:\w+\s+)?(?:gemiddelde|niveau)", r"P\d{1,2}",
    r"anders\s+dan\s+(?:normaal|verwacht)",
    r"(?:traag|laag|zwak|slecht|weinig|zwaar|dik|jong|klein|groot|sterk|goed|snel|vroeg|laat)\s+voor\s+"
    r"(?:zijn|haar|hun|deze|die)\s+leeftijd",
    rf"(?:ongewoon|uitzonderlijk|vreemd|laat|vroeg)\s+voor\s+een\s+{_CHILD}\s+van",
    rf"als\s+een\s+(?:\w+\s+)?(?:jonger|ouder)e?\s+{_CHILD}",
    r"op\s+(?:zijn|haar|hun|deze|die)\s+leeftijd\s+(?:\w+\s+){0,5}al",
    r"(?:(?:kinderen|kleuters|peuters)\s+van\s+\w+(?:\s+jaar)?|\w+jarigen?)\s+(?:kan|kunnen)\s+(?:\w+\s+){0,3}al",
    r"(?:vanaf|op|tegen|met)\s+\w+\s+jaar\s+(?:kan|kunnen|moet|moeten|hoort|horen)\s+(?:een|elk|elke|de\s+meeste)\s+"
    + _CHILD,
    rf"(?:een|elk|elke)\s+{_CHILD}\s+van\s+\w+\s+(?:jaar\s+)?(?:moet\s+(?:\w+\s+){{0,2}}kunnen|kan\s+(?:\w+\s+){{0,2}}al)",
    r"(?:zou|zouden)\s+(?:\w+\s+){0,3}moeten\s+kunnen(?!\s+\w)",
    r"(?:had|hadden)\s+(?:dit|dat|het)\s+al\s+(?:lang\s+)?moeten\s+kunnen",
    r"(?:hoort|horen)\s+(?:\w+\s+){0,4}te\s+kunnen",
    rf"{_THIS_CHILD}\s+(?:beweegt|bewegen|sport|sporten)\s+{_DEGREE}weinig",
)

_FIELD_TERM = (
    r"(?:DCD-\w+|[\w-]*dyspraxie|dyspra[ck]tisch\w*|dyspra[ck]tic(?:us|i)|[\w-]*stoornis(?:sen)?|"
    r"developmental\s+coordination\s+disorder|hypermobiel|hypermobiele\s+gewrichten|hypermobiliteit\w*|"
    r"hyp(?:o|er)tonie|"
    r"(?:motorische?\s+|motoriek|bewegings|evenwichts|co[öo]rdinatie)-?(?:probleem|problemen|beperking|beperkingen|handicap))"
)
# "over" makes it information, "iemand" and "familie" make it about somebody else, "rond" and "die"
# belong to a professional: "een kinesitherapeut die rond DCD werkt"
_WORDS = r"(?:(?!(?:over|iemand|familie|gezin|geen|zonder|rond|die)\b)[\w-]+\s+)"
_FAMILY = r"(?:ouders?|broers?|broertje|zus|zusje|vader|moeder|papa|mama)"


def _diagnosis_pattern(shared_terms):
    """Return the word orders the shared pattern does not know, for its terms and those of this field."""
    term = rf"(?:{_FIELD_TERM}|" + "|".join(re.escape(t) for t in shared_terms) + ")"
    return "|".join((
        # "heeft een ouder of broer DCD" asks about the family
        rf"\b(?:heeft|hebben)\s+(?!(?:een|je|jouw|zijn|haar)\s+{_FAMILY}\b){_WORDS}{{0,6}}{term}\b",
        rf"\b(?:zijn|was|waren|blijkt|blijken|lijkt|lijken)\s+{_WORDS}{{0,2}}(?:dyspra[ck]tisch|hypermobiel)\b",
        rf"\b(?:blijkt|blijken|lijkt|lijken|schijnt|schijnen)\s+{_WORDS}{{0,2}}{term}\s+te\s+hebben\b",
        rf"\b(?:gaat\s+(?:\w+\s+)?om)\s+{_WORDS}{{0,2}}{term}\b", rf"\b{term}\s+verklaart\b",
        rf"\b(?:door|wegens|vanwege)\s+(?:(?:de|een|zijn|haar)\s+)?{term}\b",
        rf"\b{term}\s+(?:is|kan|kunnen)\s+(?:\w+\s+){{0,2}}(?:oorzaak|reden|verklaring)\b",
        rf"\b(?:typisch|(?:we|wij|ik)\s+vermoeden?)\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?:is|kan|zou|lijdt aan|wijst op|wijzen op|duidt op|lijkt op|denken aan|past bij)\s+"
        rf"{_WORDS}{{0,3}}{term}\b",
        rf"\b(?:teken|tekenen|signaal|signalen|vermoeden|sprake|kenmerk|kenmerken|symptoom|symptomen|"
        rf"aanwijzing|aanwijzingen)\s+(?:van|voor)\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?:risico|kans)\s+op\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?<!\bgeen )diagnose\s+(?:van\s+)?{term}\b",
        rf"\b(?<!\bmet )(?<!\bover )(?<!\bfamilie )(?<!\bouder )(?<!\bbroer )(?<!\bzus )(?<!\biemand )"
        rf"{term}\s+(?:heeft|hebben)\b",
        rf"\b{term}\s+is\s+wat\s+(?:\w+\s+){{1,3}}heeft\b",
        rf"\b(?:je|jouw|uw)\s+{_CHILD}\s+met\s+{_WORDS}{{0,2}}{term}\b",
        rf"\b(?:haar|hun|(?:door|met|ondanks)\s+zijn)\s+{term}\b",
        rf"\b{term}\s+(?:van|bij)\s+(?:je|jouw|uw|dit)\s+{_CHILD}\b",
        rf"\b(?:DCD-|(?:dyspra[ck]tische?|hypermobiele?)\s+){_CHILD}\b",
    ))


def _load_shared():
    """Return a fresh instance of the shared validator, set up for this skill."""
    spec = importlib.util.spec_from_file_location("psychomotor_therapist_shared_rules", SHARED_VALIDATOR)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)

    shared.set_skill("psychomotor-therapist")

    # both shared patterns stay whole, but for the places of PLACE_WORDS; this skill only adds alternatives
    shared_words = "|".join(PLACE_WORDS.get(pattern, pattern) for pattern in shared.BANNED_PARENT_PATTERNS)
    own_words = "|".join(
        CLUMSY_PATTERNS + SPORTY_PATTERNS + WEAK_PATTERNS + WEIGHT_PATTERNS
        + DELAY_PATTERNS + COMPARISON_PATTERNS + NORM_PATTERNS
    )
    shared.BANNED_RE = re.compile(rf"(?i)\b(?:{shared_words}|{own_words})\b")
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
