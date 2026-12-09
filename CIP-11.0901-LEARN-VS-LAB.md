# CIP 11.0901 task list: Learn or Lab?

A first pass over every task in the Pennsylvania CTE competency task list for Computer Systems Networking and
Telecommunications (CIP 11.0901, graduation years 2025 to 2027). Each task gets a **split**: is it a browser
activity in [learn](https://github.com/direwolfsecurity/learn), a hands-on lab in this repo, both, or neither?

This is **not** a crosswalk yet: it does not say which existing packs or labs already cover a task.
That comes next, once the split is agreed.

## The splits

| Split | Means |
|---|---|
| **Learn** | Knowing or recognizing something. A browser activity in learn is enough. |
| **Lab** | Doing something: configure, build, attack, defend, investigate. Needs a machine or real gear. |
| **Both** | Learn the words first, then do it in a lab. Learn comes first. |
| **Class** | Neither fits well: instructor sign-off, role-play or a project. Listed so nothing is lost. |

Rule of thumb: the task's verb decides. *List, identify, explain, categorize, describe, differentiate* lean Learn.
*Install, configure, implement, use, troubleshoot, fabricate, demonstrate* lean Lab.

## The activity types

**Learn** (types the learn repo has today, plus one it doesn't yet):

| Code | Activity |
|---|---|
| Cards | Flash cards |
| Map-R / Map-B | Network map: read it, or build it (drag parts into zones and cable them) |
| PCAP | Read a packet capture |
| Pkt | Packet builder: build the reply |
| Quiz | Scenario or picture questions (**not a learn type yet**; marked so we can see how much needs it) |

**Lab**:

| Code | Lab | Where |
|---|---|---|
| VM | Configure or use an OS or service | ForgeRange Practice lab or range VMs |
| Attack | Red team: find and exploit | ForgeRange Practice lab (Kali + targets) |
| Defend | Harden, block, detect | ForgeRange Practice lab or range VMs |
| Investigate | Something is broken or something happened: find out what | ForgeRange Practice lab or range VMs |
| Device | Configure real network gear: router, switch, firewall, AP | Student seat pod (LAB-TEMPLATE.md) |
| Bench | Hands on hardware, tools, cable; instructor signs off | Shop floor (LAB-TEMPLATE.md) |

## 100 Personal and Environmental Safety

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 101 | Causes of accidents in a computer facility | Learn | Cards | |
| 102 | Wear PPE | Lab | Cards (which PPE for which job) | Bench |
| 103 | Safety hazard symbols | Learn | Quiz (pictures) | |
| 104 | Safety Data Sheets | Learn | Cards, Quiz (read an SDS) | |
| 105 | Fire extinguisher types | Learn | Cards | |
| 106 | Lift and carry heavy objects | Lab | | Bench |
| 107 | Safety and the environment | Learn | Cards | |
| 108 | Power supply hazards | Learn | Cards | |
| 109 | Disposal: batteries, displays, electronics | Learn | Cards | |
| 110 | Disposal: solvents, pressurized cans | Learn | Cards | |
| 111 | Prevent ESD | Both | Cards | Bench (strap, mat) |
| 113 | Configure power management | Lab | | VM (Windows and Linux) |
| 114 | Keep a safe work area | Lab | | Bench |
| 115 | Use ladders safely | Lab | | Bench |

## 200 Computer Hardware

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 201 | Storage, backup media, RAID | Both | Cards (RAID levels and usable space, worked) | VM (software RAID, lose a disk) |
| 202 | Computer case types | Learn | Cards, Quiz (pictures) | |
| 203 | Motherboard parts, types, features | Learn | Quiz (label the board) | |
| 204 | Power supply types | Learn | Cards | |
| 205 | CPUs and their features | Learn | Cards | |
| 206 | Cooling | Learn | Cards | |
| 207 | Memory types | Learn | Cards | |
| 208 | Display devices | Learn | Cards | |
| 209 | Adapter cards | Learn | Cards | |
| 210 | Install and configure peripherals | Lab | | Bench |
| 211 | Configure portable devices | Lab | | Bench |
| 212 | Install and configure printers | Lab | | Bench, VM (add a network printer) |
| 213 | Install, configure, maintain PC parts | Lab | | Bench |
| 214 | Replace desktop and laptop parts | Lab | | Bench |

## 300 Troubleshooting, Repair and Maintenance

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 301 | Standard troubleshooting method | Learn | Cards (the steps, in order) | Used in every Investigate lab |
| 302 | Hardware and OS symptoms and causes | Both | Cards (symptom to cause) | Investigate (a broken VM) |
| 304 | Laptop issues | Learn | Cards (symptom to fix) | |
| 305 | Preventive maintenance | Both | Cards | Bench |
| 307 | Printer issues | Both | Cards (symptom to fix) | Bench |

## 400 Operating Systems and Software

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 401 | Operating systems by feature | Learn | Cards | |
| 402 | Use user interfaces (GUI and CLI) | Both | Cards (commands) | VM |
| 403 | Install a workstation OS | Lab | | VM (from an ISO; needs a blank VM, not a template clone) |
| 404 | Boot sequence and startup tools | Both | Cards (POST, UEFI, boot loader order) | VM (safe mode, recovery) |
| 406 | Directory structures | Learn | Cards | |
| 407 | System utilities, read the results | Lab | | VM (Task Manager, Event Viewer, top, df) |
| 408 | Troubleshoot OS and software | Lab | | Investigate |
| 409 | Local users, groups, security policy | Lab | | VM |
| 410 | Install a network OS | Lab | | VM (a server with DNS and DHCP) |

## 500 Network Technologies

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 501 | TCP/IP protocols (FTP, DHCP, DNS...) | Learn | Cards, PCAP | |
| 502 | Common TCP and UDP ports | Learn | Cards | |
| 503 | Address formats: IPv4, IPv6, MAC | Learn | Cards, Pkt | |
| 504 | Subnetting, NAT/PAT, public and private, DHCP, cast types | Both | Cards (subnet math), Map-R | Device or VM (NAT, DHCP server) |
| 505 | Routing protocol types | Learn | Cards | |
| 506 | Routing: static and dynamic, next hop, route tables | Both | Map-R (follow the route), Cards | Device or VM (static routes) |
| 507 | Wireless standards | Learn | Cards | |
| 508 | Unified communications, VoIP | Learn | Cards | |
| 509 | Cloud computing | Learn | Cards | |
| 510 | Implement virtualization | Lab | Cards | VM (make a VM, network it, snapshot it) |

## 600 Network Media and Topologies

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 601 | Cable types and properties | Learn | Cards | |
| 602 | Connector types | Learn | Quiz (pictures) | |
| 603 | Physical topologies | Learn | Map-R | |
| 604 | Make 568A/568B patch, crossover, rollover cables | Both | Cards (pin colors in order) | Bench |
| 605 | WAN technologies | Learn | Cards | |
| 606 | LAN and Ethernet: CSMA/CD, collisions, broadcast | Learn | Cards, PCAP | |
| 607 | Logical topologies, peer to peer, client/server | Learn | Map-R | |
| 608 | Wiring distribution: cross connects, termination | Lab | | Bench (punch down, patch panel, test) |

## 700 Network Devices

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 701 | Install and configure connectivity devices | Both | Map-B (which device goes where) | Device |
| 702 | Specialized devices: IDS/IPS, proxy, load balancer... | Learn | Cards, Map-B | |
| 703 | Switch features: PoE, STP, VLAN, trunk, mirror | Both | Cards | Device (VLAN, trunk, port mirror) |
| 704 | Install a wireless network | Lab | | Device (AP placement, client setup) |
| 705 | Wireless encryption, channels, SSID | Lab | | Device |

## 800 Network Management

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 801 | OSI and TCP/IP layers | Learn | Cards, Pkt (pick the layers), PCAP | |
| 802 | Make network diagrams, baselines, policies | Both | Map-B | VM (baseline a network and write it up) |
| 803 | Judge a network from its documents | Learn | Map-R | |
| 804 | Network monitoring: sniffers, logs, throughput | Both | PCAP | Investigate (Wireshark, syslog, iperf) |
| 806 | Remote management | Lab | | VM (SSH, RDP, SNMP) |

## 900 Network Tools and Troubleshooting

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 901 | ping, traceroute, ipconfig, ifconfig | Both | Cards, PCAP | VM |
| 902 | Scanners, sniffers, IDS/IPS | Both | PCAP (a port scan) | Attack, Defend |
| 903 | Hardware tools for cables | Both | Cards (tool to job) | Bench (crimper, tester, toner) |
| 904 | Network troubleshooting method | Learn | Cards | Used in every Investigate lab |
| 906 | Wired and wireless connectivity problems | Lab | | Investigate (VM), Bench (physical) |
| 907 | WAN problems: DNS, router config, gateway | Lab | | Investigate |

## 1000 Security Fundamentals

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 1001 | Firewalls, DMZ, IDS/IPS, VPN concentrator | Both | Map-B (a DMZ) | Device or VM (firewall, IDS) |
| 1002 | Firewall features: stateful, layers, zones, filtering | Both | Cards | Device or VM (rules and zones) |
| 1003 | ACLs, MAC/IP filtering, VPNs | Both | Cards (VPN types) | Device or VM (ACL, VPN) |
| 1004 | Authentication: PKI, Kerberos, RADIUS, 802.1X, EAP | Learn | Cards | |
| 1005 | Device security: physical and network access | Both | Cards | Attack, Defend |
| 1006 | Common threats and how to stop them | Both | Cards | Attack, Defend |
| 1007 | BIOS password, password policy, screen lock, 2FA | Lab | | VM, Bench (BIOS password) |
| 1008 | Forensics: incident response, chain of custody | Both | Cards | Investigate (collect and hash evidence) |
| 1009 | Disaster recovery: sites, UPS, imaging, redundancy | Learn | Cards | |

## 1100 Communication and Professionalism

| Task | What | Split | Learn | Lab |
|---|---|---|---|---|
| 1101 | Soft skills: etiquette, listening | Class | Quiz (scenarios) | Role-play |
| 1102 | Solve customer problems | Class | | Role-play help-desk tickets; can wrap any Investigate lab |
| 1103 | Acceptable use policies | Learn | Cards | |
| 1104 | Keep things confidential | Learn | Cards, Quiz (scenarios) | |
| 1105 | Keep an asset inventory | Lab | | VM (scan the network, build the inventory) |
| 1106 | New and emerging technology | Class | | Research project |

## Totals

| Split | Tasks |
|---|---|
| Learn | 41 |
| Both | 23 |
| Lab | 24 |
| Class | 3 |
| **All** | **91** |

**What this says:**

- **Learn needs a Quiz type.** Seven tasks lean on pictures or scenarios that flash cards can't do well
  (hazard symbols, connectors, motherboard parts, SDS, soft skills).
- **Bench labs are a big group** (17 tasks have a Bench part). They need gear and an instructor sign-off,
  not ForgeRange. They may want a simple checklist format, not the full lab template.
- **Device labs** (seat pods: router, switch, firewall, AP) cover most of 700 and 1000. These are the
  LAB-TEMPLATE.md labs.
- **Investigate is the biggest ForgeRange gap.** The labs here today are Attack labs. 302, 408, 804, 906,
  907 and 1008 all want "something is broken, find it" labs.

## Questions for the next pass

- 403 (install an OS) needs a blank VM and an ISO. ForgeRange clones templates. Range VMs, or a new ForgeRange feature?
- Should Bench and Class tasks live in this repo at all, or in a third place?
- `learn/frameworks/cte-110901-tasks.csv` task 1007 reads "including such as". The task list strikes out
  "including", so it should read "such as".
