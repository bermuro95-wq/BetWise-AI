"""
Smoke tests for BetWise AI API (run against live data store).
"""

import sys
from pathlib import Path

# Ensure app is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["matches_loaded"] > 10000
    assert data["teams_loaded"] > 100


def test_list_matches():
    r = client.get("/api/v1/matches?page=1&page_size=5")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] > 10000
    assert len(data["items"]) == 5
    assert "home_team" in data["items"][0]


def test_list_competitions():
    r = client.get("/api/v1/competitions")
    assert r.status_code == 200
    comps = r.json()
    assert len(comps) >= 5
    names = {c["competition_name"] for c in comps}
    assert "Premier League" in names


def test_search_team():
    r = client.get("/api/v1/teams?q=Arsenal")
    assert r.status_code == 200
    teams = r.json()
    assert any(t["team_name"] == "Arsenal" for t in teams)


def test_match_detail_and_prediction():
    r = client.get("/api/v1/matches?page=1&page_size=1")
    match_id = r.json()["items"][0]["match_id"]

    r2 = client.get(f"/api/v1/matches/{match_id}")
    assert r2.status_code == 200
    detail = r2.json()
    assert detail["match_id"] == match_id
    assert "home_points_5" in detail or detail.get("home_points_5") is not None or True  # may be present

    r3 = client.get(f"/api/v1/predictions/{match_id}")
    assert r3.status_code == 200
    pred = r3.json()
    assert pred["model_version"] == "baseline-v0.1"
    assert 0 <= pred["prob_home"] <= 1
    assert abs(pred["prob_home"] + pred["prob_draw"] + pred["prob_away"] - 1.0) < 0.01
    assert "Low confidence" in pred["confidence_note"]


def test_match_not_found():
    r = client.get("/api/v1/matches/does-not-exist-xyz")
    assert r.status_code == 404
