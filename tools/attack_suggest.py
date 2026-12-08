"""Draft MITRE ATT&CK techniques from a CWE id.

There is no clean, direct CVE -> ATT&CK map. The documented chain is
CVE -> CWE (from NVD) -> CAPEC -> ATT&CK, and it is noisy. This is a SMALL,
HONEST starter table for the CWEs our intro/core labs actually use. It returns a
*draft* only. A recipe's own `attack` list always wins (see recipes/README.md),
and gen_lab.py marks every drafted technique for human review.

Keep this table short and correct. Do not pad it with low-confidence guesses:
a wrong technique taught to a student is worse than no technique.

License: GPL-3.0, Dire Wolf Security.
"""

from __future__ import annotations

# CWE -> list of (technique_id, why). Techniques are the thing a student DOES.
# Sources: MITRE CWE/CAPEC "Related Attack Patterns", MITRE ATT&CK technique pages.
CWE_TO_ATTACK: dict[str, list[tuple[str, str]]] = {
    "CWE-22":  [("T1190", "Exploit a public-facing app via path traversal")],
    "CWE-78":  [("T1059", "OS command injection runs a command interpreter")],
    "CWE-89":  [("T1190", "SQL injection against a public-facing app")],
    "CWE-79":  [("T1059.007", "Cross-site scripting runs JavaScript in the browser")],
    "CWE-98":  [("T1190", "Remote file inclusion against a public-facing app")],
    "CWE-434": [("T1190", "Unrestricted upload leads to exploiting a public app")],
    "CWE-502": [("T1190", "Insecure deserialization in a public-facing app")],
    "CWE-287": [("T1078", "Weak/broken authentication -> use valid accounts")],
    "CWE-798": [("T1078", "Hard-coded credentials -> use valid accounts")],
    "CWE-269": [("T1068", "Improper privilege management -> privilege escalation")],
    "CWE-250": [("T1068", "Execution with unnecessary privileges")],
    "CWE-120": [("T1203", "Buffer overflow -> exploitation for execution")],
    "CWE-787": [("T1203", "Out-of-bounds write -> exploitation for execution")],
}


def suggest(cwes: list[str]) -> list[dict]:
    """Return a list of {technique, why, draft:True} for the given CWE ids."""
    out: list[dict] = []
    seen: set[str] = set()
    for cwe in cwes:
        for tid, why in CWE_TO_ATTACK.get(cwe.upper(), []):
            if tid in seen:
                continue
            seen.add(tid)
            out.append({"technique": f"attack:{tid}", "why": why, "from": cwe.upper(), "draft": True})
    return out


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("usage: python tools/attack_suggest.py CWE-22 [CWE-78 ...]")
        raise SystemExit(1)
    print(json.dumps(suggest(sys.argv[1:]), indent=2))
