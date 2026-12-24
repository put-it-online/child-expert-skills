#!/usr/bin/env python3
"""Validate the advice rules, signal rules and sources of the developmental-psychologist skill.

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
# "voor je kind is wachten moeilijk" is about waiting, "elk kind" is about no one child
_CHILD_NAMED = rf"(?:(?<!\bvoor )(?:je|jouw|uw|jullie|het|dit)\s+(?:\w+\s+)?{_CHILD})"
_THIS_CHILD = rf"(?:{_CHILD_NAMED}|hij|zij|ze)"
_IS_ONE = r"(?:is|was|lijkt|blijkt|schijnt|blijft|wordt|werd|oogt)"
_IS = rf"(?:{_IS_ONE}|zijn|waren|lijken|blijken|schijnen|blijven|worden|werden|ogen)"
_CAN_ONE = r"(?:kan|kon|zal|zou)"
_CAN = rf"(?:{_CAN_ONE}|kunnen|konden|zullen|zouden)"
# "je kind kan moeilijk stoppen" and "kan moeilijk doen wat je vraagt" say what is hard and may stand
_BE = r"(?:zijn|worden|reageren|overkomen|doen(?!\s+wat\b)|uit\s+de\s+hoek\s+komen)"
_ACTS = (
    r"(?:doet|doen|reageert|reageren|speelt|spelen|praat|praten|"
    r"(?:gedraagt|gedragen|gedroeg|voelt|voelen|voelde)\s+zich)"
)
# degree, time and place; "niet" is left out: "je kind is niet stout" may stand
_MIDDLE = (
    r"(?:(?:een\s+beetje|wat|iets|erg|heel|zeer|zo|te|nogal|vrij|best|wel|echt|ook|nog|nu|al|altijd|vaak|soms|"
    r"eens|meestal|gewoon|misschien|toch|snel|duidelijk|van\s+nature|thuis|buiten|vandaag|gisteren|"
    r"regelmatig|dikwijls|steeds|weer|opnieuw|een\s+tijdje?|(?:de\s+)?laatste\s+(?:tijd|dagen|weken|maanden)|"
    r"(?:op|in|aan|bij|met|tijdens)\s+(?:(?:de|het|een|zijn|haar)\s+)?\w+)\s+){0,4}"
)


def _said_of_child(word, child=_THIS_CHILD, verb=_IS, can=_CAN):
    """Return the word orders in which a word is said of the child: main, inverted and subordinate clause."""
    return (
        rf"{child}\s+{verb}\s+{_MIDDLE}{word}",
        rf"{verb}\s+{child}\s+{_MIDDLE}{word}",
        rf"{child}\s+{_MIDDLE}{word}\s+{verb}",
        rf"{word}\s+{verb}\s+{child}",
        rf"{child}\s+{can}\s+{_MIDDLE}{word}\s+{_BE}",
        rf"{can}\s+{child}\s+{_MIDDLE}{word}\s+{_BE}",
    )


def _trait_patterns(trait, inflected):
    """Return the ways an adjective labels the child or its behaviour; inflected is its form with -e."""
    return (
        *_said_of_child(trait),
        rf"{_THIS_CHILD}\s+{_ACTS}\s+{_MIDDLE}{trait}",
        rf"{_CHILD}\s+(?:{_IS}|{_ACTS})\s+{_MIDDLE}\w+\s+(?:en|maar)\s+{_MIDDLE}{trait}",
        rf"{_CHILD}\s+(?:dat|die)\s+{_MIDDLE}{trait}\s+{_IS}",
        rf"(?:{trait}|{inflected})\s+(?:\w+\s+)?(?:{_CHILD}|gedrag|bui(?:en)?|karakter|type|trekken|trekjes|"
        r"neigingen)",
    )


TRAIT_PATTERNS = _trait_patterns(
    r"(?:agressie(?:f|ver)|verwend(?:er)?|manipulatie(?:f|ver)|stout(?:er)?|lui(?:er)?|ondeugend(?:er)?|"
    r"ongehoorza(?:am|mer)|onhandelba(?:ar|arder)|onopgevoed|brut(?:aal|aler)|asociaal|koppig(?:er)?|gemeen|"
    r"egoïstisch(?:er)?|overgevoelig(?:er)?|kinderachtig(?:er)?|aanstellerig|onrijp|onvolwassen|"
    r"ongeconcentreerd(?:er)?|labiel|gestoord|hysterisch(?:er)?|kleinzerig(?:er)?|dom(?:mer)?)",
    r"(?:agressieve|verwende|manipulatieve|stoute|luie|ondeugende|ongehoorzame|onhandelbare|onopgevoede|"
    r"brutale|asociale|koppige|gemene|egoïstische|overgevoelige|kinderachtige|aanstellerige|onrijpe|"
    r"ongeconcentreerde|labiele|gestoorde|hysterische|kleinzerige|domme)",
)
LABEL_PATTERNS = (
    rf"agressi(?:e|viteit)\s+(?:van|bij)\s+(?:je|jouw|uw|het|dit)\s+{_CHILD}",
    r"(?:zijn|haar|hun)\s+(?:agressi(?:e|viteit)|luiheid|verwendheid)", r"agressieproble(?:em|men)",
    r"verwend\s+nest", rf"{_THIS_CHILD}\s+manipule(?:ert|ren)",
    r"stouteri(?:k|ken)", r"stouterds?", r"luiaards?", r"luieri(?:k|ken)", r"bangeri(?:k|ken)",
    r"angstha(?:as|zen)", r"lafaards?", r"huilebalk(?:en)?", r"zeur(?:kous|kousen|piet|pieten|pot|potten)",
    r"lastpa(?:k|kken)", r"lastpost(?:en)?", r"treuzelaars?", r"wildebras(?:sen)?", r"kort\s+lontje",
    # "blaas een watje over de tafel" may stand
    *_said_of_child(r"een\s+watje"),
    # a reason for behaviour that blames the child; "je kind vraagt aandacht" may stand
    r"negatieve\s+aandacht", r"om\s+aandacht\s+te\s+(?:krijgen|trekken|vragen)", r"voor\s+de\s+aandacht",
    r"aandachts?(?:zoeker|trekker)s?", r"drift(?:kop|koppen|kikkers?)", r"heethoofd(?:en)?", r"pestkop(?:pen)?",
    r"druktemakers?", r"eenza(?:at|ten)", r"aansteller(?:s|ij)?",
    r"stel(?:t|len)\s+zich\s+(?:\w+\s+){0,2}aan(?!\s+(?:de|het|een)\b)",
    rf"(?:probleem|zorgen?|risico)-?{_CHILD}", r"probleemgedrag",
    r"(?:emotioneel|mentaal|sociaal|psychisch)\s+(?:\w+\s+)?(?:zwak|zwakker|labiel|onrijp|onvolwassen|gestoord|"
    r"jonger)",
    # "je kind is vaak angstig" says how it feels and may stand
    rf"angstige?\s+(?:{_CHILD}|aangelegd|type|karakter)",
)

# words that are mostly said of a day, a room or a task: a label only for the child itself, and
# "moeilijk te troosten" and "druk bezig" may stand
_NO_LABEL = r"(?!\s+(?:(?:\w+\s+){0,3}te|bezig|doende|aan\s+het|in\s+de\s+weer|voor)\b)"
_HARD = (
    r"(?:moeilijk(?:er)?|lastig(?:er)?|druk(?:ker)?|vervelend(?:er)?|raar|zwak(?:ker)?|gek(?!\s+(?:op|van)\b))"
    + _NO_LABEL
)
HARD_CHILD_PATTERNS = (
    *_said_of_child(_HARD, rf"(?:{_CHILD_NAMED}|hij|zij)"),
    # "ze" with a plural verb is mostly about things: "overgangen helpen, ook als ze lastig zijn"
    *_said_of_child(_HARD, "ze", _IS_ONE, _CAN_ONE),
    rf"{_CHILD_NAMED}\s+{_IS}\s+{_MIDDLE}\w+\s+(?:en|maar)\s+{_MIDDLE}{_HARD}",
    rf"{_THIS_CHILD}\s+(?:doet|doen)\s+{_MIDDLE}(?:moeilijk|lastig){_NO_LABEL}",
    r"(?:moeilijk|lastig|druk|vervelend|raar|zwak)\s+(?:kind(?:je)?|ventje|karakter|type)",
    rf"(?:moeilijke|lastige|drukke|vervelende|rare|zwakke)\s+(?:{_CHILD}|ventjes|types?|karakters?)",
    r"(?:moeilijke|lastige|slechte)\s+(?:in)?(?:slapers?|eters?|luisteraars?)",
)

_YOU = r"(?:je|jij|jullie|u)"
_YOUR = r"(?:je|jouw|jullie|uw)"
_NOT = r"(?<!\bniet )(?<!\bnooit )"
_NO_DENIAL = r"(?!(?:niet|niets|nooit|geen)\b)"
_PARENTS = r"(?:(?:de|zijn|haar)\s+)?(?:ouders?|mama|papa|moeder|vader)"
_FAULT = (
    r"(?:streng|toegeeflijk|soepel|zacht|bezorgd|beschermend|ongeduldig|boos|druk|hard|kwaad|gespannen|"
    r"weinig|veel|vaak|snel)"
)
BLAME_PATTERNS = (
    rf"{_NOT}door\s+(?:{_YOUR}|de)\s+(?:\w+\s+)?opvoeding", rf"{_YOUR}\s+opvoeding\s+{_IS}",
    r"opvoeding\s+(?:is|was)\s+(?:\w+\s+){0,2}(?:oorzaak|reden|schuld)",
    rf"lig(?:t|gen)\s+(?:(?!niet\b|nooit\b)\w+\s+)?aan\s+(?:(?:{_YOUR}|de)\s+(?:\w+\s+)?opvoeding|jou|jullie|jezelf)",
    r"opvoed(?:ings)?(?:probleem|problemen|fout|fouten)",
    rf"{_NOT}{_YOUR}\s+(?:eigen\s+)?(?:schuld|fout)",
    r"(?:komt|kwam)\s+(?:(?!niet\b|nooit\b)\w+\s+){0,2}door\s+(?:jou|jullie)",
    rf"{_NOT}door\s+{_YOUR}\s+(?:\w+\s+)?(?:scheiding|ruzies?|werk|stress|gedrag|aanpak|reacties?)",
    rf"schuld\s+(?:ligt|is)\s+(?:{_NO_DENIAL}\w+\s+)?(?:bij|van)\s+(?:jou|jullie|jezelf|{_PARENTS})",
    rf"{_YOU}\s+(?:bent|was|zijn|waren|reageert|reageren)\s+(?:{_NO_DENIAL}\w+\s+){{0,3}}te\s+{_FAULT}",
    rf"ouders?\s+(?:die\s+)?(?:(?:is|zijn|reageert|reageren)\s+)?te\s+{_FAULT}",
    r"voed(?:t|en)?\s+(?:\w+\s+){1,4}(?:te\s+\w+|verkeerd|slecht|fout)\s+op",
    r"(?:te\s+\w+|verkeerd|slecht|fout)\s+opvoed(?:t|en)?",
    rf"{_YOU}\s+(?:doet|doen|pakt|pakken)\s+(?:het|dit|dat|iets)\s+(?:{_NO_DENIAL}\w+\s+)?(?:verkeerd|fout|slecht)",
    rf"(?:heb|hebt|hebben)\s+{_YOU}\s+(?:{_NO_DENIAL}\w+\s+){{0,3}}veroorzaakt",
    rf"{_YOU}\s+(?:heb|hebt|hebben)\s+(?:{_NO_DENIAL}\w+\s+){{0,3}}veroorzaakt",
    rf"{_YOU}\s+(?:geeft|geven)\s+(?:altijd|steeds|telkens|overal)\s+toe",
    rf"{_YOU}\s+(?:stelt|stellen)\s+(?:\w+\s+)?(?:geen|weinig|onvoldoende)\s+(?:grenzen|regels)",
    r"mist\s+(?:\w+\s+){0,2}(?:structuur|grenzen|regels)",
    rf"{_YOU}\s+te\s+{_FAULT}\s+(?:bent|was|zijn|waren|reageert|reageren)",
    rf"{_YOU}\s+(?:bent|was|zijn|waren)\s+(?:\w+\s+)?(?:inconsequent|(?:niet|onvoldoende|weinig)\s+(?:(?!te\b)\w+\s+)?"
    r"(?:consequent|streng|duidelijk|geduldig|beschikbaar))",
    r"te\s+(?:snel|vaak|veel|gemakkelijk)\s+toe(?:geeft|geven)?",
    rf"{_YOU}\s+verwen(?:t|nen)", r"heb(?:t|ben)?\s+(?:\w+\s+){1,6}verwend",
    r"te\s+weinig\s+(?:aandacht|tijd|grenzen|structuur|liefde|regels|warmte)",
    rf"{_YOU}\s+(?:had|hadden)\s+(?:\w+\s+){{0,4}}moeten", rf"(?:had|hadden)\s+{_YOU}\s+(?:\w+\s+){{0,4}}moeten",
    r"moet(?:en)?\s+(?:\w+\s+){0,2}(?:strenger|consequenter|geduldiger|duidelijker|harder)",
    r"te\s+(?:veel|vaak)\s+ruzie",
    rf"{_NOT}te\s+(?:veel|vaak|lang)\s+(?:\w+\s+){{0,3}}"
    r"(?:scherm(?:en|tijd)?|tablet|gsm|gamen|games|tv|televisie)",
    r"(?:gamet|gamede)\s+(?:\w+\s+)?te\s+(?:veel|vaak|lang)",
)

_PEERS = (
    r"(?:(?:de|het|zijn|haar|hun|je|jouw|een|alle|veel)\s+)?"
    r"(?:(?:rest|meerderheid|helft)\s+van\s+(?:de|zijn|haar|hun)\s+)?(?:(?:meeste|andere|gemiddelde|overige)\s+)?"
    r"(?:klas|klasgeno(?:ot|ten|otje|otjes)|kinderen|kleuters|peuters|leerling(?:en)?|vrienden|vriendjes|"
    r"(?:(?:grote|kleine|oudere|jongere)\s+)?(?:broers?|broertjes?|zus|zussen|zusjes?)|"
    r"(?:(?:een|elk|je|jouw)\s+ander|(?:een|het)\s+gemiddeld)e?\s+kind|anderen|rest)"
)
_GROUP = r"(?:meeste|andere|alle)\s+(?:kinderen|kleuters|peuters|leerlingen)"
# the others as the subject: "de klas zit beter stil"
_OTHERS = rf"(?:(?:de\s+)?(?:rest\s+van\s+de\s+)?klas|\w*klasgeno(?:ten|otjes)|broer(?:tje)?|zus(?:je)?|{_GROUP})"
_DOES = (
    r"(?:slaapt|slapen|sliep|sliepen|zit|zitten|zat|wacht|wachten|luistert|luisteren|speelt|spelen|huilt|huilen|"
    r"doet|doen|deed|kan|kon|kunnen|konden|gedraagt|gedragen)"
)
_COMPARED = (
    r"(?:trager|slechter|moeilijker|minder|meer|beter|sneller|vlotter|vaker|langer|korter|rustiger|"
    r"drukker|banger|bozer|vroeger|eerder|later)"
)
_AS_MUCH = (
    r"(?:goed|snel|traag|vlot|vaak|lang|kort|veel|weinig|graag|diep|bang|boos|blij|rustig|stil|druk|sociaal|"
    r"zelfstandig)"
)
COMPARISON_PATTERNS = (
    rf"\w+er\s+dan\s+{_PEERS}", rf"{_COMPARED}\s+(?:[\w-]+\s+){{1,3}}dan\s+{_PEERS}",
    rf"(?:(?:vergeleken|in\s+vergelijking)\s+met|ten\s+opzichte\s+van|in\s+tegenstelling\s+tot|anders\s+dan)\s+{_PEERS}",
    rf"{_OTHERS}\s+{_DOES}\s+(?:\w+\s+){{0,3}}{_COMPARED}",
    rf"(?:broer(?:tje)?|zus(?:je)?|klasgeno(?:ten|otjes)|andere\s+(?:kinderen|kleuters|peuters|leerlingen))\s+{_IS}\s+"
    rf"(?:\w+\s+){{0,3}}(?:{_COMPARED}|niet\s+zo)",
    # "de meeste kinderen hebben al eens een moeilijke week" may stand
    rf"(?:broer(?:tje)?|zus(?:je)?|klas)\s+{_DOES}\s+(?:\w+\s+){{0,3}}al(?!\s+eens\b)",
    rf"(?:{_GROUP}|klasgeno(?:ten|otjes))\s+(?!die\b|dat\b)(?:\w+\s+){{1,5}}al"
    r"(?!\s+(?:eens|de|het|hun|wat|doende)\b)",
    rf"{_GROUP}\s+(?:\w+\s+){{0,2}}kunnen\s+(?:dit|dat)",
    rf"(?:zo|even)\s+{_AS_MUCH}\s+(?:\w+\s+){{0,3}}als\s+{_PEERS}",
    r"niet\s+mee\s+(?:kan\s+)?(?:met|in)\s+de\s+(?:rest\s+van\s+de\s+)?klas",
    rf"\w+ste\s+(?:{_CHILD}\s+)?van\s+(?:de|zijn|haar)\s+(?:klas|groep|school|kinderen)",
    r"leeftijdsgenootjes?", r"leeftijdgeno(?:ot|ten|otjes?)",
    r"iedereen\s+(?:in\s+(?:de|zijn|haar)\s+klas\s+)?(?:kan|kon)\s+(?:dit|dat|het)\s+al",
    r"(?:kan|kon)\s+iedereen\s+(?:dit|dat|het)\s+al",
)

_AGE = r"(?:zijn|haar|hun|deze|die)\s+leeftijd"
NORM_PATTERNS = (
    r"(?:onder|boven|beneden)\s+(?:het|de)\s+(?:\w+\s+)?\w*gemiddelde?",
    r"\w+er(?:\s+\w+){0,2}\s+dan\s+(?:het\s+)?(?:gemiddelde?|normaal|verwacht)",
    r"(?:boven|beneden|onder)gemiddelde?", r"abnorma(?:al|le)", r"niet\s+normaal", r"anders\s+dan\s+(?:normaal|verwacht)",
    rf"voor\s+{_AGE}\s+(?:{_IS}|{_DOES})",
    r"(?:traag|weinig|veel|vaak|jong|klein|groot|snel|vroeg|laat|lang|kort|bang|boos|druk|onrustig|slecht|goed)"
    rf"\s+voor\s+{_AGE}",
    rf"(?:ongewoon|uitzonderlijk|vreemd|laat|vroeg|veel|weinig|vaak|lang|kort|bang|boos|druk|onrustig)"
    rf"\s+voor\s+een\s+{_CHILD}\s+van",
    rf"als\s+een\s+(?:\w+\s+)?(?:jonger|ouder)e?\s+{_CHILD}", rf"(?:als|zoals)\s+een\s+{_CHILD}\s+van\s+\w+",
    rf"op\s+{_AGE}\s+(?:\w+\s+){{0,5}}(?:al(?!\s+eens\b)|niet\s+meer)",
    rf"(?:een|elk|elke)\s+{_CHILD}\s+van\s+\w+\s+(?:jaar\s+)?(?:slaapt|moet|hoort|(?:\w+\s+){{1,3}}niet\s+meer)",
    rf"{_THIS_CHILD}\s+{_IS}\s+{_MIDDLE}te\s+(?:oud|groot|jong)\s+om", r"leeftijdsadequaat",
    # "je kind is te bang om alleen te slapen" may stand
    rf"{_CHILD_NAMED}\s+{_IS}\s+{_MIDDLE}(?:veel\s+)?te\s+"
    r"(?:gevoelig|bang|angstig|boos|verlegen|aanhankelijk|stil|onrustig|afhankelijk)(?!\s+om\b)",
    r"(?:huilt|huilen|piekert|piekeren|roept|roepen)\s+(?:\w+\s+)?te\s+(?:veel|vaak|lang)",
    r"ontwikkelings(?:vertraging|achterstand)\w*", r"(?:vertraagde|trage)\s+(?:\w+\s+)?ontwikkeling",
    r"ontwikkeling\s+(?:van\s+(?:\w+\s+){1,3})?(?:is|lijkt|verloopt|gaat)\s+(?:\w+\s+){0,2}(?:vertraagd|traag|trager)",
    r"ontwikkel(?:t|en)\s+zich\s+(?:\w+\s+){0,2}(?:traag|trager|laat|later|minder)",
    r"(?:(?:kinderen|kleuters|peuters)\s+van\s+\w+(?:\s+jaar)?|\w+jarigen?)\s+(?:kan|kunnen)\s+(?:\w+\s+){0,3}al",
    r"(?:zou|zouden)\s+(?:\w+\s+){0,3}moeten\s+kunnen(?!\s+\w)",
    r"(?:hoort|horen)\s+(?:\w+\s+){0,4}te\s+(?:kunnen|slapen|wachten|luisteren|zitten|spelen|delen|gehoorzamen|zijn)",
    r"(?:slaapt|slapen|sliep)\s+(?:\w+\s+){0,2}te\s+(?:weinig|kort|veel|lang)",
)

# the shared patterns, without a text on bedtime ("ga niet te laat naar bed") and without a place
# ("je kind blijft achter je staan")
PLACE_WORDS = {
    r"(?:loopt|is|blijft|ligt|zit|staat)\s+(?:\w+\s+){0,3}achter(?!\s+(?:de|het|een)\b)":
        r"(?:loopt|is|blijft|ligt|zit|staat)\s+(?:\w+\s+){0,3}achter"
        r"(?!\s+(?:de|het|een|jou|jullie|mama|papa|elkaar|je(?!\s+ander))\b)",
    "te laat": r"te laat(?!\s+(?:(?:naar|in)\s+bed|(?:gaan\s+|in\s+)?slapen|in\s+slaap|op\s+de\s+avond)\b)",
}

_FIELD_TERM = (
    r"(?:ADHD(?:['’]?ers?|-(?:type|diagnose|gedrag))?|ADD|ODD|OCD|PTSS|HSP|autist(?:en)?|autisme(?:spectrum)?|"
    r"[\w-]*stoornis(?:sen)?|\w*depressies?|trauma(?:['’]?s)?|faalangst|\w*fobie(?:ën)?|\w*verslaving(?:en)?|"
    r"(?:verlatings|scheidings)angst|anorexia|boulimia|psychoses?|schizofrenie|burn-?outs?|(?:selectief\s+)?mutisme|hyperactiviteit|hoogsensitiviteit|hooggevoeligheid|"
    r"(?:gedrags|aandachts|concentratie|angst|hechtings|psychische?\s+|emotionele?\s+|sociale?\s+)-?proble(?:em|men))"
)
CONDITION_PATTERNS = _trait_patterns(
    r"(?:autistisch|depressie(?:f|ver)|faalangstig(?:er)?|getraumatiseerd|hoogsensitie(?:f|ver)|"
    r"(?:hoog|hyper)gevoelig(?:er)?|\w*verslaafd|hyper(?:-?actie(?:f|ver))?|bipolair|(?:psychisch|geestelijk)\s+ziek|"
    r"su[iï]cidaal|psychotisch)",
    r"(?:autistische|depressieve|faalangstige|getraumatiseerde|hoogsensitieve|(?:hoog|hyper)gevoelige|bipolaire|\w*verslaafde|"
    r"hyper-?actieve|su[iï]cidale|psychotische)",
)
# "over" makes it information, "iemand" and "familie" make it about somebody else, "bij", "voor", "rond"
# and "die" belong to a professional: "een psycholoog die rond trauma werkt"
_WORDS = r"(?:(?!(?:over|iemand|familie|gezin|geen|zonder|rond|die|bij|voor)\b)[\w-]+\s+)"
_FAMILY = r"(?:ouders?|broers?|broertje|zus|zusje|vader|moeder|papa|mama)"


def _diagnosis_pattern(shared_terms):
    """Return the word orders the shared pattern does not know, for its terms and those of this field."""
    term = rf"(?:{_FIELD_TERM}|" + "|".join(re.escape(t) for t in shared_terms) + ")"
    conditions = "|".join(CONDITION_PATTERNS)
    return "|".join((
        rf"\b(?:{conditions})\b",
        # "heeft een ouder of broer faalangst" asks about the family
        rf"\b(?:heeft|hebben|had|hadden|vertoont|vertonen|toont|tonen)\s+"
        rf"(?!(?:een|je|jouw|zijn|haar)\s+{_FAMILY}\b){_WORDS}{{0,6}}{term}\b",
        rf"\b(?:blijkt|blijken|lijkt|lijken|schijnt|schijnen)\s+{_WORDS}{{0,3}}{term}\s+te\s+hebben\b",
        rf"\b(?:gaat\s+(?:\w+\s+)?om)\s+{_WORDS}{{0,2}}{term}\b", rf"\b{term}\s+verklaart\b",
        rf"\b(?:door|wegens|vanwege)\s+(?:(?:de|een|zijn|haar)\s+)?{term}\b",
        rf"\b{term}\s+(?:is|kan|kunnen)\s+(?:\w+\s+){{0,2}}(?:oorzaak|reden|verklaring)\b",
        rf"\b(?:typisch|(?:we|wij|ik)\s+vermoeden?)\s+{_WORDS}{{0,2}}{term}\b",
        # "een psycholoog kan helpen bij faalangst" may stand
        rf"\b(?:kan|kunnen|zou|zouden)\s+{_WORDS}{{0,4}}{term}\s+(?:zijn|hebben|kunnen)\b",
        rf"\b(?:is|zijn|lijdt\s+aan|wijst\s+op|wijzen\s+op|duidt\s+op|duiden\s+op|lijkt\s+op|lijken\s+op|"
        rf"denken\s+aan|past\s+bij|passen\s+bij)\s+{_WORDS}{{0,3}}{term}\b",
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
        rf"\b(?:ADHD|ADD|autisme|trauma)-{_CHILD}\b",
    ))


def _load_shared():
    """Return a fresh instance of the shared validator, set up for this skill."""
    spec = importlib.util.spec_from_file_location("developmental_psychologist_shared_rules", SHARED_VALIDATOR)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)

    shared.set_skill("developmental-psychologist")

    # both shared patterns stay whole, but for the words of PLACE_WORDS; this skill only adds alternatives
    shared_words = "|".join(PLACE_WORDS.get(pattern, pattern) for pattern in shared.BANNED_PARENT_PATTERNS)
    own_words = "|".join(
        TRAIT_PATTERNS + LABEL_PATTERNS + HARD_CHILD_PATTERNS + BLAME_PATTERNS + COMPARISON_PATTERNS + NORM_PATTERNS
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
