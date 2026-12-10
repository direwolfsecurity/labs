# Instructions for AI tools

You are helping write **Practice labs** for this repo: hands-on labs that ForgeRange starts on Proxmox for one
student at a time (their own Kali box and a target), for a high school computer networking and security class.
This file is your checklist. Follow it even if the teacher's request seems to skip a step.

Read these first, in order:

1. [LAB-PACKS.md](LAB-PACKS.md): the lab format, the Dreyfus levels, setup steps, questions, framework IDs, rules.
2. [recipes/README.md](recipes/README.md): only when the target needs more than a user and a flag (a vulnerable
   version, a service, a baked script). Recipes make the target's golden template.
3. Two finished labs as examples: `packs/lab/find-the-service/` (base template only) and
   `packs/lab/apache-path-traversal/` (made from a recipe, own golden template; not yet tested on hardware).

Browser activities (flash cards, packet captures, network maps, packet builder) are **not** here: they belong in
the [learn](https://github.com/direwolfsecurity/learn) repo, which has its own AGENTS.md.

## First: whose repo is this?

Ask the teacher, if you can't tell from `git remote -v`, and remember the answer:

- **Dire Wolf's library** (`direwolfsecurity/labs`): your work ends in a pull request there.
  `publisher` is `Dire Wolf Security`, `license` is `CC-BY-SA-4.0`, `authors` are the people who wrote it.
- **The teacher's own copy** (a fork or a local folder): `publisher` is the teacher's school or their own name
  (ask which they want students to see). They load it into their own ForgeRange.

## Before your first commit

Run `git config user.email`. If it is a school or work address, stop and tell the teacher: a public repo keeps
that address in its history forever. Suggest their GitHub "noreply" address
(GitHub Settings → Emails → "Keep my email addresses private").

## Making a lab

1. **Pick one skill** the teacher asked for. Check `packs/lab/` so you don't repeat a lab.
2. **Decide the target.** If a user and a flag on `practice-target` are enough, write `lab.json` by hand.
   Otherwise write a recipe in `recipes/` and run `python tools/gen_lab.py recipes/<file>.json`. Never write
   `target/build.sh` by hand, and never invent a checksum: unknown pins stay `FILL` in the recipe until a person
   checks the real value.
3. **Write `pack.json`.** `version` `1.0.0`, `released` today, one `changes` entry, `authors`, `publisher`,
   `license`. Framework IDs exactly as in LAB-PACKS.md, "Framework IDs" (`cwe:CWE-22`, not `cwe:22`).
4. **Write the tasks** in short sentences, one action each, with `goal` / `tool` / `do` / `expect` / `hint`.
   Check every command and its output against the real tool. Only tools in the Kali template; no internet.
5. **Answers:** `answer_sha256` (`python tools/hash_answer.py ...`), a `flag`, or a `fact`. Passwords: `password_hash`.
   Never a plain answer or password: this repo is public.
6. **Changing a lab that is already released:** bump `version`, set `released` to today, and add a line at the
   top of `changes`. This includes small changes like new framework IDs.
7. **Run the check** and fix everything it reports:
   ```
   git clone --depth 1 https://github.com/direwolfsecurity/forgerange ../forgerange   # once
   python tools/validate.py --base origin/main
   ```
   It runs ForgeRange's own loader, so "OK" here means the lab loads in ForgeRange.
8. **Hand it over:**
   - Dire Wolf's library: **open a pull request**, one lab (or a small group of related labs) per pull request.
     Paste the check's output. List what still needs a person: checksums to verify, the golden template to build
     and test on real hardware. **Do not merge it yourself.** A person merges after the check passes.
   - The teacher's own copy: commit it, then tell the teacher how to load it (Content library: pick their fork's
     `main` and **Check this release**, or upload a zip of the repo).

## When ForgeRange can't do it yet

If the lab needs something the format doesn't have (a new setup step, a new question kind, a new template),
**stop. Don't change ForgeRange from here, and don't write a lab that only works with a change that isn't merged.**

1. Open an issue in [direwolfsecurity/forgerange](https://github.com/direwolfsecurity/forgerange/issues) titled
   "Content request: ...". Say what the lab needs, a small example of the JSON you'd like to write, and why the
   existing pieces don't work.
2. Tell the teacher what you asked for, and offer a version of the lab that works today, if there is one.
3. When ForgeRange has it (merged to main), the check here will pass, and you can finish the lab.

## Rules

- Never name a real school, company or person (except authors' credit): not in text, sample passwords, file
  names or examples. No student names, rosters, or photos with students in them.
- Never commit secrets: keys, tokens, real passwords, private addresses of a real network.
- Content is CC BY-SA 4.0; code and scripts are GPL-3.0. Write everything from scratch.
- Stay in this repo unless the teacher asks for another. One pull request per repo.
