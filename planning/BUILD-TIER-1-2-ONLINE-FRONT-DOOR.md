# Build, Tiers 1 and 2: Online and Front door

Planning draft; design decided. Written against a seat's real Firepower config (FPR-1010, ASA 9.20).
Team addresses are the same for every team. Range servers are placeholders (`{resolver}`, `{range_syslog}`, `{mirror}`):
their addresses stay out of this repo.

## Addresses (every team)

| Network | VLAN | Subnet | Firepower | Notes |
|---|---|---|---|---|
| inside | 10 | 10.10.10.0/24 | 10.10.10.254 | Office. DHCP pool .50 to .79. Domain controller later at .10 (Tier 6). |
| DMZ | 50 | 10.9.9.0/24 | 10.9.9.254 | Public servers: .23, .25, .50, .53, .194 |
| outside | 100 | 192.168.{seat}.0/24 | 192.168.{seat}.1 | Edge router (the ISP) is .254 |

Class rule: NAT keeps the last octet. The Proxmox box gets all three VLANs on one trunk (`vmbr{seat}`, tags 10, 50, 100).

## Tier 0: what the year-end reset leaves (proposal)

What Ansible pushes to every Firepower at year end. Everything else is the students' job.

**Kept (the teacher's, not the students'):**
- Hostname, domain name, users and AAA.
- The switch ports, VLANs, `nameif`, security levels and interface addresses (as in the config).
- The management interface, its routes, and SSH/ASDM from the management side only.
- `logging host outside {range_syslog}`: your view of every team, all year.
- **An open firewall, on purpose:** `access-list OUTSIDE_IN extended permit ip any any`, applied to outside.
  The class starts open and locks it down tier by tier (see the lockdown plan below).
- **Ping everywhere from day one:** `icmp permit any` on inside, DMZ and outside, and `inspect icmp` in
  `global_policy`. Ping is the class's go-to test tool; it is turned off later, on purpose.

**Removed (students build these):**
- The default route.
- DNS lookup.
- All NAT (inside PAT, DMZ PAT, the `DMZ-WWW` static).
- The DHCP server on inside.
- SSH and ASDM from inside.

---

## The lockdown plan

The firewall starts wide open and gets tighter as the company grows. Each step is a tier's job, and the
class can watch red cell's tickets dry up as it happens.

| When | What closes | Why then |
|---|---|---|
| Tier 0 (reset) | Nothing. `permit ip any any`, ping everywhere | Day one has to just work |
| Tier 2 Front door | `permit ip any any` replaced by `permit icmp any any`: everything closed except ping | Close the doors before anything public goes up; keep the test tool |
| Tier 3 Storefront | Opens exactly one door: web to `.50` | The first public server |
| Tier 7 NOC | Ping from the internet: the outside stops answering echo, `permit icmp any any` goes. Ping from the DMZ to the office goes too. | By now SNMP and monitoring do ping's job, so the team can give it up |

---

## Tier 1: Online

> Day one. The office has a firewall and a server rack, and nothing works. The boss wants to read email
> by lunch. Get the office on the internet.

| | |
|---|---|
| **Unlocks** | Tier 2 |
| **Time** | 1 to 2 days of training, 2 days of building |
| **CIP 11.0901** | 402, 501, 503, 504, 510, 701, 901, 906 |
| **NOCTI 8148 written** | Competencies 27, 36, 38, 39, 51, 58, 62: 33 of 200 items |

### Training (Learn, recommended next)

| Pack | Type | Status |
|---|---|---|
| IP addressing and subnetting | Cards | exists |
| Read a capture: DHCP | PCAP | exists |
| Read a capture: DNS lookups | PCAP | exists |
| Read a capture: ping and traceroute | PCAP | exists |
| Build it: ARP replies | Pkt | exists |
| Read a map: a home network | Map-R | exists |
| **NAT and PAT: one public address for the whole office** | Cards | **new** (shared with Tier 3's firewall pack) |

### Build

**Network owner**

**N1. Know your firewall.**
Goal: list the three networks, their addresses and security levels.
Tool: `show nameif`, `show interface ip brief`, `show switch vlan`.
Expect: inside 100, DMZ 50, outside 0, with the addresses above.

**N2. Point at the ISP.**
Goal: a default route to the edge router.
Do: `route outside 0.0.0.0 0.0.0.0 192.168.{seat}.254`
Expect: `ping 192.168.{seat}.254` from the firewall gets replies; `show route` shows `S*`.

**N3. Find names.**
Goal: the firewall can look up names.
Do: `dns domain-lookup outside`, then a `dns server-group DefaultDNS` with `name-server {resolver}`.
Expect: `ping check.lab` from the firewall works.

**N4. Share one public address (PAT).**
Goal: every office PC reaches the internet through 192.168.{seat}.1.
Do:
```
object network INSIDE-NET
 subnet 10.10.10.0 255.255.255.0
 nat (inside,outside) dynamic interface
```
Expect: `show xlate` lists translations once a PC browses.

**N5. Hand out addresses (DHCP).**
Goal: office PCs get an address, gateway and DNS server without typing anything.
Do:
```
dhcpd address 10.10.10.50-10.10.10.79 inside
dhcpd dns {resolver} interface inside
dhcpd domain pod.lab interface inside
dhcpd enable inside
```
Expect: `show dhcpd binding` lists the office PC.
Hint: In Tier 6 the domain controller (.10) becomes the office's DNS server, and later its DHCP server too.

**N6. Save.** `write memory`

**Server owner**

**S1. Check the trunk.**
Goal: Proxmox can put a machine on any of the three networks.
Tool: Proxmox, the `vmbr{seat}` bridge.
Expect: the bridge is VLAN-aware; you can say which tag is inside, DMZ and outside.

**S2. Build the first office PC.**
Goal: a small Linux container on inside that gets its address by DHCP.
Do: Ubuntu 24.04 container, 512 MB, bridge `vmbr{seat}`, VLAN tag 10, IPv4 DHCP.
Expect: `ip a` shows an address in .50 to .79; `ip route` shows .254; `resolvectl` shows the resolver.

**S3. Prove it's online.**
Do: `ping 10.10.10.254`, `ping 192.168.{seat}.254`, `ping check.lab`, `traceroute check.lab`, `curl http://check.lab`.
Expect: all work; the traceroute's first hop is .254.
Hint: When one fails, the first one that fails tells you where to look (904).

**Both**

**B1. The address plan.** Write the team's address plan in the notebook: three networks, what's at each address, what's coming (802).

### Check

| # | Check | How |
|---|---|---|
| C1 | The firewall reaches the ISP and finds names | Over SSH from the management side: `ping 192.168.{seat}.254` and `ping check.lab` |
| C2 | An office PC got its address by DHCP | `show dhcpd binding` has at least one lease |
| C3 | The office is online through PAT | From the office PC (`pct exec`): `curl check.lab/whoami`, and check.lab sees the request come from **192.168.{seat}.1** |
| C4 | Ping works out and back | From the office PC: `ping check.lab` |

C3 is the important one: check.lab seeing `.1` proves PAT, not just "something got out".

**All pass:** "The office is online." The tile lights up; save point `tier-1`.

### Consequences

None yet. Red cell's hourly background scan of 192.168.{seat}.1 starts here, so the firewall's logs fill with real noise from day one.

---

## Tier 2: Front door

> The office is online, and so is everyone else. Scans hit your firewall every hour. Before the company puts
> anything public on the internet, lock the doors: decide who can talk to whom, and close everything else.

| | |
|---|---|
| **Comes after** | Tier 1 |
| **Unlocks** | Tier 3 |
| **Time** | 1 to 2 days of training, 2 days of building |
| **CIP 11.0901** | 504, 806, 902, 1001, 1002, 1003, 1005 |
| **NOCTI 8148 written** | Competencies 39, 59, 63, 64, 65: 18 of 200 items |

### Training (Learn, recommended next)

| Pack | Type | Status |
|---|---|---|
| Ports and services / Service to port | Cards | exists |
| Recon and scanning | Cards | exists |
| Read a capture: a port scan | PCAP | exists |
| Build it: small office with a DMZ | Map-B | exists |
| **Firewalls, NAT and the DMZ** | Cards | **new** (also used in Tier 3) |
| **Secure or not? SSH vs. Telnet, HTTPS vs. HTTP, SNMPv3 vs. v1/2** | Cards | **new** (1005, straight from the blueprint) |

### Build

**Network owner**

**N1. Let the DMZ out (PAT).**
Goal: servers in the DMZ can reach the mirror for updates.
Do:
```
object network DMZ-NET
 subnet 10.9.9.0 255.255.255.0
 nat (DMZ,outside) dynamic interface
```

**N2. Keep the DMZ out of the office.**
Goal: the DMZ can reach the internet (mirror, resolver), but never start a connection to inside.
Do: an access list on the DMZ interface: allow ping to the office (the test tool stays until the lockdown), deny everything else to the office, then permit what the servers need out.
```
access-list DMZ_IN extended permit icmp object DMZ-NET object INSIDE-NET
access-list DMZ_IN extended deny ip object DMZ-NET object INSIDE-NET
access-list DMZ_IN extended permit ip object DMZ-NET any
access-group DMZ_IN in interface DMZ
```
Hint: Rules are checked top to bottom; the first match wins. The deny must come before the final permit.

**N3. Shut the front door (but keep ping).**
Goal: from outside, nothing but ping can start a connection in. (Tier 3 opens exactly one door.)
Tool: the `OUTSIDE_IN` access list, open since day one.
Do: add `access-list OUTSIDE_IN extended permit icmp any any`, then `no access-list OUTSIDE_IN extended permit ip any any`.
Expect: the GREY scan in the check finds no services; ping still works everywhere.
Hint: Add the ping rule **before** you remove the open one, or you lose your test tool for a moment. Then explain in one sentence why nothing else gets in now.

**N4. Manage it the safe way.**
Goal: the firewall is managed only from inside, only over secure protocols.
Do: `ssh 10.10.10.0 255.255.255.0 inside`, `http 10.10.10.0 255.255.255.0 inside`. No `telnet` lines. No `ssh` or `http` on outside.
Expect: SSH from the office PC works; from outside it doesn't (1005: secure vs. insecure, local vs. remote access).

**N5. Save.** `write memory`

**Server owner**

**S1. A test box in the DMZ.**
Goal: a throwaway container to test the DMZ rules (Tier 3's web server replaces it).
Do: container on tag 50, static 10.9.9.99, gateway 10.9.9.254, DNS `{resolver}`.
Expect: `apt update` works through the mirror.

**S2. Test the walls.**
Goal: prove each rule from both sides.
Do, from the DMZ box: `ping` the office PC (works: ping is allowed on purpose), `curl` or `ssh` to the office PC (fails), `apt update` (works).
Hint: You can't ping the firewall's **inside** address from the DMZ, whatever the rules say: a Firepower only answers ping on the interface the ping arrives on.
Do, from the office PC: `ping 10.9.9.99` (works), `ssh 10.10.10.254` to the firewall (works).

**S3. Scan yourself.**
Goal: see your company the way an attacker does.
Tool: nmap from the office PC, against the DMZ box and the firewall's inside address.
Expect: you can explain every open port you find (902).

**Both**

**B1. The rule sheet.** One line per rule in the notebook: what it allows or blocks, and why. This becomes the team's firewall policy (802, 1103).

### Check

| # | Check | How |
|---|---|---|
| C1 | Nothing answers from outside but ping | TCP scan of 192.168.{seat}.1 from GREY: no SSH, Telnet, HTTP, HTTPS or ASDM; ping still answers |
| C2 | The DMZ can get updates | From the DMZ box: `apt update` against `{mirror}` works |
| C3 | The DMZ can't reach the office | From the DMZ box: TCP connections to 10.10.10.0/24 fail (ping still works) |
| C4 | The office can reach the DMZ | From the office PC: reaches 10.9.9.99 |
| C5 | The open rule is gone | Oxidized's copy of the config has no `permit ip any any` on any interface |

C5 is a new kind of check: it reads the saved config, not the network. Oxidized already has it.

**All pass:** "The front door is locked." The tile lights up; save point `tier-2`.

### Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Port scan of 192.168.{seat}.1 | hourly | never: noise | none |
| SSH, Telnet and ASDM login tries on 192.168.{seat}.1 | daily | anything answers | Close management on outside; show the `ssh` and `http` lines |

## Decided

| Question | Answer |
|---|---|
| Starting point | Tier 0 above: the teacher's parts stay; the students build route, DNS, NAT, DHCP and management |
| Open firewall | **Yes.** `permit ip any any` is in the reset config; Tier 2 removes it |
| Ping | **Works everywhere from day one** (`icmp permit`, `inspect icmp`); turned off in **Tier 7** |
| DMZ | **10.9.9.0/24**, gateway 10.9.9.254 |

## Still open

Nothing for Tiers 1 and 2's design.
