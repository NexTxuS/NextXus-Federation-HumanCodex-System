"""Verify local copies of the pinned public canon; never fetch or modify them."""

import argparse
import hashlib
import json
from pathlib import Path

CANON_REPO = "Keywebco/nextxus-brain"
CANON_COMMIT = "fe89ad8da3fe297fb08600b967d86b5b08f277d1"
CANON_DIGESTS = {
    "SEAL.yaml": "637ea379f77c6d23d55163d4fa991b1c4769484fee8991c040510e4e35fed303",
    "directives.yaml": "990f186f518afb48a61aafa5164e8158636dd016b0d3a843bf4ec700d38caa7f",
    "directives.json": "977ff85fb5eaa1886efa85ddfe2e2eb1a70e0960f8893f48dc4918267991b8ed",
    "cathedral-v1.1-source.txt": "a08c5dc79881b1a547cd95197d6e713aaee9b20ead58c6d87631d05482f7aaec",
}


def _sequence_valid(raw):
    try:
        doc = json.loads(raw)
        return (
            doc["gate"]["id"] == "DIR-000"
            and type(doc["count"]) is int
            and doc["count"] == 73
            and [row["id"] for row in doc["directives"]]
            == [f"DIR-{n:03d}" for n in range(1, 74)]
        )
    except (KeyError, TypeError, ValueError):
        return False


def verify_canon(directory):
    """Return problems; an empty tuple confirms bytes and sequence, not compliance."""
    problems = []
    for name, expected in CANON_DIGESTS.items():
        try:
            raw = (directory / name).read_bytes()
        except OSError:
            problems.append(f"{name}: missing or unreadable")
            continue
        if hashlib.sha256(raw).hexdigest() != expected:
            problems.append(f"{name}: SHA-256 mismatch")
        elif name == "directives.json" and not _sequence_valid(raw):
            problems.append("directives.json: expected DIR-000 and ordered DIR-001–073")
    return tuple(problems)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Local copies from 00-immutable/")
    problems = verify_canon(parser.parse_args().directory)
    if problems:
        for problem in problems:
            print(problem)
        return 1
    print(f"PASS: four files from {CANON_REPO}@{CANON_COMMIT}; DIR-000 + DIR-001–073.")
    print("Evidence integrity only; runtime compliance has not been established.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
