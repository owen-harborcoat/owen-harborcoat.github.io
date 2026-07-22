"""
SilentGuard CLI — Entrypoint for lab orchestration.

Usage:
    silentguard lab start --profile trading
    silentguard lab start --profile clawjacked
    silentguard lab start --profile swarm
    silentguard lab stop
    silentguard lab status

"""

import os
import subprocess
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


# Maps profile names → docker-compose service subsets
PROFILES = {
    "trading": {
        "services": ["vulnlab-openclaw", "attacker", "defender", "dashboard"],
        "description": "Full trading-drain attack/defense cycle with fake Hardhat EVM",
    },
    "clawjacked": {
        "services": ["vulnlab-openclaw", "attacker", "dashboard"],
        "description": "ClawJacked WebSocket brute-force PoC against localhost gateway",
    },
    "swarm": {
        "services": ["vulnlab-openclaw", "attacker", "attacker", "defender", "dashboard"],
        "description": "Multi-attacker swarm simulation with concurrent memory poisoning",
    },
}


def _compose_file() -> Path:
    """Resolve docker-compose.yml from project root."""
    return Path(__file__).resolve().parent.parent / "docker-compose.yml"


def _run_compose(args: list[str], env: dict | None = None) -> int:
    """Execute docker compose with the given arguments."""
    cmd = ["docker", "compose", "-f", str(_compose_file()), *args]
    console.print(f"[dim]$ {' '.join(cmd)}[/dim]")
    
    # Merge environment variables if provided
    run_env = None
    if env:
        run_env = os.environ.copy()
        run_env.update(env)
    
    result = subprocess.run(cmd, env=run_env)
    return result.returncode


@click.group()
def main():
    """SilentGuard — Security framework for OpenClaw agentic systems."""
    pass


@main.group()
def lab():
    """Manage the SilentGuard VulnLab environment."""
    pass


@lab.command()
@click.option(
    "--profile",
    type=click.Choice(list(PROFILES.keys())),
    required=True,
    help="Attack/defense profile to launch.",
)
@click.option("--build", is_flag=True, help="Force rebuild of all images.")
@click.option("--detach/--no-detach", default=True, help="Run in background (default: yes).")
def start(profile: str, build: bool, detach: bool):
    """Start the VulnLab with a specific attack profile."""
    prof = PROFILES[profile]

    console.print(Panel(
        f"[bold cyan]Profile:[/bold cyan] {profile}\n"
        f"[bold cyan]Description:[/bold cyan] {prof['description']}\n"
        f"[bold cyan]Services:[/bold cyan] {', '.join(prof['services'])}",
        title="Launching SilentGuard Lab",
    ))

    args = ["up"]
    if build:
        args.append("--build")
    if detach:
        args.append("-d")

    # For non-swarm profiles, start only the needed services
    if profile != "swarm":
        args.extend(prof["services"])
    else:
        # Swarm uses --scale for multiple attacker instances
        args.extend(["--scale", "attacker=3"])

    # Pass the profile as an environment variable to docker-compose
    compose_env = {"ATTACK_PROFILE": profile}
    rc = _run_compose(args, env=compose_env)
    if rc == 0:
        console.print("[bold green]Lab started successfully.[/bold green]")
        console.print(f"  Dashboard: http://localhost:8080")
        console.print(f"  OpenClaw Gateway: ws://localhost:18789")
    else:
        console.print("[bold red]Failed to start lab.[/bold red]", style="red")
        sys.exit(rc)


@lab.command()
def stop():
    """Stop all SilentGuard lab services."""
    rc = _run_compose(["down", "--remove-orphans"])
    if rc == 0:
        console.print("[bold green]Lab stopped.[/bold green]")
    else:
        sys.exit(rc)


@lab.command()
def status():
    """Show status of all SilentGuard lab services."""
    _run_compose(["ps"])


@main.command(name="profiles")
def list_profiles():
    """List all available attack/defense profiles."""
    table = Table(title="Available Profiles")
    table.add_column("Profile", style="cyan bold")
    table.add_column("Services", style="green")
    table.add_column("Description")

    for name, prof in PROFILES.items():
        table.add_row(name, ", ".join(prof["services"]), prof["description"])

    console.print(table)


if __name__ == "__main__":
    main()
