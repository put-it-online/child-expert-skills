#!/usr/bin/env python3
"""Validate the advice rules, signal rules and sources of the speech-therapist skill.

Usage: check_rules.py [--coverage] [skill_dir]
Prints one ERROR/WARN line per problem; exits 1 when there is any error. With --coverage it also
prints the number of advice and signal rules per age band.

The checks are the shared ones of the six specialist skills: this file loads
specialists/check_rules.py as a module of its own and sets it up for this skill. The words a
parent text may not use are the shared ones too. Every other name (validate, run_checks,
coverage_report, ...) is the loaded module's.
"""
import importlib.util
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SHARED_VALIDATOR = SKILL_DIR.parent.parent / "specialists" / "check_rules.py"


def _load_shared():
    """Return a fresh instance of the shared validator, set up for this skill."""
    spec = importlib.util.spec_from_file_location("speech_therapist_shared_rules", SHARED_VALIDATOR)
    shared = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(shared)
    shared.set_skill("speech-therapist")
    return shared


_shared = _load_shared()


def __getattr__(name):
    return getattr(_shared, name)


def main(argv):
    return _shared.main(argv, SKILL_DIR)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
