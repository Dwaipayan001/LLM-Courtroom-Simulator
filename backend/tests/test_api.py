from fastapi.testclient import TestClient

from courtroom.core.config import get_settings
from courtroom.main import create_app


def test_case_creation_and_lookup(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("COURTROOM_DATABASE_PATH", str(tmp_path / "api.db"))
    monkeypatch.setenv("COURTROOM_PROSECUTOR_MODEL", "test-prosecutor")
    monkeypatch.setenv("COURTROOM_DEFENCE_MODEL", "test-defence")
    monkeypatch.setenv("COURTROOM_CROSS_MODEL", "test-cross")
    monkeypatch.setenv("COURTROOM_JUDGE_MODEL", "test-judge")
    get_settings.cache_clear()
    app = create_app()

    with TestClient(app) as client:
        health = client.get("/health")
        models = client.get("/models")
        created = client.post(
            "/api/v1/cases",
            json={"question": "Can the executive impose this measure?", "max_rounds": 2},
        )
        fetched = client.get(f"/api/v1/cases/{created.json()['id']}")

    assert health.status_code == 200
    assert models.status_code == 200
    assert models.json() == {
        "prosecutor": "test-prosecutor",
        "defence": "test-defence",
        "cross_examiner": "test-cross",
        "judge": "test-judge",
    }
    assert created.status_code == 201
    assert created.json()["status"] == "pending"
    assert fetched.status_code == 200
    assert fetched.json()["question"] == "Can the executive impose this measure?"
    get_settings.cache_clear()
