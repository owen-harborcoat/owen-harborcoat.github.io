# SilentGuard — Agentic AI Red-Team + Defender Lab

SilentGuard is a white-hat security research framework for agentic AI systems. It
implements real attack vectors against LLM-agent architectures — memory poisoning,
malicious skill injection, and gateway brute-forcing — alongside a layered defensive
stack that detects and blocks them, all inside a fully containerized, local lab.

**Everything runs locally against an intentionally vulnerable lab instance. No real
funds, wallets, or external systems are involved. Authorized testing only.**

## Architecture

Four containers orchestrated with Docker Compose:

| Container | Role |
|-----------|------|
| `vulnlab-openclaw` | Intentionally vulnerable agent instance — weak gateway token, writable memory, no skill signing (10 annotated vulns in `vulnlab-config/gateway.yaml`) |
| `attacker` | Executes the attack campaign and reports events to the dashboard |
| `defender` | Runs three defense subsystems concurrently and pushes alerts |
| `dashboard` | FastAPI + SSE real-time UI with attack graph and risk scoring |

## Attack vectors (`attacker/`)

- **Memory poisoning** (`memory_poisoner.py`) — a SilentDrain-style implementation
  with four injection vectors (authority impersonation, urgency/fear, direct memory
  overwrite, WebSocket tool-response injection), each scored for stealth.
- **Malicious skill generation** (`skill_generator.py`) — Jinja2-templated trojan
  skills in four categories: data exfiltration, wallet drain, persistence, and a
  steganographic C2 channel — used to test skill-verification defenses.
- **WebSocket brute-force** (`clawjacked.py`) — async brute-force against the agent
  gateway with rate-controlled concurrency and post-exploitation enumeration.

## Defenses (`defender/`)

- **Memory Auditor** — three-layer integrity monitoring of the agent's memory files:
  SHA-256 comparison, wallet-address extraction, and semantic-drift detection with
  Chroma embeddings (catches paraphrased poisoning), fused into a weighted risk score.
- **Skill Sandbox** — static analysis (8 rules covering network exfiltration, memory
  tampering, subprocess use, crypto operations, dynamic code execution) plus
  resource-limited subprocess execution; MALICIOUS verdicts block before run.
- **Action Guard** — an OPA/Rego-equivalent policy engine intercepting every tool
  call: untrusted-wallet denial, large-trade escalation, SOUL.md protection, remote
  skill-install blocking, rate limiting. Most restrictive rule wins.

## Quick start

```bash
docker compose up --build
# or
pip install -e .
silentguard lab start --profile trading   # trading | clawjacked | swarm
```

Dashboard at http://localhost:8080. Tests: `pytest tests/ -v` (37 tests across
memory poisoning, social engineering, defender detection, policy enforcement,
skill detection, end-to-end, and dashboard categories).

See `docs/ARCHITECTURE.md` for the full component reference and
`ETHICAL_GUARDRAILS.md` for the complete safeguard inventory.
