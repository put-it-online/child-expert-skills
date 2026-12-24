#!/usr/bin/env python3
"""Validate the advice rules, signal rules and sources of the giftedness-specialist skill.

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
# "elk kind" is about no one child; "betekent niet dat je kind lui is" and "je hoeft niet te weten of je kind
# hoogbegaafd is" may stand
_CHILD_NAMED = rf"(?:(?:je|jouw|uw|jullie|mijn|ons|onze|het|dit)\s+(?:\w+\s+)?{_CHILD})"
_THIS_CHILD = rf"(?:(?<!\bniet dat )(?<!\bniet te weten of )(?:{_CHILD_NAMED}|hij|zij|ze))"
_IS = (
    r"(?:is|was|lijkt|blijkt|schijnt|blijft|wordt|werd|oogt|klinkt|zijn|waren|lijken|blijken|schijnen|blijven|worden|"
    r"werden|ogen|klinken)"
)
_CAN = r"(?:kan|kon|zal|zou|moet|moest|kunnen|konden|zullen|zouden|moeten|moesten)"
# said to the child itself: "zeg maar: wat ben je slim"
_YOU = r"(?:je|jij|jullie)"
_ARE = r"(?:ben|bent|was|zijn|waren|lijkt|lijk|wordt|word|blijft|blijf)"
# degree, time and place; "niet" is left out: "je kind is niet lui" may stand
_MIDDLE = (
    r"(?:(?:een\s+beetje|wat|iets|erg|heel|hele|zeer|zo|te|nogal|vrij|best|wel|echt|ook|nog|nu|al|altijd|vaak|soms|"
    r"meestal|gewoon|misschien|waarschijnlijk|vermoedelijk|mogelijk|zeker|toch|duidelijk|bijzonder|uitzonderlijk|"
    r"ongelooflijk|enorm|uitermate|behoorlijk|ontzettend|opvallend|verbazend|ongewoon|razend|dus|eigenlijk|vast|nu\s+eenmaal|wel\s*eens|allebei|allemaal|van\s+nature|thuis|"
    r"(?:op|in|aan|bij|met|voor|volgens|zonder)\s+(?:(?:de|het|een|zijn|haar)\s+)?\w+)\s+){0,4}"
)
_BE = r"(?:kunnen\s+)?(?:zijn|worden)"
# "het" alone can be the child or a thing: "omdat het slim is" labels, "dat het slim is om te vragen" and
# the child's own words, "je kind zegt dat het dom is", may stand
_BECAUSE_IT = r"(?:omdat|doordat|want|als|of|hoewel|wanneer|(?<!\bniet )(?<!\bzegt )(?<!\bdenkt )(?<!\bvindt )dat)\s+het"
_NO_THING = r"(?!\s+(?:om|dat|te)\b)"


def _said_of_child(word):
    """Return the word orders in which a word is said of the child: main, inverted and subordinate clause."""
    return (
        rf"{_THIS_CHILD}\s+{_IS}\s+{_MIDDLE}{word}",
        rf"{_IS}\s+{_THIS_CHILD}\s+{_MIDDLE}{word}",
        rf"{_THIS_CHILD}\s+{_MIDDLE}{word}\s+{_IS}",
        rf"{word}\s+{_IS}\s+{_THIS_CHILD}",
        rf"{_THIS_CHILD}\s+{_CAN}\s+{_MIDDLE}{word}\s+{_BE}",
        rf"{_CAN}\s+{_THIS_CHILD}\s+{_MIDDLE}{word}\s+{_BE}",
        rf"{_CHILD},?\s+(?:dat|die)\s+{_MIDDLE}{word}\s+{_IS}",
        rf"{word},\s+dat\s+{_IS}\s+{_THIS_CHILD}", rf"wat\s+{_IS}\s+het\s+{_MIDDLE}{word}{_NO_THING}",
        rf"{_BECAUSE_IT}\s+{_MIDDLE}{word}\s+{_IS}{_NO_THING}", rf"want\s+het\s+{_IS}\s+{_MIDDLE}{word}{_NO_THING}",
        rf"{_YOU}\s+{_ARE}\s+{_MIDDLE}{word}",
        rf"{_ARE}\s+{_YOU}\s+{_MIDDLE}{word}",
    )


def _trait_patterns(trait, inflected):
    """Return the ways an adjective labels the child; inflected is its form with -e."""
    return (
        *_said_of_child(trait),
        *_said_of_child(rf"een\s+(?:hele?\s+)?{inflected}(?!\s+\w)"),
        rf"{_CHILD}\s+{_IS}\s+{_MIDDLE}(?:\w+,\s+){{0,3}}\w+,?\s+(?:en|maar)\s+{_MIDDLE}{trait}",
        # "vrolijk, slim en grappig", but not "klaar, knap!"
        rf"{_CHILD}\s+{_IS}\s+{_MIDDLE}(?:\w+,\s+){{1,3}}{trait}(?=,|\s+en\b)",
        rf"{_CHILD_NAMED},\s+{trait}\s+als\b", rf"{_THIS_CHILD}\s+komt\s+{_MIDDLE}{trait}\s+over",
        rf"(?:vindt?|vinden|noemt|noemen)\s+{_CHILD_NAMED}\s+{_MIDDLE}{trait}",
        # "de slimme kleuter", "een slimme jonge kleuter", "slimme koppen", but not "hoe slim je kind"
        rf"(?:{trait}|{inflected})\s+(?:(?!(?:je|de|die|deze|we|ze)\b)\w+e\s+)?(?:{_CHILD}|kop(?:je|pen|pies)?|meid(?:en)?|bol(?:len)?|"
        r"types?|baasjes?|hoofd|brein|trekken|trekjes|houding|gedrag)",
    )


# "slim aangepakt" and "slim te werk gegaan" are about a step, "knap lastig" is about a task; a bare
# "Slim!" can be about either and is left to the rules
_NO_STEP = (
    r"(?!\s+(?:te\s+werk|bezig|aangepakt|gedaan|bedacht|gevonden|opgelost|gezien|gekozen|begonnen|"
    r"lastig|moeilijk|vervelend|moe)\b)"
)
_SMART = (
    r"(?:\w*(?:slim(?:mer)?|intelligent(?:er)?)|hoog\s+intelligent|knap(?:per)?|pienter(?:der)?|schrander(?:der)?|snugger(?:der)?|"
    r"briljant(?:er)?|geniaal|genialer|getalenteerd(?:er)?|talentvol(?:ler)?|talentrijk(?:er)?|begiftigd|vroegrijp|voorlijk|"
    r"bijdehand(?:er)?|uitzonderlijk(?!\s+\w)|(?:cognitief|verstandelijk)\s+(?:(?:erg|heel|zeer|zo)\s+)?sterk)"
    + _NO_STEP
)
SMART_PATTERNS = (
    *_trait_patterns(
        _SMART,
        r"(?:\w*(?:slimme|intelligente)|knappe|pientere|schrandere|snuggere|briljante|geniale|getalenteerde|"
        r"talentvolle|talentrijke|begiftigde|vroegrijpe|voorlijke|bijdehande|uitzonderlijke?)",
    ),
    rf"{_SMART}\s+van\s+(?:je|jou|jullie|hem|haar)",
    # "dit zegt niets over hoe slim je kind is" may stand
    rf"(?<!\bover )(?<!\bniet )hoe\s+{_SMART}\s+(?:(?:{_THIS_CHILD}|{_YOU})\s+(?:{_IS}|{_ARE})|{_ARE}\s+{_YOU}|het\s+{_IS}{_NO_THING})",
    r"(?:slim|knap|intelligent|pienter|schrander)ste",
    r"(?:maak(?:t|te|ten)?|maken|word(?:t|en)?)\s+(?:\w+\s+){0,3}(?:slimmer|knapper|intelligenter|begaafder)",
    # "je maakt slim gebruik van de tijd" may stand
    r"(?:maak(?:t|te|ten)?|maken)\s+(?:\w+\s+){0,3}(?:slim|intelligent)(?!\s+gebruik)",
    r"(?<!\bover )(?<!\brond )cognitief\s+sterke?", rf"(?:sterke?|snelle?|vlugge?)\s+(?:{_CHILD}|lezers?|rekenaars?|denkers?|leerders?)",
    r"(?:vlotte?|vroege?|goede?|uitstekende?)\s+(?:leerling(?:en)?|lezers?|rekenaars?|denkers?|leerders?|bloeiers?)",
    r"(?:snel|vlug)\s+van\s+begrip", r"bijdehandjes?", r"knapperds?",
    r"plusleerling(?:en)?", r"plussers?", r"snelleerders?",
)

_NO_NEED = r"(?!(?:-\w+)?\s+is\s+niet\s+nodig)"
_GIFT = r"(?:slimheid|intelligentie|\w*talent(?:en)?|luiheid|(?:volle\s+)?potentieel|capaciteiten)"
_HAS = r"(?:heeft|hebben|had|hadden|toont|tonen|bezit|bezitten)"
_A_GIFT = (
    r"(?:\w+\s+){0,3}(?:\w*talent(?:en)?|aanleg|(?:hoge|veel)\s+(?:\w+\s+)?intelligentie|\w*potentieel|hersen(?:s|en)|gave\s+voor|"
    r"(?:goed|helder|scherp|sterk|uitzonderlijk)\s+(?:verstand|brein)|(?:sterk|uitzonderlijk|fotografisch)\s+geheugen|"
    r"hoog\s+(?:\w+\s+)?(?:leer)?vermogen)"
)
ABILITY_PATTERNS = (
    # "je hebt geen IQ-test nodig" may stand
    rf"(?<!\bgeen )(?<!\bzonder )(?:IQ|intelligentiequoti[eë]nt){_NO_NEED}(?:['’]?s|-\w+)?",
    rf"(?:zijn|haar|hun)\s+{_GIFT}", rf"{_GIFT}\s+van\s+{_CHILD_NAMED}",
    rf"{_THIS_CHILD}\s+{_HAS}\s+{_A_GIFT}", rf"{_HAS}\s+{_THIS_CHILD}\s+{_A_GIFT}", rf"{_THIS_CHILD}\s+{_A_GIFT}\s+{_HAS}",
    rf"\w*talent(?:en)?\s+{_HAS}\s+{_THIS_CHILD}", *_said_of_child(r"een\s+geboren\s+\w+"),
    *_said_of_child(r"een\s+(?:\w+\s+){0,2}(?:\w*talent|kei|krak|topper|kanjer|professor(?:tje)?|expert|ster)"),
    # "projecttalent.be" is a website for parents
    r"(?!project)\w+talent(?:en)?", r"wat\s+een\s+talent", r"in\s+(?:zijn|haar|hun)\s+mars", rf"{_CHILD_NAMED}\s+schitter(?:t|en)",
    r"(?:top|hoog)presteerders?", r"topleerling(?:en)?", r"(?:hoog|hoge|hoger)\s+(?:score\s+)?op\s+(?:de|een)\s+intelligentietest",
    r"wonderkind(?:eren|je|jes)?", r"genie(?:ën|tjes?)?", r"bolleb(?:oos|ozen|oosjes?)", r"slimmeri(?:k|ken|kje|kjes)", r"slimmerds?",
    r"\w+wonder(?:s|tjes?)?", r"\w*(?:wiskunde|reken|talen|taal)knobbels?", r"whizz?-?kids?", r"uitblinkers?",
    r"blink(?:t|en)\s+(?:\w+\s+)?uit", r"uitblink(?:t|en)", r"hoogvliegers?", r"studiebol(?:len)?", r"einsteins?",
    r"laatbloeiers?",
)

_PEERS = (
    r"(?:(?:de|het|zijn|haar|hun|je|jouw|een|alle|veel)\s+)?"
    r"(?:(?:rest|meerderheid|helft)\s+van\s+(?:de|zijn|haar|hun)\s+)?(?:(?:meeste|andere|gemiddelde|overige)\s+)?"
    r"(?:klas|klasgeno(?:ot|ten|otje|otjes)|kinderen|kleuters|peuters|leerling(?:en)?|vrienden|vriendjes|"
    r"(?:(?:grote|kleine|oudere|jongere)\s+)?(?:broers?|broertjes?|zus|zussen|zusjes?)|"
    r"(?:(?:een|elk|je|jouw)\s+ander|(?:een|het)\s+gemiddeld)e?\s+kind|anderen|rest)"
)
_AHEAD_BY = r"(?:ver|jaar|jaren|maand(?:en)?|leerja(?:ar|ren)|klas(?:sen)?|stap(?:pen)?)"
_CLAUSE_END = r"(?=\s*(?:$|[.,;:!?)]))"
AHEAD_PATTERNS = (
    r"\w*voorsprong\w*", r"voorlo(?:opt|pen|pers?)", r"voorliep(?:en)?", r"vooroplo(?:opt|pen)",
    # "loopt voor je uit", "zit voor in de auto" and "stap voor stap" may stand
    rf"(?:loopt|lopen|liep|liepen)\s+(?:\w+\s+){{0,3}}voor(?:{_CLAUSE_END}|(?=\s+(?:in\s+(?!de\s+rij\b)|met\b)))",
    rf"loop(?:t|en)\s+(?:\w+\s+)?voorop{_CLAUSE_END}",
    rf"{_AHEAD_BY}\s+voor{_CLAUSE_END}", rf"(?:voor|vooruit)\s+op\s+{_PEERS}",
    # "je kind gaat vooruit" and "vooruitgegaan" are about its own progress
    rf"(?<!\bte ){_AHEAD_BY}\s+vooruit(?!\s+(?:te|ge\w+|gaan|plannen|kijken|denken)\b)",
    *_said_of_child(r"vooruit(?!\s+(?:te|ge\w+|gaan)\b)"), r"(?:rest|groep|anderen)\s+vooruit(?!\s+(?:te|ge\w+|gaan)\b)",
    rf"{_THIS_CHILD}\s+(?:ligt|lag|liggen|staat|stond|staan)\s+{_MIDDLE}voor{_CLAUSE_END}",
    # "deze oefening gaat verder dan het eerste leerjaar" is about the exercise
    rf"{_THIS_CHILD}\s+(?:{_IS}|staat|staan|zit|zitten)\s+{_MIDDLE}verder\s+dan\s+(?:het|de)\s+(?:\w+\s+)?"
    r"(?:leerjaar|kleuterklas|programma|leerstof)",
    # "een stap verder dan vorige maand" is about its own progress
    rf"{_THIS_CHILD}\s+(?:{_IS}|staat|staan|zit|zitten)\s+{_MIDDLE}(?:\w+\s+)?(?:jaar|jaren|leerja(?:ar|ren))\s+verder",
    r"(?:zijn|haar|hun)\s+tijd\s+(?:ver\s+)?vooruit",
)

_OWN = r"(?:(?:zijn|haar|hun)\s+(?:eigen\s+)?)"
UNDER_PATTERNS = (
    r"onderprest\w+", r"presteer(?:t|de)\s+(?:\w+\s+)?ondermaats", rf"presteer(?:t|de)\s+(?:\w+\s+)?onder{_CLAUSE_END}",
    rf"(?:onder|beneden)\s+{_OWN}(?:kunnen|niveau|mogelijkheden|capaciteiten)",
    rf"haal(?:t|de|den)?\s+(?:er\s+)?niet\s+(?:alles|genoeg)\s+uit\s+{_OWN}\w+", rf"meer\s+in\s+{_CHILD_NAMED}",
    rf"{_THIS_CHILD}\s+(?:kan|kunnen)\s+(?:(?:veel|zoveel|nog|best|duidelijk)\s+)?(?:beter|meer)"
    rf"(?:{_CLAUSE_END}|(?=\s+dan\s+(?:hij|zij|ze|het|je)\b))",
    rf"{_THIS_CHILD}\s+(?:zou|zouden)\s+(?:\w+\s+)?(?:beter|meer)\s+kunnen{_CLAUSE_END}",
    rf"prestee?r(?:t|de)\s+(?:\w+\s+)?boven\s+{_OWN}(?:kunnen|niveau)",
    r"presteer(?:t|de)\s+(?:\w+\s+)?minder\s+dan\s+(?:het|hij|zij|ze)\s+(?:kan|kon)",
    rf"er\s+zit\s+meer\s+in(?:{_CLAUSE_END}|\s+dan)", r"haal(?:t|de)\s+er\s+niet\s+uit\s+wat",
    r"doe(?:t|n)\s+(?:(?:zijn|haar|hun)\s+best\s+niet|(?:niet|te\s+weinig)\s+(?:\w+\s+)?(?:zijn|haar|hun)\s+best)",
)

TRAIT_PATTERNS = (
    *_trait_patterns(
        r"(?:lui(?:er)?|perfectionistisch(?:er)?|ongemotiveerd(?:er)?|(?:weinig|slecht|niet)\s+gemotiveerd|ongeïnteresseerd|"
        r"prikkelgevoelig(?:er)?|te\s+gevoelig|"
        r"gemakzuchtig(?:er)?|eigenwij(?:s|zer)|betweterig|koppig(?:er)?|arrogant|overgevoelig(?:er)?|slordig(?:er)?|"
        r"nonchalant|dom(?:mer)?)",
        r"(?:luie|perfectionistische|ongemotiveerde|ongeïnteresseerde|gemakzuchtige|eigenwijze|betweterige|koppige|"
        r"arrogante|overgevoelige|slordige|nonchalante|domme)",
    ),
    r"luiaards?", r"luieri(?:k|ken)", r"perfectionist(?:en?|je|jes)?", r"betweters?", r"wijsneu(?:s|zen|sje)",
    r"beelddenkers?", r"buitenbeentjes?", r"streb(?:er|ers)", r"nerds?", r"weetal(?:len)?", r"(?:fixed|vaste)\s+mindset",
    *_said_of_child(r"een\s+(?:\w+\s+)?(?:dromer|denker|piekeraar)"), r"geen\s+motivatie", r"luie\s+kant", r"nieuwetijdskind(?:eren)?",
    r"(?:moeilijk|lastig|vervelend|druk|gevoelig|bijzonder|speciaal)\s+kind(?:je)?",
    rf"(?:moeilijke|lastige|vervelende|drukke|gevoelige|bijzondere|speciale)\s+{_CHILD}",
)

_GROUP = r"(?:meeste|andere|alle)\s+(?:kinderen|kleuters|peuters|leerlingen)"
# the others as the subject: "de klas leest nog niet"
_OTHERS = rf"(?:(?:de\s+)?(?:rest\s+van\s+de\s+)?klas|\w*klasgeno(?:ten|otjes)|broer(?:tje)?|zus(?:je)?|{_GROUP})"
_DOES = (
    r"(?:leest|lezen|las|lazen|rekent|rekenen|rekende|leert|leren|leerde|schrijft|schrijven|schreef|telt|tellen|telde|"
    r"werkt|werken|doet|doen|deed|kan|kon|kunnen|konden|kent|kennen|kende|zit|zitten|staat|staan)"
)
_COMPARED = r"(?:trager|slechter|moeilijker|minder|meer|beter|sneller|vlotter|vaker|verder|sterker|hoger|vroeger|eerder|later)"
_NOT_YET = r"(?:nog\s+(?:niet|geen)|al(?!\s+eens\b))"
_AS_MUCH = r"(?:goed|snel|traag|vlot|vaak|veel|weinig|graag|ver|vroeg)"
COMPARISON_PATTERNS = (
    rf"\w+er\s+dan\s+{_PEERS}", rf"{_COMPARED}\s+(?:[\w-]+\s+){{1,3}}dan\s+{_PEERS}", rf"(?:hogere|betere)\s+\w+\s+dan\s+{_PEERS}",
    rf"(?:(?:vergeleken|in\s+vergelijking)\s+met|ten\s+opzichte\s+van|in\s+tegenstelling\s+tot|(?<!\bzich )anders\s+dan)\s+{_PEERS}",
    rf"steek(?:t|en)\s+(?:\w+\s+)?boven\s+{_PEERS}\s+uit", r"steek(?:t|en)\s+er\s*boven\s*uit",
    rf"{_OTHERS}\s+{_DOES}\s+(?:\w+\s+){{0,3}}(?:{_COMPARED}|{_NOT_YET})",
    rf"(?:zo|even)\s+{_AS_MUCH}\s+(?:\w+\s+){{0,3}}als\s+{_PEERS}",
    # "je kind doet niet mee in de klas" may stand
    r"(?<!\bdoet )(?<!\bdoen )(?<!\bdeed )niet\s+mee\s+(?:kan\s+)?(?:met|in)\s+de\s+(?:rest\s+van\s+de\s+)?klas",
    rf"\w+ste\s+(?:{_CHILD}\s+)?van\s+(?:de|zijn|haar)\s+(?:klas|groep|school|kinderen)",
    r"(?:verst|top)\s+van\s+(?:de|zijn|haar)\s+(?:klas|groep|school)",
    rf",\s+(?:(?:maar|en|terwijl)\s+)?(?:(?:de|zijn|haar|hun)\s+)?{_OTHERS}\s+(?:nog\s+)?niet{_CLAUSE_END}",
    r"(?:bij|tot)\s+de\s+(?:beste|sterkste|snelste)n?", r"als\s+enige\s+(?:van|in|uit)\s+(?:de|zijn|haar)\s+(?:klas|groep)",
    r"leeftijdsgenootjes?", r"leeftijdgeno(?:ot|ten|otjes?)",
)

_AGE = r"(?:zijn|haar|hun|deze|die)\s+leeftijd"
_YEARS = r"(?:\d+|één|twee|drie|vier|vijf|zes|zeven|acht|negen|tien|elf|twaalf)(?:\s+jaar)?"
_MUCH = (
    r"(?:goed|vlot|snel|vroeg|laat|ver|veel|weinig|traag|sterk|knap|ongewoon|uitzonderlijk|bijzonder|opvallend|jong|"
    r"groot|klein|slim|verstandig|volwassen|rijp|wijs|moeilijk)"
)
# "je kinderen" are the parent's own
_CHILDREN = r"(?:(?<!\bje )(?<!\bjouw )(?<!\bjullie )(?<!\bonze )(?:kinderen|kleuters|peuters|leerlingen))"
NORM_PATTERNS = (
    r"(?:onder|boven|beneden)\s+(?:het|de)\s+(?:\w+\s+)?\w*gemiddelde?", r"(?:boven|beneden|onder)\s?gemiddelde?", r"(?:boven|onder|beneden)\s+niveau", r"\w+klasniveau",
    r"\w+er(?:\s+\w+){0,2}\s+dan\s+(?:het\s+)?(?:gemiddelde?|normaal|verwacht)", r"abnorma(?:al|le)", r"niet\s+normaal",
    rf"(?:boven|onder|beneden|dan)\s+{_AGE}", rf"voor\s+{_AGE}\s+(?:{_IS}|{_DOES})", rf"{_MUCH}\s+voor\s+{_AGE}",
    rf"{_MUCH}\s+voor\s+een\s+{_CHILD}", rf"(?:als|zoals)\s+een\s+{_CHILD}\s+van\s+\w+",
    rf"(?:als|zoals)\s+een\s+(?:\w+\s+)?(?:jonger|ouder)e?\s+{_CHILD}",
    r"(?:als|zoals)\s+een\s+\w+jarige", rf"voor\s+een\s+(?:{_CHILD}|\w+jarige)\s+{_IS}\s+(?:dat|dit|het)\s+{_MIDDLE}{_MUCH}",
    r"(?:hoort|horen|hoorde|moet|moeten|moest)\s+(?:\w+\s+){0,2}al\s+(?:te\s+)?kunnen",
    rf"{_CHILDREN}\s+{_DOES}\s+pas\s+(?:in|op|vanaf|later)", rf"{_DOES}\s+{_CHILDREN}\s+(?:\w+\s+){{0,3}}(?:nog\s+niet|pas)",
    rf"{_CHILD}\s+van\s+{_YEARS}\s+{_DOES}", rf"\w+jarigen?\s+{_DOES}",
    r"(?:op|boven|onder)\s+(?:het\s+)?niveau\s+van\s+(?:\w+\s+){0,2}(?:leerjaar|kleuterklas|klas|kind|groep)",
    r"(?:lees|reken|taal)leeftijd", r"(?:mentale|verstandelijke)\s+leeftijd",
    r"dan\s+(?:je|men)\s+(?:\w+\s+){0,3}leeftijd", rf"normaal\s+{_DOES}\s+(?:een\s+)?{_CHILD}",
    rf"{_CHILDREN}\s+{_DOES}\s+(?:\w+\s+){{0,3}}nog\s+niet",
    rf"(?:weinig|niet\s+veel)\s+(?:andere\s+)?{_CHILDREN}\s+(?:van\s+(?:\w+\s+){{1,2}})?{_DOES}",
    rf"{_DOES}\s+(?:maar|slechts|heel)\s+weinig\s+{_CHILDREN}",
)

_GIFTED = r"(?:(?:hoog|meer|zeer|sterk|zwak)[\s-]?)?begaafd"
CONDITION_PATTERNS = (
    *_trait_patterns(
        rf"(?:(?:(?!(?:niet|geen)\b)\w+\s+)?{_GIFTED}(?:er)?|HB(?:['’]?er)?|dubbel[\s-]?bijzonder|"
        r"(?:hoog|hyper)[\s-]?(?:sensitie(?:f|ver)|gevoelig(?:er)?)|faalangstig(?:er)?|autistisch|hyper-?actie(?:f|ver)|dyslectisch)",
        rf"(?:{_GIFTED}e|dubbel[\s-]?bijzondere|(?:hoog|hyper)[\s-]?(?:sensitieve|gevoelige)|faalangstige|autistische|"
        r"hyper-?actieve|dyslectische)",
    ),
    rf"(?:een|deze|alle)\s+{_GIFTED}e(?!\s+\w)", rf"{_GIFTED}en", rf"als\s+{_GIFTED}", r"HB['’]?ers?", "gifted", r"twice[\s-]exceptional",
)
_FIELD_TERM = (
    r"(?:(?:hoog|meer)?begaafdheid(?:s\w+)?|hoogsensitiviteit|hooggevoeligheid|perfectionisme|faalangst|HSP|"
    r"ADHD['’]?ers?|ADD|autist(?:en)?|autisme(?:spectrum)?|dysorthografie|[\w-]*stoornis(?:sen)?|leerproble(?:em|men))"
)
# "over" makes it information, "iemand" and "familie" make it about somebody else, "ervaring", "rond" and
# "die" belong to a professional: "een psycholoog die rond hoogbegaafdheid werkt"
_WORDS = r"(?:(?!(?:over|iemand|familie|gezin|geen|zonder|rond|die|bij|voor|ervaring)\b)[\w-]+\s+)"


def _diagnosis_pattern(shared_terms):
    """Return the word orders the shared pattern does not know, for its terms and those of this field."""
    term = rf"(?:{_FIELD_TERM}|" + "|".join(re.escape(t) for t in shared_terms) + ")"
    return "|".join(rf"\b(?:{pattern})\b" for pattern in (
        *CONDITION_PATTERNS,
        rf"(?:heeft|hebben|had|hadden|vertoont|vertonen|toont|tonen)\s+{_WORDS}{{0,6}}{term}",
        rf"(?:blijkt|blijken|lijkt|lijken|schijnt|schijnen)\s+{_WORDS}{{0,3}}{term}\s+te\s+hebben",
        rf"{term}\s+verkla(?:art|ren)", rf"(?:door|wegens|vanwege)\s+(?:(?:de|een|zijn|haar)\s+)?{term}",
        rf"{term}\s+(?:is|kan|kunnen)\s+(?:\w+\s+){{0,2}}(?:oorzaak|reden|verklaring)",
        rf"(?:typisch|(?:we|wij|ik)\s+vermoeden?)\s+{_WORDS}{{0,2}}{term}",
        rf"(?:kan|kunnen|zou|zouden)\s+{_WORDS}{{0,4}}{term}\s+(?:zijn|hebben)",
        rf"(?:is|zijn|gaat\s+(?:\w+\s+)?om|lijdt\s+aan|wijst\s+op|wijzen\s+op|duidt\s+op|duiden\s+op|lijkt\s+op|lijken\s+op|"
        rf"denk(?:t|en)\s+aan|past\s+bij|passen\s+bij)\s+{_WORDS}{{0,3}}{term}",
        rf"(?:teken|tekenen|signaal|signalen|vermoeden|sprake|kenmerk|kenmerken|aanwijzing|aanwijzingen)\s+"
        rf"(?:van|voor)\s+{_WORDS}{{0,2}}{term}",
        rf"(?:risico|kans)\s+op\s+{_WORDS}{{0,2}}{term}",
        rf"(?<!\bmet )(?<!\bover )(?<!\bfamilie )(?<!\biemand ){term}\s+(?:heeft|hebben)",
        rf"{_CHILD_NAMED}\s+met\s+{_WORDS}{{0,2}}{term}",
        rf"(?:haar|hun|(?:door|met|ondanks)\s+zijn)\s+{term}", rf"{term}\s+(?:van|bij)\s+{_CHILD_NAMED}",
    ))


def _load_shared():
    """Return a fresh instance of the shared validator, set up for this skill."""
    spec = importlib.util.spec_from_file_location("giftedness_specialist_shared_rules", SHARED_VALIDATOR)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)

    shared.set_skill("giftedness-specialist")

    # both shared patterns stay whole; this skill only adds alternatives
    own_words = "|".join(
        SMART_PATTERNS + ABILITY_PATTERNS + AHEAD_PATTERNS + UNDER_PATTERNS + TRAIT_PATTERNS + COMPARISON_PATTERNS
        + NORM_PATTERNS
    )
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
