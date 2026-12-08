# ForgeRange side: `run-facts` + `fact` (and the two lab systems)

This captures the ForgeRange-side work for the randomized-service lab (`know-your-ports`). It is written
against the real ForgeRange code (read-only), file and function names cited so it is apply-ready.

> **Access note.** This session has read access to `direwolfsecurity/forgerange` but **not push**, and
> ForgeRange is database-first and governance-gated (`scripts/check_all.sh`, "golden test first"). So the
> change set below is a reviewed, apply-ready patch — not committed to `forgerange` here. Grant push (or
> apply it there) and it follows ForgeRange's own contract. It is untested against the live DB/Proxmox;
> treat the golden tests as the first step, per that repo's rules.

## First, the finding: ForgeRange has two lab systems

They are both real and both live. Know which one a lab uses before touching anything.

| | **Practice packs** | **Experiences (V3)** |
|---|---|---|
| Content | `labs` repo `packs/lab/<id>/` (`pack.json` + `lab.json`) | `forgerange` `config/experiences/…` (`experience.json` + `profile.json`) |
| Parsed/validated by | `app/services/learn/packs.py`, `app/services/practice/lab.py` | `runtime/config_loader.py` |
| Built on Proxmox by | `runtime/practice_builder.py` + `runtime/practice_worker.py` | `runtime/session_provisioner.py` + transform engine (`profile.json` `environment_steps` — **not built yet**) |
| **Graded by** | typed answers → `app/services/practice/scoring.py` (`is_right`): `answers` / `answer_sha256` / `flag` | **evidence**: Zeek network events matched to **anchors** (`config/anchors/*.json`), `runtime/evidence/` |
| Difficulty | Dreyfus via `lab.json` level parts | Dreyfus via `difficulty/scales.json` + `environment_steps` |

Our `know-your-ports` lab is a **Practice pack**. So `run-facts` / `fact` belong in the pack path. They
are a near-exact mirror of the existing per-run **`flag`** mechanism — the only new idea is that a fact is
*captured from the target at build time* (the random pick), whereas a flag is *pushed to the target*.

> There is precedent in the tree: `app/services/learn/netmap/` already has a `Fact` concept with `{fact}`
> question templating (`netmap/check.py`). The `fact` question kind below is the Practice-pack analogue —
> keep the two consistent in spirit (a question references a named, per-try value).

## The change set (Practice-pack path)

Five files + a migration + golden tests. Flags light the way: do exactly what `flag` does, in parallel.

### 1. Per-run storage — `app/models/practice.py`

`PracticeRun` already has `flags` (JSONB). Add `facts` beside it:

```python
# after:  flags: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'"))
facts: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default=text("'{}'"))
```

### 2. Migration + schema dump — `db/migrations/NNNN_practice_run_facts.sql`

Database-first (no `create_all`, no Alembic). Add the column, then re-dump `db/schema.sql` and keep
`db/BASELINE` in step (per `CLAUDE.md`).

```sql
-- NNNN_practice_run_facts.sql
ALTER TABLE forgerange.practice_runs
    ADD COLUMN IF NOT EXISTS facts jsonb NOT NULL DEFAULT '{}'::jsonb;
```

### 3. Validation — `app/services/practice/lab.py`

```python
# QUESTION_KEYS: add "fact"
QUESTION_KEYS = {"id", "ask", "answers", "answer_sha256", "flag", "fact", "points", "frameworks"}

# SETUP_KEYS: add the run-facts step
SETUP_KEYS = {
    "user": {"machine", "do", "name", "password", "password_hash"},
    "flag": {"machine", "do", "id", "path", "owner"},
    "run-facts": {"machine", "do", "command", "facts"},
}

FACT_NAME = re.compile(r"^[a-z][a-z0-9_]{0,31}$")   # fact key, e.g. port, service, secure
MAX_FACTS = 20
```

`_check_setup(...)` returns `(steps, flags)` today — extend it to also collect fact names and return
`(steps, flags, facts)`. For a `run-facts` step: `command` is text (1–300 chars, no HTML), `facts` is a
list of 1..MAX_FACTS `FACT_NAME`s; emit a step `{"machine", "do": "run-facts", "command", "facts"}` and add
its names to the fact set. (Update the one caller in `check_lab` to unpack the third value and pass it on.)

`_check_question(question, flags, names, errors, where, refs_check, seen, facts)` — add `facts` param and
the `fact` kind:

```python
kinds = [k for k in ("answers", "answer_sha256", "flag", "fact") if k in question]
if len(kinds) != 1:
    errors.append(f"{spot}: give one of answers, answer_sha256, flag or fact")
    return None
...
elif kinds == ["fact"]:
    if question["fact"] not in facts:
        errors.append(f"{spot}: fact {question['fact']!r} is not produced by a run-facts step")
        return None
    out["fact"] = question["fact"]
```

`render_for_player(...)` — a `fact` question is typed like a normal text answer, so its `kind` stays
`"text"` (only `flag` renders specially). No change needed beyond not crashing on the new key.

### 4. Grading — `app/services/practice/scoring.py`

`is_right(run, question, typed)` gets one branch, matching `flag`'s shape but normalized like `answers`
(service names / ports are case-insensitive, space-collapsed):

```python
def is_right(run: PracticeRun, question: dict, typed: str) -> bool:
    if "flag" in question:
        want = (run.flags or {}).get(question["flag"])
        return bool(want) and typed.strip() == want
    if "fact" in question:
        want = (run.facts or {}).get(question["fact"])
        return bool(want) and normalize_answer(typed) == normalize_answer(want)
    if "answer_sha256" in question:
        return answer_hash(typed) in {h.lower() for h in question["answer_sha256"]}
    return normalize_answer(typed) in {normalize_answer(a) for a in question.get("answers") or []}
```

### 5. Capture at build — `runtime/practice_builder.py`

Flags flow worker → target; **facts flow target → worker** (the random pick is decided on the box).
`GuestExecutor.run(...)` returns an `ExecResult` with `.out` (stdout), so `_apply` can capture it. Have
`build()` collect facts and return them alongside the vmids.

```python
# _apply(...) — add a branch; return captured facts for run-facts, else None
elif step["do"] == "run-facts":
    result = self.guest.run(vmid, step["command"], timeout_s=60)
    captured = {}
    for line in result.out.splitlines():
        if "=" in line:
            key, _, val = line.partition("=")
            key = key.strip()
            if key in step.get("facts", []):
                captured[key] = val.strip()
    missing = [f for f in step.get("facts", []) if f not in captured]
    if missing:
        raise LabBuildError(f"run-facts did not produce: {', '.join(missing)}")
    return captured
```

`build(self, lab)` accumulates a `facts: dict[str, str]` from `_apply` return values and returns it (today
it returns `planned_vmids`; return `(vmids, facts)` or set `self.facts`). The worker writes it to the run.

### 6. Store on the run — `runtime/practice_worker.py`

`build_run(...)` already does `lab = LabBuild(..., flags=dict(run.flags or {}))` then `builder.build(lab)`.
Capture the returned facts and persist:

```python
facts = builder.build(lab)          # or vmids, facts = builder.build(lab)
run.facts = facts
```

### 7. Golden tests first (the contract)

Per `CLAUDE.md`: add/modify a golden pytest case, watch it fail, then change the engine. Minimum:

- `app/tests/practice/` validation: a `fact` question referencing a declared `run-facts` fact **passes**;
  a `fact` with no matching `run-facts` step **fails** with the clear message; `run-facts` with a bad
  `facts` list fails.
- scoring: `is_right` returns true when `run.facts["port"] == "23"` and the student types `23 ` /
  `23/tcp`-less exact (normalized), false otherwise; precedence (`flag` before `fact` before hashes).
- Run `cd app && python -m pytest tests/practice` and `bash scripts/check_all.sh`.

## When to use `fact` vs the native evidence path

`fact` is the right tool for the **Practice-pack** system (typed-answer labs, the content in this repo). It
is the smallest change that makes "same questions, randomized per run" work there, and it reuses the whole
existing Practice runner.

If a lab should instead be graded by **what the learner did** (did they actually scan and connect to the
chosen service?), that is the **Experience** path: model the random pick as an `environment_steps` transform
op (e.g. a `random_service` op next to the existing `service_port`) and score it with **anchors** over Zeek
`network_connection` evidence (`config/anchors/*.json`, `runtime/evidence/`). That is a larger build — it
needs the transform engine, which `profile.json` itself marks as not yet built — and it belongs in a
ForgeRange change, not here. `know-your-ports` deliberately uses the lighter `fact` path so it can ship on
the Practice runner today.

## Mapping summary

| labs-repo pack concept | ForgeRange Practice-path home |
|---|---|
| `setup: {"do":"run-facts","command","facts"}` | `lab.py` SETUP_KEYS + `_check_setup`; realized in `practice_builder._apply`; stored on `PracticeRun.facts` |
| question `{"fact":"port"}` | `lab.py` `_check_question`; graded in `scoring.is_right` |
| per-run fact values | `PracticeRun.facts` (JSONB), mirror of `PracticeRun.flags` |

License: CC BY-SA 4.0 (docs), Dire Wolf Security.
