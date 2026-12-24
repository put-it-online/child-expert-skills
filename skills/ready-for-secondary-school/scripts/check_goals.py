#!/usr/bin/env python3
"""Validate the goals, build order, review rules and sources of the ready-for-secondary-school skill.

Usage: check_goals.py [--coverage] [skill_dir]
Prints one ERROR/WARN line per problem; exits 1 when there is any error.
--coverage also prints the goal count per domain x age band and per domain x school year
and warns on empty cells.
"""
import math
import re
import sys
from datetime import date
from pathlib import Path

STALE_AFTER_DAYS = 180

GOAL_FILES = {
    "dutch-reading.md": ("RDG", "dutch-reading"),
    "dutch-writing.md": ("WRT", "dutch-writing"),
    "dutch-oral.md": ("ORA", "dutch-oral"),
    "maths-number.md": ("NUM", "maths-number"),
    "maths-measure-space.md": ("MSP", "maths-measure-space"),
    "french.md": ("FRA", "french"),
    "world.md": ("WOR", "world"),
    "arts.md": ("ART", "arts"),
    "physical.md": ("PHY", "physical"),
    "digital-media.md": ("DIG", "digital-media"),
    "learning-to-learn.md": ("LTL", "learning-to-learn"),
    "social-emotional.md": ("SEW", "social-emotional"),
}
DOMAINS = [domain for _, domain in GOAL_FILES.values()]
FIT_PREFIX = "FIT"
SCHOOL_YEARS = ["G1", "G2", "G3", "G4", "G5", "G6"]
# the years the official minimum goals of primary school are set for
OFFICIAL_YEARS = {"G4", "G6"}
PRACTISED = {"app", "home", "class"}
MEASURES = {"tap", "adult", "none"}
STRENGTHS = {"strong", "moderate", "weak", "unknown"}
TRAINABLE = {"lasting", "short-term", "unknown"}
YES_NO = {"yes", "no"}
GRADES = {"strong", "moderate", "limited", "consensus"}
KINDS = {"judgement", "how-to", "goal"}
STEP1_TYPES = {
    "meta-analysis", "systematic-review", "peer-reviewed",
    "government", "professional", "commercial",
}
OFFICIAL_TYPES = {"legislation", "official-goals", "curriculum", "method"}
CHECKED_TYPES = {"legislation", "official-goals", "curriculum"}  # these go stale
SOURCE_TYPES = STEP1_TYPES | OFFICIAL_TYPES
ACCESS = {"full-text", "abstract", "public-pages"}
JURISDICTIONS = {"BE-VL", "NL", "other"}
AGE_GROUPS = {"6-8": (6.0, 8.0), "8-10": (8.0, 10.0), "10-12": (10.0, 13.0)}
ADULT_AGE = 18.0
STRONG_TYPES = {"meta-analysis", "systematic-review"}
COMMERCIAL_TYPES = {"commercial", "method"}
OFFICIAL_ORIGIN_TYPES = {"legislation", "official-goals"}
BANNED_VERBS = re.compile(
    r"\b(understands?|knows about|is ready|has knowledge of)\b", re.IGNORECASE
)
READING_LEVEL_RE = re.compile(
    r"(?i:\b(?:AVI|DMT|reading level|leesniveau|wpm)\b|\bper minu(?:te|ut)\b)"
    r"|\b(?:AVI-)?[EM][3-8]\b"
)
# domain -> key of the phased in-force regime
IN_FORCE_KEY = {
    "dutch-reading": "nl", "dutch-writing": "nl", "dutch-oral": "nl",
    "maths-number": "math", "maths-measure-space": "math", "french": "fr",
    "world": "other", "arts": "other", "physical": "other", "digital-media": "other",
    "learning-to-learn": "other", "social-emotional": "other",
}
IN_FORCE_KEYS = set(IN_FORCE_KEY.values())

HEADING_RE = re.compile(r"^### (.+?): (.+)$")
FIELD_RE = re.compile(r"^- ([a-z-]+):[ \t]*(.*)$")
COMMENT_RE = re.compile(r"\s+#.*$")
GOAL_ID_RE = re.compile(r"^([A-Z]+)-\d{2,3}$")
RULE_ID_RE = re.compile(r"^([A-Z]+)-\d{2}$")
SOURCE_ID_RE = re.compile(r"^G\d{3}$")
SOURCE_LINE_RE = re.compile(r"^- (G\d{3}) \| ")
ANY_ID_RE = re.compile(r"\b([A-Z]{2,5})-(\d{2,3})\b")
QUALIFIED_ID_RE = re.compile(r"\b([a-z-]+):([A-Z]{2,5}-\d{2,3})\b")
KINDERGARTEN_SKILL = "ready-for-first-grade"
POPULATION_RE = re.compile(r"^(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?|adult)$")
LANGUAGE_RE = re.compile(r"^[a-z]{2,3}(,\s*[a-z]{2,3})*$")
RANGE_RE = re.compile(r"^(\d{4})-\d{2}(?:\+|\.\.(\d{4})-\d{2})$")
ORDER_LINE_RE = re.compile(r"^(\d+)\. (.*)$")
GOAL_ORIGIN_MIN_WORDS = {
    "official-to-reach": 2, "official-to-pursue": 2, "curriculum": 3, "mapped": 2,
}


def parse_population(value):
    """Return the half-open (start, end) age interval of a population, or None."""
    match = POPULATION_RE.match(value)
    if value == "adult":
        return (ADULT_AGE, math.inf)
    if not match:
        return None
    low = float(match.group(1))
    if match.group(2) == "adult":
        return (low, math.inf)
    high = float(match.group(2))
    end = high + 1 if high.is_integer() else high + 1 / 12
    return (low, end) if high >= low else None


def overlaps(a, b):
    return min(a[1], b[1]) - max(a[0], b[0]) > 0


def parse_ages(value):
    if value == "all":
        return list(AGE_GROUPS)
    groups = [g.strip() for g in value.split(",")]
    return groups if groups and all(g in AGE_GROUPS for g in groups) else None


def split_list(value):
    return [item.strip() for item in value.split(",") if item.strip()]


def school_year_start(today):
    """First calendar year of the school year that contains today (September starts one)."""
    return today.year if today.month >= 9 else today.year - 1


def parse_in_force(value):
    """Return {key: (start, end|None)|'unknown'} with key 'all' for a plain range; None when invalid."""

    def parse_range(text):
        text = text.strip()
        if text == "unknown":
            return "unknown"
        match = RANGE_RE.match(text)
        if not match:
            return None
        return (int(match.group(1)), int(match.group(2)) if match.group(2) else None)

    if "=" not in value:
        parsed = parse_range(value)
        return None if parsed is None else {"all": parsed}
    result = {}
    for part in value.split(";"):
        key, _, text = part.partition("=")
        key = key.strip()
        parsed = parse_range(text)
        if key not in IN_FORCE_KEYS or parsed is None or key in result:
            return None
        result[key] = parsed
    return result


def in_force_status(in_force, domain, today):
    """Return 'yes', 'no' or 'unknown' for a parsed in-force value, a domain and a date."""
    entry = in_force.get("all") or in_force.get(IN_FORCE_KEY[domain])
    if entry is None:
        return "no"
    if entry == "unknown":
        return "unknown"
    start, end = entry
    current = school_year_start(today)
    return "yes" if start <= current and (end is None or current <= end) else "no"


def parse_fields(lines):
    """Return (fields, duplicate keys) for the '- key: value' lines of a block."""
    fields, duplicates = {}, []
    for line in lines:
        match = FIELD_RE.match(line)
        if not match:
            continue
        if match.group(1) in fields:
            duplicates.append(match.group(1))
        else:
            fields[match.group(1)] = COMMENT_RE.sub("", match.group(2)).strip()
    return fields, duplicates


def split_blocks(text):
    """Return a {heading, lines} dict for every ### block."""
    blocks, current = [], None
    for line in text.splitlines():
        if line.startswith("### "):
            current = {"heading": line, "lines": []}
            blocks.append(current)
        elif current is not None:
            current["lines"].append(line)
    for block in blocks:
        block["fields"], block["duplicates"] = parse_fields(block["lines"])
        block["body"] = "\n".join(
            line for line in block["lines"] if not FIELD_RE.match(line)
        )
    return blocks


def read_heading_ids(directory, digits=r"\d{2}"):
    """Return the set of IDs of the '### ID: title' headings in a directory's .md files, or None."""
    if directory is None or not directory.is_dir():
        return None
    ids = set()
    for path in sorted(directory.glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(rf"^### ([A-Z]+-{digits}): ", line)
            if match:
                ids.add(match.group(1))
    return ids


def read_step1_ids(step1_dir):
    """Return the set of rule IDs in how-pupils-learn's rule files, or None."""
    return read_heading_ids(step1_dir)


def parse_sources(path, today, errors):
    """Return {source id: {type, jurisdiction, population, in_force}}."""
    sources = {}
    if not path.exists():
        errors.append("sources.md:-: file not found")
        return sources
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() == "## Notes":
            break
        if not line.startswith("- "):
            continue
        match = SOURCE_LINE_RE.match(line)
        if not match:
            errors.append(f"sources.md:-: malformed source line: {line[:60]}")
            continue
        source_id = match.group(1)
        where = f"sources.md:{source_id}"

        def error(message, where=where):
            errors.append(f"{where}: {message}")

        if source_id in sources:
            error("duplicate source ID")
        fields = {}
        for part in [p.strip() for p in line.split(" | ")][2:]:
            key, _, value = part.partition(":")
            fields[key.strip()] = value.strip()
        info = {k: fields.get(k) for k in ("type", "jurisdiction", "framework")}
        info.update(population=None, in_force=None)
        sources[source_id] = info
        stype = fields.get("type")
        for key in ("type", "population", "language", "access", "jurisdiction"):
            if not fields.get(key):
                error(f"missing field '{key}'")
        for key, allowed in (("type", SOURCE_TYPES), ("access", ACCESS),
                             ("jurisdiction", JURISDICTIONS)):
            if fields.get(key) and fields[key] not in allowed:
                error(f"invalid {key} '{fields[key]}'")
        if fields.get("language") and not LANGUAGE_RE.match(fields["language"]):
            error(f"invalid language '{fields['language']}'")
        population = fields.get("population")
        if population == "n/a":
            if stype not in OFFICIAL_TYPES:
                error("population 'n/a' is only allowed for legislation, official-goals, curriculum and method")
        elif population:
            info["population"] = parse_population(population)
            if info["population"] is None:
                error(f"invalid population '{population}'")
        if stype in OFFICIAL_TYPES:
            for key in ("version", "in-force", "checked"):
                if not fields.get(key):
                    error(f"missing field '{key}'")
        if fields.get("in-force"):
            info["in_force"] = parse_in_force(fields["in-force"])
            if info["in_force"] is None:
                error(f"invalid in-force '{fields['in-force']}'")
        if fields.get("checked"):
            try:
                checked = date.fromisoformat(fields["checked"])
            except ValueError:
                error(f"invalid checked date '{fields['checked']}'")
            else:
                age = (today - checked).days
                if stype in CHECKED_TYPES and age > STALE_AFTER_DAYS:
                    error(
                        f"stale: checked {fields['checked']} is {age} days ago "
                        f"(max {STALE_AFTER_DAYS}); re-check it and update checked, in-force and its goals"
                    )
    return sources


def check_source_list(fields, key, sources, used, error, required=False):
    """Validate a comma-separated source ID field; return the known IDs."""
    ids = split_list(fields.get(key, ""))
    if required and not ids:
        error(f"field '{key}' needs at least one source")
    known = []
    for source_id in ids:
        if source_id in sources:
            known.append(source_id)
            used.add(source_id)
        else:
            error(f"unknown source '{source_id}'")
    return known


def check_goal_origin(origin, error):
    kind, _, rest = origin.partition(": ")
    if origin == "research":
        return
    if kind not in GOAL_ORIGIN_MIN_WORDS or len(rest.split()) < GOAL_ORIGIN_MIN_WORDS[kind]:
        error(f"invalid goal-origin '{origin}'")


def check_grade_strength(grade, known, sources, secondary, extrapolated, error, label="grade"):
    """Step 1's grade checks: 'strong' needs a synthesis source and no secondary/extrapolated claim;
    a grade above 'limited' needs a non-commercial source (a method counts as commercial)."""
    if grade not in GRADES:
        return
    if grade == "strong" and (secondary == "yes" or extrapolated not in (None, "no")):
        error(f"{label} 'strong' not allowed on a secondary or extrapolated claim")
    if grade == "strong" and known and not any(sources[s]["type"] in STRONG_TYPES for s in known):
        error(f"{label} 'strong' needs at least one meta-analysis or systematic-review source")
    if grade != "limited" and known and all(sources[s]["type"] in COMMERCIAL_TYPES for s in known):
        error(f"{label} '{grade}' not allowed when all sources are commercial or a method")


def check_population(groups, known, sources, extrapolated, error):
    """With extrapolated 'no', every age group must overlap a cited source population.
    Sources without a population (n/a) are skipped."""
    if not groups or extrapolated != "no":
        return
    intervals = [sources[s]["population"] for s in known if sources[s]["population"]]
    if not intervals:
        return
    uncovered = [g for g in groups if not any(overlaps(AGE_GROUPS[g], i) for i in intervals)]
    if uncovered:
        error(f"age group {', '.join(uncovered)} outside the cited source populations; "
              "extrapolated must not be 'no'")


def check_qualified_refs(texts, ctx, error):
    """Every skill-qualified ID (skill:ID) cited in the given {label: text} must exist in that skill."""
    for text in texts.values():
        for skill, ref in QUALIFIED_ID_RE.findall(text):
            if skill not in ctx["other_ids"]:
                error(f"unknown skill '{skill}' in '{skill}:{ref}'")
            elif ctx["other_ids"][skill] is not None and ref not in ctx["other_ids"][skill]:
                error(f"unknown goal {skill}:{ref}")


def check_step1_refs(texts, ctx, error):
    """Every unqualified ID of another skill cited in the given {label: text} must exist in
    how-pupils-learn; an unqualified kindergarten-only goal ID is never valid."""
    check_qualified_refs(texts, ctx, error)
    for label, text in texts.items():
        for prefix_found, number in ANY_ID_RE.findall(QUALIFIED_ID_RE.sub(" ", text)):
            ref = f"{prefix_found}-{number}"
            if prefix_found in ctx["own_prefixes"]:
                continue
            if ctx["step1_ids"] is not None:
                if ref not in ctx["step1_ids"]:
                    error(f"{label} cites unknown ID '{ref}'")
            elif prefix_found in ctx["other_prefixes"]:
                error(f"{label} cites unknown ID '{ref}'")


def check_own_refs(text, own_prefixes, goals, rules, sources, error):
    """Every goal, FIT rule and G source ID of this skill cited in text must exist."""
    text = QUALIFIED_ID_RE.sub(" ", text)
    for prefix_found, number in ANY_ID_RE.findall(text):
        ref = f"{prefix_found}-{number}"
        if prefix_found in own_prefixes and ref not in goals and ref not in rules:
            error(f"cites unknown ID '{ref}'")
    for ref in sorted(set(re.findall(r"\bG\d{3}\b", text))):
        if ref not in sources:
            error(f"cites unknown ID '{ref}'")


def check_graded_pair(fields, name, allowed_values, ctx, error, groups, secondary, extrapolated):
    """predicts / trainable: value plus grade and sources, required unless 'unknown'."""
    sources = ctx["sources"]
    value = fields.get(name)
    if value and value not in allowed_values:
        error(f"invalid {name} '{value}'")
        return
    grade_key, sources_key = f"{name}-grade", f"{name}-sources"
    if value == "unknown":
        for key in (grade_key, sources_key):
            if key in fields:
                error(f"{key} not allowed when {name} is unknown")
        return
    if not value:
        return
    grade = fields.get(grade_key)
    if not grade:
        error(f"missing field '{grade_key}'")
    elif grade not in GRADES:
        error(f"invalid {grade_key} '{grade}'")
    known = []
    if not fields.get(sources_key):
        error(f"missing field '{sources_key}'")
    else:
        known = check_source_list(fields, sources_key, sources, ctx["used"], error)
    check_grade_strength(grade, known, sources, secondary, extrapolated, error, label=grade_key)
    check_population(groups, known, sources, extrapolated, error)


def check_official_origin(domain, framework, cited, sources, today, error):
    """An official-* goal needs a BE-VL source in force for its domain whose `framework`
    is the framework named in the goal-origin (for example MD-BAO-2025)."""
    flemish = [s for s in cited if sources[s]["jurisdiction"] == "BE-VL"
               and sources[s]["type"] in OFFICIAL_ORIGIN_TYPES and sources[s]["in_force"]]
    if not flemish:
        error("official goal needs a BE-VL source of type legislation or official-goals with an in-force value")
        return
    statuses = {s: in_force_status(sources[s]["in_force"], domain, today) for s in flemish}
    in_force = [s for s, status in statuses.items() if status == "yes"]
    if in_force:
        if not any(sources[s]["framework"] == framework for s in in_force):
            error(f"goal-origin framework '{framework}' matches no cited BE-VL source in force for "
                  f"{domain}; the source needs 'framework: {framework}'")
        return
    if "unknown" in statuses.values():
        error(f"official goal cites a source whose in-force is unknown for {domain}")
    else:
        error(f"official goal cites no BE-VL source in force for {domain} in school year "
              f"{school_year_start(today)}-{(school_year_start(today) + 1) % 100:02d} (not in force)")


def check_goal(block, filename, ctx):
    errors = ctx["errors"]
    heading = HEADING_RE.match(block["heading"])
    if not heading or not GOAL_ID_RE.match(heading.group(1)):
        errors.append(f"{filename}:-: malformed goal heading: {block['heading']}")
        return
    goal_id = heading.group(1)
    where = f"{filename}:{goal_id}"
    fields = block["fields"]
    sources, today = ctx["sources"], ctx["today"]

    def error(message):
        errors.append(f"{where}: {message}")

    prefix = GOAL_ID_RE.match(goal_id).group(1)
    expected_prefix, expected_domain = GOAL_FILES.get(Path(filename).name, (None, None))
    if goal_id in ctx["goals"]:
        error("duplicate goal ID")
    if expected_prefix is None:
        error("goal file has no known ID prefix")
    elif prefix != expected_prefix:
        error(f"ID prefix must be {expected_prefix} in this file")
    if prefix in ctx["step1_prefixes"]:
        error(f"ID prefix {prefix} clashes with how-pupils-learn")
    for key in block["duplicates"]:
        error(f"duplicate field '{key}'")
    for key in ("statement", "domain", "ages", "school-year", "goal-origin", "prerequisites", "practised", "measure",
                "predicts", "trainable", "extrapolated", "secondary", "sources", "practise"):
        if not fields.get(key):
            error(f"missing field '{key}'")

    domain = fields.get("domain")
    if domain and domain not in DOMAINS:
        error(f"invalid domain '{domain}'")
        domain = None
    elif domain and expected_domain and domain != expected_domain:
        error(f"domain must be {expected_domain} in this file")
    years = split_list(fields.get("school-year", ""))
    if fields.get("school-year") and (not years or not set(years) <= set(SCHOOL_YEARS)):
        error(f"invalid school-year '{fields['school-year']}'")
    practised = split_list(fields.get("practised", ""))
    if fields.get("practised") and (not practised or not set(practised) <= PRACTISED):
        error(f"invalid practised '{fields['practised']}'")
    measures = split_list(fields.get("measure", ""))
    if fields.get("measure"):
        if not measures or not set(measures) <= MEASURES:
            error(f"invalid measure '{fields['measure']}'")
        elif "none" in measures and len(measures) > 1:
            error("measure 'none' cannot be combined with tap or adult")
    if fields.get("secondary") and fields["secondary"] not in YES_NO:
        error(f"invalid secondary '{fields['secondary']}'")
    groups = parse_ages(fields["ages"]) if fields.get("ages") else None
    if fields.get("ages") and groups is None:
        error(f"invalid ages '{fields['ages']}'")
    if fields.get("goal-origin"):
        check_goal_origin(fields["goal-origin"], error)
    statement = fields.get("statement", "")
    banned = BANNED_VERBS.search(statement)
    if banned:
        error(f"vague verb '{banned.group(1)}' in statement; describe what the pupil does")
    for key in ("statement", "practise"):
        level = READING_LEVEL_RE.search(fields.get(key, ""))
        if level:
            error(f"reading level as a norm in {key} ('{level.group(0)}'); a goal never names a level")

    secondary, extrapolated = fields.get("secondary"), fields.get("extrapolated")
    cited = check_source_list(fields, "sources", sources, ctx["used"], error, required=True)
    for name, allowed in (("predicts", STRENGTHS), ("trainable", TRAINABLE)):
        check_graded_pair(fields, name, allowed, ctx, error, groups, secondary, extrapolated)

    if extrapolated == "yes":
        error("extrapolated must be 'no' or a reason, not 'yes'")
    origin_kind = fields.get("goal-origin", "").partition(": ")[0]
    if origin_kind.startswith("official-"):
        if not OFFICIAL_YEARS & set(years):
            error("official goal's school-year must include G4 or G6 (official goals are set for the end "
                  "of the fourth and the sixth year)")
        if domain:
            framework_name = fields["goal-origin"].partition(": ")[2].split(" ")[0]
            check_official_origin(domain, framework_name, cited, sources, today, error)
    framework = [s for s in cited if sources[s]["type"] in CHECKED_TYPES
                 and sources[s]["jurisdiction"] != "BE-VL"]
    if framework:
        if origin_kind != "mapped":
            error(f"cites non-Flemish source {', '.join(framework)}: goal-origin must be 'mapped: ...'")
        if extrapolated == "no":
            error(f"cites non-Flemish source {', '.join(framework)}: extrapolated must not be 'no'")
    check_population(groups, cited, sources, extrapolated, error)
    check_step1_refs({"practise": fields.get("practise", ""), "rationale": block["body"]}, ctx, error)

    prerequisites = [p for p in split_list(fields.get("prerequisites", "")) if p.lower() != "none"]
    check_qualified_refs({"prerequisites": ", ".join(prerequisites)}, ctx, error)
    ctx["goals"][goal_id] = {
        "domain": domain or expected_domain,
        "ages": groups or [],
        "years": [y for y in years if y in SCHOOL_YEARS],
        "group": fields.get("group") or None,
        "prerequisites": [p for p in prerequisites if not QUALIFIED_ID_RE.fullmatch(p)],
        "where": where,
    }


def check_contents(text, filename, errors, level="### ", required=False):
    """Add an error when a '## Contents' list differs from the file's headings of the given level.

    A file without the list is an error when required, otherwise it is skipped.
    """
    lines = text.splitlines()
    if "## Contents" not in lines:
        if required:
            errors.append(f"{filename}:-: no ## Contents list")
        return
    bullets, in_contents = [], False
    for line in lines:
        if line.startswith("#"):
            in_contents = line == "## Contents"
        elif in_contents and line.startswith("- "):
            bullets.append(line[2:].strip())
    headings = [l[len(level):].strip() for l in lines if l.startswith(level) and l != "## Contents"]
    for index in range(max(len(bullets), len(headings))):
        bullet = bullets[index] if index < len(bullets) else None
        heading = headings[index] if index < len(headings) else None
        if bullet != heading:
            errors.append(f"{filename}:-: contents list differs at {bullet or heading}")
            return


def find_cycle(goals):
    """Return a goal ID on a prerequisite cycle, or None."""
    state = {}

    def visit(goal_id):
        state[goal_id] = "open"
        for prereq in goals[goal_id]["prerequisites"]:
            if prereq not in goals:
                continue
            if state.get(prereq) == "open":
                return prereq
            if prereq not in state:
                found = visit(prereq)
                if found:
                    return found
        state[goal_id] = "done"
        return None

    for goal_id in goals:
        if goal_id not in state:
            found = visit(goal_id)
            if found:
                return found
    return None


def check_goal_graph(goals, errors):
    for goal_id, info in goals.items():
        for prereq in info["prerequisites"]:
            if prereq not in goals:
                errors.append(f"{info['where']}: unknown prerequisite '{prereq}'")
    cyclic = find_cycle(goals)
    if cyclic:
        errors.append(f"{goals[cyclic]['where']}: prerequisite cycle through {cyclic}")


def check_build_order(path, goals, sources, used, errors):
    if not path.exists():
        errors.append("build-order.md:-: file not found")
        return
    entry_of, position = {}, {}
    groups = {info["group"] for info in goals.values() if info["group"]}
    expected = 1
    for line in path.read_text(encoding="utf-8").splitlines():
        match = ORDER_LINE_RE.match(line)
        if not match:
            continue
        number = int(match.group(1))
        where = f"build-order.md:{number}"
        if number != expected:
            errors.append(f"{where}: entries must be numbered 1, 2, 3 ... (expected {expected})")
        expected = number + 1
        parts = [p.strip() for p in match.group(2).split(" | ")]
        if len(parts) != 3:
            errors.append(f"{where}: entry must be '<goal or group:name> | <reason> | <source IDs>'")
            continue
        key, reason, source_text = parts
        if not reason:
            errors.append(f"{where}: missing reason")
        ids = split_list(source_text)
        if not ids:
            errors.append(f"{where}: reason needs a source ID")
        for source_id in ids:
            if source_id in sources:
                used.add(source_id)
            else:
                errors.append(f"{where}: unknown source '{source_id}'")
        if key.startswith("group:"):
            name = key[len("group:"):]
            if name not in groups:
                errors.append(f"{where}: unknown group '{name}'")
                continue
            members = [g for g, info in goals.items() if info["group"] == name]
        elif key in goals:
            if goals[key]["group"]:
                errors.append(f"{where}: {key} is a member of group '{goals[key]['group']}', list the group")
                continue
            members = [key]
        else:
            errors.append(f"{where}: unknown goal '{key}'")
            continue
        for member in members:
            if member in entry_of:
                errors.append(f"{where}: {member} is listed more than once")
            else:
                entry_of[member] = key
                position[key] = number
    for goal_id in goals:
        if goal_id not in entry_of:
            errors.append(f"build-order.md:-: {goal_id} is not in the build order")
    for goal_id, info in goals.items():
        for prereq in info["prerequisites"]:
            if goal_id not in entry_of or prereq not in entry_of or entry_of[goal_id] == entry_of[prereq]:
                continue
            if position[entry_of[prereq]] > position[entry_of[goal_id]]:
                errors.append(
                    f"build-order.md:{position[entry_of[goal_id]]}: {goal_id} comes before its "
                    f"prerequisite {prereq}, which is listed after it"
                )


def check_mirror_fit_refs(step1_skill_md, fit_ids, errors):
    """Every FIT ID named anywhere in how-pupils-learn's SKILL.md (in practice its mirror boundary table) must exist in rules/fit.md."""
    if not step1_skill_md.is_file():
        return
    label = f"{step1_skill_md.parent.name}/SKILL.md"
    named = re.findall(rf"\b{FIT_PREFIX}-\d{{2}}\b", step1_skill_md.read_text(encoding="utf-8"))
    for rule_id in sorted(set(named)):
        if rule_id not in fit_ids:
            errors.append(f"{label}:{rule_id}: names a FIT rule that is not in rules/fit.md")


def check_rule(block, filename, ctx, seen_ids):
    errors = ctx["errors"]
    heading = HEADING_RE.match(block["heading"])
    if not heading or not RULE_ID_RE.match(heading.group(1)):
        errors.append(f"{filename}:-: malformed rule heading: {block['heading']}")
        return
    rule_id = heading.group(1)
    where = f"{filename}:{rule_id}"
    fields = block["fields"]

    def error(message):
        errors.append(f"{where}: {message}")

    if rule_id in seen_ids:
        error("duplicate rule ID")
    seen_ids.add(rule_id)
    if RULE_ID_RE.match(rule_id).group(1) != FIT_PREFIX:
        error(f"ID prefix must be {FIT_PREFIX} in this file")
    if rule_id in (ctx["step1_ids"] or ()):
        error("ID clashes with how-pupils-learn")
    for key in block["duplicates"]:
        error(f"duplicate field '{key}'")
    for key in ("statement", "ages", "kind", "warning", "origin", "extrapolated", "secondary", "check"):
        if not fields.get(key):
            error(f"missing field '{key}'")
    if "sources" not in fields:
        error("missing field 'sources'")

    origin, grade = fields.get("origin"), fields.get("grade")
    if origin and origin not in ("evidence", "decision: owner", "official"):
        error(f"invalid origin '{origin}'")
    if origin == "decision: owner" and grade is not None:
        error("field 'grade' not allowed on a decision rule")
    if origin == "evidence" and not grade:
        error("missing field 'grade'")
    if origin == "official" and grade != "consensus":
        error("an official rule needs grade 'consensus'")
    if grade and grade not in GRADES:
        error(f"invalid grade '{grade}'")
    for key, allowed in (("kind", KINDS), ("warning", YES_NO), ("secondary", YES_NO)):
        if fields.get(key) and fields[key] not in allowed:
            error(f"invalid {key} '{fields[key]}'")
    if fields.get("ages") and parse_ages(fields["ages"]) is None:
        error(f"invalid ages '{fields['ages']}'")
    if fields.get("extrapolated") == "yes":
        error("extrapolated must be 'no' or a reason, not 'yes'")
    known = check_source_list(fields, "sources", ctx["sources"], ctx["used"], error,
                              required=origin in ("evidence", "official"))
    extrapolated = fields.get("extrapolated")
    check_grade_strength(grade, known, ctx["sources"], fields.get("secondary"), extrapolated, error)
    check_population(parse_ages(fields.get("ages", "")), known, ctx["sources"], extrapolated, error)
    texts = {k: v for k, v in fields.items()}
    texts["rationale"] = block["body"]
    check_step1_refs(texts, ctx, error)


def run_checks(skill_dir, today, step1_dir=None, other_skills=None):
    """Return (errors, warnings, goal count, rule count, source count, goals).

    other_skills maps a skill name to its goals directory, for skill-qualified references."""
    skill_dir = Path(skill_dir)
    if step1_dir is None:
        step1_dir = skill_dir.parent / "how-pupils-learn" / "rules"
    if other_skills is None:
        other_skills = {KINDERGARTEN_SKILL: skill_dir.parent / KINDERGARTEN_SKILL / "goals"}
    step1_ids = read_step1_ids(Path(step1_dir))
    other_ids = {name: read_heading_ids(Path(path), r"\d{2,3}") for name, path in other_skills.items()}
    errors, warnings = [], []
    sources = parse_sources(skill_dir / "sources.md", today, errors)
    ctx = {
        "errors": errors, "sources": sources, "today": today, "used": set(), "goals": {},
        "step1_ids": step1_ids,
        "step1_prefixes": {i.split("-")[0] for i in step1_ids or ()},
        "other_ids": other_ids,
        "other_prefixes": {i.split("-")[0] for ids in other_ids.values() for i in ids or ()},
        "own_prefixes": {p for p, _ in GOAL_FILES.values()} | {FIT_PREFIX},
    }
    for path in sorted((skill_dir / "goals").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        check_contents(text, f"goals/{path.name}", errors, required=True)
        for block in split_blocks(text):
            check_goal(block, f"goals/{path.name}", ctx)
    check_goal_graph(ctx["goals"], errors)
    check_build_order(skill_dir / "build-order.md", ctx["goals"], sources, ctx["used"], errors)
    if (skill_dir / "build-order.md").exists():
        check_contents((skill_dir / "build-order.md").read_text(encoding="utf-8"), "build-order.md",
                       errors, level="## ", required=True)
    seen_rules, rule_count = set(), 0
    for path in sorted((skill_dir / "rules").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        blocks = split_blocks(text)
        rule_count += len(blocks)
        if path.name != "fit.md":
            errors.append(f"rules/{path.name}:-: only rules/fit.md is allowed")
            continue
        check_contents(text, f"rules/{path.name}", errors)
        for block in blocks:
            check_rule(block, f"rules/{path.name}", ctx, seen_rules)
    check_mirror_fit_refs(Path(step1_dir).parent / "SKILL.md", seen_rules, errors)
    whole_files = [("build-order.md", skill_dir / "build-order.md")]
    whole_files += [(f"goals/{p.name}", p) for p in sorted((skill_dir / "goals").glob("*.md"))]
    for label, path in whole_files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        report = lambda message, label=label: errors.append(f"{label}:-: {message}")
        check_qualified_refs({"text": text}, ctx, report)
        check_own_refs(text, ctx["own_prefixes"], ctx["goals"], seen_rules, sources, report)
    if (skill_dir / "SKILL.md").is_file():
        check_step1_refs({"text": (skill_dir / "SKILL.md").read_text(encoding="utf-8")}, ctx,
                         lambda message: errors.append(f"SKILL.md:-: {message}"))
        check_own_refs((skill_dir / "SKILL.md").read_text(encoding="utf-8"), ctx["own_prefixes"],
                       ctx["goals"], seen_rules, sources, lambda message: errors.append(f"SKILL.md:-: {message}"))
    if step1_ids is None:
        warnings.append(f"how-pupils-learn rules not found at {step1_dir}: how-pupils-learn ID references and clashes are not checked")
    for name, ids in other_ids.items():
        if ids is None:
            warnings.append(f"{name} goals not found at {other_skills[name]}: references {name}:<ID> are not checked")
    for source_id in sources:
        if source_id not in ctx["used"]:
            warnings.append(f"sources.md:{source_id}: source is not used by any goal, rule or build-order entry")
    return errors, warnings, len(ctx["goals"]), rule_count, len(sources), ctx["goals"]


def validate(skill_dir, today, step1_dir=None, other_skills=None):
    """Return (errors, warnings) for the skill at skill_dir."""
    return run_checks(skill_dir, today, step1_dir, other_skills)[:2]


def coverage_table(goals, key, columns, label):
    """Return (table lines, warnings) of the goal count per domain x column of goals[...][key]."""
    counts = {(d, c): 0 for d in DOMAINS for c in columns}
    for info in goals.values():
        for column in info[key]:
            if (info["domain"], column) in counts:
                counts[(info["domain"], column)] += 1
    width = max(len(d) for d in DOMAINS)
    lines = [f"{'domain':<{width}}  " + "  ".join(f"{c:>6}" for c in columns)]
    for domain in DOMAINS:
        lines.append(f"{domain:<{width}}  " + "  ".join(f"{counts[(domain, c)]:>6}" for c in columns))
    warnings = [f"coverage: no goals for {label} {c} x domain {d}" for (d, c), n in counts.items() if n == 0]
    return lines, warnings


def coverage_report(goals):
    """Return (table lines, warnings): goal count per domain x age band and per domain x school year."""
    age_lines, age_warnings = coverage_table(goals, "ages", list(AGE_GROUPS), "ages")
    year_lines, year_warnings = coverage_table(goals, "years", SCHOOL_YEARS, "school year")
    return age_lines + [""] + year_lines, age_warnings + year_warnings


def main(argv):
    args = [a for a in argv[1:] if a != "--coverage"]
    show_coverage = "--coverage" in argv[1:]
    skill_dir = Path(args[0]) if args else Path(__file__).resolve().parent.parent
    errors, warnings, goal_count, rule_count, source_count, goals = run_checks(skill_dir, date.today())
    if show_coverage:
        lines, coverage_warnings = coverage_report(goals)
        print("\n".join(lines))
        warnings += coverage_warnings
    for message in warnings:
        print(f"WARN: {message}")
    for message in errors:
        print(f"ERROR: {message}")
    if errors:
        return 1
    print(f"OK: {goal_count} goals, {rule_count} rules, {source_count} sources")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
