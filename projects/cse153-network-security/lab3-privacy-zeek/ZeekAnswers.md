# Zeek Lab Answers — Part 1: The Analyst's Eye

> Environment: Zeek 8.0.1 on Debian Bullseye (GitHub Codespace)
> Capture: tcpdump on loopback + external interfaces, processed with `zeek -C -r` (checksum offloading ignored)
> Custom script: `zeek-scripts/privacy_monitor.zeek`

---

## HTTP Questions

### Q1: How does Zeek differentiate between HTTP requests originating from your local machine and those initiated by other systems on the network?

Zeek differentiates local vs. external HTTP requests using the connection metadata in `conn.log` and `http.log`:

1. **IP Address Fields:** Each entry records `id.orig_h` (source IP) and `id.resp_h` (destination IP). Local requests show private/loopback addresses (`127.0.0.1`, `::1`, `10.x.x.x`), while external systems have public IPs.

2. **`local_orig` and `local_resp` fields:** In `conn.log`, Zeek sets booleans based on the `Site::local_nets` configuration. Defining your network (e.g., `redef Site::local_nets += { 10.0.0.0/8 };`) lets Zeek auto-tag whether each endpoint is local.

3. **The `host` header:** In `http.log`, requests to `localhost` vs. external domains (e.g., `example.com`) are immediately distinguishable.

**Log excerpt from http.log:**
```
# Local requests (to our Apache server on localhost):
1771617519.426249   localhost       /               GET
1771617519.426653   localhost       /lab3test.html  GET

# External request (to example.com at public IP 104.18.27.120):
1771617519.463580   example.com     /               GET

# Azure infrastructure traffic (Codespace background):
1771617521.223629   168.63.129.16   /machine/?comp=goalstate   GET
```

The first two requests originate from `127.0.0.1` → `127.0.0.1` (local), while the `example.com` request goes from `10.0.10.101` (our Codespace private IP) → `104.18.27.120` (public). The Azure requests are Codespace infrastructure — Zeek captures everything on the interface.

---

### Q2: How can you use Zeek to identify and analyze HTTP requests to specific domains or websites?

Zeek's `http.log` captures the HTTP `Host` header in the `host` field. To analyze requests to a specific domain:

**Method 1 — Filter with zeek-cut:**
```bash
cat http.log | zeek-cut ts host uri method | grep "example.com"
```
Output:
```
1771617519.463580   example.com     /       GET
```

**Method 2 — Custom Zeek script:**
```zeek
event http_request(c: connection, method: string, original_URI: string,
                   unescaped_URI: string, version: string) {
    if ( c$http$host == "example.com" )
        print fmt("Request to example.com: %s %s", method, original_URI);
}
```

**Key fields for analysis in http.log:**
| Field | Description | Example from our capture |
|-------|-------------|------------------------|
| `host` | Target domain | `localhost`, `example.com` |
| `uri` | Resource path | `/`, `/lab3test.html` |
| `method` | HTTP method | `GET`, `PUT`, `POST` |
| `user_agent` | Client identifier | `curl/7.74.0` |
| `status_code` | Response code | `200`, `304` |

Our capture also revealed background Azure Codespace traffic (`168.63.129.16` — goalstate checks, vmSettings, health service), demonstrating how Zeek captures all HTTP traffic on the interface, not just what you intentionally generate.

---

## Samba/FTP Questions

### Q1: What are the key fields in the Zeek `ftp` log that provide information about file transfers?

The key fields in Zeek's `ftp.log` are:

| Field | Description | Privacy/Security Relevance |
|-------|-------------|---------------------------|
| `user` | Username for authentication | Reveals who is accessing the server; **sent in cleartext** |
| `password` | Password (if captured) | FTP sends passwords in cleartext — major privacy risk |
| `command` | FTP command (RETR, STOR, LIST, etc.) | Shows what operation was performed |
| `arg` | Command argument (filename) | Reveals what files were accessed |
| `file_size` | Size of transferred file | Can indicate exfiltration of large datasets |
| `reply_code` | FTP response code | 200=OK, 530=login failed, 226=transfer complete |
| `reply_msg` | Human-readable response | Additional context |
| `data_channel.resp_h` | Data channel IP | Where data is actually being sent |
| `data_channel.resp_p` | Data channel port | Passive mode port assignment |

**Evidence from conn.log (FTP connections on port 21):**
```
1771617519.675000   ::1   ::1   21   tcp   ftp
1771617522.751095   ::1   ::1   21   tcp   ftp
1771617525.535378   ::1   ::1   21   tcp   ftp
... (10 FTP connections total — matching our 10 brute force attempts)
```

Note: Our capture used IPv6 loopback (`::1`) for FTP, so Zeek classified the connections as `ftp` in `conn.log` service field but did not generate a separate `ftp.log` in the clean capture. The original full capture did produce an `ftp.log` with detailed command-level logging.

---

### Q2: How can you use Zeek to track user activity on the Samba/FTP server?

**FTP tracking from ftp.log:**
```bash
# All activity by a specific user:
cat ftp.log | zeek-cut ts user command arg reply_code | grep "ftpuser"

# All file downloads:
cat ftp.log | zeek-cut ts user command arg file_size | grep "RETR"

# All file uploads:
cat ftp.log | zeek-cut ts user command arg file_size | grep "STOR"
```

**FTP tracking from conn.log (when ftp.log is unavailable):**
Even without a detailed `ftp.log`, `conn.log` records every FTP connection with timestamps, source/destination IPs, and the `ftp` service tag:
```
1771617519.675000   ::1   ::1   21   tcp   ftp    (connection 1)
1771617522.751095   ::1   ::1   21   tcp   ftp    (connection 2 — 3 seconds later)
...
1771617546.978661   ::1   ::1   21   tcp   ftp    (connection 10)
```
The timing pattern (10 connections over ~27 seconds) clearly shows automated/scripted access — a brute force pattern.

**Samba tracking:**
Zeek generates `smb_files.log` and `smb_mapping.log` for SMB traffic, recording file access operations (`action`: READ/WRITE/DELETE), filenames, paths, and sizes. These can be filtered the same way with `zeek-cut`.

---

### Q3: How can you use Zeek to identify potential data exfiltration through Samba/FTP?

Data exfiltration indicators detectable with Zeek:

1. **Unusually large outbound transfers:** Filter `ftp.log` for RETR commands with large `file_size` values:
   ```bash
   cat ftp.log | zeek-cut ts id.orig_h user command arg file_size | grep "RETR" | awk '$6 > 1000000'
   ```

2. **Transfers to external/unexpected IPs:** If `id.orig_h` is an external IP downloading files from the FTP server, this is suspicious.

3. **Bulk file access in short timeframes:** Our conn.log shows 10 FTP connections from `::1` in 27 seconds — the rapid cadence is characteristic of automated tools:
   ```
   1771617519.675000   ::1   ::1   21   tcp   ftp
   1771617522.751095   ::1   ::1   21   tcp   ftp
   ... (8 more in quick succession)
   ```

4. **Access to sensitive filenames:** Grep for keywords in `ftp.log`:
   ```bash
   cat ftp.log | zeek-cut ts user command arg | grep -iE "(secret|password|confidential|employee|backup)"
   ```

5. **Automated detection with custom scripts:** Our `privacy_monitor.zeek` triggers `Large_FTP_Transfer` notices when any transfer exceeds 1MB, and `Failed_FTP_Login` when brute force is detected (a precursor to exfiltration):
   ```
   1771617534.969091   PrivacyMonitor::Failed_FTP_Login   Multiple failed FTP logins (5) from ::1
   ```

---

## General Questions

### Q1: How can you use Zeek to identify and analyze DNS queries, including those to known malicious domains?

Zeek's `dns.log` captures every query with fields: `query`, `qtype_name`, `rcode_name`, `answers`.

**Manual analysis from our capture:**
```
# Our intentional DNS queries:
1771617519.445985   example.com              A      104.18.27.120,104.18.26.120
1771617519.604685   google.com               A      142.251.41.14
1771617519.605808   yahoo.com                A      74.6.231.21,98.137.11.164,...
1771617519.606353   github.com               A      140.82.113.3
1771617519.607628   malware-domain.com       A      52.219.179.56,52.219.232.208,...
1771617519.626143   tracking.badserver.net   A      172.245.84.38

# Background Codespace DNS (reveals infrastructure):
1771617550.083318   vsoprodrelusw3bkiusw3.blob.core.windows.net   A   57.150.168.97
1771617556.543016   westus3.online.visualstudio.com                A   20.150.253.153
```

**Using Zeek's Intel Framework for known-bad domains:**
```zeek
@load frameworks/intel
redef Intel::read_files += { "/path/to/malicious_domains.intel" };
```
The Intel framework automatically matches DNS queries against threat intelligence feeds and generates notices in `intel.log`.

**Our custom privacy_monitor.zeek approach:**
The script maintains a set of known tracking domains and fires `Tracking_Domain_Query` notices on matches:
```
1771617519.626143   PrivacyMonitor::Tracking_Domain_Query   DNS query to known tracking domain: tracking.badserver.net
1771617519.626291   PrivacyMonitor::Tracking_Domain_Query   DNS query to known tracking domain: tracking.badserver.net
```
It also monitors DNS query volume per host — excessive queries may indicate DNS tunneling.

**Useful commands:**
```bash
# All unique queried domains:
cat dns.log | zeek-cut query | sort -u

# Count queries per domain:
cat dns.log | zeek-cut query | sort | uniq -c | sort -rn

# Find NXDOMAIN responses (could indicate DGA):
cat dns.log | zeek-cut query rcode_name | grep "NXDOMAIN"
```

---

### Q2: What are some common security-related events that Zeek can help identify, beyond HTTP and file transfer?

Zeek detects a wide range of security events:

1. **SSL/TLS Certificate Anomalies** (`ssl.log`):
   Our capture shows TLSv1.3 connections to Azure services:
   ```
   1771617550.087632   vsoprodrelusw3bkiusw3.blob.core.windows.net   TLSv13
   1771617556.547198   westus3.online.visualstudio.com                TLSv13
   ```
   Zeek can detect self-signed certificates, expired certs, weak cipher suites, or outdated TLS versions.

2. **SSH Brute Force** (`ssh.log`): Multiple failed SSH authentication attempts trigger alerts via `detect-bruteforcing.zeek`.

3. **Connection Anomalies** (`weird.log`):
   Our capture detected:
   ```
   1771617550.063938   connection_originator_SYN_ack   -
   ```
   This indicates an unexpected SYN+ACK from a connection originator — a protocol anomaly from our nmap scan.

4. **Network Scanning** (with `@load misc/scan`): Detects port scans and host scans, generating `Scan::Port_Scan` notices.

5. **Tunneling Detection** (`tunnel.log`): DNS tunneling, ICMP tunneling, or unusual encapsulation.

6. **SMTP/Email Monitoring** (`smtp.log`): Outbound email to suspicious addresses, large attachments.

7. **DHCP Anomalies** (`dhcp.log`): Rogue DHCP servers, address exhaustion attacks.

---

### Q3: How can you use Zeek to detect Denial of Service attacks?

Zeek detects DoS through connection patterns in `conn.log`.

**SYN Flood evidence from our hping3 simulation:**
Our `conn.log` shows many rapid connections from `127.0.0.1` to port 80:
```
1771617552.021066   127.0.0.1   127.0.0.1   80   tcp   -
1771617552.121127   127.0.0.1   127.0.0.1   80   tcp   -
1771617552.221208   127.0.0.1   127.0.0.1   80   tcp   -
1771617552.321290   127.0.0.1   127.0.0.1   80   tcp   -
1771617552.421358   127.0.0.1   127.0.0.1   80   tcp   -
... (many more at ~100ms intervals)
```

Key indicators:
- **High connection rate:** Connections every ~100ms from a single source
- **No service identification:** Zeek shows `service: -` (no completed handshake = SYN flood)
- **Same destination port:** All targeting port 80

**Detection approaches:**
1. Count connections per source: `cat conn.log | zeek-cut id.orig_h | sort | uniq -c | sort -rn`
2. Filter for incomplete connections: `cat conn.log | zeek-cut id.orig_h conn_state | grep "S0"`
3. Custom Zeek script tracking connection rate per source IP with threshold alerting

---

### Q4: How can you use Zeek to detect Port Scanning?

Zeek has built-in scan detection via `@load misc/scan` which generates `Scan::Port_Scan` notices.

**Port scan evidence from our nmap scan:**
Our `conn.log` clearly shows sequential port probing from `127.0.0.1`:
```
127.0.0.1   1    tcp
127.0.0.1   2    tcp
127.0.0.1   3    tcp
127.0.0.1   4    tcp
127.0.0.1   5    tcp
127.0.0.1   6    tcp
...
127.0.0.1   20   tcp
127.0.0.1   21   tcp
```
This is a textbook sequential port scan — one source IP connecting to incrementally numbered ports on the same destination.

**Detection methods:**
1. **Built-in:** `@load misc/scan` tracks unique destination ports per source IP and alerts above threshold
2. **Manual:** Count unique ports per source:
   ```bash
   cat conn.log | zeek-cut id.orig_h id.resp_p | sort -u | cut -f1 | sort | uniq -c | sort -rn
   ```
3. **Indicators:** Many short-lived connections, sequential ports, mostly `REJ` or `S0` conn_state (closed ports return RST)

---

### Q5: How can you use Zeek to analyze system logs and identify unusual events?

**Failed Login Attempts:**

Our capture demonstrates FTP brute force detection. The `conn.log` shows 10 FTP connections to port 21 in rapid succession:
```
1771617519.675000   ::1   ::1   21   tcp   ftp
1771617522.751095   ::1   ::1   21   tcp   ftp
1771617525.535378   ::1   ::1   21   tcp   ftp
... (7 more connections through 1771617546.978661)
```

Our `privacy_monitor.zeek` custom script tracked these failed logins and triggered an alert after 5 failures:
```
1771617534.969091   PrivacyMonitor::Failed_FTP_Login   Multiple failed FTP logins (5) from ::1
```

For SSH, Zeek's `ssh.log` records `auth_success` (T/F), and the built-in `detect-bruteforcing.zeek` script auto-alerts on repeated failures.

**Resource Exhaustion Indicators:**
- `conn.log`: Sudden spike in connections or many `S0` state connections (server not responding)
- `weird.log`: Protocol anomalies increase under stress. Our capture showed:
  ```
  1771617550.063938   connection_originator_SYN_ack   -
  ```
  This anomaly resulted from nmap's SYN scan technique, which sends unusual packet sequences.
- `reporter.log`: Zeek's internal log shows if Zeek is dropping packets due to high traffic volume — an indirect indicator of network resource exhaustion.
