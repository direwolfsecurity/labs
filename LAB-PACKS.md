# Writing a Practice lab for ForgeRange

A Practice lab is a hands-on lab that ForgeRange starts on Proxmox for one student: their own Kali box and one or
more targets on a private network, for a set time. The student reads the steps, answers questions, and scores.
When they stop, the machines are destroyed.

Each lab is a folder in `packs/lab/<id>/` with two files:

| File | What |
|---|---|
| `pack.json` | Title, summary, version, level, minutes, ATT&CK ids, tags, credits. Same format as the [learn](https://github.com/direwolfsecurity/learn) repo's packs, with `"type": "lab"`. |
| `lab.json` | The machines, what is set up on them, and the tasks with their questions. |

ForgeRange loads labs from this repo's releases (Content library). It checks every file when a teacher loads it
and says exactly what is wrong.

The two first labs are the examples: [`find-the-service`](packs/lab/find-the-service/lab.json) (recon) and
[`pop-the-box`](packs/lab/pop-the-box/lab.json) (weak SSH password, flag).

## The levels: write each task once

ForgeRange follows the Dreyfus model: the same lab at five levels, with less help each step up. You write each
task once, in parts, and the level the student picks decides which parts they see.

| Part | What to write | Shown at |
|---|---|---|
| `goal` (required) | What to find out or do, as a goal: "Find which TCP port on {target_ip} is open." | 1, 2, 3, 4 |
| `tool` | The tool to use: "Use nmap with a TCP connect scan." | 1, 2 |
| `do` | The exact command: `nmap -sT {target_ip}` | 1 |
| `expect` | What they should see: "A table with PORT, STATE and SERVICE." | 1 |
| `hint` | A nudge, not the answer. Costs half the task's points. | the levels in `hint_levels` (default 2 and 3) |

| Level | The student sees |
|---|---|
| 1 Novice | goal, tool, exact command, what they should see |
| 2 Advanced beginner | goal and tool, hint button |
| 3 Competent | goal, hint button |
| 4 Proficient | goal |
| 5 Expert | only the lab's `objective`, then the questions (no task titles, no hints) |

The questions and points are the same at every level. The level is recorded with the score.

## Machines and addresses

```json
"machines": [
  {"id": "kali", "role": "attacker", "template": "practice-kali"},
  {"id": "target", "role": "target", "template": "practice-target"}
]
```

One attacker and 1 to 5 targets. `template` is a Proxmox template built by the range repo
(`assets/white/practice-proxmox/build-templates.sh`). Each lab runs alone on its own private network, so the
addresses are always the same:

| Placeholder | Value |
|---|---|
| `{network}` | 10.13.13.0/24 |
| `{kali_ip}` (the attacker) | 10.13.13.10 |
| `{target_ip}` (first target) | 10.13.13.50, then .51, .52 for the next targets (`{<id>_ip}`) |

Write `{{` and `}}` for a plain `{` and `}`, for example "a flag looks like `DW{{...}}`".

## Setup on the targets

Done by ForgeRange after the target boots, before the student can reach it:

```json
"setup": [
  {"machine": "target", "do": "user", "name": "bob", "password_hash": "$6$..."},
  {"machine": "target", "do": "flag", "id": "bob-flag", "path": "/home/bob/flag.txt", "owner": "bob"}
]
```

- `user`: a Linux user. Use `password_hash` (make it with `openssl passwd -6 'thepassword'`) so the password is not
  readable here; `password` (plain) also works for a private repo.
- `flag`: a file with a flag made for each student and each run (`DW{...}`). A question with `"flag": "bob-flag"`
  is right only with that student's own flag, so flags can't be shared.

## Questions

```json
{"id": "port", "ask": "Which TCP port is open? (just the number)", "answer_sha256": ["...", "..."], "points": 10}
{"id": "flag", "ask": "What is in flag.txt?", "flag": "bob-flag", "points": 20}
```

Each question has exactly one of:

- `answer_sha256`: hashes of the right answers. **Use this here:** this repo is public and students can read it.
  Make them with `python tools/hash_answer.py 22 "22/tcp"`.
- `answers`: the right answers as plain text (only for a private repo).
- `flag`: the id of a flag from `setup`.

Answers are compared without outside spaces, with inside spaces made single, and not case-sensitive. List every
spelling you accept (`22` and `22/tcp`). Ask for one short thing and say its form: "(just the number)".

Points: 1 to 100. Tries are unlimited.

## Rules

- Plain text only (no HTML). Short sentences: students read below grade level and some are learning English.
- One action per task. A task has 1 to 10 questions; a lab 1 to 30 tasks.
- Only use tools that are in the Kali template. The lab has no internet.
- Bump `version` in `pack.json` and add a line to `changes` for every change.
