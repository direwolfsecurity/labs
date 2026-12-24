# Custom targets: plan

Planning only. Nothing here is built yet, and each target is built only after the instructor approves it.
This is a cleaned-up version of a target plan written with a teacher's AI, checked against the range and the
[company ladder](https://github.com/direwolfsecurity/learn/tree/main/paths/company-ladder).

## What we want

Small, readable vulnerable targets that teach a class of bug from both sides: how to exploit it, and how to
block, detect and fix it. Each one becomes one or more Practice labs in this repo (`packs/lab/<id>/`), and many
also stand in for a red cell play on the ladder (the ladder's `red-side.md` says every play should become a lab).

## Ground rules

- **Air-gapped.** Nothing may need the internet at build time or run time. Packages come from the range
  mirror (`mirror.lab`, including its PyPI cache).
- **No Docker.** Targets are Proxmox VM templates. No Docker images, no Docker Compose (so no Vulhub), and no
  tools that run on Docker inside (such as Security Onion).
- **Practice labs, not team networks.** Each student gets their own copy as a Practice lab: on demand, on its own
  private network (`10.13.13.0/24`, Kali `.10`, targets `.50` and up), destroyed when the lab stops. Targets never
  go in a team's DMZ: the DMZ is the team's company, scored, with fixed addresses (`.80` web, `.53` DNS,
  `.25` mail, `.50` specialty).
- **Practice targets are VMs.** ForgeRange writes each student's flag through the guest agent, which a
  container can't take. Each lab with its own target has a golden template built by `target/build.sh`
  (see [recipes/README.md](../recipes/README.md)).
- **Targets, not tooling.** Students use standard Kali tools (nmap, curl, Burp, sqlmap, Hydra, Wireshark).
  No exploit scripts, payload generators, evasion code, or anything that reaches outside the range.
- **Custom over CVE where it teaches better.** A small app where the bug is one line a student can point at.
  Real CVEs stay as recipe-built labs, like `apache-path-traversal` (fingerprint, research, exploit).
- **Plain text for students.** Short sentences, staged hints. Many students read below grade level; some are
  learning English.

## Two kinds of level

- **Student level (Dreyfus: Novice, Competent, Expert)** is ForgeRange's: the same lab with less help at each step
  up. Every lab gets this for free from its `goal / tool / do / expect / hint` parts. A lab with an `environment`
  entry also gets a moved port, then a firewall and other machines (see [LAB-PACKS.md](../LAB-PACKS.md)).
- **Target hardening** is the target's own setting: `open`, `hardened`, `patched`. These are
  **separate lab packs** for now (decided 2026-12-17), for example `cityweb-sqli-open` and `cityweb-sqli-patched`.
  There is no `filtered` pack: the Expert level puts a firewall in front of any lab (decided 2026-12-24).
  Don't call them easy, medium and hard: that clashes with the Dreyfus names.

## What every module ships

| Part | What |
|---|---|
| Attack path | The lab's tasks and questions, with staged hints. The flag is per student (ForgeRange writes it) |
| Logs | Clean, structured log lines for a normal request and for the attack, so the defend side has something to find |
| Network control | An ASA access list where one applies (the range's Firepowers run ASA), plus a **Suricata** rule. No Snort or FTD rules (decided 2026-12-17) |
| Fix | The vulnerable line, the fixed line, and the patched variant where the attack fails |
| Grading | Lab questions with hashed answers (as in every lab here). For services that stay up, a check for the range's service checker (`range` repo, `assets/white/checker`) |
| Answer key | Kept private, as for every lab |

Detection inside a Practice lab stays inside the lab (its network has no way out): add a small log or IDS
machine to the lab, or ask about the logs as questions. Team-wide detection is ladder Tier 10 (Wazuh and Suricata
on the team's own Proxmox, with a port mirror on the firewall).

## The targets

| Target | Modules | Ladder tier | Existing lab it builds on | Red play it matches |
|---|---|---|---|---|
| Legacy services box (stock packages, config only) | Anonymous FTP, Telnet with weak logins, SNMP v1/v2c `public`/`private`, DNS zone transfer, Samba guest share, SMTP `VRFY`, NFS `no_root_squash`; optional Asterisk SIP | 2, 4, 9, 10 | `know-your-ports`, `find-the-service` | Firewall management from outside (2); zone transfer (4) |
| CityWeb portal (custom Flask app) | Path traversal, SQL injection, command injection, weak login | 2, 3, 6, 8 | `apache-path-traversal`, `pop-the-box` | Website leftovers (3); SSH guessing (3); password spraying (6) |
| CityWeb, the other modules | XSS, file upload, IDOR, CSRF, SSRF, XXE | 7 | | Known CVEs on the specialty app (7) |
| Linux privilege escalation box | SUID binary, sudo shell escape, writable root cron, PATH hijack, file capability, readable credentials | 6, 10 | `linux-first-steps`, `pop-the-box` | Staged intrusion with persistence (10) |
| Windows host box | Weak service permissions, unquoted service path, stored credentials, AlwaysInstallElevated, weak scheduled task | 6 | | Password spraying (6) |
| BloodHound lab (later) | An Active Directory attack path to find and break | 6 | | Password spraying (6) |
| City ICS/IoT target | Open MQTT publish/subscribe, Modbus/TCP coil and register writes, a control panel with default logins | 7, 8 | | Specialty default passwords (7) |
| Real-CVE labs | Recipe-built old versions, or plain VM images such as Metasploitable 2 | 3, 7 | `apache-path-traversal` | Known CVEs (7) |

Notes:

- **Command injection and SSRF** teach best against the team's own Tier 2 rule that keeps the DMZ out of the
  office, and Tier 8's egress filtering.
- **CityWeb themes** (a utilities portal, a badge kiosk admin, a wallet page) are fakes. A wallet theme must never
  point at a real ClassCoin server or real keys: the ClassCoin server is out of scope for students.
- **ICS:** the PLC is an **AutomationDirect Click** (decided 2026-12-17). Match the Modbus register layout to
  OpenPLC, which the Tier 7 power, water, farm and fuel companies run. Any write that drives a real city output
  needs a hardware or software interlock.
- **Beaconing hunts** use the range's Caldera red cell agents, which already check in on a schedule. No beacon
  generator gets written.
- **Evidence and capture packs** are learn content: the learn repo's PCAP pack type makes a new capture per try.
- **Not planned:** WiFi, drone and SDR labs (not for a long time).

## Build order

1. Legacy services, as more `know-your-ports`-style labs (one service per lab, an open and a patched pack).
2. CityWeb core and its first four modules.
3. Linux privilege escalation.
4. The other CityWeb modules.
5. Windows host box, then the BloodHound lab.
6. City ICS/IoT target (needs the Click and city tiles on the network).

## Acceptance for each module

- [ ] The attack works on `open` with standard Kali tools only, and fails on `patched`.
- [ ] The fix is a small change a student can see.
- [ ] The attack leaves a log line a student can find, and the Suricata rule fires on it but not on normal use.
- [ ] Where a network control applies, the ASA rule blocks it.
- [ ] `tools/validate.py` passes, and the lab builds and runs on a practice server.
- [ ] Student text is short and plain, with staged hints; the answer key is private.
