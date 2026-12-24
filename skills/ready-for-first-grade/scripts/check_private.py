#!/usr/bin/env python3
"""Check skill files against a private deny-list.

Usage: check_private.py <deny_list> <dir>...
Prints OK, SKIP (deny-list absent) or one ERROR line per hit; exits 1 on a hit.

Deny-list format: one term per line, matched case-insensitively as whole
words (a multi-word phrase matches as a whole-word phrase). A line
`letters: s k a b` matches a list of at least three distinct letters, all
from that set, in any order, separated by `,`, `/`, `and`, `en`, `or` or `of`. Lines starting with `#` and blank lines are ignored.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

LETTERS_PREFIX = "letters:"


def term_pattern(term):
    words = r"\s+".join(re.escape(w) for w in term.split())
    return re.compile(rf"(?<!\w){words}(?!\w)", re.IGNORECASE)


MIN_LETTERS = 3
LETTER = r"(?<!\w)\w(?!\w)"
SEPARATOR = r"(?:\s*,\s*(?:(?:and|en|or|of)\s+)?|\s*/\s*|\s+(?:and|en|or|of)\s+)"
LIST_RE = re.compile(rf"{LETTER}(?:{SEPARATOR}{LETTER})+", re.IGNORECASE)
ITEM_RE = re.compile(LETTER)


def letters_matcher(letters):
    """Match a list of at least MIN_LETTERS distinct letters, all from `letters`."""
    wanted = {letter.lower() for letter in letters}

    def match(line):
        for found in LIST_RE.finditer(line):
            items = {i.lower() for i in ITEM_RE.findall(found.group(0))}
            if len(items) >= MIN_LETTERS and items <= wanted:
                return True
        return False

    return match


def load_terms(deny_list):
    """Return a list of (label, matcher) pairs."""
    terms = []
    for raw in deny_list.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith(LETTERS_PREFIX):
            letters = line[len(LETTERS_PREFIX):].split()
            terms.append((line, letters_matcher(letters)))
        else:
            terms.append((line, lambda text, p=term_pattern(line): bool(p.search(text))))
    return terms


def git_env():
    """The environment without the variables a git hook sets, so -C picks the repo."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git_ignored(directory, paths):
    """Return the paths git ignores; none when directory is not in a git repo."""
    if not paths:
        return set()
    result = subprocess.run(
        ["git", "-C", str(directory), "check-ignore", "--stdin", "-z"],
        input="\0".join(str(p) for p in paths), capture_output=True, text=True, env=git_env(),
    )
    if result.returncode not in (0, 1):  # 0: some ignored, 1: none; else not a repo: scan everything
        return set()
    return {Path(p) for p in result.stdout.split("\0") if p}


def find_private(deny_list, dirs):
    """Return the hit lines, or None when the deny-list is absent."""
    if not deny_list.is_file():
        return None
    terms = load_terms(deny_list)
    errors = []
    for directory in dirs:
        files = [p for p in directory.rglob("*") if p.is_file()]
        ignored = git_ignored(directory, files)
        for path in sorted(p for p in files if p not in ignored):
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (UnicodeDecodeError, OSError):
                continue
            for number, line in enumerate(lines, 1):
                for label, matches in terms:
                    if matches(line):
                        errors.append(
                            f"ERROR: {path}:{number}: private term '{label}'"
                        )
    return errors


def main(argv):
    if len(argv) < 3:
        print("Usage: check_private.py <deny_list> <dir>...")
        return 2
    errors = find_private(Path(argv[1]), [Path(a) for a in argv[2:]])
    if errors is None:
        print("SKIP: no deny-list")
        return 0
    for error in errors:
        print(error)
    if errors:
        return 1
    print("OK: no private terms")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
