#!/usr/bin/env python3
"""Check the topic files and the goals files of the ask-about-my-child skill.

Usage: check_topics.py [--repo ROOT]
ROOT is the repository, or a folder that holds only this skill (an unpacked ZIP). Prints one line per
problem and exits 1 when there is any ERROR. When the other skills are there too, it also compares
every entry with the rules and sources it cites, and the goals files with the goals they come from; without them it says that it skipped that.
"""
import argparse
import re
import sys
from pathlib import Path

SKILL_NAME = "ask-about-my-child"
PREFIXES = {
    "sleep-and-screens": "SLEEP", "feelings-and-hard-times": "FEEL", "behaviour-and-attention": "BEHAVE",
    "motivation-and-practice": "MOTIV", "friends-and-school": "SCHOOL", "learning-fast": "FAST",
    "speech-and-language": "SPEECH", "reading-and-spelling": "READ", "numbers-and-maths": "MATHS",
    "hands-and-daily-skills": "HANDS", "moving-and-play": "MOVE", "ready-for-school": "READY",
}
ANSWERS, SOMEONE, SOURCES = "Answers", "When to talk to someone", "Sources"
SECTIONS = [ANSWERS, SOMEONE, SOURCES]
FIELDS = {
    ANSWERS: ["ages", "answer", "evidence", "caveat", "from", "sources"],
    SOMEONE: ["ages", "pattern", "period", "who", "caveat", "from", "sources"],
}
FIRST_SOMEONE_NUMBER = 50
MAX_SENTENCES = 4
MAX_DESCRIPTION = 1024

# the last year counts: "10-12" is 10, 11 and 12; "6-7" is a band of the kindergarten skills
BANDS = {"2-4": (2, 3), "4-6": (4, 5), "6-7": (6, 7), "6-8": (6, 7), "8-10": (8, 9), "10-12": (10, 11, 12)}
ENTRY_BANDS = {"2-4", "4-6", "6-8", "8-10", "10-12"}
# what "ages: all" means in a skill that does not cover 2 to 12
ALL_YEARS = {
    "how-children-learn": range(2, 8), "ready-for-first-grade": range(2, 8),
    "how-pupils-learn": range(6, 13), "ready-for-secondary-school": range(6, 13),
}
GRADES = ["consensus", "limited", "moderate", "strong"]  # weakest first

FIRST_GRADE, SECONDARY = "ready-for-first-grade", "ready-for-secondary-school"
# file: (the skill its goals come from, the school years it covers); kindergarten holds every goal of its skill
GOAL_FILES = {
    "kindergarten": (FIRST_GRADE, {"K0", "K1", "K2", "K3", "G1"}),
    "grades-1-and-2": (SECONDARY, {"G1", "G2"}),
    "grades-3-and-4": (SECONDARY, {"G3", "G4"}),
    "grades-5-and-6": (SECONDARY, {"G5", "G6"}),
}
SCHOOL_YEARS = ["K0", "K1", "K2", "K3", "G1", "G2", "G3", "G4", "G5", "G6"]
ORIGIN_LABELS = {
    "official goal, to reach", "official goal, to pursue", "old official goal, to pursue", "curriculum of GO!",
    "curriculum of OVSG", "curriculum of KOV", "learning line of Mediawijs", "research", "Dutch goal (Netherlands)",
}
MAX_GOAL_WORDS = 45

GOAL_LINE_RE = re.compile(r"^- ([^|]*) \| ([^|]*\S) \| ([^|]*\S) \| ([A-Z]+-\d+)$")
ENTRY_RE = re.compile(r"^### ([A-Z]+)-(\d{2}): \S.*$")
FIELD_RE = re.compile(r"^- ([a-z-]+):[ \t]*(.*)$")
QUALIFIED_RE = re.compile(r"^([a-z][a-z-]*):([A-Z]+-?\d+)$")
SOURCE_LINE_RE = re.compile(r"^- ([a-z][a-z-]*:[A-Z]\d+) \| (.*\S) \| (https?://\S+|no URL)$")
RULE_HEAD_RE = re.compile(r"^### ([A-Z]+-\d+): ")
SOURCE_ID_RE = re.compile(r"(?:\b([a-z]+(?:-[a-z]+)+)[ :])?\b([SG]\d{3,})\b")
REFERENCE_RE = re.compile(r"\]\(([^)\s]+)[^)]*\)|`([^`\n]+)`")
OUTSIDE_RE = re.compile(r"\.\./|\$\{|^~|^/(?:Users|home|private|tmp|var)/|^(?:\./)?(?:skills|specialists)/")
FILE_RE = re.compile(r"^[\w./-]+\.(?:md|py)$")


class Report:
    def __init__(self):
        self.errors, self.warnings, self.notes = [], [], []

    def error(self, where, text):
        self.errors.append(f"{where}: {text}")

    def warn(self, where, text):
        self.warnings.append(f"{where}: {text}")


class Entry:
    def __init__(self, where, section):
        self.where, self.section, self.fields = where, section, {}

    def items(self, name):
        return [part.strip() for part in self.fields.get(name, "").split(",") if part.strip()]


class Topic:
    def __init__(self, where):
        self.where, self.entries, self.sources = where, [], {}


def years(value, skill=None):
    """Return the set of years of an ages value, or None when it has an unknown band."""
    if value == "all":
        return set(ALL_YEARS.get(skill, range(2, 13)))
    bands = [band.strip() for band in value.split(",")]
    if any(band not in BANDS for band in bands):
        return None
    return {year for band in bands for year in BANDS[band]}


# --- the format of one topic file ---------------------------------------------------------------

def parse_topic(where, text, prefix, seen_ids, report):
    topic = Topic(where)
    lines = text.splitlines()
    if not lines or not re.match(r"^# \S", lines[0]):
        report.error(where, "the first line must be the title ('# ...')")
    section, entry, introduction, sections = None, None, False, []
    for number, line in enumerate(lines, 1):
        at = f"{where}: line {number}"
        if not line.strip() or (number == 1 and line.startswith("# ")):
            continue
        if line.startswith("## "):
            section, entry = line[3:].strip(), None
            if section not in SECTIONS:
                report.error(at, f"unknown section '{section}'")
            sections.append(section)
        elif line.startswith("### "):
            entry = start_entry(at, line, section, prefix, topic, seen_ids, report)
        elif line.startswith("#"):
            report.error(at, "unexpected heading")
        elif section is None:
            introduction = True
        elif section == SOURCES:
            add_source(at, line, topic, report)
        elif entry is not None:
            add_field(at, line, entry, report)
        else:
            report.error(at, "text outside an entry")
    if not introduction:
        report.error(where, "the introduction under the title is missing")
    known = [name for name in sections if name in SECTIONS]
    if known != sorted(set(known), key=SECTIONS.index):
        report.error(where, "sections must stand once and in the order " + ", ".join(SECTIONS))
    for item in topic.entries:
        check_fields(item, report)
    check_source_list(topic, report)
    return topic


def start_entry(at, line, section, prefix, topic, seen_ids, report):
    match = ENTRY_RE.match(line)
    if not match:
        report.error(at, "entry heading must look like '### SLEEP-01: title'")
        entry_id = line[4:].strip()
    else:
        entry_id = f"{match.group(1)}-{match.group(2)}"
        where = f"{topic.where}: {entry_id}"
        if prefix and match.group(1) != prefix:
            report.error(where, f"prefix must be {prefix}")
        if entry_id in seen_ids:
            report.error(where, f"ID used twice (also in {seen_ids[entry_id]})")
        seen_ids.setdefault(entry_id, topic.where)
        number = int(match.group(2))
        if section == ANSWERS and not 1 <= number < FIRST_SOMEONE_NUMBER:
            report.error(where, "answer IDs run from 01 to 49")
        if section == SOMEONE and number < FIRST_SOMEONE_NUMBER:
            report.error(where, "IDs under 'When to talk to someone' run from 50")
    entry = Entry(f"{topic.where}: {entry_id}", section)
    topic.entries.append(entry)
    return entry


def add_field(at, line, entry, report):
    match = FIELD_RE.match(line)
    if not match:
        report.error(at, "each field must stand on one line, as '- name: value'")
        return
    name, value = match.group(1), match.group(2).strip()
    if name in entry.fields:
        report.error(entry.where, f"field {name} twice")
    entry.fields[name] = value


def check_fields(entry, report):
    expected = FIELDS.get(entry.section)
    if expected is None:
        return
    for name in expected:
        if name not in entry.fields:
            report.error(entry.where, f"missing field {name}")
        elif not entry.fields[name]:
            report.error(entry.where, f"empty field {name}")
    for name in entry.fields:
        if name not in expected:
            report.error(entry.where, f"unknown field {name}")
    order = [name for name in entry.fields if name in expected]
    if order != [name for name in expected if name in entry.fields]:
        report.error(entry.where, "field order must be " + ", ".join(expected))
    ages = entry.fields.get("ages")
    if ages and ages != "all" and any(age not in ENTRY_BANDS for age in entry.items("ages")):
        report.error(entry.where, f"ages '{ages}' must be all, or some of 2-4, 4-6, 6-8, 8-10, 10-12")
    evidence = entry.fields.get("evidence")
    if evidence and evidence not in GRADES + ["goal"]:
        report.error(entry.where, f"evidence '{evidence}' is not strong, moderate, limited, consensus or goal")
    for name in ("from", "sources"):
        for item in entry.items(name):
            if not QUALIFIED_RE.match(item):
                report.error(entry.where, f"'{item}' in {name} must look like skill-name:ID")
    count = len(re.findall(r"[.!?][\"')]*(?=\s+[\"'(]?[A-Z0-9]|$)", entry.fields.get("answer", "")))
    if count > MAX_SENTENCES:
        report.warn(entry.where, f"the answer has about {count} sentences, more than {MAX_SENTENCES}")


def add_source(at, line, topic, report):
    match = SOURCE_LINE_RE.match(line)
    if not match:
        report.error(at, "source line must look like '- skill-name:S001 | citation | URL or \"no URL\"'")
        return
    if match.group(1) in topic.sources:
        report.error(at, f"{match.group(1)} is listed twice")
    topic.sources[match.group(1)] = match.group(3)


def check_source_list(topic, report):
    used = {}
    for entry in topic.entries:
        for source in entry.items("sources"):
            used.setdefault(source, entry.where)
    for source, where in used.items():
        if source not in topic.sources:
            report.error(where, f"{source} is not in ## Sources")
    for source in topic.sources:
        if source not in used:
            report.error(topic.where, f"{source} is used by no entry")


# --- the format of one goals file ---------------------------------------------------------------

class GoalFile:
    def __init__(self, where, skill, covered):
        self.where, self.skill, self.covered = where, skill, covered
        self.lines, self.sources = [], {}  # lines: (goal ID, school years, origin label)


def origin_label(value):
    """Return the words for parents of a goal-origin value, or None when it has an unknown form."""
    if value.startswith("official-to-reach"):
        return "official goal, to reach"
    if value.startswith("official-to-pursue: OD"):
        return "old official goal, to pursue"
    if value.startswith("official-to-pursue"):
        return "official goal, to pursue"
    network = re.search(r"\b(GO!|OVSG|KOV)", value) if value.startswith("curriculum") else None
    if network:
        return f"curriculum of {network.group(1)}"
    if value.startswith("curriculum: Mediawijs"):
        return "learning line of Mediawijs"
    if value.startswith("research"):
        return "research"
    return "Dutch goal (Netherlands)" if value.startswith("mapped") else None


def parse_goals(name, text, report):
    skill, covered = GOAL_FILES[name]
    goals = GoalFile(f"goals/{name}.md", skill, covered)
    lines = text.splitlines()
    if not lines or not re.match(r"^# \S", lines[0]):
        report.error(goals.where, "the first line must be the title ('# ...')")
    section, introduction, source_lines = None, False, []
    for number, line in enumerate(lines, 1):
        at = f"{goals.where}: line {number}"
        if re.search(r"\bTODO\b", line):
            report.error(at, "TODO is not filled in")
        if not line.strip() or (number == 1 and line.startswith("# ")):
            continue
        if line.startswith("## "):
            if section == SOURCES:
                report.error(at, "## Sources must be the last section")
            section = line[3:].strip()
        elif line.startswith("#"):
            report.error(at, "unexpected heading")
        elif section is None:
            if line.startswith("source:"):
                source_lines.append(line.strip())
            else:
                introduction = True
        elif section == SOURCES:
            add_source(at, line, goals, report)
        else:
            add_goal(at, line, goals, report)
    if not introduction:
        report.error(goals.where, "the introduction under the title is missing")
    if source_lines != [f"source: {skill}"]:
        report.error(goals.where, f"one line above the first section must be 'source: {skill}'")
    if section != SOURCES:
        report.error(goals.where, "the last section must be ## Sources")
    elif not goals.sources:
        report.error(goals.where, "there is no source under ## Sources")
    ids = [goal_id for goal_id, _, _ in goals.lines]
    for goal_id in sorted(set(ids)):
        if ids.count(goal_id) > 1:
            report.error(goals.where, f"{goal_id} stands here {ids.count(goal_id)} times")
    return goals


def add_goal(at, line, goals, report):
    match = GOAL_LINE_RE.match(line)
    if not match or any(part != part.strip() for part in match.groups()[1:]):
        report.error(at, "goal line must look like '- text | school years | origin | ID'")
        return
    text, school_years, origin, goal_id = match.groups()
    if not text.strip():
        report.error(at, f"{goal_id} has an empty text")
    elif text != text.strip():
        report.error(at, "goal line must look like '- text | school years | origin | ID'")
    named = school_years.split(", ")
    if named != [year for year in SCHOOL_YEARS if year in named]:
        report.error(at, f"school years '{school_years}' must be some of {', '.join(SCHOOL_YEARS)}, in that order")
    elif not goals.covered & set(named):
        report.error(at, f"{goal_id} has no year of this file ({school_years})")
    if origin not in ORIGIN_LABELS:
        report.error(at, f"unknown origin '{origin}'")
    count = len(text.split())
    if count > MAX_GOAL_WORDS:
        report.warn(at, f"the text of {goal_id} has {count} words, more than {MAX_GOAL_WORDS}")
    goals.lines.append((goal_id, school_years, origin))


def read_goals(skill, report):
    """Return the goals files that are there; report the missing and the unknown ones."""
    found = []
    for path in sorted((skill / "goals").glob("*.md")):
        if path.stem not in GOAL_FILES:
            report.error(f"goals/{path.name}", "unknown goals file")
    for name in GOAL_FILES:
        path = skill / "goals" / f"{name}.md"
        if path.is_file():
            found.append(parse_goals(name, path.read_text(encoding="utf-8"), report))
        else:
            report.error(f"goals/{name}.md", "the file is missing")
    return found


# --- the skill folder ---------------------------------------------------------------------------

def frontmatter_value(text, name):
    match = re.search(rf"^{name}:[ \t]*(.*)$", text.split("\n---", 1)[0], re.MULTILINE)
    return match.group(1).strip().strip("\"'") if match else ""


def check_folder(skill, text, report):
    if frontmatter_value(text, "name") != skill.name:
        report.error("SKILL.md", f"the frontmatter name must be '{skill.name}', the name of the folder")
    value = frontmatter_value(text, "description")
    if not value.startswith("Use when"):
        report.error("SKILL.md", "the frontmatter needs a description that starts with 'Use when'")
    if len(value) > MAX_DESCRIPTION:
        report.error("SKILL.md", f"the description has {len(value)} characters, more than {MAX_DESCRIPTION}")
    for folder in ("topics", "goals"):
        named = set(re.findall(rf"{folder}/([\w-]+\.md)", text))
        present = {path.name for path in (skill / folder).glob("*.md")}
        for name in sorted(present - named):
            report.error(f"{folder}/{name}", f"{name} is not named in SKILL.md")
        for name in sorted(named - present):
            report.error("SKILL.md", f"{folder}/{name} does not exist")
        if not present:
            report.error(folder, f"there are no {folder} files")
    copy = skill / "urgent-notes.md"
    original = skill.parent.parent / "specialists" / "urgent-notes.md"
    if not copy.is_file():
        report.error("urgent-notes.md", "urgent-notes.md is missing")
    elif original.is_file() and copy.read_bytes() != original.read_bytes():
        report.error("urgent-notes.md", "differs from specialists/urgent-notes.md")


def check_references(skill, path, report):
    where = path.relative_to(skill).as_posix()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        for match in REFERENCE_RE.finditer(line):
            link, code = match.groups()
            target = link or code
            if re.match(r"[a-z]+:", target) or target.startswith("#"):
                continue
            if OUTSIDE_RE.search(target) or (link and link.startswith("/")):
                report.error(f"{where}: line {number}", f"'{target}' leaves the skill folder")
            elif link or FILE_RE.match(target):
                name = target.split("#")[0]
                if name.startswith(("topics/", "goals/")) or (name.startswith("scripts/") and not (skill / "scripts").is_dir()):
                    continue  # topics and goals are checked by name; the ZIP for parents has no scripts
                if not (skill / name).exists() and not (path.parent / name).exists():
                    report.error(f"{where}: line {number}", f"'{target}' does not exist")


# --- the rules and sources of the other skills --------------------------------------------------

class Rule:
    def __init__(self, skill, is_goal, block):
        fields = {}
        for line in block:
            match = FIELD_RE.match(line)
            if match:
                fields.setdefault(match.group(1), match.group(2).strip())
        self.years = years(fields.get("ages", ""), skill)
        self.grade = fields.get("grade")
        self.is_goal = is_goal and self.grade is None
        self.is_decision = fields.get("origin", "").startswith("decision")
        self.sources = {f"{other or skill}:{source}" for other, source in SOURCE_ID_RE.findall("\n".join(block))}


class Siblings:
    """The other skills, each read once when an entry first cites it."""

    def __init__(self, folder):
        self.folder, self._rules, self._sources = folder, {}, {}

    def goals(self, skill):
        """Return {goal ID: (school years, goal-origin)} of a skill; empty when it is not here."""
        found = {}
        for path in sorted((self.folder / skill / "goals").glob("*.md")):
            for block in re.split(r"^### ", path.read_text(encoding="utf-8"), flags=re.MULTILINE)[1:]:
                fields = dict(re.findall(r"^- ([a-z-]+):[ \t]*(.*?)[ \t]*$", block, re.MULTILINE))
                found[block.split(":", 1)[0]] = (fields.get("school-year", ""), fields.get("goal-origin", ""))
        return found

    def exist(self):
        return any(path.parent.name != SKILL_NAME for path in self.folder.glob("*/sources.md"))

    def rule(self, qualified):
        skill, rule_id = qualified.split(":")
        if skill not in self._rules:
            self._rules[skill] = self._read_rules(skill)
        return self._rules[skill].get(rule_id)

    def source_line(self, qualified):
        skill, source_id = qualified.split(":")
        if skill not in self._sources:
            path = self.folder / skill / "sources.md"
            text = path.read_text(encoding="utf-8") if path.is_file() else ""
            self._sources[skill] = dict(re.findall(r"^- ([A-Z]\d+) \| (.*)$", text, re.MULTILINE))
        return self._sources[skill].get(source_id)

    def _read_rules(self, skill):
        rules = {}
        for kind in ("rules", "signals", "goals"):
            for path in sorted((self.folder / skill / kind).glob("*.md")):
                rule_id, block = None, []
                for line in path.read_text(encoding="utf-8").splitlines() + ["## end"]:
                    if re.match(r"^#{1,3} ", line):
                        if rule_id:
                            rules[rule_id] = Rule(skill, kind == "goals", block)
                        head = RULE_HEAD_RE.match(line)
                        rule_id, block = (head.group(1) if head else None), []
                    else:
                        block.append(line)
        return rules


def urls_in(line):
    """Return the whole URLs in a source line, without the punctuation of the sentence around them."""
    found = set()
    for url in re.findall(r"https?://[^\s|<>]+", line):
        url = url.rstrip(".,;:")
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1].rstrip(".,;:")
        found.add(url)
    return found


def check_against_siblings(topic, siblings, report):
    for entry in topic.entries:
        check_entry(entry, siblings, report)
    check_urls(topic, siblings, report)


def check_urls(topic, siblings, report):
    """Compare the source list of a topic file or goals file with sources.md of the skills it names."""
    for source, url in topic.sources.items():
        line = siblings.source_line(source)
        if line is None:
            report.error(topic.where, f"{source} does not exist in that skill's sources.md")
        elif url == "no URL":
            if re.search(r"https?://", line):
                report.warn(topic.where, f"{source} says 'no URL', but that skill's sources.md has one")
        elif url not in urls_in(line):
            report.error(topic.where, f"{source}: the URL is not in that skill's sources.md")


def check_goals_against_siblings(goals, siblings, report):
    """Compare one goals file with its skill. Return False when that skill is not here."""
    source = siblings.goals(goals.skill)
    if not source:
        return False
    for goal_id, school_years, label in goals.lines:
        where = f"{goals.where}: {goal_id}"
        if goal_id not in source:
            report.error(where, f"{goal_id} does not exist in {goals.skill}")
            continue
        expected_years, value = source[goal_id]
        if school_years != expected_years:
            report.error(where, f"school years '{school_years}' must be '{expected_years}'")
        expected_label = origin_label(value)
        if expected_label is None:
            report.error(where, f"goal-origin '{value}' has no label for parents")
        elif label != expected_label:
            report.error(where, f"origin '{label}' must be '{expected_label}'")
    present = {goal_id for goal_id, _, _ in goals.lines}
    expected = {goal_id for goal_id, (value, _) in source.items()
                if goals.skill == FIRST_GRADE or goals.covered & set(value.split(", "))}
    for goal_id in sorted(expected - present):
        report.error(goals.where, f"{goal_id} is missing")
    for goal_id in sorted((present & set(source)) - expected):
        report.error(goals.where, f"{goal_id} does not belong in this file ({source[goal_id][0]})")
    check_urls(goals, siblings, report)
    return True


def check_entry(entry, siblings, report):
    cited = [item for item in entry.items("from") if QUALIFIED_RE.match(item)]
    rules = []
    for item in cited:
        rule = siblings.rule(item)
        if rule is None:
            report.error(entry.where, f"{item} does not exist")
        elif rule.is_decision:
            report.error(entry.where, f"{item} is a decision of the owner, not evidence")
        else:
            rules.append(rule)
    if not rules or len(rules) < len(cited):
        return  # the comparisons below need every cited rule
    ages = years(entry.fields.get("ages", ""))
    if ages:
        outside = sorted(ages - set().union(*(rule.years or set() for rule in rules)))
        if outside:
            report.error(entry.where, f"ages wider than the cited rules ({', '.join(map(str, outside))})")
    check_evidence(entry, rules, report)
    named = set().union(*(rule.sources for rule in rules))
    for source in entry.items("sources"):
        if source not in named:
            report.error(entry.where, f"{source} is named by no cited rule")


def check_evidence(entry, rules, report):
    evidence = entry.fields.get("evidence")
    if evidence == "goal":
        if not any(rule.is_goal for rule in rules):
            report.error(entry.where, "evidence is goal, but there is no cited goal")
        return
    if evidence not in GRADES:
        return
    grades = [rule.grade for rule in rules if rule.grade in GRADES]
    if not grades:
        report.error(entry.where, "evidence must be goal: no cited rule has a grade")
        return
    weakest = min(grades, key=GRADES.index)
    if GRADES.index(evidence) > GRADES.index(weakest):
        report.error(entry.where, f"evidence {evidence} is stronger than the weakest cited grade ({weakest})")


# --- the whole check ----------------------------------------------------------------------------

def find_skill(root):
    for folder in (root / "skills" / SKILL_NAME, root / SKILL_NAME, root):
        if (folder / "SKILL.md").is_file() and (folder != root or root.name == SKILL_NAME):
            return folder
    return None


def check(root):
    report = Report()
    skill = find_skill(Path(root).resolve())
    if skill is None:
        report.error(str(root), f"no {SKILL_NAME}/SKILL.md found")
        return report
    check_folder(skill, (skill / "SKILL.md").read_text(encoding="utf-8"), report)
    topics, seen_ids = [], {}
    for path in sorted((skill / "topics").glob("*.md")):
        where, prefix = f"topics/{path.name}", PREFIXES.get(path.stem)
        if prefix is None:
            report.error(where, "no ID prefix is known for this file")
        topics.append(parse_topic(where, path.read_text(encoding="utf-8"), prefix, seen_ids, report))
    goal_files = read_goals(skill, report)
    for path in [skill / "SKILL.md", skill / "urgent-notes.md", *sorted((skill / "topics").glob("*.md")),
                 *sorted((skill / "goals").glob("*.md"))]:
        if path.is_file():
            check_references(skill, path, report)
    siblings = Siblings(skill.parent)
    if siblings.exist():
        for topic in topics:
            check_against_siblings(topic, siblings, report)
    else:
        report.notes.append("SKIPPED: the other skills are not here, so rule IDs, source IDs, ages, evidence and URLs were not compared")
    skipped = [goals.where for goals in goal_files if not check_goals_against_siblings(goals, siblings, report)]
    if skipped:
        report.notes.append("SKIPPED: the skills these goals come from are not here, so completeness, goal IDs, school years, "
                            f"origins, source IDs and URLs were not compared: {', '.join(skipped)}")
    report.notes.append(f"{len(goal_files)} goals files, {sum(len(goals.lines) for goals in goal_files)} goal lines")
    report.notes.append(f"{len(topics)} topic files, {sum(len(topic.entries) for topic in topics)} entries")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the topic and goals files of the ask-about-my-child skill.")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3], help="the repository")
    report = check(parser.parse_args(argv).repo)
    for label, lines in (("ERROR", report.errors), ("WARN", report.warnings)):
        for line in lines:
            print(f"{label}: {line}")
    for note in report.notes:
        print(note)
    print(f"{len(report.errors)} errors, {len(report.warnings)} warnings")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
