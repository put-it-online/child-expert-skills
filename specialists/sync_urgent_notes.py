#!/usr/bin/env python3
"""Copy the urgent list into each skill that reads it, so that a skill folder also works by itself.

Usage: sync_urgent_notes.py [--check]
specialists/urgent-notes.md is the master: change only that file, then run this script. With --check
it writes nothing, names each missing or different copy and exits 1 when there is one.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE_NAME = "urgent-notes.md"
MASTER = ROOT / "specialists" / FILE_NAME
READERS = (
    "speech-therapist",
    "occupational-therapist",
    "remedial-educator",
    "psychomotor-therapist",
    "developmental-psychologist",
    "giftedness-specialist",
    "ask-about-my-child",
)


def outdated_copies(master):
    """Return (path, problem) for each copy that is missing or differs from the master's bytes."""
    found = []
    for skill in READERS:
        path = ROOT / "skills" / skill / FILE_NAME
        if not path.is_file():
            found.append((path, "missing"))
        elif path.read_bytes() != master:
            found.append((path, "differs from specialists/urgent-notes.md"))
    return found


def main():
    parser = argparse.ArgumentParser(description="Copy the urgent list into each skill that reads it.")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 when a copy is missing or differs")
    check = parser.parse_args().check
    master = MASTER.read_bytes()
    outdated = outdated_copies(master)
    for path, problem in outdated:
        name = path.relative_to(ROOT).as_posix()
        if check:
            print(f"{name}: {problem}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(master)
            print(f"{name}: written")
    if check and outdated:
        return 1
    if not outdated:
        print(f"OK: {len(READERS)} copies equal the master")
    return 0


if __name__ == "__main__":
    sys.exit(main())
