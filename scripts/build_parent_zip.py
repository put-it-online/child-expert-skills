#!/usr/bin/env python3
"""Build downloads/ask-about-my-child.zip, the one file a parent uploads.

Usage: build_parent_zip.py [--check] [--repo ROOT]
The same input always gives the same bytes: sorted names, fixed times and permissions, and no
compression, because compressed bytes differ between zlib versions. With --check nothing is written;
it exits 1 when the ZIP in the repository is missing or differs from what would be built.
"""
import argparse
import io
import sys
import zipfile
from pathlib import Path

SKILL_NAME = "ask-about-my-child"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
FILE_MODE = 0o100644
UNIX = 3


def collect(repo):
    """Return {name in the ZIP: file}; raise FileNotFoundError when a needed file is missing."""
    skill = repo / "skills" / SKILL_NAME
    files = {"LICENSE": repo / "LICENSE", "SKILL.md": skill / "SKILL.md", "urgent-notes.md": skill / "urgent-notes.md"}
    topics = {f"topics/{path.name}": path for path in (skill / "topics").glob("*.md")}
    if not topics:
        raise FileNotFoundError(f"no topic files in {skill / 'topics'}")
    goals = {f"goals/{path.name}": path for path in (skill / "goals").glob("*.md")}
    if not goals:
        raise FileNotFoundError(f"no goals files in {skill / 'goals'}")
    for path in files.values():
        if not path.is_file():
            raise FileNotFoundError(f"missing file {path}")
    return {**files, **goals, **topics}


def build(repo):
    """Return the bytes of the ZIP."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        for name, path in sorted(collect(repo).items()):
            info = zipfile.ZipInfo(f"{SKILL_NAME}/{name}", FIXED_TIME)
            info.create_system = UNIX
            info.external_attr = FILE_MODE << 16
            archive.writestr(info, path.read_bytes())
    return buffer.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the ZIP for parents.")
    parser.add_argument("--check", action="store_true", help="only compare the ZIP in the repository")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1], help="the repository")
    args = parser.parse_args(argv)
    target = args.repo / "downloads" / f"{SKILL_NAME}.zip"
    try:
        content = build(args.repo)
    except FileNotFoundError as problem:
        print(f"ERROR: {problem}")
        return 1
    if args.check:
        if target.is_file() and target.read_bytes() == content:
            print(f"OK: {target} is up to date")
            return 0
        print(f"ERROR: {target} is missing or out of date; run scripts/build_parent_zip.py")
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    print(f"Wrote {target} ({len(content)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
