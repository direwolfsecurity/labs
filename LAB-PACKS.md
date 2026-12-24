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
and says exactly what is wrong. Run the same check before you commit: `python tools/validate.py`
(see "Check your lab" at the end). AI tools: read [AGENTS.md](AGENTS.md) first.

The two first labs are the examples: [`find-the-service`](packs/lab/find-the-service/lab.json) (recon) and
[`pop-the-box`](packs/lab/pop-the-box/lab.json) (weak SSH password, flag).

## The levels: write each task once

ForgeRange follows the Dreyfus model: the same lab at three levels, with less help each step up. You write each
task once, in parts, and the level the student picks decides which parts they see. A lab can also make the
**environment** harder at the same time (next section).

| Part | What to write | Shown at |
|---|---|---|
| `goal` (required) | What to find out or do, as a goal: "Find which TCP port on {target_ip} is open." | Novice, Competent |
| `tool` | The tool to use: "Use nmap with a TCP connect scan." | Novice; at Competent it is the first line of the hint |
| `do` | The exact command: `nmap -sT {target_ip}` | Novice |
| `expect` | What they should see: "A table with PORT, STATE and SERVICE." | Novice |
| `hint` | A nudge, not the answer. Costs half the task's points. | Competent |

| Level | The student sees |
|---|---|
| 1 Novice | goal, tool, exact command, what they should see |
| 3 Competent | goal, hint button (the hint is the `tool` line, then `hint`) |
| 5 Expert | only the lab's `objective`, then the questions (no task titles, no hints) |

The questions and points are the same at every level. The level is recorded with the score. The numbers come from
the five-step Dreyfus scale; 2 and 4 are not used, because they were too close to their neighbors.

## The environment: a harder target at Competent and Expert

Add one entry to `lab.json` and ForgeRange also changes what the student is up against. It is all done inside the
target, so you don't change the template or write a second lab:

```json
"environment": {"machine": "target", "port": 22, "neighbors": ["web", "mail", "printer"]}
```

| Level | What changes |
|---|---|
| 1 Novice | Nothing: one target, the normal port |
| 3 Competent | The service answers on another port, picked for each run. The normal port is closed |
| 5 Expert | Another port, a firewall that drops everything else (ping still works), the `neighbors`, and the page does not show the target's address |

- `machine`: the target it applies to.
- `port`: the service's normal TCP port. If a `run-facts` step picks the service, give the name of the fact that
  holds the port (`"port": "port"`), as in [`know-your-ports`](packs/lab/know-your-ports/lab.json).
- `neighbors` (optional, up to 3): small extra machines: `web`, `mail`, `ftp`, `printer`. Leave out any kind that
  could be mistaken for the target.

Write the lab so it is true at all three levels:

- Ask for the port with `"fact": "port"`. ForgeRange makes that fact for every run, and accepts `8022` and
  `8022/tcp`. A fixed answer would be wrong for most students, so the check refuses it.
- Don't put `{target_ip}` in the `objective`, the `intro` or a question. Expert students have to find it.
- `do` and `expect` are only for Novice, so they can use the normal port. `goal` and `hint` are for Competent, so
  don't name a port there. Say how the tool takes another port ("add -s and the port number").
- nmap without `-sV` guesses the service from the port number, so its guess is wrong on a moved port.

**Leave the entry out** when the network is not part of the lesson, as in
[`linux-first-steps`](packs/lab/linux-first-steps/lab.json). Only the instructions change then. Leave it out too if
the service uses UDP or more than one port; FTP file transfers don't get through the Expert firewall.

## Machines and addresses

```json
"machines": [
  {"id": "kali", "role": "attacker", "template": "practice-kali"},
  {"id": "target", "role": "target", "template": "practice-target"}
]
```

One attacker and 1 to 5 targets. `template` is a Proxmox template:

- `practice-kali` and `practice-target` are built by the range repo
  (`assets/white/practice-proxmox/build-templates.sh`). Use them when `setup` is all the target needs.
- A target that needs more (a vulnerable version, a baked script) gets its own **golden template**, named after
  the lab, made by the lab's `target/build.sh` (write a recipe and let `tools/gen_lab.py` make it; see
  [recipes/README.md](recipes/README.md)). It must be built on every practice server before ForgeRange can
  start the lab there.

Each lab runs alone on its own private network, so the addresses are always the same:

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
  is right only with that student's own flag, so flags can't be shared. `owner` is `root` or a user made by an
  earlier `user` step on the same machine (even one that already exists, like `www-data`).
- `run-facts`: runs a command on the target when the lab starts and keeps the `key=value` lines it prints as this
  run's **facts**. Use it when the right answer is picked at random each run (see "Answers picked at lab start").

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
- `fact`: the name of a fact from a `run-facts` step, or `port` in a lab with an `environment`.

Answers are compared without outside spaces, with inside spaces made single, and not case-sensitive. List every
spelling you accept (`22` and `22/tcp`). Ask for one short thing and say its form: "(just the number)".

Points: 1 to 100. Tries are unlimited.

## Answers picked at lab start

Some labs pick the answer when they start, so every student gets the same questions on a different target (for
example, one service picked at random). The answer can't be a hash in this repo, so:

```json
"setup": [
  {"machine": "target", "do": "run-facts", "command": "/opt/labs/pick-service.sh", "facts": ["service", "port"]}
]
{"id": "port", "ask": "Which TCP port is open? (just the number)", "fact": "port", "points": 10}
```

The command is a script baked into the lab's golden template. It starts the chosen service and prints one
`name=value` line per fact (`port=23`). If a fact is missing, the lab fails to start and the teacher sees why.
Answers are compared the same way as `answer_sha256`. Example: [`know-your-ports`](packs/lab/know-your-ports/lab.json).

## Framework IDs

`frameworks` (in `pack.json` and on each task) are IDs with a prefix. Write them exactly like this:

| Prefix | Example | Notes |
|---|---|---|
| `attack:` | `attack:T1046`, `attack:T1059.004` | MITRE ATT&CK technique |
| `cwe:` | `cwe:CWE-22` | keep the `CWE-` part |
| `capec:` | `capec:CAPEC-126` | keep the `CAPEC-` part |
| `d3fend:` | `d3fend:D3-NTA` | |
| `cte:` | `cte:502` | Pennsylvania's CIP 11.0901 task list, used by Dire Wolf's labs |

A teacher with another task list uses their own short key (`txcs:`, `nicenet:`) and loads that list into ForgeRange.

## Rules

- Plain text only (no HTML). Short sentences: students read below grade level and some are learning English.
- One action per task. A task has 1 to 10 questions; a lab 1 to 30 tasks.
- Only use tools that are in the Kali template. The lab has no internet.
- Bump `version` in `pack.json` and add a line at the top of `changes` for every change to a released lab
  (fix 1.0.0 → 1.0.1, new tasks → 1.1.0, a rework → 2.0.0), and set `released` to that day. Teachers only see an
  update when the version goes up.
- This repo is public: answers as `answer_sha256`, passwords as `password_hash`. Never a plain answer or password.
- Never name a real school, company or person (except authors' credit), in text, sample passwords or file names.
  No real student names, rosters or photos of students.

## Check your lab

ForgeRange must be next to this repo (`git clone --depth 1 https://github.com/direwolfsecurity/forgerange ../forgerange`). Then:

```
python tools/validate.py --base origin/main
```

It runs ForgeRange's own loader on every lab, then this repo's rules: hashes only, release details, no `FILL`
checksums, known templates, and a new version for every changed lab. Fix everything it reports. Every pull request
runs the same check, and a lab that fails it can't be merged.
