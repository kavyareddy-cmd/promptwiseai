# tests/test_api.py

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from backend.database import db
from backend import main
from backend.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", str(tmp_path / "api_test.db"))
    db.initialize_database()
    with TestClient(app) as c:
        yield c


def test_health_and_frontend_routes(client):
    r_root = client.get("/")
    r_css = client.get("/static/styles.css")
    r_js = client.get("/static/app.js")
    r_info = client.get("/api/info")
    r_health = client.get("/health")
    assert r_root.status_code == 200
    assert "PromptWiseAI" in r_root.text
    assert "Turn rough ideas into A+ AI prompts" in r_root.text
    assert 'id="rough-prompt"' in r_root.text
    assert r_css.status_code == 200
    assert r_js.status_code == 200
    assert r_info.status_code == 200
    assert r_health.status_code == 200
    assert r_health.json() == {"status": "ok"}
    assert client.get("/favicon.ico").status_code == 204


def test_optimize_endpoint_full_flow(client):
    resp = client.post(
        "/optimize",
        json={
            "prompt": "explain binary search in python",
            "domain": "Auto",
            "student_level": "Beginner",
            "output_style": "Code + Walkthrough",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["domain"] == "Coding"
    assert data["original_score"] < data["optimized_score"]
    assert data["improvement"] > 0
    assert any("programming language" in s.lower() for s in data["suggestions"])

    # Verify persisted to SQLite history
    hist = client.get("/history")
    assert hist.status_code == 200
    assert hist.json()["count"] == 1


def test_optimize_rejects_blank_prompt(client):
    resp = client.post("/optimize", json={"prompt": "   ", "domain": "General"})
    assert resp.status_code == 422


def test_history_delete_and_clear(client):
    r1 = client.post("/optimize", json={"prompt": "explain dna", "domain": "Education"})
    rec_id = r1.json()["id"]

    del_resp = client.delete(f"/history/{rec_id}")
    assert del_resp.status_code == 200

    clear_resp = client.delete("/history")
    assert clear_resp.status_code == 200
    assert client.get("/history").json()["count"] == 0


def test_root_health_and_favicon_survive_database_startup_failure(monkeypatch, caplog):
    def fail_database_initialization():
        raise OSError("database unavailable")

    monkeypatch.setattr(main, "initialize_database", fail_database_initialization)

    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        assert client.get("/health").json() == {"status": "ok"}
        assert client.get("/favicon.ico").status_code == 204

    assert "Database initialization failed" in caplog.text
