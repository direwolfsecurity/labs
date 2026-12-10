"""Check every Practice lab in this repo, the same way ForgeRange will.

    python tools/validate.py                      # check all labs (CI runs this)
    python tools/validate.py --base origin/main   # also: every changed pack has a new version

It runs ForgeRange's own pack loader on this repo, so a lab that passes here
loads in ForgeRange. Then it checks a few things ForgeRange can't see:

- this repo is public, so answers are hashes and passwords are crypt hashes
- every pack has its release details (authors, publisher, license, released, changes)
- no checksum is still FILL in a target build
- every template is a base template or a golden template built by a lab here
- with --base: a pack that changed has a higher version than on that branch
  (changes only under target/, the golden-template build kit, need no new version)

ForgeRange must be next to this repo (../forgerange), or say where with
--forgerange or the FORGERANGE_DIR environment variable. To get it:

    git clone --depth 1 https://github.com/direwolfsecurity/forgerange ../forgerange

Needs Python 3.10+ and nothing else. Exit code 0 = all good, 1 = something to fix.

License: GPL-3.0, Dire Wolf Security.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABS = ROOT / "packs" / "lab"

# Templates the range repo builds (assets/white/practice-proxmox/build-templates.sh).
BASE_TEMPLATES = {"practice-kali", "practice-target"}

# Release details every pack here must have (ForgeRange allows them to be missing).
RELEASE_KEYS = ("authors", "publisher", "license", "released", "changes")


def load_forgerange(path: Path):
    """Import ForgeRange's pack loader from a checkout."""
    app = path / "app"
    if not (app / "services" / "learn" / "packs.py").is_file():
        print(f"ERROR ForgeRange not found at {path}.")
        print("  Get it:  git clone --depth 1 https://github.com/direwolfsecurity/forgerange "
              f"{path}")
        print("  Or say where it is with --forgerange PATH.")
        raise SystemExit(1)
    sys.path.insert(0, str(app))
    from services.learn import packs  # noqa: E402  (ForgeRange's own code)
    return packs


def repo_zip() -> bytes:
    """The packs folder as a release zip, like the one ForgeRange downloads."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for path in sorted((ROOT / "packs").rglob("*")):
            if path.is_file():
                archive.write(path, "labs/" + path.relative_to(ROOT).as_posix())
    return buffer.getvalue()


def forgerange_errors(packs) -> list[str]:
    errors: list[str] = []
    for pack in packs.read_archive(repo_zip()):
        errors += [f"ForgeRange: {e}" for e in pack.errors]
    return errors


def load(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None  # ForgeRange's check already reports it


def golden_templates() -> set[str]:
    """Labs with a target/build.sh make a golden template named after the lab."""
    return {d.name for d in LABS.iterdir() if (d / "target" / "build.sh").is_file()}


def public_repo_errors(lab_id: str, lab: dict) -> list[str]:
    errors = []
    for step in lab.get("setup") or []:
        if isinstance(step, dict) and step.get("do") == "user" and "password" in step:
            errors.append(f"{lab_id}: setup user {step.get('name')!r} has a plain password. "
                          "This repo is public: use password_hash (openssl passwd -6 'thepassword').")
    for task in lab.get("tasks") or []:
        for question in (task.get("questions") or []) if isinstance(task, dict) else []:
            if isinstance(question, dict) and "answers" in question:
                errors.append(f"{lab_id}: question {question.get('id')!r} has plain answers. "
                              "This repo is public: use answer_sha256 (python tools/hash_answer.py ...).")
    return errors


def release_errors(lab_id: str, meta: dict) -> list[str]:
    errors = [f"{lab_id}: pack.json needs {key}" for key in RELEASE_KEYS if not meta.get(key)]
    changes = meta.get("changes") or []
    if changes and isinstance(changes[0], dict):
        if changes[0].get("version") != meta.get("version"):
            errors.append(f"{lab_id}: the first entry in changes must be this version ({meta.get('version')})")
        if changes[0].get("date") != meta.get("released"):
            errors.append(f"{lab_id}: released must be the date of the first entry in changes")
    return errors


def template_errors(lab_id: str, lab: dict, golden: set[str]) -> list[str]:
    errors = []
    for machine in lab.get("machines") or []:
        template = machine.get("template") if isinstance(machine, dict) else None
        if isinstance(template, str) and template not in BASE_TEMPLATES | golden:
            errors.append(f"{lab_id}: template {template!r} is not a base template "
                          f"({', '.join(sorted(BASE_TEMPLATES))}) or a lab here with target/build.sh")
    has_run_facts = any(isinstance(s, dict) and s.get("do") == "run-facts" for s in lab.get("setup") or [])
    targets = [m.get("template") for m in lab.get("machines") or [] if isinstance(m, dict) and m.get("role") == "target"]
    if has_run_facts and all(t in BASE_TEMPLATES for t in targets):
        errors.append(f"{lab_id}: run-facts runs a script, but the base target template has none. "
                      "Bake the script into a golden template (target/build.sh) and use that template.")
    return errors


def pin_errors(lab_id: str, folder: Path) -> list[str]:
    errors = []
    # build.json: "sha256": "FILL". build.sh: verify_pin 'FILL' (its own check function also says "FILL").
    for name, mark in (("build.json", '"FILL"'), ("build.sh", "'FILL'")):
        path = folder / "target" / name
        if path.is_file() and mark in path.read_text(encoding="utf-8"):
            errors.append(f"{lab_id}: target/{name} still has a FILL checksum. "
                          "Put the verified sha256 in the recipe and re-generate.")
    return errors


def git(*args: str) -> str:
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def version_tuple(text: str) -> tuple[int, ...]:
    try:
        return tuple(int(part) for part in str(text).split("."))
    except ValueError:
        return (0,)


def bump_errors(base: str) -> list[str]:
    """A pack that changed since base needs a higher version."""
    try:
        changed = git("diff", "--name-only", f"{base}...HEAD", "--", "packs/lab").split()
    except RuntimeError as error:
        return [f"--base {base}: {error}"]
    errors = []
    # target/ is the build kit for the golden template, not part of what ForgeRange loads,
    # so changing only the build doesn't need a new version.
    loaded = [p for p in changed if p.count("/") >= 3 and p.split("/")[3] != "target"]
    for lab_id in sorted({p.split("/")[2] for p in loaded}):
        try:
            old = json.loads(git("show", f"{base}:packs/lab/{lab_id}/pack.json"))
        except (RuntimeError, ValueError):
            continue  # a new pack
        new = load(LABS / lab_id / "pack.json")
        if new is None:
            continue  # deleted or broken; reported elsewhere
        if version_tuple(new.get("version")) <= version_tuple(old.get("version")):
            errors.append(f"{lab_id}: changed since {base} but version is still {new.get('version')}. "
                          "Bump it (fix 1.0.1, new tasks 1.1.0, rework 2.0.0) and add a line at the top of changes.")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--forgerange", type=Path,
                        default=Path(os.environ.get("FORGERANGE_DIR") or ROOT.parent / "forgerange"),
                        help="ForgeRange checkout (default ../forgerange)")
    parser.add_argument("--base", help="branch to compare with, e.g. origin/main: changed packs need a new version")
    args = parser.parse_args()

    errors = forgerange_errors(load_forgerange(args.forgerange.resolve()))
    golden = golden_templates()
    count = 0
    for folder in sorted(p for p in LABS.iterdir() if p.is_dir()):
        count += 1
        meta = load(folder / "pack.json") or {}
        lab = load(folder / "lab.json") or {}
        errors += release_errors(folder.name, meta)
        errors += public_repo_errors(folder.name, lab)
        errors += template_errors(folder.name, lab, golden)
        errors += pin_errors(folder.name, folder)
    if args.base:
        errors += bump_errors(args.base)

    for error in errors:
        print(f"ERROR {error}")
    if errors:
        print(f"\n{len(errors)} thing(s) to fix in {count} lab(s).")
        return 1
    print(f"OK: {count} lab(s) pass ForgeRange's checks and this repo's rules.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
