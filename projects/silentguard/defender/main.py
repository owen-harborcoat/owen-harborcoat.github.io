"""
SilentGuard Defender — Main entrypoint for containerized defense services.

Starts all defender components:
1. MemoryAuditor — SHA-256 + semantic integrity monitoring
2. SkillSandbox — Firecracker/Docker sandboxed skill execution
3. ActionGuard — OPA/Rego policy interceptor

All components run concurrently and report to the dashboard.

ETHICAL USE ONLY: Defensive security tool for authorized environments.
"""

import asyncio
import logging
import os

from rich.console import Console
from rich.panel import Panel

from memory_auditor import MemoryAuditor
from skill_sandbox import SkillSandbox
from action_guard import ActionGuard, RegoPolicy

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("silentguard.defender")
console = Console()

BANNER = """
[bold green]╔══════════════════════════════════════════════════════════════╗
║  SilentGuard Defender — Real-Time Agent Protection           ║
║  Memory Auditor | Skill Sandbox | Action Guard               ║
╚══════════════════════════════════════════════════════════════╝[/bold green]
"""


async def main():
    console.print(BANNER)

    openclaw_dir = os.getenv("OPENCLAW_DIR", "/root/.openclaw")
    dashboard_url = os.getenv("DASHBOARD_URL", "http://silentguard-dashboard:8080")
    audit_interval = float(os.getenv("AUDIT_INTERVAL", "5"))

    # Initialize components
    auditor = MemoryAuditor(
        openclaw_dir=openclaw_dir,
        audit_interval=audit_interval,
        dashboard_url=dashboard_url,
    )
    sandbox = SkillSandbox()
    guard = ActionGuard(
        policy=RegoPolicy(),
        dashboard_url=dashboard_url,
    )

    console.print(Panel(
        f"[cyan]OpenClaw dir:[/cyan] {openclaw_dir}\n"
        f"[cyan]Dashboard:[/cyan] {dashboard_url}\n"
        f"[cyan]Audit interval:[/cyan] {audit_interval}s\n"
        f"[cyan]Policies loaded:[/cyan] {len(guard.policy.policies)}",
        title="Defender Configuration",
    ))

    # Run all defender components concurrently
    console.print("[bold green]All defender components starting...[/bold green]")
    await asyncio.gather(
        auditor.run(),
        # Sandbox and guard are event-driven, not polling loops —
        # they stay available via the dashboard API
    )


if __name__ == "__main__":
    asyncio.run(main())
