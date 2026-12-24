# CVE recipes: automated Practice-lab targets

A **recipe** is one file that describes a vulnerable target by its CVE. The generator
([`tools/gen_lab.py`](../tools/gen_lab.py)) turns a recipe into a full Practice lab:

```
recipes/CVE-2021-41773.json ──▶ tools/gen_lab.py ──▶ packs/lab/<id>/
                                                       ├── pack.json        (metadata, see LAB-PACKS.md)
                                                       ├── lab.json         (tasks + questions, answers hashed)
                                                       └── target/
                                                           ├── build.json   (declarative bake manifest)
                                                           ├── build.sh      (reviewable offline bake, fail-closed)
                                                           └── NOTES.md      (what to verify on hardware)
```

You write **one recipe**; the generator writes the scaffold. Then a human writes the teaching
prose (the layered `goal` / `tool` / `hint`), because our labs are read by students below grade
level and auto-written hints are not good enough. This is on purpose: **automate the plumbing,
keep the pedagogy human.**

## The two layers (don't mix them up)

| Layer | When | Who runs it | What it does |
|---|---|---|---|
| **Bake** (`target.build`) | Once, at build time, **internet allowed** | A build host (Proxmox), like `range`'s `build-templates.sh` | Makes the box vulnerable: compile/install a pinned version, drop the app, configure, enable the service. Result is a **golden template**. |
| **Per-clone setup** (`lab.setup`) | Every student run, **no internet** | ForgeRange, after the clone boots | Adds this student's `user` and per-run `flag`. Same tiny vocabulary as the hand-written labs. |

The golden template is built once with internet, then cloned offline for each student — exactly how
`practice-kali` and `practice-target` already work.

## Checksums: fail closed, never faked

The generator **never invents a `sha256` or image digest.** When a pin is unknown it writes the
sentinel `"FILL"`, and the generated `build.sh` refuses to run until every `FILL` is replaced with a
real, verified value. Nothing vulnerable ships as "verified" unless a human (or CI) verified the pin.

## Config labs (no CVE)

A recipe may describe a target that is **not** about a single CVE — e.g. "one service running,
picked at random" for CIP 502. Give it `"kind": "config"` and omit `cve`. Everything else is the same:
the `target.build` ops bake the golden template, and the lab still carries ATT&CK / CIP frameworks.
See `recipes/ports-roulette.json`.

## Frameworks in the pack

The generator fills each lab's `frameworks` array (in `pack.json`) from the recipe:

- `attack:` from the recipe's `attack` list (lab-level) and each task's `attack`.
- `cte:` from `cip.tasks` — ForgeRange loads the CIP 11.0901 task list as a custom framework and packs
  map to it as `cte:<task>` (e.g. `cte:502`).
- `cwe:` from the recipe's `cwe` list (e.g. `CWE-22` → `cwe:CWE-22`; ForgeRange needs the `CWE-` part).

## Per-run (randomized) answers: `run-facts` + `fact`

Some labs decide the right answer **when the lab starts** (a randomized service, a generated value),
so the answer cannot be a fixed hash in a public pack. Two primitives handle this — a generalization of
the existing per-student `flag`:

- **`run-facts`** (a `setup` step): ForgeRange runs a command **on the target** at lab start and captures
  its stdout `key=value` lines as this run's *facts*. The randomization lives in the baked script, not in
  ForgeRange.
  ```json
  {"do": "run-facts", "command": "/opt/labs/pick-service.sh", "facts": ["service", "port", "secure"]}
  ```
- **`fact`** (a question kind, alongside `answers` / `flag`): graded against a captured fact, using the
  same normalization as `answer_sha256` (trim, collapse spaces, case-insensitive).
  ```json
  {"id": "port", "ask": "Which TCP port is open?", "fact": "port", "points": 10}
  ```

The baked script prints the facts and starts the chosen state; it is fully testable offline.
ForgeRange supports both since forgerange #52. The script lives in the lab's **golden template**, so a
lab with `run-facts` always uses its own template (the generator does this for you).

## CVE → ATT&CK: a draft you check

There is no clean, direct CVE→ATT&CK map. The documented chain is **CVE → CWE** (from NVD) **→ CAPEC
→ ATT&CK technique**, and it is noisy. So:

- The recipe's explicit `attack` lists **win**. Write the technique the student actually *does*
  (scan = `T1046`, exploit a public app = `T1190`, run a command through it = `T1059.004`).
- If a task has no `attack`, the generator adds a **draft** from the CWE using
  [`tools/attack_suggest.py`](../tools/attack_suggest.py), and marks it in `target/NOTES.md` for review.

## CIP 11.0901

The recipe's `cip.tasks` become `cte:<task>` IDs in `pack.json` (see "Frameworks in the pack"), and
`target/NOTES.md` lists them for the instructor to confirm. `cte:` is Pennsylvania's CIP 11.0901 task
list, used by Dire Wolf's labs. A teacher elsewhere uses their own task list with their own short key.

## Recipe format

```jsonc
{
  "cve": "CVE-2021-41773",              // required
  "id": "apache-path-traversal",        // lab + folder id (LAB-PACKS.md rules)
  "title": "Walk out of the web root",
  "summary": "One line for the catalog.",
  "level": "core",                       // intro | core | advanced
  "minutes": 45,
  "tags": ["web", "apache", "path traversal", "rce"],
  "authors": ["Tim Rosenberg"],

  "cwe": ["CWE-22"],                      // from NVD; drives the ATT&CK draft
  "cvss": 9.8,
  "attack": ["attack:T1190", "attack:T1059.004"],   // lab-level techniques (override wins)
  "cip": {"cluster": "11.0901", "tasks": [], "covers": "scanning, web-app exploitation, documenting an exploit"},

  "objective": "Shown to Expert students instead of the task titles.",
  "intro": "Where the student works, what is on the Kali box already.",

  "target": {                            // the BAKE layer -> golden template
    "template": "practice-target",       // base template to clone and customize
    "listen": [{"proto": "tcp", "port": 80, "service": "http"}],
    "strategy": "source-build",          // source-build | apt-pin | container | drop-app
    "build": [                           // ordered, declarative; see "Bake vocabulary" below
      {"op": "apt-install", "packages": ["build-essential", "libpcre2-dev"]},
      {"op": "fetch", "url": "https://.../httpd-2.4.49.tar.gz", "dest": "/tmp/h.tgz", "sha256": "FILL"},
      {"op": "run", "shell": "cd /tmp && tar xzf h.tgz && ..."},
      {"op": "write-file", "path": "/opt/httpd/conf/httpd.conf", "content": "..."},
      {"op": "enable-service", "name": "httpd"}
    ]
  },

  "setup": [                             // the PER-CLONE layer (ForgeRange, offline)
    {"do": "flag", "id": "web-flag", "path": "/var/www/flag.txt", "owner": "www-data"}
  ],

  "environment": {"machine": "target", "port": 80, "neighbors": ["mail", "ftp"]},   // optional: a harder target at Competent and Expert (LAB-PACKS.md)

  "tasks": [                             // written once; levels reveal different parts (LAB-PACKS.md)
    {
      "id": "find-the-port",
      "title": "Find the web server",
      "goal": "Find which TCP port on {target_ip} serves web pages.",
      "tool": "Use nmap with a TCP connect scan.",
      "do": "nmap -sT {target_ip}",
      "expect": "A table with one open port, http in the SERVICE column.",
      "hint": "Look for the row whose STATE is open.",
      "attack": ["attack:T1046"],
      "questions": [
        {"id": "port", "ask": "Which TCP port is open? (just the number)",
         "fact": "port", "points": 5}
      ]
    }
  ]
}
```

### Questions

Write answers in **plain text** in the recipe; the generator hashes them (`answer_sha256`) so this
public repo never shows them. Use:

- `answers`: list every spelling you accept (`"80"`, `"80/tcp"`). Compared with outside spaces
  removed, inside spaces collapsed, case-insensitive — same as `tools/hash_answer.py`.
- `flag`: the id of a `flag` from `setup`, for per-student flags.
- `fact`: the name of a fact from a `run-facts` setup step, for per-run (randomized) answers (see below), or
  `port` when the recipe has an `environment`.

Exactly one of `answers` / `flag` / `fact` per question. Points 1–100.

### Bake vocabulary (`target.build`)

| `op` | Fields | Becomes (in `build.sh`) |
|---|---|---|
| `apt-install` | `packages[]` | `virt-customize --install pkg,pkg` |
| `fetch` | `url`, `dest`, `sha256` | download at bake, checksum-verified (`FILL` = fail closed) |
| `write-file` | `path`, `content` | `virt-customize --write path:content` |
| `run` | `shell` | `virt-customize --run-command '...'` |
| `enable-service` | `name` | `virt-customize --run-command 'systemctl enable name'` |
| `copy-pinned` | `src` (repo path), `dest`, `sha256` | copy a pinned artifact carried in the release |

`strategy` is a label for humans; the ops are what run. `container` recipes use `apt-install docker`
+ `run` (`docker pull …@sha256:…`), so the vulnerable image is pinned by digest and baked in.

## Make a lab from a recipe

```bash
python tools/gen_lab.py recipes/CVE-2021-41773.json
```

Writes `packs/lab/<id>/`. Re-run after editing the recipe; output is deterministic. Then:

1. Fill every `FILL` pin **in the recipe** with a verified checksum and re-generate.
2. Write the teaching prose a human still owns (`goal` / `tool` / `hint`) if the recipe left it thin.
3. Bump `version` and add a `changes` line in `pack.json` if the lab was already released.
4. Run `python tools/validate.py --base origin/main` and fix everything it says.
5. Build the golden template on a practice Proxmox host with internet (`bash target/build.sh --go`), test the
   exploit from Kali, and record results in `target/NOTES.md`. `lab.json` names this golden template
   (the lab's id), so it must be built on **every** practice server before ForgeRange can start the lab.

License: GPL-3.0 for the tools, CC BY-SA 4.0 for the recipe content.
