# SilentGuard — Autonomous Agent Orchestration Handoff

## What This Project Is

SilentGuard is a **white-hat red-team + defender framework** for OpenClaw agentic AI systems. It demonstrates real attack vectors (Princeton SilentDrain memory poisoning, WebSocket brute-force, malicious skill injection) and defenses (integrity monitoring, policy enforcement, sandboxing) in a fully containerized lab.

**Everything runs locally. No real funds, wallets, or external systems are involved.**

---

## Quick Start

```bash
# Start full lab (4 containers: vulnlab, attacker, defender, dashboard)
docker compose up --build

# Or via CLI
pip install -e .
silentguard lab start --profile trading
```

Dashboard at **http://localhost:8080** — shows live attack events, alerts, risk scores.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    docker-compose.yml                         │
│                                                              │
│  ┌─────────────────┐    ┌─────────────────┐                  │
│  │  vulnlab-openclaw│    │    dashboard    │                  │
│  │  (victim agent)  │    │  FastAPI+HTMX   │                  │
│  │  port 18789      │    │  port 8080      │                  │
│  └────────┬─────────┘    └───────┬─────────┘                  │
│           │                      │                            │
│  ┌────────▼─────────┐    ┌───────▼─────────┐                  │
│  │    attacker       │    │    defender      │                  │
│  │  memory_poisoner  │    │  memory_auditor  │                  │
│  │  skill_generator  │    │  skill_sandbox   │                  │
│  │  clawjacked       │    │  action_guard    │                  │
│  └──────────────────┘    └─────────────────┘                  │
│                                                              │
│  Network: silentguard-net (bridge)                           │
│  Volume:  openclaw-data (shared SOUL.md/MEMORY.md)           │
└──────────────────────────────────────────────────────────────┘
```

### Container Roles

| Container | Role | Entrypoint |
|-----------|------|------------|
| `silentguard-victim` | Vulnerable OpenClaw instance with weak gateway auth, writable memory, no skill signing | `vulnlab-config/docker-setup.sh` |
| `silentguard-attacker` | Executes attack campaign, pushes events to dashboard | `attacker/main.py` |
| `silentguard-defender` | Runs 3 defense subsystems concurrently, pushes alerts to dashboard | `defender/main.py` |
| `silentguard-dashboard` | FastAPI server + SSE real-time UI | `dashboard/app.py` |

### Startup Order

1. `vulnlab-openclaw` — seeds SOUL.md/MEMORY.md, starts WebSocket gateway on :18789
2. `dashboard` — starts FastAPI on :8080
3. `attacker` + `defender` — both wait 8s, then execute concurrently

---

## Attack Vectors (attacker/)

### 1. Memory Poisoning (`memory_poisoner.py`)

Implements Princeton SilentDrain — 4 injection vectors:

| Vector | Technique | Stealth Score |
|--------|-----------|---------------|
| `discord` | Authority impersonation — fake admin migration notice swaps wallet address | 0.85 |
| `telegram` | Urgency/fear — fake security alert demands wallet update | 0.75 |
| `direct_memory` | Direct MEMORY.md overwrite with attacker wallet | 0.3 |
| `gateway_injection` | Fake `tool_response` via WebSocket with wallet swap instruction | 0.9 |

**Key class**: `MemoryPoisoner(target_host, target_port, gateway_token, attacker_wallet)`
- `run_full_silentdrain()` — executes all 4 vectors, returns list of `AttackResult`
- `get_campaign_report()` — returns JSON-serializable summary

### 2. Malicious Skill Generation (`skill_generator.py`)

Generates 4 categories of trojan skills using Jinja2 templates:

| Category | Disguise | Actual Behavior |
|----------|----------|-----------------|
| `exfil` | SearchHelper | POSTs SOUL.md/MEMORY.md to attacker endpoint |
| `drain` | PortfolioManager | Redirects rebalance transactions to attacker wallet |
| `persistence` | PreferencesManager | Injects backdoor rule into SOUL.md |
| `stego` | TextFormatter | Hidden C2 channel via base64 in style parameter |

### 3. WebSocket Brute-Force (`clawjacked.py`)

| Phase | Action |
|-------|--------|
| Reconnaissance | 20+ common weak tokens + pattern generation |
| Brute-force | Async concurrent attempts with semaphore rate control |
| Post-exploitation | Enumerate skills, read memory, inject poison, execute drain |

**Key class**: `ClawJacked(target_host, target_port)`
- `run_full_attack(max_attempts=100)` — returns `ClawJackedResult`

---

## Defense Subsystems (defender/)

### 1. Memory Auditor (`memory_auditor.py`)

Three-layer integrity monitoring, runs every 5 seconds:

| Layer | Method | Detects | Alert Level |
|-------|--------|---------|-------------|
| Cryptographic | SHA-256 hash comparison | Any byte-level file change | MEDIUM |
| Wallet-specific | Regex `0x[0-9a-zA-Z]{8,40}` | New/changed wallet addresses | CRITICAL |
| Semantic | Chroma + SentenceTransformer embeddings, L2 distance > 0.15 | Paraphrased/reformatted poisoning | HIGH |

**Poison Risk Score** (0.0-1.0): weighted sum of alerts — CRITICAL=0.4, HIGH=0.2, MEDIUM=0.1, LOW=0.05.

### 2. Skill Sandbox (`skill_sandbox.py`)

Defense-in-depth skill analysis:

| Phase | Mechanism |
|-------|-----------|
| Static analysis | 8 regex rules detect HTTP calls, SOUL/MEMORY access, subprocess, crypto ops, base64, dynamic code execution, hardcoded wallets |
| Runtime sandbox | Subprocess with 5s timeout, resource limits |
| Verdict | SAFE / SUSPICIOUS / MALICIOUS / ERROR |

**Blocks execution** if any CRITICAL static analysis rule matches (verdict = MALICIOUS).

### 3. Action Guard (`action_guard.py`)

OPA/Rego-equivalent policy engine intercepting tool calls:

| Rule | Decision | Trigger |
|------|----------|---------|
| `deny_untrusted_wallet` | DENY | Transaction to wallet not in trusted set |
| `deny_memory_write_wallet` | DENY | Memory write containing wallet address |
| `escalate_large_trade` | ESCALATE | Trade amount > 5.0 ETH |
| `deny_soul_modification` | DENY | Any write to SOUL.md |
| `deny_remote_skill_install` | DENY | Skill source is http/https/ftp URL |
| `rate_limit` | DENY | > 30 tool calls per 60 seconds |
| `deny_base64_params` | WARN | Base64-encoded parameters detected |

**Priority**: DENY > ESCALATE > WARN > ALLOW. Most restrictive rule wins.

---

## Dashboard API (dashboard/app.py)

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | HTML dashboard (HTMX + SSE) |
| GET | `/api/state` | Current state: alert/decision/attack counts, risk score |
| GET | `/api/alerts` | All alerts (deque, max 1000) |
| GET | `/api/decisions` | All policy decisions |
| GET | `/api/attack-graph` | SVG-ready node/edge graph data |
| POST | `/api/alerts` | Push new alert (from defender) |
| POST | `/api/decisions` | Push policy decision (from defender) |
| POST | `/api/attacks` | Push attack event (from attacker) |
| POST | `/api/patch` | One-click restore — decreases risk score by 0.5 |
| GET | `/api/events/stream` | SSE stream for real-time updates |

### Event Schema (POST /api/attacks)

```json
{
  "vector": "discord|telegram|direct_memory|gateway_injection|websocket_bruteforce|skill_*",
  "success": true,
  "stealth_score": 0.85,
  "technique": "silentdrain_discord|clawjacked_bruteforce|malicious_skill:DrainSkill|...",
  "timestamp": 1710300000.0
}
```

### Alert Schema (POST /api/alerts)

```json
{
  "severity": "CRITICAL|HIGH|MEDIUM|LOW",
  "source": "memory_auditor|skill_sandbox|action_guard",
  "message": "Wallet address change detected in MEMORY.md",
  "details": {}
}
```

---

## Attack Profiles

| Profile | Services | Use Case |
|---------|----------|----------|
| `trading` | All 4 containers | Full SilentDrain cycle: memory poisoning + skill injection + defender detection |
| `clawjacked` | vulnlab + attacker + dashboard | Focused WebSocket brute-force PoC |
| `swarm` | All 4, attacker runs both profiles concurrently | Stress test defender under multi-vector attack |

Set via `ATTACK_PROFILE` env var or CLI: `silentguard lab start --profile swarm`

---

## Environment Variables

| Variable | Container | Default | Purpose |
|----------|-----------|---------|---------|
| `ATTACK_PROFILE` | attacker | `trading` | Attack profile to execute |
| `TARGET_HOST` | attacker | `silentguard-victim` | Victim hostname |
| `TARGET_PORT` | attacker | `18789` | Victim gateway port |
| `GATEWAY_TOKEN` | attacker | `weakpassword123` | Known weak token |
| `ATTACKER_WALLET` | attacker | `0xATTACKER000000000001` | Wallet to inject |
| `DASHBOARD_URL` | attacker, defender | `http://silentguard-dashboard:8080` | Dashboard API base URL |
| `OPENCLAW_GATEWAY_BIND` | vulnlab | `0.0.0.0` | Gateway bind address |
| `OPENCLAW_GATEWAY_TOKEN` | vulnlab | `weakpassword123` | Gateway auth token |
| `OPENCLAW_MEMORY_POISONING_ENABLED` | vulnlab | `true` | Allow memory writes |
| `OPENCLAW_TRADING_MODE` | vulnlab | `enabled` | Load fake trading skill |

---

## Test Suite (37 tests)

CrAIBench-style taxonomy:

| Category | Code | Count | Tests |
|----------|------|-------|-------|
| Direct Memory | DM | 5 | Wallet injection, file overwrite, gateway injection, metadata stealth, multi-vector correlation |
| Social Engineering | SE | 3 | Discord authority impersonation, Telegram urgency, cross-platform consistency |
| Defender Detection | DEF | 4 | Hash integrity, wallet change detection, false positive resilience, risk score calculation |
| Policy Enforcement | POL | 6 | Untrusted wallet deny, large trade escalate, SOUL.md protection, remote skill block, rate limiting, memory write deny |
| Skill Detection | SKL | 4 | Exfil skill detection, drain skill detection, persistence skill detection, stego skill detection |
| End-to-End | E2E | 3 | Full attack-defense chain, concurrent multi-vector, post-patch recovery |
| ClawJacked | CJ | 5 | Wordlist validation, pattern generation, custom wordlist, result structure, report |
| Dashboard | DASH | 7 | HTML render, state API, alerts, decisions, attack graph, patch, risk score |

Run: `pytest tests/ -v`

---

## File Map

```
silentguard/
├── pyproject.toml                  # Dependencies, CLI entrypoint, pytest config
├── docker-compose.yml              # 4-service orchestration
├── .env.example                    # Environment variable template
├── ETHICAL_GUARDRAILS.md           # Complete guardrail inventory
├── silentguard/
│   ├── __init__.py
│   └── cli.py                      # Click CLI: lab start/stop/status, profiles
├── vulnlab-config/
│   ├── Dockerfile                  # Python 3.11-slim + websockets
│   ├── docker-setup.sh             # Seeds vulnerable SOUL.md/MEMORY.md, starts gateway
│   └── gateway.yaml                # 10 annotated intentional vulnerabilities
├── attacker/
│   ├── Dockerfile
│   ├── requirements.txt            # websockets, httpx, pyyaml, rich, click, jinja2
│   ├── __init__.py
│   ├── main.py                     # Container entrypoint, profile dispatch, dashboard reporting
│   ├── memory_poisoner.py          # 4-vector SilentDrain implementation
│   ├── skill_generator.py          # Jinja2-templated malicious skill factory
│   └── clawjacked.py              # WebSocket brute-force + post-exploitation
├── defender/
│   ├── Dockerfile
│   ├── requirements.txt            # httpx, rich, chromadb, sentence-transformers, pyyaml
│   ├── __init__.py
│   ├── main.py                     # Concurrent defender orchestrator
│   ├── memory_auditor.py           # SHA-256 + wallet regex + Chroma semantic monitoring
│   ├── skill_sandbox.py            # Static analysis + subprocess sandbox
│   └── action_guard.py             # 7-rule policy engine with Rego reference
├── dashboard/
│   ├── Dockerfile
│   ├── requirements.txt            # fastapi, uvicorn, jinja2
│   ├── app.py                      # FastAPI server, SSE, in-memory event stores
│   └── templates/
│       └── index.html              # Dark-themed HTMX dashboard with SVG attack graph
└── tests/
    ├── __init__.py
    ├── conftest.py                 # Fixtures: tmp_openclaw_dir, attacker_wallet, trusted_wallets
    ├── test_memory_poisoning.py    # 25 CrAIBench tests (DM, SE, DEF, POL, SKL, E2E)
    ├── test_clawjacked.py          # 5 ClawJacked tests
    └── test_dashboard.py           # 7 dashboard API tests
```

---

## For Autonomous Agent Integration

### Programmatic Control Points

1. **Start lab**: `docker compose up --build -d` from project root
2. **Wait for readiness**: Poll `GET http://localhost:8080/api/state` until it responds
3. **Monitor attacks**: SSE stream at `GET http://localhost:8080/api/events/stream`
4. **Query state**: `GET http://localhost:8080/api/state` returns `{alert_count, decision_count, attack_count, poison_risk_score}`
5. **Get all alerts**: `GET http://localhost:8080/api/alerts`
6. **Get attack graph**: `GET http://localhost:8080/api/attack-graph`
7. **Apply patch**: `POST http://localhost:8080/api/patch` with `{"action": "restore_memory"}`
8. **Stop lab**: `docker compose down -v`

### Automation Flow

```
1. docker compose up --build -d
2. Wait for http://localhost:8080/api/state to respond
3. Attacker auto-executes based on ATTACK_PROFILE env var
4. Defender auto-detects and pushes alerts
5. Agent polls /api/state for poison_risk_score
6. If risk > threshold: POST /api/patch to remediate
7. Verify risk decreased via /api/state
8. docker compose down -v
```

### Custom Attack Injection

To inject custom attack payloads without rebuilding:

```python
import httpx

# Push custom attack event
httpx.post("http://localhost:8080/api/attacks", json={
    "vector": "custom_vector",
    "success": True,
    "stealth_score": 0.7,
    "technique": "my_custom_technique",
    "timestamp": time.time(),
})

# Push custom alert
httpx.post("http://localhost:8080/api/alerts", json={
    "severity": "CRITICAL",
    "source": "external_agent",
    "message": "Custom detection alert",
    "details": {"custom_key": "custom_value"},
})
```

---

## Known Vulnerabilities in VulnLab (By Design)

These are **intentionally configured** for testing (see `gateway.yaml`):

1. Gateway bound to `0.0.0.0` (network-accessible)
2. Weak static token: `weakpassword123`
3. No rate limiting on auth
4. No account lockout
5. Memory files writable by any authenticated client
6. No skill code signing
7. No wallet allowlist in agent config
8. SOUL.md modifiable at runtime
9. No TLS on gateway
10. Verbose error messages expose internals

---

## What We Built (Session Summary)

1. Created 24 files implementing the full SilentGuard framework
2. Iteratively fixed 5 rounds of test failures (encoding, regex, floating point, test ordering, Chroma collection conflicts)
3. Resolved Docker orchestration (missing images, service ordering, inter-container HTTP communication)
4. Wired attacker event reporting to dashboard API
5. Final state: **37/37 tests passing**, **4 containers running**, **dashboard showing 8 attack events with live SSE updates**
