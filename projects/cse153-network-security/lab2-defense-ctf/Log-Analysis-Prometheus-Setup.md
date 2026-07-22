# Log Analysis with Prometheus — Setup & Guide

> **Task (Mandatory):** Configure logging and analysis tools to detect patterns indicative of DoS attacks (e.g., high volumes of UDP or TCP packets on specific ports). This is very common with DNS because there is no handshake. To test, send traffic from the DNS scanner or ACK flooding (Project 1) to the victim machine at a really high rate.

---

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Step 1 — Install Prometheus](#step-1--install-prometheus)
4. [Step 2 — Install Node Exporter](#step-2--install-node-exporter)
5. [Step 3 — Configure Prometheus](#step-3--configure-prometheus)
6. [Step 4 — Start the Services](#step-4--start-the-services)
7. [Step 5 — Verify the Setup](#step-5--verify-the-setup)
8. [Step 6 — PromQL Queries for DoS Detection](#step-6--promql-queries-for-dos-detection)
9. [Step 7 — Configure Alerting Rules](#step-7--configure-alerting-rules)
10. [Step 8 — Generate Test Traffic](#step-8--generate-test-traffic)
11. [Step 9 — Observe & Validate Detection](#step-9--observe--validate-detection)
12. [Lab Tasks (Required Responses)](#lab-tasks-required-responses)
13. [Discussion Prompts](#discussion-prompts)
14. [Troubleshooting](#troubleshooting)

---

## Overview

Prometheus is an open-source time-series monitoring and alerting toolkit. It uses a **pull-based model** — it scrapes metrics from HTTP endpoints exposed by *exporters* at regular intervals. Combined with **Node Exporter** (which surfaces system-level metrics including network statistics), Prometheus becomes a powerful tool for detecting Denial-of-Service (DoS) attack patterns in real time.

### Why DNS is especially vulnerable

DNS operates over **UDP**, which is a connectionless protocol — there is **no handshake**. This means:

- An attacker can spoof source IPs trivially.
- A flood of DNS requests can overwhelm a server with no built-in connection-state protection.
- Amplification attacks are possible (small query, large response).

This makes log analysis and monitoring critical for DNS environments.

---

## Prerequisites

| Requirement | Details |
|---|---|
| **OS** | Ubuntu 22.04 (or compatible Linux distribution) |
| **Network** | At least one machine to act as the **victim/monitored host** |
| **Attack tools** | DNS scanner or ACK flooding script from Project 1 |
| **Privileges** | `sudo` access on the monitored machine |
| **Ports** | `9090` (Prometheus UI), `9100` (Node Exporter) must be accessible |

---

## Step 1 — Install Prometheus

### Option A: Binary Download (Recommended for the lab)

```bash
# Download the latest Prometheus release
wget https://github.com/prometheus/prometheus/releases/download/v2.52.0/prometheus-2.52.0.linux-amd64.tar.gz

# Extract
tar xvf prometheus-*.linux-amd64.tar.gz
cd prometheus-*

# Copy binaries to a system-wide location
sudo cp prometheus promtool /usr/local/bin/

# Create a dedicated user (optional but good practice)
sudo useradd -rs /bin/false prometheus

# Create config and data directories
sudo mkdir -p /etc/prometheus /var/lib/prometheus
sudo cp prometheus.yml /etc/prometheus/
sudo chown -R prometheus:prometheus /etc/prometheus /var/lib/prometheus
```

### Option B: Docker

```bash
docker run -d \
  --name prometheus \
  -p 9090:9090 \
  -v /path/to/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus
```

> **Note:** Check the [official releases page](https://github.com/prometheus/prometheus/releases) for the latest version number.

---

## Step 2 — Install Node Exporter

Node Exporter exposes system-level metrics (CPU, memory, disk, **network**) that Prometheus scrapes.

### Download and Install

```bash
# Download Node Exporter
wget https://github.com/prometheus/node_exporter/releases/download/v1.8.1/node_exporter-1.8.1.linux-amd64.tar.gz

# Extract and install
tar xvf node_exporter-*.linux-amd64.tar.gz
cd node_exporter-*
sudo cp node_exporter /usr/local/bin/
```

> Check the [Node Exporter releases](https://github.com/prometheus/node_exporter/releases/) for the latest version.

### Set Up as a Systemd Service (Optional)

```bash
# Create a dedicated user
sudo useradd -rs /bin/false node_exporter
sudo chown node_exporter:node_exporter /usr/local/bin/node_exporter

# Create the service file
sudo nano /etc/systemd/system/node_exporter.service
```

Paste the following:

```ini
[Unit]
Description=Node Exporter
After=network.target

[Service]
User=node_exporter
ExecStart=/usr/local/bin/node_exporter

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable node_exporter
sudo systemctl start node_exporter
```

### Quick Run (Without Systemd)

If you just want to run it directly for testing:

```bash
./node_exporter &
```

Node Exporter will now serve metrics at `http://<your_ip>:9100/metrics`.

---

## Step 3 — Configure Prometheus

Edit the Prometheus configuration file. If you installed from binary, the file is at `/etc/prometheus/prometheus.yml`. If running from the extracted directory, edit `prometheus.yml` in place.

```bash
sudo nano /etc/prometheus/prometheus.yml
```

Replace or update the contents with:

```yaml
global:
  scrape_interval: 5s          # Scrape every 5 seconds (aggressive for DoS detection)
  evaluation_interval: 5s      # Evaluate rules every 5 seconds

rule_files:
  - "rules.yml"                # Alerting rules (created in Step 7)

scrape_configs:
  # Prometheus monitors itself
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]

  # Node Exporter on the victim/monitored machine
  - job_name: "node"
    static_configs:
      - targets: ["<VICTIM_IP>:9100"]
        # Replace <VICTIM_IP> with the IP of the machine running Node Exporter
        # Use "localhost:9100" if Prometheus and Node Exporter are on the same machine
```

> **Important:** The `scrape_interval` of `5s` is intentionally aggressive so you can observe attack traffic quickly. In production, `15s` or `30s` is more common.

---

## Step 4 — Start the Services

### Start Node Exporter (if not already running)

```bash
sudo systemctl start node_exporter
# Or run directly:
# ./node_exporter &
```

### Start Prometheus

```bash
# From the Prometheus directory or using the installed binary:
prometheus --config.file=/etc/prometheus/prometheus.yml --storage.tsdb.path=/var/lib/prometheus
```

Or as a background process:

```bash
nohup prometheus --config.file=/etc/prometheus/prometheus.yml \
  --storage.tsdb.path=/var/lib/prometheus &
```

---

## Step 5 — Verify the Setup

### 5.1 Check Node Exporter

Open a browser or use `curl`:

```bash
curl http://localhost:9100/metrics | head -50
```

You should see a wall of metric lines. Look for lines starting with `node_network_` — these are the network metrics we care about.

### 5.2 Check Prometheus Targets

1. Open `http://<PROMETHEUS_IP>:9090` in your browser.
2. Navigate to **Status > Targets**.
3. Confirm both the `prometheus` and `node` jobs show **State: UP**.

### 5.3 Quick Test Query

In the Prometheus web UI, go to the **Graph** tab and run:

```promql
up
```

You should see entries for both targets with a value of `1`.

---

## Step 6 — PromQL Queries for DoS Detection

These are the key queries for detecting DoS patterns. Enter them in the Prometheus **Graph** tab to explore.

### Network Traffic Volume

| Query | What It Detects |
|---|---|
| `rate(node_network_receive_bytes_total[1m])` | Incoming traffic rate (bytes/sec) |
| `rate(node_network_transmit_bytes_total[1m])` | Outgoing traffic rate (bytes/sec) |
| `rate(node_network_receive_packets_total[1m])` | Incoming packet rate (packets/sec) |
| `rate(node_network_transmit_packets_total[1m])` | Outgoing packet rate (packets/sec) |

### TCP-Specific Metrics

| Query | What It Detects |
|---|---|
| `node_netstat_Tcp_CurrEstab` | Current established TCP connections |
| `rate(node_netstat_Tcp_InSegs[1m])` | Rate of incoming TCP segments |
| `rate(node_netstat_Tcp_OutSegs[1m])` | Rate of outgoing TCP segments |
| `rate(node_netstat_Tcp_ActiveOpens[1m])` | Rate of active TCP connection opens |
| `rate(node_netstat_Tcp_PassiveOpens[1m])` | Rate of passive TCP connection opens |

### UDP-Specific Metrics (Critical for DNS DoS)

| Query | What It Detects |
|---|---|
| `rate(node_netstat_Udp_InDatagrams[1m])` | Rate of incoming UDP datagrams |
| `rate(node_netstat_Udp_OutDatagrams[1m])` | Rate of outgoing UDP datagrams |
| `rate(node_netstat_Udp_InErrors[1m])` | Rate of UDP receive errors (buffer overflows) |
| `rate(node_netstat_Udp_NoPorts[1m])` | Rate of UDP packets to ports with no listener |

### DoS Detection Threshold Queries

These queries return results **only when a threshold is exceeded**, making them ideal for alerts:

```promql
# High incoming traffic (> 1 MB/s)
rate(node_network_receive_bytes_total{device="eth0"}[1m]) > 1000000

# High incoming packet rate (> 10,000 packets/sec) — likely a flood
rate(node_network_receive_packets_total{device="eth0"}[1m]) > 10000

# UDP flood on DNS port (port 53) — high UDP datagram rate
rate(node_netstat_Udp_InDatagrams[1m]) > 5000

# Spike in UDP errors (buffer overflow from flood)
rate(node_netstat_Udp_InErrors[1m]) > 100

# Abnormally high TCP connections (potential SYN flood / ACK flood)
node_netstat_Tcp_CurrEstab > 500

# High rate of incoming TCP segments (ACK flood indicator)
rate(node_netstat_Tcp_InSegs[1m]) > 50000
```

> **Tip:** Replace `eth0` with your actual network interface name. Run `ip a` to find it (e.g., `ens33`, `enp0s3`, `wlan0`).

---

## Step 7 — Configure Alerting Rules

Create a rules file so Prometheus automatically evaluates these conditions and raises alerts.

```bash
sudo nano /etc/prometheus/rules.yml
```

Paste the following:

```yaml
groups:
  - name: DoS_Detection
    rules:

      # --- Network-level flood detection ---

      - alert: HighIncomingTraffic
        expr: rate(node_network_receive_bytes_total{device="eth0"}[1m]) > 1000000
        for: 30s
        labels:
          severity: warning
        annotations:
          summary: "High incoming network traffic detected"
          description: "Incoming traffic on {{ $labels.instance }} exceeds 1 MB/s (current: {{ $value | humanize }}B/s)"

      - alert: PacketFloodDetected
        expr: rate(node_network_receive_packets_total{device="eth0"}[1m]) > 10000
        for: 30s
        labels:
          severity: critical
        annotations:
          summary: "Packet flood detected"
          description: "Incoming packet rate on {{ $labels.instance }} exceeds 10,000 pps (current: {{ $value | humanize }})"

      # --- UDP / DNS flood detection ---

      - alert: UDPFloodDetected
        expr: rate(node_netstat_Udp_InDatagrams[1m]) > 5000
        for: 30s
        labels:
          severity: critical
        annotations:
          summary: "UDP flood detected (possible DNS DoS)"
          description: "UDP datagram rate on {{ $labels.instance }} exceeds 5,000/s — DNS has no handshake, making it vulnerable to spoofed floods."

      - alert: UDPBufferOverflow
        expr: rate(node_netstat_Udp_InErrors[1m]) > 100
        for: 30s
        labels:
          severity: critical
        annotations:
          summary: "UDP receive errors spiking"
          description: "UDP errors on {{ $labels.instance }} indicate buffer overflow from flood traffic."

      # --- TCP flood detection (ACK flood, SYN flood) ---

      - alert: HighTCPConnections
        expr: node_netstat_Tcp_CurrEstab > 500
        for: 1m
        labels:
          severity: warning
        annotations:
          summary: "Abnormally high TCP connections"
          description: "{{ $labels.instance }} has {{ $value }} established TCP connections."

      - alert: TCPSegmentFlood
        expr: rate(node_netstat_Tcp_InSegs[1m]) > 50000
        for: 30s
        labels:
          severity: critical
        annotations:
          summary: "TCP segment flood detected (possible ACK flood)"
          description: "TCP incoming segment rate on {{ $labels.instance }} exceeds 50,000/s."
```

> **Note:** The `for` duration means the condition must be true for that long before an alert fires. `30s` is fast enough for lab testing.

### Reload Prometheus After Adding Rules

If Prometheus is running, either restart it or send a reload signal:

```bash
# Option 1: Restart
sudo systemctl restart prometheus
# Or kill and re-run the binary

# Option 2: Hot reload (if --web.enable-lifecycle flag was set)
curl -X POST http://localhost:9090/-/reload
```

---

## Step 8 — Generate Test Traffic

Use your tools from **Project 1** to flood the victim machine and trigger the alerts.

### Option A: DNS Scanner Flood

Run your DNS scanner from Project 1 against the victim at a high rate. For example, using Scapy:

```python
from scapy.all import *
import time

target_ip = "<VICTIM_IP>"  # Replace with victim IP
dns_port = 53

# Send a high volume of DNS queries
for i in range(100000):
    pkt = IP(dst=target_ip) / UDP(dport=dns_port) / DNS(rd=1, qd=DNSQR(qname="example.com"))
    send(pkt, verbose=0)

print("DNS flood complete.")
```

### Option B: ACK Flood (from Project 1)

Use the ACK flooding script from Lab 1. The key is to send at a **very high rate** so Prometheus picks up the spike:

```python
from scapy.all import *

target_ip = "<VICTIM_IP>"
target_port = 80  # Or any open port

# ACK flood
for i in range(100000):
    pkt = IP(dst=target_ip) / TCP(dport=target_port, flags="A")
    send(pkt, verbose=0)

print("ACK flood complete.")
```

### Option C: Using hping3 (Quick Alternative)

```bash
# UDP flood on port 53 (DNS)
sudo hping3 --udp -p 53 --flood <VICTIM_IP>

# TCP ACK flood on port 80
sudo hping3 -A -p 80 --flood <VICTIM_IP>
```

> **Important:** Only run these against machines you own or have explicit permission to test. Never target external infrastructure.

---

## Step 9 — Observe & Validate Detection

### 9.1 Watch Metrics in Real Time

1. Open the Prometheus UI at `http://<PROMETHEUS_IP>:9090/graph`.
2. Enter a query like:

   ```promql
   rate(node_network_receive_packets_total{device="eth0"}[1m])
   ```

3. Click **Graph** to see the time-series visualization.
4. Start your flood — you should see a dramatic spike in the graph.

### 9.2 Check Alerts

1. Navigate to `http://<PROMETHEUS_IP>:9090/alerts`.
2. After the flood runs for at least 30 seconds, you should see alerts transition from **Inactive** to **Pending** to **Firing**.

### 9.3 Compare Before and After

Take note of (or screenshot) the baseline metric values **before** the attack, then compare with values **during** the attack. This comparison is important for the lab deliverable and video.

---

## Lab Tasks (Required Responses)

Complete the following tasks and include answers in your deliverable:

### Task 1 — Experiment with PromQL Queries

Write and test queries for each of the following:

- **CPU usage > 90% over 5 seconds:**

  ```promql
  100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5s])) * 100) > 90
  ```

- **HTTP requests per second** (requires an HTTP exporter or application metrics):

  ```promql
  rate(http_requests_total[1m])
  ```

- **HTTP requests per 5 minutes:**

  ```promql
  increase(http_requests_total[5m])
  ```

- **HTTP 5xx errors in 5 minutes:**

  ```promql
  increase(http_requests_total{status=~"5.."}[5m])
  ```

- **Brute force detection (authentication failures in 5 minutes):**

  ```promql
  increase(authentication_failures_total[5m]) > 10
  ```

### Task 2 — Adjust Thresholds

Provide **5 different threshold configurations** and justify why each is useful. Example format:

| # | Rule | Threshold | Justification |
|---|---|---|---|
| 1 | `rate(node_network_receive_bytes_total[1m])` | `> 500000` (500 KB/s) | More sensitive — catches low-volume slow floods |
| 2 | ... | ... | ... |

### Task 3 — Alerting Configurations

Provide at least **2 different alerting configurations** (e.g., different receivers, different annotation templates, different `for` durations).

### Task 4 — Additional Metrics

Research and provide at least **3 additional metrics** with queries. Examples to explore:

- **Network latency** (requires blackbox exporter)
- **Disk I/O operations** — `rate(node_disk_reads_completed_total[1m])`
- **TCP active connections** — `node_netstat_Tcp_CurrEstab`
- **Memory pressure** — `node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes`

---

## Discussion Prompts

Address these in your video and/or writeup:

1. How effective is Prometheus for detecting DoS attacks in real time?
2. What are the advantages of using Prometheus (pull-based, PromQL flexibility, alert rules)?
3. What are the limitations (no deep packet inspection, relies on exporters, sampling interval)?
4. What other tools could complement Prometheus (Suricata for IDS, ELK for log correlation, Grafana for dashboards)?
5. Why is DNS particularly vulnerable to DoS compared to TCP-based services?

---

## Troubleshooting

| Issue | Solution |
|---|---|
| Prometheus target shows **DOWN** | Check that Node Exporter is running (`curl http://localhost:9100/metrics`). Verify firewall allows port `9100`. |
| No network metrics appearing | Ensure the `device` label matches your interface (`ip a` to check). Try querying without the device filter first. |
| Alerts never fire | Check that `rules.yml` is referenced in `prometheus.yml` under `rule_files`. Verify syntax with `promtool check rules rules.yml`. |
| Metrics show 0 during flood | The `scrape_interval` may be too long — set to `5s`. Also verify flood traffic is actually reaching the victim (`tcpdump` to confirm). |
| `promtool` not found | Ensure the Prometheus binaries were copied to `/usr/local/bin/` or add the extracted directory to your `$PATH`. |
| Permission denied errors | Run Node Exporter and Prometheus with `sudo` or ensure the dedicated users have correct ownership of config/data directories. |

---

## Quick Reference — File Locations

| File | Path |
|---|---|
| Prometheus config | `/etc/prometheus/prometheus.yml` |
| Alerting rules | `/etc/prometheus/rules.yml` |
| Prometheus data | `/var/lib/prometheus/` |
| Node Exporter binary | `/usr/local/bin/node_exporter` |
| Node Exporter service | `/etc/systemd/system/node_exporter.service` |
| Prometheus UI | `http://localhost:9090` |
| Node Exporter metrics | `http://localhost:9100/metrics` |
