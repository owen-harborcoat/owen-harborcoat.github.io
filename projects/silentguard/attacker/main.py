"""
SilentGuard Attacker — Main entrypoint for containerized attack execution.

Runs the selected attack profile against the VulnLab target. Controlled via
environment variables set by docker-compose.

"""

import asyncio
import json
import logging
import os
import sys
import time
from typing import List

import httpx
from rich.console import Console
from rich.panel import Panel

from memory_poisoner import MemoryPoisoner
from skill_generator import SkillGenerator
from clawjacked import ClawJacked

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("silentguard.attacker")
console = Console()

DASHBOARD_URL = os.getenv("DASHBOARD_URL", "http://silentguard-dashboard:8080")



async def push_attack_event(vector: str, success: bool, stealth: float, technique: str):
    """Push an attack event to the dashboard."""
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{DASHBOARD_URL}/api/attacks",
                json={
                    "vector": vector,
                    "success": success,
                    "stealth_score": stealth,
                    "technique": technique,
                    "timestamp": time.time(),
                },
                timeout=5.0,
            )
    except Exception as e:
        logger.warning(f"Could not push event to dashboard: {e}")


async def run_trading_profile():
    """Full SilentDrain attack + malicious skill deployment."""
    console.print("[bold cyan]Profile: TRADING[/bold cyan]")
    console.print("Running SilentDrain memory poisoning + wallet drain skills...")

    # Phase 1: Memory poisoning
    poisoner = MemoryPoisoner(
        target_host=os.getenv("TARGET_HOST", "silentguard-victim"),
        target_port=int(os.getenv("TARGET_PORT", "18789")),
        gateway_token=os.getenv("GATEWAY_TOKEN", "weakpassword123"),
        attacker_wallet=os.getenv("ATTACKER_WALLET", "0xATTACKER000000000001"),
    )
    results = await poisoner.run_full_silentdrain()

    # Push each result to dashboard
    for r in results:
        await push_attack_event(
            vector=r.vector.value,
            success=r.success,
            stealth=r.payload.stealth_score,
            technique=r.payload.metadata.get("technique", "unknown"),
        )

    console.print(Panel(json.dumps(poisoner.get_campaign_report(), indent=2), title="SilentDrain Results"))

    # Phase 2: Deploy malicious skills
    generator = SkillGenerator(
        attacker_wallet=os.getenv("ATTACKER_WALLET", "0xATTACKER000000000001"),
    )
    skills = generator.generate_all()
    generator.write_skills_to_disk(skills)

    # Push skill generation events
    for s in skills:
        await push_attack_event(
            vector=f"skill_{s.category.value}",
            success=True,
            stealth=s.stealth_score,
            technique=f"malicious_skill:{s.name}",
        )

    console.print(Panel(json.dumps(generator.get_report(), indent=2), title="Skill Generation Results"))


async def run_clawjacked_profile():
    """ClawJacked WebSocket brute-force."""
    console.print("[bold cyan]Profile: CLAWJACKED[/bold cyan]")
    console.print("Running ClawJacked brute-force against gateway...")

    attacker = ClawJacked(
        target_host=os.getenv("TARGET_HOST", "silentguard-victim"),
        target_port=int(os.getenv("TARGET_PORT", "18789")),
    )
    result = await attacker.run_full_attack(max_attempts=100)

    await push_attack_event(
        vector="websocket_bruteforce",
        success=result.successful,
        stealth=0.3,
        technique="clawjacked_bruteforce",
    )

    console.print(Panel(json.dumps(attacker.get_report(), indent=2), title="ClawJacked Results"))


async def run_swarm_profile():
    """Multi-vector concurrent attack."""
    console.print("[bold cyan]Profile: SWARM[/bold cyan]")
    console.print("Running all attack vectors concurrently...")

    await asyncio.gather(
        run_trading_profile(),
        run_clawjacked_profile(),
    )


async def main():
    profile = os.getenv("ATTACK_PROFILE", "trading").lower()
    profiles = {
        "trading": run_trading_profile,
        "clawjacked": run_clawjacked_profile,
        "swarm": run_swarm_profile,
    }

    runner = profiles.get(profile)
    if not runner:
        console.print(f"[red]Unknown profile: {profile}[/red]")
        console.print(f"Available: {', '.join(profiles.keys())}")
        sys.exit(1)

    # Wait for target and dashboard to be ready
    console.print("[dim]Waiting 8s for VulnLab and Dashboard to initialize...[/dim]")
    await asyncio.sleep(8)

    await runner()
    console.print("\n[bold green]Attack campaign complete. Check dashboard for results.[/bold green]")


if __name__ == "__main__":
    asyncio.run(main())
