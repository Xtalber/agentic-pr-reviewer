"""Unit and integration tests for Agentic PR Reviewer."""
from fastapi.testclient import TestClient
from src.agents import ReviewCoordinator
from src.api import app

client = TestClient(app)


def test_coordinator_catches_security_and_bare_except():
    bad_code = "api_key = 'sk-1234567890'\ndef f(x):\n    try:\n        return eval(x)\n    except:\n        return None\n"
    res = ReviewCoordinator().review(bad_code)
    assert res["approved"] is False
    agents = {f["agent"] for f in res["findings"]}
    assert "SecurityAgent" in agents
    assert "MaintainabilityAgent" in agents


def test_api_review_and_history():
    good_code = 'def add(a: int, b: int) -> int:\n    """Add two integers."""\n    return a + b\n'
    r = client.post("/api/v1/review", json={"repo": "Xtalber/demo", "pr_id": "PR-12", "code": good_code})
    assert r.status_code == 200
    assert r.json()["approved"] is True
    assert client.get("/api/v1/reviews").status_code == 200
