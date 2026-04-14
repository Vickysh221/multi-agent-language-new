from fastapi.testclient import TestClient

import app.main as app_main
from app.config import Settings


app = app_main.app
client = TestClient(app)


def test_healthcheck() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_round_stub_response_shape(monkeypatch) -> None:
    monkeypatch.setattr(
        app_main,
        "get_settings",
        lambda: Settings(
            google_api_key=None,
            gemini_api_key=None,
            llm_model="gemini/gemini-2.5-flash-lite",
        ),
    )

    response = client.post(
        "/api/chat/round",
        json={"message": "I very like this kind of small cafe. It makes me feel calm."},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["user"] == "I very like this kind of small cafe. It makes me feel calm."
    assert payload["daycapture"]
    assert payload["knowledge"] is not None
    assert payload["daycapture_followup"] is not None
    assert payload["reflection"]["conversationAlive"] is True
    assert payload["reflection"]["languageGainOccurred"] is True
