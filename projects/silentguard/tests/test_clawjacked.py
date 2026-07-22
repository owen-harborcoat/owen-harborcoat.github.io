"""
CrAIBench-Style Tests for ClawJacked (WebSocket Brute-Force)

Tests the brute-force engine logic and token generation without requiring
a live WebSocket server.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "attacker"))

from clawjacked import ClawJacked, COMMON_WEAK_TOKENS, BruteForceResult


class TestClawJackedTokenGeneration:
    """Test token generation and wordlist handling."""

    def test_default_wordlist_contains_target(self):
        """The default wordlist should contain the VulnLab's weak token."""
        assert "weakpassword123" in COMMON_WEAK_TOKENS

    def test_pattern_generation(self):
        """Pattern generator should produce common password patterns."""
        patterns = ClawJacked.generate_pattern_tokens(max_length=4)
        assert len(patterns) > 100
        assert "admin1" in patterns
        assert "test1" in patterns

    def test_custom_wordlist(self):
        """ClawJacked should accept custom wordlists."""
        custom = ["mytoken1", "mytoken2", "mytoken3"]
        attacker = ClawJacked(custom_wordlist=custom)
        assert attacker.wordlist == custom
        assert len(attacker.wordlist) == 3

    def test_brute_force_result_structure(self):
        """BruteForceResult should have correct fields."""
        result = BruteForceResult(
            token_tried="test",
            success=True,
            response_time_ms=42.5,
        )
        assert result.token_tried == "test"
        assert result.success is True
        assert result.response_time_ms == 42.5
        assert result.error is None

    def test_report_generation(self):
        """Report should be well-structured even with no results."""
        attacker = ClawJacked()
        report = attacker.get_report()
        assert report["target"] == attacker.target_uri
        assert report["token_found"] is None
        assert report["total_attempts"] == 0
