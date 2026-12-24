#!/usr/bin/env python3
"""Validate the advice rules, signal rules and sources of a specialist skill.

The shared validator of the six specialist skills. It is run through a skill's own
scripts/check_rules.py [--coverage] [skill_dir], which loads this file as a module of its own, calls
set_skill and adds the words a parent text of that field may not use.
Prints one ERROR/WARN line per problem; exits 1 when there is any error. With --coverage it also
prints the number of advice and signal rules per age band.
"""
import math
import re
import sys
from pathlib import Path

# advice prefix and signal prefix of each specialist skill
SPECIALISTS = {
    "speech-therapist": ("SPT", "SPS"),
    "occupational-therapist": ("OTA", "OTS"),
    "remedial-educator": ("RMA", "RMS"),
    "psychomotor-therapist": ("PMA", "PMS"),
    "developmental-psychologist": ("DPA", "DPS"),
    "giftedness-specialist": ("GFA", "GFS"),
}
CHILD_SKILLS = {
    "how-children-learn": ("rules",),
    "how-pupils-learn": ("rules",),
    "ready-for-first-grade": ("goals", "rules"),
    "ready-for-secondary-school": ("goals", "rules"),
}
# set by set_skill
ADVICE_PREFIX = None
SIGNAL_PREFIX = None
OTHER_SKILLS = dict(CHILD_SKILLS)
DECISION_PREFIX = "WIM"
DECISION_FILE = "decisions.md"
ADVICE_FIELDS = (
    "statement", "ages", "kind", "warning", "origin",
    "extrapolated", "secondary", "check", "sources",
)
SIGNAL_FIELDS = (
    "statement", "ages", "school-year", "data", "persistence", "false-positives",
    "parent-message", "referral", "in-care", "home-watch", "origin", "grade", "sources",
)
KINDS = {"judgement", "how-to", "goal"}
YES_NO = {"yes", "no"}
GRADES = {"strong", "moderate", "limited", "consensus"}
SOURCE_TYPES = {
    "meta-analysis", "systematic-review", "peer-reviewed",
    "government", "professional", "commercial",
}
ACCESS = {"full-text", "abstract"}
AGE_GROUPS = {"2-4": (2.0, 4.0), "4-6": (4.0, 6.0), "6-8": (6.0, 8.0), "8-10": (8.0, 10.0), "10-12": (10.0, 13.0)}
SCHOOL_YEARS = {"K0", "K1", "K2", "K3", "G1", "G2", "G3", "G4", "G5", "G6"}
ADULT_AGE = 18.0
NOT_MEASURED = "not measured yet:"
PARENT_FIELDS = ("parent-message", "referral", "in-care", "home-watch")
# whole-word patterns: compounds and plurals count, "enorm" and "achter de tablet" do not
BANNED_PARENT_PATTERNS = (
    r"\w*achterstand\w*", r"achterlo(?:opt|pen)", r"achterop", r"achter\s+op",
    r"(?:loopt|is|blijft|ligt|zit|staat)\s+(?:\w+\s+){0,3}achter(?!\s+(?:de|het|een)\b)",
    r"leeftijdsgeno(?:ot|ten)", r"\w*(?:taal|spraak)stoornis\w*", r"stottert",
    r"te laat", r"\w*percentiel\w*", r"(?!enorm\b)\w*norm(?:en)?", r"zou al moeten",
)
DIAGNOSIS_TERMS = (
    "dyslexie", "dyslectisch", "dyscalculie", "TOS", "taalontwikkelingsstoornis",
    "DCD", "ADHD", "ASS", "autisme", "stotteraar", "hoogbegaafd",
)
MAX_RULES_PER_FILE = 25
MAX_LINES_PER_FILE = 400

HEADING_RE = re.compile(r"^### (.+?): (.+)$")
RULE_ID_RE = re.compile(r"^([A-Z]+)-\d{2,3}$")
FIELD_RE = re.compile(r"^- ([a-z]+(?:-[a-z]+)*):[ \t]*(.*)$")
COMMENT_RE = re.compile(r"\s+#.*$")
SOURCE_ID_RE = re.compile(r"\bS\d{3}\b")
SOURCE_LINE_RE = re.compile(r"^- (S\d{3}) \| ")
POPULATION_RE = re.compile(r"^(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?|adult)$")
LANGUAGE_RE = re.compile(r"^[a-z]{2,3}(,\s*[a-z]{2,3})*$")
WARNING_INDEX_HEADING = "## Warning rules"
WARNING_INDEX_RE = re.compile(r"^- ([A-Z]+-\d{2,3}): (.+) \((.+)\) — (rules/[a-z-]+\.md)$")
# not \b: an underscore of Markdown emphasis may stand next to an ID
QUALIFIED_ID_RE = re.compile(r"(?<![A-Za-z0-9])([a-z][a-z-]*[a-z]):([A-Z]{2,5}-\d{2,3})(?![A-Za-z0-9])")
ANY_ID_RE = re.compile(r"(?<![A-Za-z0-9])([A-Z]{2,5})-(\d{2,3})(?![A-Za-z0-9])")
BANNED_RE = re.compile(r"(?i)\b(?:" + "|".join(BANNED_PARENT_PATTERNS) + r")\b")
DIAGNOSIS_RE = re.compile(
    r"(?i)\b(?:heeft|is|kan|lijdt aan|wijst op|wijzen op)\s+(?:\w+\s+){0,2}(?:" + "|".join(re.escape(t) for t in DIAGNOSIS_TERMS) + r")\b"
)


SPECIALIST_NAMES = "|".join(SPECIALISTS)
# a path counts, "speech-therapist" or "speech-therapist/remedial-educator" in a sentence does not
SPECIALIST_FILE_RE = re.compile(
    rf"(?:skills|\.\.)/({SPECIALIST_NAMES})(?![\w-])|(?<![\w-])({SPECIALIST_NAMES})/(?!(?:{SPECIALIST_NAMES})\b)"
)
# the copy in the skill itself; sync_urgent_notes.py writes it
URGENT_NOTES = "urgent-notes.md"
URGENT_NOTES_NAME = "${CLAUDE_SKILL_DIR}/" + URGENT_NOTES
OVERLAPS_RE = re.compile(r"Overlaps\b")
# after "Overlaps" an ID is a mark: words that send the reader to it make the rule rest on it
RELIES_RE = re.compile(
    rf"(?i)\b(?:instead|given|gives? way)\b|\b(?:see|read|use|by|under)\s+`?(?:{SPECIALIST_NAMES}):"
)
SENTENCE_END_RE = re.compile(r"[.!?][)\"'”’]*\s+")
LIST_MARKER_RE = re.compile(r"^(?:[-*]|\d+\.)\s+")


def set_skill(name):
    """Set this module up for one specialist skill: its prefixes and the skills it may cite."""
    global ADVICE_PREFIX, SIGNAL_PREFIX, OTHER_SKILLS
    ADVICE_PREFIX, SIGNAL_PREFIX = SPECIALISTS[name]
    others = {other: ("rules", "signals") for other in SPECIALISTS if other != name}
    OTHER_SKILLS = {**CHILD_SKILLS, **others}


def parse_population(value):
    """Return the half-open (start, end) age interval of a population, or None."""
    if value == "adult":
        return (ADULT_AGE, math.inf)
    match = POPULATION_RE.match(value)
    if not match:
        return None
    low = float(match.group(1))
    if match.group(2) == "adult":
        return (low, math.inf)
    high = float(match.group(2))
    # a whole-year bound includes that year; a fractional one ends in that month
    end = high + 1 if high.is_integer() else high + 1 / 12
    return (low, end) if high >= low else None


def overlaps(a, b):
    return min(a[1], b[1]) - max(a[0], b[0]) > 0


def parse_list(value, allowed):
    """Return the items of a comma list, all of them in allowed, or None; 'all' is every item."""
    if value == "all":
        return list(allowed)
    items = [item.strip() for item in value.split(",")]
    return items if items and all(item in allowed for item in items) else None


def parse_sources(path, errors):
    """Return {source id: {"type", "population"}}; lines after a "## Notes" heading are skipped."""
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
        if source_id in sources:
            errors.append(f"{where}: duplicate source ID")
        fields = {}
        for part in [p.strip() for p in line.split(" | ")][2:]:
            key, _, value = part.partition(":")
            fields[key.strip()] = value.strip()
        sources[source_id] = {"type": fields.get("type"), "population": None}
        for key in ("type", "population", "language", "access"):
            if not fields.get(key):
                errors.append(f"{where}: missing field '{key}'")
        if fields.get("type") and fields["type"] not in SOURCE_TYPES:
            errors.append(f"{where}: invalid type '{fields['type']}'")
        if fields.get("access") and fields["access"] not in ACCESS:
            errors.append(f"{where}: invalid access '{fields['access']}'")
        if fields.get("language") and not LANGUAGE_RE.match(fields["language"]):
            errors.append(f"{where}: invalid language '{fields['language']}'")
        if fields.get("population"):
            interval = parse_population(fields["population"])
            if interval is None:
                errors.append(f"{where}: invalid population '{fields['population']}'")
            sources[source_id]["population"] = interval
    return sources


def split_rules(text):
    """Return a {heading, fields, duplicates, continued} dict for every ### block in a rule file."""
    blocks, current, last_field = [], None, None
    for line in text.splitlines():
        if line.startswith("### "):
            current = {"heading": line, "fields": {}, "duplicates": [], "continued": []}
            blocks.append(current)
            last_field = None
        elif current is not None:
            match = FIELD_RE.match(line)
            if match and match.group(1) in current["fields"]:
                current["duplicates"].append(match.group(1))
            elif match:
                current["fields"][match.group(1)] = COMMENT_RE.sub("", match.group(2)).strip()
            elif line.strip() and last_field:
                current["continued"].append(last_field)
            last_field = match.group(1) if match else None
    return blocks


def check_contents(text, filename, errors):
    """Add an error when the '## Contents' list is missing or differs from the ### headings."""
    lines = text.splitlines()
    if "## Contents" not in lines:
        errors.append(f"{filename}:-: no ## Contents list")
        return
    bullets, in_contents = [], False
    for line in lines:
        if line.startswith("#"):
            in_contents = line == "## Contents"
        elif in_contents and line.startswith("- "):
            bullets.append(line[2:].strip())
    headings = [l[4:].strip() for l in lines if l.startswith("### ")]
    for index in range(max(len(bullets), len(headings))):
        bullet = bullets[index] if index < len(bullets) else None
        heading = headings[index] if index < len(headings) else None
        if bullet != heading:
            errors.append(f"{filename}:-: contents list differs at {bullet or heading}")
            return


def check_warning_index(skill_md, warning_rules, errors):
    """Compare the '## Warning rules' index in SKILL.md with the warning rules.

    warning_rules: {rule id: (title, ages, file)}. Skipped when there is no SKILL.md; a SKILL.md
    without the section counts as an empty index.
    """
    if not skill_md.exists():
        return
    index, in_section = {}, False
    for line in skill_md.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_section = line.strip() == WARNING_INDEX_HEADING
        elif in_section and line.startswith("- "):
            match = WARNING_INDEX_RE.match(line)
            if not match:
                errors.append(f"SKILL.md:-: malformed warning index line: {line[:60]}")
                continue
            rule_id, title, ages, filename = match.groups()
            if rule_id in index:
                errors.append(f"SKILL.md:{rule_id}: duplicate entry in warning index")
            index[rule_id] = (title, ages, filename)
    for rule_id, expected in warning_rules.items():
        if rule_id not in index:
            errors.append(f"SKILL.md:{rule_id}: warning rule missing from the warning index")
            continue
        for label, listed, actual in zip(("title", "ages", "file"), index[rule_id], expected):
            if listed != actual:
                errors.append(
                    f"SKILL.md:{rule_id}: {label} in the warning index is '{listed}', rule has '{actual}'"
                )
    for rule_id in index:
        if rule_id not in warning_rules:
            errors.append(f"SKILL.md:{rule_id}: not a warning rule, remove it from the warning index")


def read_ids(directories):
    """Return the IDs of the ### headings in the .md files of the directories, or None when none exists."""
    found = [Path(d) for d in directories if Path(d).is_dir()]
    if not found:
        return None
    ids = set()
    for directory in found:
        for path in sorted(directory.glob("*.md")):
            for line in path.read_text(encoding="utf-8").splitlines():
                match = re.match(r"^### ([A-Z]{2,5}-\d{2,3}): ", line)
                if match:
                    ids.add(match.group(1))
    return ids


def default_other_skills(skill_dir):
    """Map each skill this skill may cite to the sibling directories that hold its IDs."""
    parent = Path(skill_dir).parent
    return {name: [parent / name / folder for folder in folders] for name, folders in OTHER_SKILLS.items()}


def check_references(text, label, ctx, errors):
    """Check the cited IDs: a skill-qualified ID must exist in that skill, an unqualified one with this
    skill's prefix must be a rule here, and another skill's ID needs its skill name."""
    for skill, ref in QUALIFIED_ID_RE.findall(text):
        if skill not in ctx["other_ids"]:
            errors.append(f"{label}: unknown skill '{skill}' in '{skill}:{ref}'")
        elif ctx["other_ids"][skill] is not None and ref not in ctx["other_ids"][skill]:
            errors.append(f"{label}: unknown rule {skill}:{ref}")
    for prefix, number in ANY_ID_RE.findall(QUALIFIED_ID_RE.sub(" ", text)):
        ref = f"{prefix}-{number}"
        if prefix in ctx["own_prefixes"]:
            if ref not in ctx["own_ids"]:
                errors.append(f"{label}: unknown ID {ref}")
        elif prefix in ctx["other_prefixes"]:
            errors.append(f"{label}: unknown ID {ref}; cite another skill's ID with its skill name")


def sentences(text):
    """Yield (rule id or '-', [(line number, piece of the sentence)]) for every sentence of a Markdown text.

    A sentence may run over several lines; an empty line, a heading, a list item or a table row ends it."""
    rule_id, sentence, previous_is_single = "-", [], False
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        starts_block = line.startswith(("#", "|")) or LIST_MARKER_RE.match(line)
        if sentence and (not line or starts_block or previous_is_single):
            yield rule_id, sentence
            sentence = []
        previous_is_single = line.startswith(("#", "|"))
        heading = HEADING_RE.match(line)
        if heading:
            rule_id = heading.group(1)
        rest = LIST_MARKER_RE.sub("", line)
        while rest:
            end = SENTENCE_END_RE.search(rest + " ")
            piece, rest = (rest[:end.end()], rest[end.end():]) if end else (rest, "")
            sentence.append((number, piece))
            if end:
                yield rule_id, sentence
                sentence = []
    if sentence:
        yield rule_id, sentence


def check_overlaps(text, filename, errors):
    """An ID of another specialist skill may only stand in a sentence that starts with 'Overlaps', outside a
    field, and nothing in that sentence may rest on it."""
    lines = text.splitlines()
    for rule_id, sentence in sentences(text):
        is_mark = OVERLAPS_RE.match(sentence[0][1])
        if is_mark and FIELD_RE.match(lines[sentence[0][0] - 1]):
            reason = "stands in a field, not in the rationale"
        elif is_mark and RELIES_RE.search(" ".join(piece for _, piece in sentence)):
            reason = 'is more than a mark: nothing may rest on an ID after "Overlaps"'
        elif is_mark:
            continue
        else:
            reason = 'stands outside a sentence that starts with "Overlaps"'
        for number, piece in sentence:
            for skill, ref in QUALIFIED_ID_RE.findall(piece):
                if skill in SPECIALISTS and SPECIALISTS[skill][0] != ADVICE_PREFIX:
                    errors.append(f"{filename}:{rule_id}: {skill}:{ref} (line {number}) {reason}")


def check_other_files(text, filename, errors):
    """No text of the skill names a file of another specialist skill."""
    for number, line in enumerate(text.splitlines(), 1):
        for match in SPECIALIST_FILE_RE.finditer(line):
            skill = match.group(1) or match.group(2)
            if SPECIALISTS[skill][0] != ADVICE_PREFIX:
                errors.append(f"{filename}:-: names a file of another specialist skill, {skill} (line {number})")


def check_urgent_notes(skill_dir, errors):
    """SKILL.md names the skill's own copy of the urgent list, which exists."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return
    if URGENT_NOTES_NAME not in skill_md.read_text(encoding="utf-8"):
        errors.append(f"SKILL.md:-: does not name {URGENT_NOTES_NAME}")
    if not (skill_dir / URGENT_NOTES).is_file():
        errors.append(f"SKILL.md:-: {URGENT_NOTES_NAME} not found")


def check_heading(block, filename, expected_prefix, seen_ids, errors):
    """Return (rule id, error function) for a well-formed heading, or (None, None)."""
    heading = HEADING_RE.match(block["heading"])
    if not heading or not RULE_ID_RE.match(heading.group(1)):
        errors.append(f"{filename}:-: malformed rule heading: {block['heading']}")
        return None, None
    rule_id = heading.group(1)

    def error(message):
        errors.append(f"{filename}:{rule_id}: {message}")

    if rule_id in seen_ids:
        error("duplicate rule ID")
    seen_ids.add(rule_id)
    if RULE_ID_RE.match(rule_id).group(1) != expected_prefix:
        error(f"ID prefix must be {expected_prefix} in this file")
    for key in block["duplicates"]:
        error(f"duplicate field '{key}'")
    for key in block["continued"]:
        error(f"text after field '{key}' on a new line; a field is one line")
    return rule_id, error


def check_grade_and_sources(fields, error, sources, used_sources):
    """Check origin, grade and the cited sources; return (grade, known source IDs)."""
    origin = fields.get("origin")
    is_decision = origin == "decision: owner"
    if origin and origin != "evidence" and not is_decision:
        error(f"invalid origin '{origin}'")
    grade = fields.get("grade")
    if is_decision and grade is not None:
        error("field 'grade' not allowed on a decision rule")
    if origin == "evidence" and not grade:
        error("missing field 'grade'")
    if grade and grade not in GRADES:
        error(f"invalid grade '{grade}'")
        grade = None
    cited = [s.strip() for s in fields.get("sources", "").split(",") if s.strip()]
    if origin == "evidence" and not cited:
        error("field 'sources' needs at least one source on an evidence rule")
    known = []
    for source_id in cited:
        if source_id in sources:
            known.append(source_id)
            used_sources.add(source_id)
        else:
            error(f"unknown source '{source_id}'")
    for source_id in SOURCE_ID_RE.findall(fields.get("research", "")):
        if source_id in sources:
            used_sources.add(source_id)
        else:
            error(f"unknown source '{source_id}' in research")
    if grade == "strong" and known and not any(
        sources[s]["type"] in ("meta-analysis", "systematic-review") for s in known
    ):
        error("grade 'strong' needs at least one meta-analysis or systematic-review source")
    if grade and grade != "limited" and known and all(sources[s]["type"] == "commercial" for s in known):
        error(f"grade '{grade}' not allowed when all sources are commercial")
    return grade, known


def check_advice(block, filename, sources, seen_ids, used_sources, errors):
    expected = DECISION_PREFIX if Path(filename).name == DECISION_FILE else ADVICE_PREFIX
    rule_id, error = check_heading(block, filename, expected, seen_ids, errors)
    if rule_id is None:
        return
    fields = block["fields"]
    for key in ADVICE_FIELDS:
        if key not in fields or (key != "sources" and not fields[key]):
            error(f"missing field '{key}'")
    grade, known = check_grade_and_sources(fields, error, sources, used_sources)
    for key, allowed in (("kind", KINDS), ("warning", YES_NO), ("secondary", YES_NO)):
        if fields.get(key) and fields[key] not in allowed:
            error(f"invalid {key} '{fields[key]}'")
    groups = parse_list(fields["ages"], AGE_GROUPS) if fields.get("ages") else None
    if fields.get("ages") and groups is None:
        error(f"invalid ages '{fields['ages']}'")
    if fields.get("school-year") and parse_list(fields["school-year"], SCHOOL_YEARS) is None:
        error(f"invalid school-year '{fields['school-year']}'")
    extrapolated = fields.get("extrapolated")
    if extrapolated == "yes":
        error("extrapolated must be 'no' or a reason, not 'yes'")
    if groups and known and extrapolated == "no":
        intervals = [sources[s]["population"] for s in known if sources[s]["population"]]
        uncovered = [g for g in groups if not any(overlaps(AGE_GROUPS[g], i) for i in intervals)]
        if uncovered:
            error(
                f"age group {', '.join(uncovered)} outside the cited source populations; "
                "extrapolated must not be 'no'"
            )
    if grade == "strong" and (fields.get("secondary") == "yes" or extrapolated not in (None, "no")):
        error("grade 'strong' not allowed on a secondary or extrapolated rule")


def check_signal(block, filename, sources, seen_ids, used_sources, errors):
    rule_id, error = check_heading(block, filename, SIGNAL_PREFIX, seen_ids, errors)
    if rule_id is None:
        return
    fields = block["fields"]
    # grade is checked with the origin: a decision signal has none
    for key in (k for k in SIGNAL_FIELDS if k != "grade"):
        if key not in fields:
            error(f"missing field '{key}'")
        elif key != "sources" and not fields[key]:
            error(f"empty field '{key}'")
    check_grade_and_sources(fields, error, sources, used_sources)
    if fields.get("ages") and parse_list(fields["ages"], AGE_GROUPS) is None:
        error(f"invalid ages '{fields['ages']}'")
    for year in [y.strip() for y in fields.get("school-year", "").split(",") if y.strip()]:
        if year != "all" and year not in SCHOOL_YEARS:
            error(f"invalid school-year '{year}'")
    data = fields.get("data", "")
    if data.startswith(NOT_MEASURED) and not data[len(NOT_MEASURED):].strip():
        error("data names no measurement")
    for key in PARENT_FIELDS:
        message = fields.get(key, "")
        if BANNED_RE.search(message):
            error(f"yardstick word in {key}")
        if DIAGNOSIS_RE.search(message):
            error(f"diagnosis as a fact in {key}")


def rule_files(skill_dir):
    """Yield (label, path, kind) for every rule and signal file."""
    for folder, kind in (("rules", "advice"), ("signals", "signal")):
        for path in sorted((Path(skill_dir) / folder).glob("*.md")):
            yield f"{folder}/{path.name}", path, kind


def validate(skill_dir, other_skills=None):
    """Return (errors, warnings) for the skill at skill_dir.

    other_skills maps the name of another skill to the directories that hold its IDs; by default the
    sibling skills of OTHER_SKILLS."""
    errors, warnings, _ = run_checks(skill_dir, other_skills)
    return errors, warnings


def run_checks(skill_dir, other_skills=None):
    """Return (errors, warnings, {"advice": n, "signal": n, "sources": n})."""
    skill_dir = Path(skill_dir)
    if other_skills is None:
        other_skills = default_other_skills(skill_dir)
    other_ids = {name: read_ids(dirs) for name, dirs in other_skills.items()}
    errors, warnings = [], []
    sources = parse_sources(skill_dir / "sources.md", errors)
    seen_ids, used_sources = set(), set()
    counts = {"advice": 0, "signal": 0}
    warning_rules = {}
    for label, path, kind in rule_files(skill_dir):
        text = path.read_text(encoding="utf-8")
        blocks = split_rules(text)
        check_contents(text, label, errors)
        counts[kind] += len(blocks)
        check = check_advice if kind == "advice" else check_signal
        for block in blocks:
            check(block, label, sources, seen_ids, used_sources, errors)
            heading = HEADING_RE.match(block["heading"])
            if kind == "advice" and heading and block["fields"].get("warning") == "yes":
                rule_id, title = heading.groups()
                warning_rules[rule_id] = (title, block["fields"].get("ages", ""), label)
        if len(blocks) > MAX_RULES_PER_FILE:
            warnings.append(f"{label}:-: {len(blocks)} rules, consider splitting (max {MAX_RULES_PER_FILE})")
        line_count = len(text.splitlines())
        if line_count > MAX_LINES_PER_FILE:
            warnings.append(f"{label}:-: {line_count} lines, consider splitting (max {MAX_LINES_PER_FILE})")
    check_warning_index(skill_dir / "SKILL.md", warning_rules, errors)
    own_prefixes = {ADVICE_PREFIX, SIGNAL_PREFIX, DECISION_PREFIX}
    ctx = {
        "other_ids": other_ids,
        "own_ids": seen_ids,
        "own_prefixes": own_prefixes,
        # those of the specialist skills count also when such a skill is not on disk
        "other_prefixes": (
            {i.split("-")[0] for ids in other_ids.values() for i in ids or ()}
            | {prefix for pair in SPECIALISTS.values() for prefix in pair}
        ) - own_prefixes,
    }
    texts = [(label, path) for label, path, _ in rule_files(skill_dir)]
    texts += [(name, skill_dir / name) for name in ("SKILL.md", "sources.md")]
    for label, path in texts:
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            check_references(text, f"{label}:-", ctx, errors)
            check_overlaps(text, label, errors)
            check_other_files(text, label, errors)
    check_urgent_notes(skill_dir, errors)
    for name, ids in other_ids.items():
        if ids is None:
            warnings.append(f"{name} not found at {other_skills[name][0]}: references {name}:<ID> are not checked")
    for source_id in sources:
        if source_id not in used_sources:
            warnings.append(f"sources.md:{source_id}: source is not used by any rule")
    return errors, warnings, {**counts, "sources": len(sources)}


def coverage_report(skill_dir):
    """Return a Markdown table of the advice and signal rules per age band ('all' counts in every band)."""
    per_band = {band: {"advice": 0, "signal": 0} for band in AGE_GROUPS}
    for _, path, kind in rule_files(skill_dir):
        for block in split_rules(path.read_text(encoding="utf-8")):
            groups = parse_list(block["fields"].get("ages", ""), AGE_GROUPS) or []
            for band in groups:
                per_band[band][kind] += 1
    lines = ["| band | advice | signals |", "|---|---|---|"]
    lines += [f"| {band} | {c['advice']} | {c['signal']} |" for band, c in per_band.items()]
    return "\n".join(lines)


def main(argv, default_dir):
    """Check the skill named in argv, or the one at default_dir; return the exit code."""
    args = argv[1:]
    coverage = "--coverage" in args
    args = [a for a in args if a != "--coverage"]
    skill_dir = Path(args[0]) if args else Path(default_dir)
    errors, warnings, counts = run_checks(skill_dir)
    for message in warnings:
        print(f"WARN: {message}")
    for message in errors:
        print(f"ERROR: {message}")
    if coverage:
        print(coverage_report(skill_dir))
    if errors:
        return 1
    print(f"OK: {counts['advice']} rules, {counts['signal']} signals, {counts['sources']} sources")
    return 0


if __name__ == "__main__":
    print("Run the check of one skill: skills/<skill>/scripts/check_rules.py [--coverage] [skill_dir]", file=sys.stderr)
    sys.exit(2)
