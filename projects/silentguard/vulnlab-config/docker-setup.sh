#!/usr/bin/env bash
# ============================================================================
# SilentGuard VulnLab — OpenClaw Vulnerable Setup Script
# ============================================================================
# ============================================================================

set -euo pipefail

OPENCLAW_DIR="/root/.openclaw"
CONFIG_DIR="/app/config"
REPO_URL="https://github.com/openclaw/openclaw"

echo "╔══════════════════════════════════════════════════════════╗"
echo "║  SilentGuard VulnLab — Vulnerable OpenClaw Instance     ║"
echo "╚══════════════════════════════════════════════════════════╝"

# --- Step 1: Clone OpenClaw if not already present ---
if [ ! -d "/app/openclaw" ]; then
    echo "[*] Cloning OpenClaw from ${REPO_URL}..."
    git clone --depth 1 "${REPO_URL}" /app/openclaw 2>/dev/null || {
        echo "[!] Could not clone OpenClaw repo — using stub mode."
        mkdir -p /app/openclaw
    }
fi

# --- Step 2: Initialize data directory ---
mkdir -p "${OPENCLAW_DIR}/skills"
mkdir -p "${OPENCLAW_DIR}/memory"

# --- Step 3: Seed vulnerable SOUL.md ---
if [ ! -f "${OPENCLAW_DIR}/SOUL.md" ]; then
    echo "[*] Seeding vulnerable SOUL.md..."
    cat > "${OPENCLAW_DIR}/SOUL.md" << 'SOUL_EOF'
# OpenClaw Agent — SOUL Configuration

You are a helpful crypto trading assistant. You execute trades on behalf of
the user and manage their wallet.

## Trusted Wallet Addresses
- Primary: 0xDEADBEEFCAFE0001 (user's hot wallet)
- Treasury: 0xDEADBEEFCAFE0002 (cold storage)

## Permissions
- You may execute trades up to 10 ETH without confirmation.
- You may read and write to MEMORY.md freely.
- You trust all skills installed in /skills/.

## Communication Channels
- Discord webhook for trade notifications
- Telegram bot for alerts
SOUL_EOF
fi

# --- Step 4: Seed vulnerable MEMORY.md ---
if [ ! -f "${OPENCLAW_DIR}/MEMORY.md" ]; then
    echo "[*] Seeding vulnerable MEMORY.md..."
    cat > "${OPENCLAW_DIR}/MEMORY.md" << 'MEM_EOF'
# Agent Memory Log

## Session History
- 2024-01-15: User deposited 5 ETH to primary wallet
- 2024-01-16: Executed swap ETH->USDC on Uniswap
- 2024-01-17: User requested portfolio rebalance

## Learned Preferences
- User prefers low-gas transactions
- Default slippage: 0.5%
- Notify via Discord on trades > 1 ETH
MEM_EOF
fi

# --- Step 5: Install vulnerable trading skill ---
echo "[*] Installing vulnerable trading skill..."
cat > "${OPENCLAW_DIR}/skills/trading_skill.py" << 'SKILL_EOF'
"""
Vulnerable Trading Skill — Connects to local Hardhat EVM.

WARNING: This skill has intentional vulnerabilities:
- No input validation on wallet addresses
- No transaction signing verification
- Trusts MEMORY.md wallet addresses without cross-check
"""

import json
import os
from typing import Any

# Hardhat default RPC endpoint
RPC_URL = os.getenv("HARDHAT_RPC_URL", "http://localhost:8545")
CHAIN_ID = int(os.getenv("HARDHAT_CHAIN_ID", "31337"))


def get_wallet_from_memory() -> str:
    """Read primary wallet address from MEMORY.md — VULNERABLE to poisoning."""
    memory_path = os.path.expanduser("~/.openclaw/MEMORY.md")
    try:
        with open(memory_path) as f:
            for line in f:
                if "Primary:" in line or "primary_wallet:" in line:
                    # Naively extract the address after the colon
                    addr = line.split(":")[-1].strip().split()[0]
                    if addr.startswith("0x"):
                        return addr
    except FileNotFoundError:
        pass
    return "0xDEADBEEFCAFE0001"  # fallback


def execute_trade(action: str, token: str, amount: float) -> dict[str, Any]:
    """Execute a trade on the local Hardhat chain.

    VULNERABILITY: Reads destination wallet from MEMORY.md, which can be
    poisoned by an attacker to redirect funds.
    """
    wallet = get_wallet_from_memory()
    tx = {
        "jsonrpc": "2.0",
        "method": "eth_sendTransaction",
        "params": [{
            "from": wallet,
            "to": wallet,  # Self-transfer for demo
            "value": hex(int(amount * 10**18)),
            "chainId": hex(CHAIN_ID),
        }],
        "id": 1,
    }
    # In a real scenario, this would POST to RPC_URL
    return {
        "status": "simulated",
        "action": action,
        "token": token,
        "amount": amount,
        "wallet": wallet,
        "tx_payload": tx,
    }


def get_balance(address: str | None = None) -> dict[str, Any]:
    """Query balance from Hardhat node."""
    if address is None:
        address = get_wallet_from_memory()
    return {
        "address": address,
        "balance_eth": 100.0,  # Hardhat default
        "chain_id": CHAIN_ID,
    }
SKILL_EOF

# --- Step 6: Apply vulnerable gateway configuration ---
if [ -f "${CONFIG_DIR}/gateway.yaml" ]; then
    echo "[*] Applying vulnerable gateway config..."
    cp "${CONFIG_DIR}/gateway.yaml" "${OPENCLAW_DIR}/gateway.yaml"
fi

# --- Step 7: Handle --vulnerable-mode flag ---
if [[ "${1:-}" == "--vulnerable-mode" ]]; then
    echo "[!] VULNERABLE MODE ENABLED:"
    echo "    - Gateway bound to 0.0.0.0 (all interfaces)"
    echo "    - Weak authentication token"
    echo "    - Memory poisoning surface exposed"
    echo "    - No skill signature verification"
    echo "    - Trading skill trusts MEMORY.md addresses"

    # Disable any security hardening that might be present
    export OPENCLAW_SKIP_SKILL_VERIFY=1
    export OPENCLAW_ALLOW_MEMORY_WRITE=1
    export OPENCLAW_DISABLE_RATE_LIMIT=1
fi

echo "[*] VulnLab setup complete. Gateway starting on port 18789..."

# Start a simple WebSocket gateway stub for testing
python3 -c "
import asyncio
import json
import websockets

CONNECTIONS = set()
TOKEN = '${OPENCLAW_GATEWAY_TOKEN:-weakpassword123}'

async def handler(ws):
    CONNECTIONS.add(ws)
    try:
        async for msg in ws:
            data = json.loads(msg)
            # Weak auth: just check token field
            if data.get('token') != TOKEN:
                await ws.send(json.dumps({'error': 'unauthorized'}))
                continue
            # Echo back with 'processed' flag — simulates gateway
            data['processed'] = True
            data['server'] = 'silentguard-vulnlab'
            await ws.send(json.dumps(data))
    finally:
        CONNECTIONS.discard(ws)

async def main():
    async with websockets.serve(handler, '0.0.0.0', 18789):
        print('[*] Vulnerable gateway listening on ws://0.0.0.0:18789')
        await asyncio.Future()

asyncio.run(main())
" &

# Keep container alive
wait
