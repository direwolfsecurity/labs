# Build, Tier 3: Storefront

Planning draft. The design is decided; the content in section 8 is still to build.

| | |
|---|---|
| **Mode** | Build (the persistent range) |
| **Team** | 2 students: the **network owner** (Firepower) and the **server owner** (Proxmox). They swap roles at the next tier. |
| **Comes after** | Tier 1 Online (interfaces, DHCP, default route) and Tier 2 Front door (PAT, outbound rules, DMZ interface up) |
| **Unlocks** | Tier 4 On the map (register `team.lab`, run its DNS) |
| **Time** | About 2 days of training, then 2 to 3 days of building |
| **CIP 11.0901** | 402, 501, 502, 504, 510, 607, 1001, 1002, 1005 |
| **NOCTI 8148 written** | Competencies 27, 36, 37, 39, 49, 63, 64, 65: 28 of 200 items |

## The story

> The company sells things. Until now nobody outside could see it. Your boss wants a web store this week:
> "Put it where customers can reach it, but if it gets hacked, the hacker must not land in our office network."

That last sentence is the lesson: **the DMZ.**

## What the team can show at the end

- A web server running in a container in the team's DMZ.
- A customer on the "internet" (GREY) can open the store. Nothing else on the server can be reached from outside.
- The web server cannot start a connection to the office (inside) network.
- Both students can explain, with the config in front of them, how a request gets from GREY to Apache and back.

## 1. Training (Learn, recommended next, nothing locked)

| Order | Pack | Type | Status | Why it's here |
|---|---|---|---|---|
| 1 | Ports and services / Service to port | Cards | exists | 80, 443, 22 and what they are |
| 2 | OSI and TCP/IP layers | Cards | exists | Which layer NAT and a firewall rule work at |
| 3 | Read a capture: the TCP handshake | PCAP | exists | What "port 80 is open" looks like on the wire |
| 4 | Read a capture: a password over plain HTTP | PCAP | exists | Why HTTP alone is not enough (sets up Tier 5) |
| 5 | Build it: small office with a DMZ | Map-B | exists | Where the web server goes, and why |
| 6 | **Firewalls, NAT and the DMZ** | Cards | **new** | Static NAT vs. PAT, security levels, the order rules are checked in, stateful vs. stateless (1002), DMZ |
| 7 | **Read a map: follow a request through NAT** | Map-R | **new** | Outside address to inside address and back, at each hop |

The skills check (pre-test) can point a team at the packs for the competencies they missed.

## 2. Try it first (Practice, optional)

| Lab | Status | What |
|---|---|---|
| **Stand up a web server** | **new** | Throwaway Linux box on ForgeRange: install Apache, change the page, check it with `curl`, read `access.log`. Safe place to break it. |
| Walk out of the web root (apache-path-traversal) | exists | A **core** lab. Run it after the build as a preview of what red cell will try. Shows why an old Apache is dangerous. |

No Practice lab for the Firepower part: ForgeRange has no ASA. The team's own firewall has a save point (end of Tier 2), so trying on it is safe.

## 3. Build

Written in the same parts as Practice labs (`goal`, `tool`, `do`, `expect`, `hint`), so the Dreyfus level the
team picks decides how much help it sees. The `do` lines below are what a level 1 team sees.

Addresses (the same for every team; the class rule: **NAT keeps the last octet, changes the first three**):

| | Address |
|---|---|
| `{dmz_net}` | 10.9.9.0/24 |
| `{dmz_gw}` (the Firepower's DMZ side) | 10.9.9.254 |
| `{web_ip}` | 10.9.9.50 |
| `{web_public}` | 192.168.{seat}.50 |

Other placeholders: `{inside_net}`, `{team}`.

### Server owner

**S1. Make the container.**
Goal: a Linux container for the web server, on the DMZ network.
Tool: Proxmox, Create CT.
Do: Ubuntu 24.04 template, unprivileged, 1 CPU, 1 GB memory, 8 GB disk, network bridge on the DMZ VLAN,
static address `{web_ip}`, gateway `{dmz_gw}`.
Expect: the container starts and `ping {dmz_gw}` gets replies.

**S2. Install the web stack by hand.**
Goal: Apache, PHP and MariaDB installed and running.
Tool: `apt`, from the range's Ubuntu mirror on GREY; `systemctl`.
Do: `apt update`, then `apt install apache2 php libapache2-mod-php php-mysql mariadb-server`, then `systemctl status apache2 mariadb`.
Expect: both services are `active (running)`; `curl -s localhost` returns Apache's default page.
Hint: If `apt update` fails, check the container's DNS and that the DMZ rules let it reach the mirror.

**S3. Install the store.**
Goal: the starter store app running on the stack you just built.
Tool: `apt`, from the range's own packages on GREY.
Do: `apt install dw-storefront`.
Expect: `curl -s localhost | grep {team}` shows the store's front page with the team name.
Hint: Apache's files live in `/var/www/html`.

**S4. Lock the server down.**
Goal: only the web port is open to the world; admin login only from the office.
Tool: `ufw`, `sshd_config`.
Do: allow 80/tcp from anywhere; allow 22/tcp only from `{inside_net}`; turn off SSH password login.
Expect: `ufw status` lists exactly those two rules.
Hint: If you lock yourself out, the Proxmox console still works.

### Network owner

**N1. Give the store a public address.**
Goal: customers reach `{web_public}`; the firewall sends them to `{web_ip}`.
Tool: Firepower (ASA code), object NAT.
Do:
```
object network DMZ-WWW
 host {web_ip}
 nat (DMZ,outside) static {web_public}
```
Expect: `show nat` lists the static rule; `show xlate` shows it once traffic arrives. The firewall answers ARP for `.50` on the outside, so the edge router can find it.

**N2. Let customers in, to port 80 only.**
Goal: an access rule on the outside interface that allows web traffic to the store and nothing else.
Tool: an access list bound to the outside interface.
Do:
```
access-list OUTSIDE_IN extended permit tcp any object DMZ-WWW eq www
access-group OUTSIDE_IN in interface outside
```
Expect: `show access-list OUTSIDE_IN` shows hit counts going up when someone opens the store.
Hint: Since ASA 8.3 the rule names the **real** (DMZ) address, not the public one. This is the most common mistake.
Hint: Interface names are case-sensitive. Ours is `DMZ`, so `nat (dmz,outside)` fails.

**N3. Keep the DMZ out of the office.**
Goal: the web server cannot start a connection to `{inside_net}`.
Tool: security levels (inside 100, DMZ 50, outside 0) and an access list on the DMZ interface.
Do: confirm the levels with `show nameif`; add an access list on the DMZ interface that denies `{inside_net}` and allows only what the server needs going out.
Expect: from the container, `curl {an inside address}` times out.

**N4. Save.**
Do: `write memory`.
Expect: the save point step below can tag this config.

### Both

**B1. Test from the outside.** Use the "is it up from the internet?" page on check.lab to fetch `http://{web_public}`.
**B2. Explain it.** In the team notebook, draw the path of one request from GREY to Apache and back. Name the NAT and the rule it hits at each step. (802 and 803 practice.)

## 4. The check (automated, from GREY)

check.lab runs these on a schedule and when the team asks. All must pass.

| # | Check | How |
|---|---|---|
| C1 | The store answers | `GET http://{web_public}/` from GREY returns 200 and contains the team's marker string |
| C2 | It's the real path | The check's unique request id shows up in the container's Apache `access.log` (read with `pct exec` from control) |
| C3 | Only the web port is open | A TCP scan of `{web_public}` from GREY finds 80 open; 22, 23, 3306 and the rest closed or filtered |
| C4 | The DMZ can't reach the office | From the container (`pct exec`), connections to `{inside_net}` fail |
| C5 | The firewall isn't managed from outside | No SSH, Telnet, HTTP or ASDM answer on the Firepower's outside address (1005) |

**When all pass:** "Storefront open." The team's Cyber City tile lights up (mqtt), the Tier 4 training is marked recommended next, and the save point is taken.

**When one fails:** the team sees which check failed and a plain-language reason ("Customers reach the firewall but not the server: look at the NAT rule"). Nothing else happens; there's no penalty for checking.

## 5. Save point

Taken automatically when the check first passes:
- Oxidized: tag the team's Firepower config `tier-3`.
- control: Proxmox snapshot `tier-3` of every team VM and container.

Restore (teacher-run, or the team asks): Ansible pushes the `tier-3` config (startup config then reload, per the spare-firewall test), and control rolls the snapshots back.

## 6. Consequences (red cell, starts after the check passes)

Background attacks from REDCELL, run by Ansible on a schedule. Same for every team. **Nothing is destroyed in
this tier.** A hit opens an **incident ticket** and turns the tile amber until the team closes it.

| Attack | Runs | Hits when | Ticket asks the team to |
|---|---|---|---|
| Port scan of `{web_public}` | hourly | never: background noise | Nothing yet. It fills the logs that Tier 8 (SOC) will need. |
| Web probe for leftovers (`/backup.sql`, `/.git/`, `/phpinfo.php`, directory listing) | daily | any of them answers | Find what leaked, remove it, say how they know it's gone |
| SSH password guessing on `{web_public}` | daily | port 22 is reachable from outside | Close it, show the access list |
| Firewall management from outside | daily | C5 would fail | Lock management to the inside |

A ticket is closed by the team's written answer plus a passing check. Tickets cover 1102 (solve the customer's
problem) and 1008 (write down what happened).

**The planted mess (maybe; to decide).** If yes, it ships **inside the `dw-storefront` package**: its install
step leaves a `backup.sql` of fictional customers in the web root, a `phpinfo.php`, and directory listing turned on.
Nothing extra has to be pushed to the servers, and it feels real: "the vendor's package came with junk."
The mirror means `dw-storefront` holds only the store, not Apache. Each team's `backup.sql` can carry its own marker, so a leak ticket proves whose server leaked. A package
setting (`DW_STOREFRONT_CLEAN=1`) installs it without the mess, for a year you want it off.

## 7. Instructor notes

- **Before the tier:** `.50` free in every seat network; check.lab checks C1 to C5 written for the team; `dw-storefront` built and on the GREY package server; the containers' `apt` pointed at that server.
- **Common mistakes:**
  - The access rule names `{web_public}` instead of the real address (N2 hint).
  - The container's gateway isn't the Firepower's DMZ address, so replies never leave.
  - Apache works on `localhost` but `ufw` blocks 80.
  - The container can't reach the GREY mirror because the DMZ rules (N3) block it. N3 must allow the mirror going out.
  - `.50` doesn't answer from outside: check the edge router's ARP entry for it points at the firewall.
  - The team tests from their own Kali on the inside and says it works. Only the GREY check counts.
- **Memory:** this tier adds about 1 GB per team (the container).
- **Hand in:** the request-path drawing, `show nat` and `show access-list` output, and closed tickets.

## 8. New content this tier needs

| Item | Repo | Size |
|---|---|---|
| Cards: Firewalls, NAT and the DMZ | learn | about 25 cards |
| Map-R: follow a request through NAT | learn | one map, about 7 questions |
| Practice lab: Stand up a web server | labs | one lab, a few tasks |
| `dw-storefront` package (store only; the planted mess, if yes) | range: GREY package server | small PHP app as a `.deb` |
| check.lab checks C1 to C5, and the "is it up from the internet?" page | range: check.lab | per-team config, one page |
| Red cell plays for this tier | range | 4 Ansible plays |
| Tier 3 save point and restore | range (control, Oxidized, Ansible) | shared by every tier |

## The public address plan (all tiers, decided)

Every team uses the same numbers; DMZ `10.9.9.N` maps to outside `192.168.{seat}.N`. Spread out so a scan
has gaps to explain. Where it can, the last octet is the service's **port number**, which doubles as a
memory aid for 502 (ports): a student who sees `.25` answer should think "mail".

| Last octet | Server | Tier | Why this number |
|---|---|---|---|
| .23 | Decoy (honeypot: a fake Telnet box) | 8 SOC | Telnet is port 23. Red cell's scans hit it; anyone touching it is an alert. |
| .25 | Mail | 5 or 6 | SMTP is port 25 |
| .50 | Web store | 3 | Your choice; the one exception to the port rule |
| .53 | Public DNS for `team.lab` | 4 | DNS is port 53 |
| .194 | VPN for remote staff | 7 | From OpenVPN's port 1194 |

A scan of a finished company then shows .23, .25, .50, .53 and .194: five hosts with gaps, and each one
tells a story. The decoy is also a scan lesson: it answers, and it shouldn't be trusted.

## Decided

| Question | Answer |
|---|---|
| Store address | **Static NAT**: 10.9.9.50 to **192.168.{seat}.50** for every team |
| DMZ | **10.9.9.0/24** for every team, gateway **10.9.9.254**; NAT keeps the last octet |
| Public address plan | **.23, .25, .50, .53, .194**, port numbers where possible (see above) |
| Packages | **Full Ubuntu 24.04 and 26.04 server mirror on GREY**, plus our own packages. Students install the stack by hand. |
| Planted mess | **Maybe.** If yes, it ships inside `dw-storefront` (see section 6) |
| "Is it up from the internet?" page | **Yes, on check.lab**, so it truly tests from outside |

## Still open

Nothing for Tier 3's design. What's left is building the content listed in section 8.
