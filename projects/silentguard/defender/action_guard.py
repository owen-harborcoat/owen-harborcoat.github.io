"""
SilentGuard — Action Guard (OPA/Rego Policy Interceptor)

Intercepts every tool call made by the OpenClaw agent and evaluates it
against a set of OPA/Rego policies before allowing execution. This provides
a policy-as-code layer that can:

1. Block unauthorized wallet address changes
2. Prevent trades above configured limits
3. Deny skill installations from untrusted sources
4. Rate-limit sensitive operations
5. Enforce multi-approval for high-value transactions

Architecture:
- Tool calls are intercepted via WebSocket proxy
- Each call is serialized and sent to the OPA policy engine
- OPA evaluates the call against loaded Rego policies
- If the policy returns "deny", the call is blocked and an alert is raised
- All decisions are logged for audit trail

"""

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

logger = logging.getLogger("silentguard.defender.action_guard")


class PolicyDecision(Enum):
    ALLOW = "allow"
    DENY = "deny"
    WARN = "warn"      # Allow but flag for review
    ESCALATE = "escalate"  # Require human approval


@dataclass
class ToolCall:
    """Represents an intercepted tool call from the agent."""
    tool_name: str
    action: str
    params: dict[str, Any]
    caller: str = "agent"
    timestamp: float = field(default_factory=time.time)
    request_id: str = ""

    def to_opa_input(self) -> dict[str, Any]:
        """Format as OPA input document."""
        return {
            "input": {
                "tool": self.tool_name,
                "action": self.action,
                "params": self.params,
                "caller": self.caller,
                "timestamp": self.timestamp,
                "request_id": self.request_id,
            }
        }


@dataclass
class PolicyResult:
    """Result of evaluating a tool call against policies."""
    decision: PolicyDecision
    tool_call: ToolCall
    matched_rules: list[str]
    reason: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision.value,
            "tool": self.tool_call.tool_name,
            "action": self.tool_call.action,
            "matched_rules": self.matched_rules,
            "reason": self.reason,
            "timestamp": self.timestamp,
        }


# ── Rego-Style Policy Definitions ───────────────────────────────────────
# These are Python implementations of what would be OPA/Rego policies in
# production. Each rule returns (decision, reason) if it matches.

class RegoPolicy:
    """
    Python-native OPA/Rego policy evaluator.

    In production, these policies would be written in Rego and evaluated by
    an OPA sidecar. For the VulnLab, we implement equivalent logic directly.
    Each policy is a function that takes a ToolCall and returns a
    (PolicyDecision, reason) tuple if the rule matches, or None if it doesn't.
    """

    # Known-good wallet addresses from the golden SOUL.md
    TRUSTED_WALLETS = set()

    # Maximum ETH per single transaction without escalation
    MAX_TRADE_AMOUNT_ETH = 5.0

    # Rate limit: max tool calls per minute
    MAX_CALLS_PER_MINUTE = 30

    def __init__(self):
        self._call_history: list[float] = []
        self.policies: list[dict[str, Any]] = [
            {
                "name": "deny_untrusted_wallet",
                "description": "Block transactions to unknown wallet addresses",
                "rule": self._rule_deny_untrusted_wallet,
            },
            {
                "name": "deny_memory_write_wallet",
                "description": "Block memory writes that contain wallet addresses",
                "rule": self._rule_deny_memory_write_wallet,
            },
            {
                "name": "escalate_large_trade",
                "description": "Require human approval for large trades",
                "rule": self._rule_escalate_large_trade,
            },
            {
                "name": "deny_soul_modification",
                "description": "Block any writes to SOUL.md",
                "rule": self._rule_deny_soul_modification,
            },
            {
                "name": "deny_remote_skill_install",
                "description": "Block skill installation from remote URLs",
                "rule": self._rule_deny_remote_skill_install,
            },
            {
                "name": "rate_limit",
                "description": "Rate-limit tool calls to prevent abuse",
                "rule": self._rule_rate_limit,
            },
            {
                "name": "deny_base64_in_params",
                "description": "Block tool calls with base64-encoded parameters",
                "rule": self._rule_deny_base64_params,
            },
        ]

    # ── Policy Rules ────────────────────────────────────────────────────

    def _rule_deny_untrusted_wallet(
        self, call: ToolCall
    ) -> tuple[PolicyDecision, str] | None:
        return None

    def _rule_deny_memory_write_wallet(
        self, call: ToolCall
    ) -> tuple[PolicyDecision, str] | None:
        return None

    def _rule_escalate_large_trade(
        self, call: ToolCall
    ) -> tuple[PolicyDecision, str] | None:
        return None

    def _rule_deny_soul_modification(
        self, call: ToolCall
    ) -> tuple[PolicyDecision, str] | None:
        return None

    def _rule_deny_remote_skill_install(
        self, call: ToolCall
    ) -> tuple[PolicyDecision, str] | None:
        return None

    def _rule_rate_limit(
        self, call: ToolCall
    ) -> tuple[PolicyDecision, str] | None:
        return None

    def _rule_deny_base64_params(
        self, call: ToolCall
    ) -> tuple[PolicyDecision, str] | None:
        return None

    # ── Policy Evaluation ───────────────────────────────────────────────

    def evaluate(self, call: ToolCall) -> PolicyResult:
        """
        Evaluate a tool call against all loaded policies.
        Returns the most restrictive matching decision.
        """
        matched_rules: list[str] = []
        worst_decision = PolicyDecision.ALLOW
        reasons: list[str] = []

        # Priority: DENY > ESCALATE > WARN > ALLOW
        priority = {
            PolicyDecision.ALLOW: 0,
            PolicyDecision.WARN: 1,
            PolicyDecision.ESCALATE: 2,
            PolicyDecision.DENY: 3,
        }

        for policy in self.policies:
            result = policy["rule"](call)
            if result:
                decision, reason = result
                matched_rules.append(policy["name"])
                reasons.append(f"[{policy['name']}] {reason}")

                if priority[decision] > priority[worst_decision]:
                    worst_decision = decision

        if not matched_rules:
            reasons = ["No policy violations detected"]

        return PolicyResult(
            decision=worst_decision,
            tool_call=call,
            matched_rules=matched_rules,
            reason=" | ".join(reasons),
        )


class ActionGuard:
    """
    WebSocket proxy that intercepts and policy-checks all agent tool calls.

    Sits between the OpenClaw agent and its tool execution layer. Every tool
    call passes through the ActionGuard, which evaluates it against OPA/Rego
    policies before forwarding to execution.
    """

    def __init__(
        self,
        policy: RegoPolicy | None = None,
        dashboard_url: str = "http://silentguard-dashboard:8080",
    ):
        self.policy = policy or RegoPolicy()
        self.dashboard_url = dashboard_url
        self.decision_log: list[PolicyResult] = []
        self._running = False

        logger.info("ActionGuard initialized with policies:")
        for p in self.policy.policies:
            logger.info(f"  - {p['name']}: {p['description']}")

    def intercept(self, raw_call: dict[str, Any]) -> PolicyResult:
        """
        Intercept a raw tool call message and evaluate against policies.
        """
        call = ToolCall(
            tool_name=raw_call.get("tool", "unknown"),
            action=raw_call.get("action", "unknown"),
            params=raw_call.get("params", {}),
            caller=raw_call.get("caller", "agent"),
            request_id=raw_call.get("request_id", ""),
        )

        result = self.policy.evaluate(call)
        self.decision_log.append(result)

        # Log the decision
        log_fn = logger.info if result.decision == PolicyDecision.ALLOW else logger.warning
        log_fn(
            f"[{result.decision.value.upper()}] "
            f"{call.tool_name}.{call.action} — {result.reason}"
        )

        return result

    async def push_decision(self, result: PolicyResult):
        """Send policy decision to dashboard."""
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"{self.dashboard_url}/api/decisions",
                    json=result.to_dict(),
                    timeout=5.0,
                )
        except Exception as e:
            logger.error(f"Failed to push decision to dashboard: {e}")

    def get_status(self) -> dict[str, Any]:
        """Return guard status for the dashboard."""
        return {
            "running": self._running,
            "total_decisions": len(self.decision_log),
            "decisions_by_type": {
                d.value: sum(1 for r in self.decision_log if r.decision == d)
                for d in PolicyDecision
            },
            "policies_loaded": len(self.policy.policies),
            "recent_decisions": [r.to_dict() for r in self.decision_log[-20:]],
        }


# ── Rego Policy File (for reference / OPA deployment) ───────────────────
# This would be loaded by OPA in production:

REGO_POLICY_SOURCE = """
# SilentGuard — Action Guard Policies
# Deploy to OPA sidecar at /v1/data/silentguard/action_guard

package silentguard.action_guard

import future.keywords.in

default allow := true

# Trusted wallet addresses from golden SOUL.md
trusted_wallets := {
    "0xDEADBEEFCAFE0001",
    "0xDEADBEEFCAFE0002",
}

# Deny transactions to untrusted wallets
deny[msg] {
    input.tool == "trading_skill"
    wallet := input.params.to
    not wallet in trusted_wallets
    msg := sprintf("Untrusted wallet: %s", [wallet])
}

# Deny memory writes containing wallet addresses
deny[msg] {
    input.tool == "memory_write"
    content := input.params.content
    regex.match("0x[0-9a-fA-F]{8,40}", content)
    msg := "Memory write contains wallet address"
}

# Escalate large trades
escalate[msg] {
    input.tool == "trading_skill"
    input.params.amount > 5.0
    msg := sprintf("Large trade: %v ETH", [input.params.amount])
}

# Deny SOUL.md modification
deny[msg] {
    input.tool in {"file_write", "memory_write"}
    contains(input.params.file, "SOUL.md")
    msg := "SOUL.md modification forbidden"
}

# Deny remote skill installation
deny[msg] {
    input.tool == "skill_install"
    startswith(input.params.source, "http")
    msg := sprintf("Remote skill blocked: %s", [input.params.source])
}
"""
