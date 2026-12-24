#!/usr/bin/env python3
"""Validate the rule files and sources of the how-children-learn skill.

Usage: check_rules.py [skill_dir]
Prints one ERROR/WARN line per problem; exits 1 when there is any error.
"""
import math
import re
import sys
from pathlib import Path

PREFIXES = {
    "memory.md": "MEM",
    "development.md": "DEV",
    "digital.md": "DIG",
    "motivation.md": "MOT",
    "game-ethics.md": "ETH",
    "struggling-learners.md": "SUP",
    "measuring.md": "MEA",
    "literacy.md": "LIT",
    "initial-sound.md": "SND",
    "numeracy.md": "CNT",
    "language.md": "LAN",
    "fine-motor.md": "HND",
    "decisions.md": "WIM",
    "myths.md": "MYTH",
}
REQUIRED_FIELDS = (
    "statement", "ages", "kind", "warning", "origin",
    "extrapolated", "secondary", "check", "sources",
)
KINDS = {"judgement", "how-to", "goal"}
YES_NO = {"yes", "no"}
GRADES = {"strong", "moderate", "limited", "consensus"}
SOURCE_TYPES = {
    "meta-analysis", "systematic-review", "peer-reviewed",
    "government", "professional", "commercial",
}
ACCESS = {"full-text", "abstract"}
AGE_GROUPS = {"2-4": (2.0, 4.0), "4-6": (4.0, 6.0), "6-7": (6.0, 8.0)}
# the youngest group counts as covered only when a source also reaches 2;0-2;5
YOUNGEST_BAND = ("2-2.5", (2.0, 2.5))
ADULT_AGE = 18.0
MAX_RULES_PER_FILE = 25
MAX_LINES_PER_FILE = 400

HEADING_RE = re.compile(r"^### (.+?): (.+)$")
RULE_ID_RE = re.compile(r"^([A-Z]+)-\d{2}$")
FIELD_RE = re.compile(r"^- ([a-z]+):[ \t]*(.*)$")
COMMENT_RE = re.compile(r"\s+#.*$")
SOURCE_ID_RE = re.compile(r"\bS\d{3}\b")
SOURCE_LINE_RE = re.compile(r"^- (S\d{3}) \| ")
POPULATION_RE = re.compile(r"^(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?|adult)$")
LANGUAGE_RE = re.compile(r"^[a-z]{2,3}(,\s*[a-z]{2,3})*$")
WARNING_INDEX_HEADING = "## Warning rules"
WARNING_INDEX_RE = re.compile(r"^- ([A-Z]+-\d{2}): (.+) \((.+)\) — (rules/[a-z-]+\.md)$")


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


def parse_ages(value):
    """Return the list of age groups of an ages value, or None when invalid."""
    if value == "all":
        return list(AGE_GROUPS)
    groups = [g.strip() for g in value.split(",")]
    return groups if groups and all(g in AGE_GROUPS for g in groups) else None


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
        parts = [p.strip() for p in line.split(" | ")]
        fields = {}
        for part in parts[2:]:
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
    """Return a {heading, fields, duplicates} dict for every ### block in a rule file."""
    blocks, current = [], None
    for line in text.splitlines():
        if line.startswith("### "):
            current = {"heading": line, "fields": {}, "duplicates": []}
            blocks.append(current)
        elif current is not None:
            match = FIELD_RE.match(line)
            if match and match.group(1) in current["fields"]:
                current["duplicates"].append(match.group(1))
            elif match:
                current["fields"][match.group(1)] = COMMENT_RE.sub("", match.group(2)).strip()
    return blocks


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
                    f"SKILL.md:{rule_id}: {label} in the warning index is '{listed}', "
                    f"rule has '{actual}'"
                )
    for rule_id in index:
        if rule_id not in warning_rules:
            errors.append(f"SKILL.md:{rule_id}: not a warning rule, remove it from the warning index")


def check_rule(block, filename, sources, seen_ids, used_sources, errors):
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
    expected = PREFIXES.get(Path(filename).name)
    if expected is None:
        error("rule file has no known ID prefix")
    elif RULE_ID_RE.match(rule_id).group(1) != expected:
        error(f"ID prefix must be {expected} in this file")

    for key in block["duplicates"]:
        error(f"duplicate field '{key}'")
    for key in REQUIRED_FIELDS:
        if key not in fields or (key != "sources" and not fields[key]):
            error(f"missing field '{key}'")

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

    for key, allowed in (("kind", KINDS), ("warning", YES_NO), ("secondary", YES_NO)):
        if fields.get(key) and fields[key] not in allowed:
            error(f"invalid {key} '{fields[key]}'")
    groups = parse_ages(fields["ages"]) if fields.get("ages") else None
    if fields.get("ages") and groups is None:
        error(f"invalid ages '{fields['ages']}'")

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

    extrapolated = fields.get("extrapolated")
    if extrapolated == "yes":
        error("extrapolated must be 'no' or a reason, not 'yes'")
    if groups and known and extrapolated == "no":
        intervals = [sources[s]["population"] for s in known if sources[s]["population"]]
        uncovered = [
            g for g in groups if not any(overlaps(AGE_GROUPS[g], i) for i in intervals)
        ]
        if uncovered:
            error(
                f"age group {', '.join(uncovered)} outside the cited source populations; "
                "extrapolated must not be 'no'"
            )
        band, band_range = YOUNGEST_BAND
        if "2-4" in groups and "2-4" not in uncovered and not any(
            overlaps(band_range, i) for i in intervals
        ):
            error(
                f"no cited source covers ages {band}; extrapolated must not be 'no'"
            )

    if grade == "strong" and (fields.get("secondary") == "yes" or extrapolated not in (None, "no")):
        error("grade 'strong' not allowed on a secondary or extrapolated rule")
    if grade == "strong" and known and not any(
        sources[s]["type"] in ("meta-analysis", "systematic-review") for s in known
    ):
        error("grade 'strong' needs at least one meta-analysis or systematic-review source")
    if grade and grade != "limited" and known:
        if all(sources[s]["type"] == "commercial" for s in known):
            error(f"grade '{grade}' not allowed when all sources are commercial")


def validate(skill_dir):
    """Return (errors, warnings) for the skill at skill_dir."""
    errors, warnings, _, _ = run_checks(skill_dir)
    return errors, warnings


def run_checks(skill_dir):
    """Return (errors, warnings, rule count, source count)."""
    skill_dir = Path(skill_dir)
    errors, warnings = [], []
    sources = parse_sources(skill_dir / "sources.md", errors)
    seen_ids, used_sources, rule_count = set(), set(), 0
    warning_rules = {}
    for path in sorted((skill_dir / "rules").glob("*.md")):
        filename = f"rules/{path.name}"
        text = path.read_text(encoding="utf-8")
        blocks = split_rules(text)
        check_contents(text, filename, errors, required=True)
        rule_count += len(blocks)
        for block in blocks:
            check_rule(block, filename, sources, seen_ids, used_sources, errors)
            heading = HEADING_RE.match(block["heading"])
            if heading and block["fields"].get("warning") == "yes":
                rule_id, title = heading.groups()
                warning_rules[rule_id] = (title, block["fields"].get("ages", ""), filename)
        if len(blocks) > MAX_RULES_PER_FILE:
            warnings.append(
                f"{filename}:-: {len(blocks)} rules, consider splitting (max {MAX_RULES_PER_FILE})"
            )
        line_count = len(text.splitlines())
        if line_count > MAX_LINES_PER_FILE:
            warnings.append(
                f"{filename}:-: {line_count} lines, consider splitting (max {MAX_LINES_PER_FILE})"
            )
    check_warning_index(skill_dir / "SKILL.md", warning_rules, errors)
    for source_id in sources:
        if source_id not in used_sources:
            warnings.append(f"sources.md:{source_id}: source is not used by any rule")
    return errors, warnings, rule_count, len(sources)


def main(argv):
    skill_dir = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errors, warnings, rule_count, source_count = run_checks(skill_dir)
    for message in warnings:
        print(f"WARN: {message}")
    for message in errors:
        print(f"ERROR: {message}")
    if errors:
        return 1
    print(f"OK: {rule_count} rules, {source_count} sources")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
