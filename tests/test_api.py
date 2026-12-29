"""Automated API tests for the Pharmexa GP1 prototype."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "pharmexa"
    assert body["drugs_loaded"] >= 10


def test_index_serves_html() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "Pharmexa" in response.text
    assert "text/html" in response.headers["content-type"]


def test_list_drugs_and_search() -> None:
    all_resp = client.get("/api/drugs")
    assert all_resp.status_code == 200
    all_drugs = all_resp.json()
    assert len(all_drugs) >= 10

    filtered = client.get("/api/drugs", params={"q": "warfarin"})
    assert filtered.status_code == 200
    names = [item["name"] for item in filtered.json()]
    assert "Warfarin" in names


def test_major_interaction_detected_case_insensitive() -> None:
    response = client.post(
        "/api/interactions/check",
        json={"drugs": ["warfarin", "ASPIRIN"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["overall_risk"] == "major"
    assert body["total_pairs_checked"] == 1
    assert body["summary"]["major"] == 1
    assert len(body["interactions"]) == 1
    assert body["interactions"][0]["severity"] == "major"


def test_multiple_drugs_sorted_by_severity() -> None:
    response = client.post(
        "/api/interactions/check",
        json={"drugs": ["Warfarin", "Aspirin", "Paracetamol"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total_pairs_checked"] == 3
    assert body["summary"]["major"] == 1
    assert body["summary"]["minor"] == 1
    assert body["interactions"][0]["severity"] == "major"
    assert body["interactions"][1]["severity"] == "minor"


def test_no_interaction_pair() -> None:
    response = client.post(
        "/api/interactions/check",
        json={"drugs": ["Metformin", "Amoxicillin"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["overall_risk"] == "none"
    assert body["interactions"] == []
    assert body["total_pairs_checked"] == 1


def test_unknown_drug_reported_gracefully() -> None:
    response = client.post(
        "/api/interactions/check",
        json={"drugs": ["Sildenafil", "Nitroglycerin", "UnknownDrugXYZ"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["overall_risk"] == "major"
    assert "UnknownDrugXYZ" in body["unknown_drugs"]


def test_duplicates_deduplicated() -> None:
    response = client.post(
        "/api/interactions/check",
        json={"drugs": ["Warfarin", "warfarin", "Aspirin"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["checked_drugs"] == ["Warfarin", "Aspirin"]
    assert body["total_pairs_checked"] == 1


def test_requires_at_least_two_drugs() -> None:
    single = client.post("/api/interactions/check", json={"drugs": ["Warfarin"]})
    assert single.status_code == 422

    blank = client.post("/api/interactions/check", json={"drugs": ["   ", ""]})
    assert blank.status_code == 400
