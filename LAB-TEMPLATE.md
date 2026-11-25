<!--
Dire Wolf Security generic lab template.
Copy this file to labs/<track>/<lab-id>-<short-name>/README.md and replace everything in <angle brackets>.
Delete these comment blocks before publishing.
Attack, defend and investigate exercises will have their own templates.
-->

# <Lab title: a verb and an object, e.g. "Build a VLAN and route between two seats">

| | |
|---|---|
| **Lab ID** | <TRACK-NNN, e.g. NET-012> |
| **Track** | <Networking / Systems / Defensive / Cyber City / ...> |
| **Time** | <minutes, e.g. 90 min> |
| **Level** | <Intro / Core / Advanced> |
| **Prerequisite labs** | <lab IDs, or "none"> |
| **CIP 11.0901 tasks** | <task numbers, e.g. 402, 405> |
| **CompTIA objectives** | <exam and objective, e.g. Network+ N10-009 2.1; A+ 220-1201 2.4> |
| **Range mode** | <BUILD / CLOSED / RED TEAM> |
| **License** | CC BY-SA 4.0 |

## What you will be able to do

<Two to four outcomes, each one a thing the student can show, not "understand". For example:>

- <Create a VLAN on the Firepower and put a VM on it with the right tag>
- <Prove two hosts can or cannot reach each other, and explain why>

## Why it matters

<Two or three sentences tying the skill to a real job or a real incident. No history lesson.>

## Before you start

**Your pod.** You are seat **S-NN**. Use your own seat's numbers everywhere this lab says `SNN`.

| You need | Where | Notes |
|---|---|---|
| <Firewall FW-S-NN> | <Management IP on the label, login `student`> | <SSH or ASDM> |
| <Kali VM> | <Proxmox, bridge `vmbrSNN`, tag 100> | <192.168.SNN.100/24, gateway .254> |
| <...> | <...> | <...> |

**Starting state.** <What must already be true, e.g. "Your firewall has the baseline config" or "Run snapshot `base` first".
Say how to get back to it if something breaks.>

## Steps

<Numbered steps. Each step has: what to do, the exact command or click path, and what you should see.
One action per step. Put commands in code blocks. Use the student's seat placeholders (SNN), never another seat's numbers.>

1. **<Short step name>**
   <What to do, in one or two sentences.>
   ```
   <command>
   ```
   You should see: <expected output, or the key line of it>.

2. **<Short step name>**
   ...

> **Checkpoint:** <A question the student answers in their notes before moving on, or a quick self-test.>

## Prove it

<How the student, the instructor and ForgeRange know the lab is done. Each check is something a machine can test.>

| # | Check | How it is checked | Points |
|---|---|---|---|
| 1 | <e.g. Kali can reach 192.168.SNN.254> | <ForgeRange ping from Kali / screenshot / instructor> | <n> |
| 2 | <e.g. Inside VM gets a 10.10.10.5x address> | <...> | <n> |

**Hand in:** <what goes in the student's notebook or portfolio: screenshots, a config excerpt, a one-paragraph answer>.

## If it doesn't work

| Symptom | Likely cause | Fix |
|---|---|---|
| <No reply from .254> | <VM on the wrong tag> | <Check the VM NIC is `vmbrSNN`, tag 100> |
| <...> | <...> | <...> |

## Go further (optional)

- <One or two stretch tasks for students who finish early>

## Clean up

<What to undo or snapshot so the next lab starts clean. Write "Nothing" if nothing.>

---

## Instructor notes

<!-- Keep this section in the repo. It is for teachers, and it is fine for students to read. -->

- **Setup before class:** <VMs, snapshots, configs to load, and how long it takes>
- **Common mistakes:** <what students get wrong, and the hint that unsticks them>
- **Answer key / expected outputs:** <or a link to a file in this folder>
- **NOCTI / CompTIA tie-in:** <how this shows up on the test, in one or two lines>
- **Time check:** <which steps run long>

## Credits

- **Written by:** <author>, Dire Wolf Security
- **Reviewed by:** <reviewer>; **tested by:** <tester>
- **Version:** <1.0, date>

This lab is part of Dire Wolf Security's free curriculum, licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). You may use, copy and change it;
credit Dire Wolf Security and share your version under the same license.
