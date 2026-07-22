# CSE153 Network Security — Selected Labs

Selected coursework from UCSC CSE153 (Network Security), completed as a
3-person team. This repository contains my own work and shared team
artifacts only; course-provided material (assignment instructions,
provided notebooks, packet captures) is excluded.

My confirmed solo contributions: the lab2 CTF final stage
(`Project2-P3.ipynb`) and the lab3 Zeek privacy monitor, log analysis,
and environment setup automation. The lab1 tools and lab4 notebooks were
collaborative team efforts.

All servers, hostnames, credentials, and course-specific secrets have
been replaced with documentation-range placeholders (see "Sanitization"
below).

## Lab 1 — Offensive Tools (`lab1-offensive-tools/`)

Three Scapy-based network tools, written as a team:

- `arp_spoof.py` — ARP-poisoning man-in-the-middle. Sends gratuitous
  ARP replies to both victim and gateway to redirect traffic through the
  attacker machine, then restores the original ARP tables on exit so the
  network is left in a clean state.
- `ip_spoof.py` — IP-spoofing proxy. Forwards traffic while rewriting
  the source address to an arbitrary spoofed IP.
- `opt_ack.py` — OPT-ACK flooding tool. Exploits optimistic TCP ACK
  behavior to inflate throughput / congestion-window growth against a
  target.

## Lab 2 — Defense: Log Analysis + CTF (`lab2-defense-ctf/`)

- `Log-Analysis-Prometheus-Setup.md` — setup and configuration notes for
  a Prometheus-based DoS alerting pipeline over web-server logs.
- `Project2-P3.ipynb` — final stage of a multi-stage CTF (my solo
  contribution). The chain: a DNS TXT record yields a clue, a SYN scan
  against the target reveals an open "gatekeeper" port, and the flag is
  retrieved by building a raw-socket TCP handshake in Scapy (bypassing
  the kernel stack, with iptables RST suppression) and sending an HTTP
  request with a custom method hinted by the server's responses.

## Lab 3 — Privacy: Zeek Monitoring (`lab3-privacy-zeek/`)

My solo contribution.

- `privacy_monitor.zeek` — a Zeek script built on the Notice framework
  implementing 7 detection types (e.g., plaintext-credential protocols,
  port scans, connection floods, suspicious DNS).
- `ZeekAnswers.md` — forensic analysis of the Zeek logs (`conn`, `dns`,
  `http`, `ssl`, `weird`, `notice`) generated from captured traffic,
  including detection of a port scan and a connection flood from the
  logs alone.
- `setup.sh` — automated lab-environment setup: installs and configures
  Apache, Samba, and vsftpd, generates HTTP/FTP/SMB/DNS traffic under
  `tcpdump`, and runs Zeek over the resulting capture.

## Lab 4 — Censorship Circumvention (`lab4-censorship-circumvention/`)

Team effort.

- `P4P1.ipynb` — a censorship detector/simulator: sniffs DNS queries and
  inspects TLS ClientHello messages with a byte-level SNI parser to
  match connections against blocked-domain policies (with explicit
  exceptions, e.g. Google Public DNS, to avoid collateral damage).
- `P4P2.ipynb` — onion-routing client. Builds a 3-hop circuit and wraps
  the payload in layered Fernet encryption (one layer per hop).
- `P4P3.ipynb` — the three relay nodes (entry, middle, exit). Each node
  peels one encryption layer and forwards to the next hop; the exit node
  performs the final request.

## Sanitization

For publication, the following were replaced in these copies:

- Course server IP → `203.0.113.10` (TEST-NET-3, RFC 5737 documentation
  range); course hostname → `cse153-lab.example.com`.
- The CTF flag value → `flag{redacted}`.
- Hardcoded Fernet keys in lab4 → placeholders; generate your own with
  `Fernet.generate_key()` and share one set across the client and node
  notebooks.
- Lab-only FTP password in `setup.sh` → `CHANGEME-lab-only`.

## Environment

`.devcontainer/devcontainer.json` defines the container used for these
labs (Linux with Scapy/Zeek tooling). Several tools require root /
`NET_RAW` privileges for raw sockets and packet capture.

## Disclaimer

Every tool here was built for, and run only against, an authorized
university lab environment (course infrastructure, localhost circuits,
and self-generated captures). They are published for educational
portfolios; do not use them against systems you do not own or have
explicit permission to test.
