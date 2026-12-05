"""Make the answer_sha256 value for a lab question, so the answer is not readable in this public repo.

    python tools/hash_answer.py "22/tcp"
    python tools/hash_answer.py 22 "22/tcp"      (several right answers: one hash each)

ForgeRange compares the same way: outside spaces removed, inside spaces made single, not case-sensitive.
License: GPL-3.0, Dire Wolf Security.
"""

from __future__ import annotations

import hashlib
import json
import sys


def normalize_answer(text: str) -> str:
    return " ".join(text.casefold().split())


def answer_hash(text: str) -> str:
    return hashlib.sha256(normalize_answer(text).encode("utf-8")).hexdigest()


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    print(json.dumps([answer_hash(a) for a in sys.argv[1:]], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
