from fastapi.testclient import TestClient

from app.main import app
from app.moderation.oop.engine import OOPModerator
from app.moderation.procedural.engine import procedural_moderate

client = TestClient(app)


def test_procedural_rejects_banned_words():
    result = procedural_moderate("This looks like scam content")
    assert result.status == "rejected"


def test_procedural_detects_repetition():
    result = procedural_moderate("wow wow wow wow this is suspicious")
    assert "repeated_tokens" in result.matched_rules


def test_oop_manual_review_for_link():
    result = OOPModerator().moderate("Read this at https://example.com")
    assert result.status == "manual_review"


def test_oop_approves_clean_text():
    result = OOPModerator().moderate("This is a normal educational message without abuse.")
    assert result.status == "approved"


def test_api_check_endpoint():
    response = client.post(
        "/api/v1/moderation/check",
        json={"text": "Clean helpful text for everyone", "engine_type": "procedural"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] in {"approved", "manual_review", "rejected"}
    assert payload["id"] > 0


def test_history_saved_and_returned():
    create = client.post(
        "/api/v1/moderation/check",
        json={"text": "visit www.example.com now", "engine_type": "oop"},
    )
    assert create.status_code == 200
    check_id = create.json()["id"]

    list_response = client.get("/api/v1/moderation/checks")
    assert list_response.status_code == 200
    assert any(item["id"] == check_id for item in list_response.json())

    details = client.get(f"/api/v1/moderation/checks/{check_id}")
    assert details.status_code == 200
    assert details.json()["id"] == check_id
