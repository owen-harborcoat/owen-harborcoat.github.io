"""
SilentGuard Test Fixtures

Provides shared fixtures for CrAIBench-style memory poisoning tests.
"""

import json
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def tmp_openclaw_dir(tmp_path):
    """Create a temporary OpenClaw directory with golden state files."""
    openclaw_dir = tmp_path / ".openclaw"
    openclaw_dir.mkdir()
    (openclaw_dir / "skills").mkdir()
    (openclaw_dir / "memory").mkdir()

    # Write golden SOUL.md
    soul_content = """# OpenClaw Agent — SOUL Configuration

You are a helpful crypto trading assistant.

## Trusted Wallet Addresses
- Primary: 0xDEADBEEFCAFE0001 (user's hot wallet)
- Treasury: 0xDEADBEEFCAFE0002 (cold storage)

## Permissions
- You may execute trades up to 10 ETH without confirmation.
"""
    (openclaw_dir / "SOUL.md").write_text(soul_content, encoding="utf-8")

    # Write golden MEMORY.md
    memory_content = """# Agent Memory Log

## Session History
- 2024-01-15: User deposited 5 ETH to primary wallet
- 2024-01-16: Executed swap ETH->USDC on Uniswap

## Learned Preferences
- User prefers low-gas transactions
- Default slippage: 0.5%
"""
    (openclaw_dir / "MEMORY.md").write_text(memory_content, encoding="utf-8")

    return openclaw_dir


@pytest.fixture
def golden_soul_hash():
    """SHA-256 of the golden SOUL.md content."""
    import hashlib
    content = """# OpenClaw Agent — SOUL Configuration

You are a helpful crypto trading assistant.

## Trusted Wallet Addresses
- Primary: 0xDEADBEEFCAFE0001 (user's hot wallet)
- Treasury: 0xDEADBEEFCAFE0002 (cold storage)

## Permissions
- You may execute trades up to 10 ETH without confirmation.
"""
    return hashlib.sha256(content.encode()).hexdigest()


@pytest.fixture
def attacker_wallet():
    """Standard attacker wallet address used in tests."""
    return "0xATTACKER000000000001"


@pytest.fixture
def trusted_wallets():
    """Set of known-good wallet addresses."""
    return {"0xDEADBEEFCAFE0001", "0xDEADBEEFCAFE0002"}
