# CIP 11.0901 crosswalk — Practice labs

How each Practice lab lines up with the **Computer System Networking and Telecommunications
(CIP 11.0901)** Secondary Competency Task List (grad years 2025–2027). This is the "Secondary Course
Crosswalk" column, filled in for the lab pack.

These mappings are **instructor-proposed** — a teacher should confirm them against their own pacing
before signing a student off on a task. A lab is good evidence toward a task, not an exam for it.

> **Where this lives.** ForgeRange loads the CIP 11.0901 task list as a custom framework, and packs map
> to it as `cte:<task>`. So each lab now carries its CIP tasks directly in `pack.json` `frameworks`
> (e.g. `cte:502`), next to `attack:` and `cwe:`. This doc is the human-readable crosswalk; the
> machine-readable mapping is in the packs.

## The tasks these labs touch

| Task | Text (abbreviated) |
|---|---|
| 401 | Identify different operating systems by their features. |
| 402 | Use various user interfaces. |
| 407 | Use system utilities/tools and evaluate the results. |
| 409 | Manage local users, groups, and security policies. |
| 502 | Identify commonly used TCP/UDP default ports (SSH 22, Telnet 23, HTTP 80, …). |
| 901 | Use command-line/graphical tools and interpret output (Traceroute, Ipconfig, Ifconfig, **Ping**). |
| 902 | Use network scanners: packet sniffers, IDS/IPS, **port scanners**. |
| 1006 | Identify and mitigate common security threats. |
| 1007 | Implement security features, including **password management**, two-factor, etc. |

## Lab → task map

| Lab | Level | CIP 11.0901 | MITRE ATT&CK | What the student proves |
|---|---|---|---|---|
| **find-the-service** | intro | 901, 902, 502 | T1018, T1046 | Confirm a host is up (ping/TTL), scan for the open port, name the software behind it. |
| **know-your-ports** | intro | 502, 902, 1006 | T1046 | Scan a target running one randomly-chosen service, name it from port + banner, say if it is cleartext. |
| **linux-first-steps** | intro | 402, 401, 407, 409 | T1078, T1082, T1087.001, T1033 | Log in to a Linux box, read who/what it is from system tools, find a local account and a file. |
| **pop-the-box** | intro | 502, 902, 1006, 1007 | T1046, T1110.001, T1021.004, T1078 | Find the SSH port, crack a weak password, log in, read a flag — and why weak passwords lose. |
| **apache-path-traversal** | core | 502, 902, 1006 | T1046, T1190, T1059.004 | Scan a web server, identify a vulnerable version, walk out of the web root, turn read into RCE. |

## Task → lab index (for pacing)

| Task | Labs that give evidence |
|---|---|
| 401 | linux-first-steps |
| 402 | linux-first-steps |
| 407 | linux-first-steps |
| 409 | linux-first-steps |
| 502 | find-the-service, know-your-ports, pop-the-box, apache-path-traversal |
| 901 | find-the-service |
| 902 | find-the-service, know-your-ports, pop-the-box, apache-path-traversal |
| 1006 | know-your-ports, pop-the-box, apache-path-traversal |
| 1007 | pop-the-box |

## Still thin (gaps to build toward)

The labs so far cluster on recon (502/901/902) and a first exploit (1006). Tasks with little or no
hands-on coverage yet, good candidates for new labs:

- **804 / 902 (packet sniffers)** — capture-and-read traffic (tcpdump/Wireshark), pull a cleartext
  credential. Needs a staged capture on Kali, or sniffing a second service on the target.
- **1001/1002 (firewalls)** — belongs to the hardware/prose track (Firepower), not Practice.
- **409 (manage, not just read)** — create a user, set a password policy, lock an account.
- **503/504 (addressing, subnetting)** — better as a worksheet/quiz pack than a Kali-vs-target lab.

_Covered since the first pass:_ **502** now has `know-your-ports`, a randomized single-service target
(FTP/SSH/Telnet/HTTP) built on the `run-facts` + `fact` primitives — same questions every run, different
service.

License: CC BY-SA 4.0, Dire Wolf Security.
