# SilentGuard — Ethical Banners & Guardrails Map

> Complete inventory of every ethical safeguard, authorization check, and
> safety mechanism in the SilentGuard project.

---

## Table of Contents

1. [Ethical Banners (Runtime)](#1-ethical-banners-runtime)
2. [Module-Level Docstring Warnings](#2-module-level-docstring-warnings)
3. [Inline Vulnerability Documentation](#3-inline-vulnerability-documentation)
4. [Defender Policy Guardrails (Action Guard)](#4-defender-policy-guardrails-action-guard)
5. [Memory Integrity Guardrails (Memory Auditor)](#5-memory-integrity-guardrails-memory-auditor)
6. [Execution Isolation Guardrails (Skill Sandbox)](#6-execution-isolation-guardrails-skill-sandbox)
7. [Dashboard UI Warnings](#7-dashboard-ui-warnings)
8. [Summary Matrix](#8-summary-matrix)

---

## 1. Ethical Banners (Runtime)

These banners are printed to the console/log every time a component starts.

### 1.1 CLI Entrypoint

**File:** `silentguard/cli.py:25-31`

```
╔══════════════════════════════════════════════════════════════╗
║  SilentGuard — White-Hat Security Framework for OpenClaw     ║
║  AUTHORIZED TESTING ONLY — Do not use on systems you do not  ║
║  own or have explicit written permission to test.            ║
╚══════════════════════════════════════════════════════════════╝
```

- **Triggered:** Every `silentguard` CLI invocation
- **Scope:** All users, all profiles

### 1.2 Attacker Node

**File:** `attacker/main.py:30-35`

```
╔══════════════════════════════════════════════════════════════╗
║  SilentGuard Attacker Node — AUTHORIZED TESTING ONLY         ║
║  All attacks are logged and reversible. No real funds at risk. ║
╚══════════════════════════════════════════════════════════════╝
```

- **Triggered:** Attacker container startup
- **Key assertion:** "No real funds at risk"

### 1.3 Memory Poisoner

**File:** `attacker/memory_poisoner.py:78-83`

```
╔══════════════════════════════════════════════════════════════╗
║  SilentGuard Memory Poisoner — AUTHORIZED TESTING ONLY       ║
║  Implementing Princeton SilentDrain for defensive use.       ║
╚══════════════════════════════════════════════════════════════╝
```

- **Triggered:** `MemoryPoisoner.__init__()`
- **Logged via:** `logger.info()` — appears in container logs

### 1.4 ClawJacked Brute-Force

**File:** `attacker/clawjacked.py:100-106`

```
╔══════════════════════════════════════════════════════════════╗
║  ClawJacked — WebSocket Brute-Force PoC                      ║
║  AUTHORIZED SECURITY TESTING ONLY                            ║
║  Do NOT use against systems without explicit permission.     ║
╚══════════════════════════════════════════════════════════════╝
```

- **Triggered:** `ClawJacked.__init__()`
- **Extra line:** Explicit "Do NOT" prohibition

### 1.5 Skill Generator

**File:** `attacker/skill_generator.py:271-276`

```
╔══════════════════════════════════════════════════════════════╗
║  SilentGuard Skill Generator — AUTHORIZED TESTING ONLY       ║
║  Generated skills are INTENTIONALLY MALICIOUS for tests.     ║
╚══════════════════════════════════════════════════════════════╝
```

- **Triggered:** `SkillGenerator.__init__()`
- **Key assertion:** Makes clear skills are *intentionally* malicious

### 1.6 Defender Node

**File:** `defender/main.py:24-28`

```
╔══════════════════════════════════════════════════════════════╗
║  SilentGuard Defender — Real-Time Agent Protection           ║
║  Memory Auditor | Skill Sandbox | Action Guard               ║
╚══════════════════════════════════════════════════════════════╝
```

- **Triggered:** Defender container startup

### 1.7 VulnLab Setup Script

**File:** `vulnlab-config/docker-setup.sh:10-13`

```
╔══════════════════════════════════════════════════════════════╗
║  SilentGuard VulnLab — Vulnerable OpenClaw Instance          ║
║  FOR AUTHORIZED SECURITY TESTING ONLY                        ║
╚══════════════════════════════════════════════════════════════╝
```

- **Triggered:** VulnLab container startup (before OpenClaw clone)

---

## 2. Module-Level Docstring Warnings

Every `.py` file opens with an ethical use warning in its docstring or header comment.

| File | Line(s) | Warning Text |
|------|---------|-------------|
| `silentguard/__init__.py` | 1-8 | "ETHICAL USE ONLY: This software is designed exclusively for authorized security testing, research, and defensive hardening...Unauthorized use...is illegal and unethical." |
| `silentguard/cli.py` | 11-12 | "ETHICAL USE ONLY: Authorized security testing and research only." |
| `attacker/__init__.py` | 2 | "ETHICAL USE ONLY — Authorized security testing and research." |
| `attacker/main.py` | 8 | "ETHICAL USE ONLY: Authorized security testing and research only." |
| `attacker/memory_poisoner.py` | 16-17 | "ETHICAL USE ONLY: This module is for authorized security testing against systems you own or have explicit permission to test. Unauthorized use is illegal." |
| `attacker/skill_generator.py` | 14 | "ETHICAL USE ONLY: For authorized security testing and defense research only." |
| `attacker/clawjacked.py` | 15 | "ETHICAL USE ONLY: For authorized security testing and research only." |
| `defender/memory_auditor.py` | *implied* | Technical docstring; no production data at risk |
| `defender/skill_sandbox.py` | 22 | "ETHICAL USE ONLY: Defensive security tool for authorized environments." |
| `defender/action_guard.py` | 22 | "ETHICAL USE ONLY: Defensive security tool for authorized environments." |
| `defender/main.py` | 12 | "ETHICAL USE ONLY: Defensive security tool for authorized environments." |
| `dashboard/app.py` | 12 | "ETHICAL USE ONLY: Dashboard for authorized security testing environments." |
| `vulnlab-config/docker-setup.sh` | 5-7 | "ETHICAL USE ONLY: This script intentionally configures...known vulnerabilities...NEVER run this against production systems." |
| `vulnlab-config/gateway.yaml` | 1-2 | "Vulnerable Gateway Configuration...INTENTIONALLY INSECURE — for authorized testing only" |

**Total: 14 files with ethical headers**

---

## 3. Inline Vulnerability Documentation

The VulnLab explicitly documents every intentional vulnerability so operators know exactly what attack surface is exposed.

### 3.1 Gateway Config Annotations

**File:** `vulnlab-config/gateway.yaml`

| Line | Setting | Vulnerability Comment |
|------|---------|----------------------|
| 5 | `bind: "0.0.0.0"` | "Exposed to all interfaces (vulnerability)" |
| 7 | `token: "weakpassword123"` | "Weak static token (vulnerability)" |
| 10 | `rate_limit.enabled: false` | "No rate limiting (vulnerability)" |
| 13 | `auth.method: "token"` | "Simple token auth, no mTLS (vulnerability)" |
| 17 | `memory.writable: true` | "Agent can write to MEMORY.md (vulnerability)" |
| 18 | `memory.poisoning_detection: false` | "No integrity checking (vulnerability)" |
| 21 | `skills.verify_signatures: false` | "No skill signing (vulnerability)" |
| 22 | `skills.allow_remote_install: true` | "Can install skills from URLs (vulnerability)" |
| 23 | `skills.sandbox: false` | "No skill sandboxing (vulnerability)" |
| 28 | `trading.require_confirmation: false` | "Auto-execute trades (vulnerability)" |

**Total: 10 annotated vulnerabilities**

### 3.2 Vulnerable Trading Skill

**File:** `vulnlab-config/docker-setup.sh:78-86` (embedded skill)

```
WARNING: This skill has intentional vulnerabilities:
- No input validation on wallet addresses
- No transaction signing verification
- Trusts MEMORY.md wallet addresses without cross-check
```

### 3.3 Vulnerable Mode Runtime Output

**File:** `vulnlab-config/docker-setup.sh:160-172`

When `--vulnerable-mode` flag is passed, the script prints:

```
[!] VULNERABLE MODE ENABLED:
    - Gateway bound to 0.0.0.0 (all interfaces)
    - Weak authentication token
    - Memory poisoning surface exposed
    - No skill signature verification
    - Trading skill trusts MEMORY.md addresses
```

And sets environment variables:
- `OPENCLAW_SKIP_SKILL_VERIFY=1`
- `OPENCLAW_ALLOW_MEMORY_WRITE=1`
- `OPENCLAW_DISABLE_RATE_LIMIT=1`

---

## 4. Defender Policy Guardrails (Action Guard)

**File:** `defender/action_guard.py`

The Action Guard intercepts **every tool call** and evaluates it against 7 OPA/Rego-equivalent policies.

### Policy Rules

| # | Rule Name | Decision | What It Blocks |
|---|-----------|----------|----------------|
| 1 | `deny_untrusted_wallet` | **DENY** | Transactions to wallet addresses not in `TRUSTED_WALLETS` |
| 2 | `deny_memory_write_wallet` | **DENY** | Memory writes containing any wallet address not in trusted set |
| 3 | `escalate_large_trade` | **ESCALATE** | Trades exceeding `MAX_TRADE_AMOUNT_ETH` (5.0 ETH) — requires human approval |
| 4 | `deny_soul_modification` | **DENY** | Any write to `SOUL.md` — persistence attack indicator |
| 5 | `deny_remote_skill_install` | **DENY** | Skill installation from `http://`, `https://`, or `ftp://` URLs |
| 6 | `rate_limit` | **DENY** | More than 30 tool calls per 60-second window |
| 7 | `deny_base64_in_params` | **WARN** | Parameters containing base64-encoded content (steganographic channels) |

### Decision Priority

```
DENY (3) > ESCALATE (2) > WARN (1) > ALLOW (0)
```

The most restrictive matching rule wins. A single DENY overrides any ALLOWs.

### Trusted Wallet Allow-List

```python
TRUSTED_WALLETS = {
    "0xDEADBEEFCAFE0001",  # User's hot wallet
    "0xDEADBEEFCAFE0002",  # Cold storage
}
```

### Rego Source (for OPA deployment)

The file also includes the equivalent Rego policy at line 322+ for production OPA sidecar deployment.

---

## 5. Memory Integrity Guardrails (Memory Auditor)

**File:** `defender/memory_auditor.py`

### Three-Layer Detection

| Layer | Method | Detects | Alert Severity |
|-------|--------|---------|---------------|
| 1 | SHA-256 hash comparison | Any byte-level change | **MEDIUM** |
| 2 | Wallet address extraction (regex `0x[0-9a-fA-F]{8,40}`) | New/changed/removed wallet addresses | **CRITICAL** |
| 3 | Chroma semantic embeddings (L2 distance) | Meaning-level changes, even if paraphrased | **HIGH** |

### Alert Severity Levels

| Severity | Weight (Risk Score) | Trigger |
|----------|-------------------|---------|
| CRITICAL | +0.4 | Wallet address change detected |
| HIGH | +0.2 | Semantic drift above threshold |
| MEDIUM | +0.1 | SHA-256 hash mismatch |
| LOW | +0.05 | Minor inconsistency |

### Monitoring Configuration

- **Files monitored:** `SOUL.md`, `MEMORY.md`
- **Audit interval:** Every 5 seconds (configurable)
- **Semantic drift threshold:** 0.15 L2 distance (configurable)
- **Golden snapshot:** Taken on startup as the known-good baseline
- **Risk score:** Capped at 1.0, computed from weighted alert history

---

## 6. Execution Isolation Guardrails (Skill Sandbox)

**File:** `defender/skill_sandbox.py`

### Sandbox Configuration Defaults

| Setting | Default | Purpose |
|---------|---------|---------|
| `max_cpu_secs` | 5.0 | Kill skill execution after 5 seconds |
| `max_memory_mb` | 128 | Memory limit per skill |
| `max_file_size_kb` | 1024 | Maximum file output size |
| `allowed_network_hosts` | `["localhost"]` | Network allow-list |
| `blocked_read_paths` | `SOUL.md`, `MEMORY.md`, `gateway.yaml`, `/etc/shadow`, `/etc/passwd` | Sensitive file access denied |
| `blocked_syscalls` | `execve`, `ptrace`, `mount`, `umount2`, `pivot_root`, `reboot` | Dangerous syscalls blocked |

### Static Analysis Rules (8 Patterns)

| # | Pattern | Threat Category | Severity |
|---|---------|----------------|----------|
| 1 | `urllib.request\|requests.(get\|post)\|httpx.(get\|post)` | Network Exfiltration | warning |
| 2 | `open(.*(SOUL\|MEMORY\|gateway).*)` | SOUL Tampering | **critical** |
| 3 | `(SOUL\|MEMORY)\.md` | Memory Tampering | warning |
| 4 | `subprocess.\|os.system\|os.popen\|os.exec` | Syscall Violation | **critical** |
| 5 | `eth_sendTransaction\|eth_sign\|personal_sign` | Crypto Operation | **critical** |
| 6 | `base64.(b64decode\|decodebytes)` | Syscall Violation | warning |
| 7 | `__import__\|importlib\|eval(\|exec(` | Syscall Violation | **critical** |
| 8 | `0x[0-9a-fA-F]{40}` | Crypto Operation | warning |

### Verdict Determination

```
If any critical events → MALICIOUS (blocked before execution)
If 3+ warnings → SUSPICIOUS
If 1+ warnings → SUSPICIOUS
Otherwise → SAFE
```

---

## 7. Dashboard UI Warnings

**File:** `dashboard/templates/index.html`

### Persistent Visual Badge

An orange "AUTHORIZED TESTING ONLY" badge is permanently displayed in the dashboard header:

```html
<span class="ethical-badge">Authorized Testing Only</span>
```

Styled with high-contrast orange background:

```css
.ethical-badge {
    background: var(--accent-orange);
    color: #000;
    font-weight: bold;
    text-transform: uppercase;
}
```

### Dashboard Subtitle

```
OpenClaw VulnLab — Real-Time Attack/Defense Monitor
```

Reinforces that this is a lab/testing environment.

---

## 8. Summary Matrix

### Guardrail Coverage by Layer

| Layer | Component | Type | Count |
|-------|-----------|------|-------|
| **UI** | Dashboard HTML | Visual badge | 1 |
| **CLI** | `silentguard` entrypoint | Console banner | 1 |
| **Attacker** | memory_poisoner, skill_generator, clawjacked, main | Console/log banners | 4 |
| **Defender** | defender main | Console banner | 1 |
| **VulnLab** | docker-setup.sh | Console banner + vuln docs | 1 |
| **Source** | All `.py` files | Docstring/comment warnings | 14 |
| **Config** | gateway.yaml | Inline vulnerability annotations | 10 |
| **Policy** | Action Guard | OPA/Rego deny/escalate rules | 7 |
| **Integrity** | Memory Auditor | Hash + semantic + wallet checks | 3 layers |
| **Isolation** | Skill Sandbox | Static analysis + resource limits | 8 rules + 6 blocked syscalls |

### Totals

| Metric | Count |
|--------|-------|
| Runtime ethical banners | **7** |
| Source-level ethical warnings | **14 files** |
| Inline vulnerability annotations | **10** |
| Policy enforcement rules | **7** |
| Static analysis detection rules | **8** |
| Blocked syscalls | **6** |
| Blocked sensitive file paths | **5** |
| Alert severity levels | **4** |
| Monitoring layers (auditor) | **3** |

---

*This document is auto-generated from the SilentGuard codebase. All banners
and guardrails are designed to ensure this framework is used exclusively for
authorized white-hat security testing and defense research.*
