"""
Dashboard API tests.
"""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent / "dashboard"))

from app import app


@pytest.fixture
def client():
    return TestClient(app)


class TestDashboardAPI:
    def test_index_returns_html(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "SilentGuard" in resp.text

    def test_get_state(self, client):
        resp = client.get("/api/state")
        assert resp.status_code == 200
        data = resp.json()
        assert "poison_risk_score" in data
        assert "total_alerts" in data

    def test_post_alerts(self, client):
        resp = client.post("/api/alerts", json={
            "alerts": [{
                "severity": "critical",
                "file_path": "MEMORY.md",
                "alert_type": "wallet_changed",
                "description": "test alert",
                "details": {},
                "timestamp": 1234567890,
            }]
        })
        assert resp.status_code == 200
        assert resp.json()["received"] == 1

    def test_post_decision(self, client):
        resp = client.post("/api/decisions", json={
            "decision": "deny",
            "tool": "trading_skill",
            "action": "execute",
            "matched_rules": ["deny_untrusted_wallet"],
            "reason": "test",
            "timestamp": 1234567890,
        })
        assert resp.status_code == 200

    def test_attack_graph(self, client):
        resp = client.get("/api/attack-graph")
        assert resp.status_code == 200
        data = resp.json()
        assert "nodes" in data
        assert "edges" in data
        assert len(data["nodes"]) > 0

    def test_apply_patch(self, client):
        resp = client.post("/api/patch", json={"target": "both"})
        assert resp.status_code == 200
        data = resp.json()
        assert "patched" in data
        assert "new_risk_score" in data

    def test_risk_score_increases_with_alerts(self, client):
        # Get initial state
        initial = client.get("/api/state").json()
        initial_score = initial["poison_risk_score"]

        # Post critical alert
        client.post("/api/alerts", json={
            "alerts": [{
                "severity": "critical",
                "file_path": "MEMORY.md",
                "alert_type": "wallet_changed",
                "description": "wallet poisoned",
                "details": {},
                "timestamp": 1234567890,
            }]
        })

        # Score should increase
        updated = client.get("/api/state").json()
        assert updated["poison_risk_score"] > initial_score
