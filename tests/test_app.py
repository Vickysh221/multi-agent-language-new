from fastapi.testclient import TestClient

import app.main as app_main


app = app_main.app
client = TestClient(app)


def test_healthcheck() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_round_runs_minimal_daycapture_turn() -> None:
    response = client.post(
        "/api/chat/round",
        json={
            "user_id": "stage-user-1",
            "date_key": "2026-04-15",
            "message": "I went to a bookstore after work and just walked around for an hour.",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["user"] == "I went to a bookstore after work and just walked around for an hour."
    assert payload["daycapture"]
    assert payload["knowledge"] is None
    assert payload["daycapture_followup"] is None
    assert payload["reflection"]["conversationAlive"] is True
    assert payload["reflection"]["languageGainOccurred"] is False
    assert payload["debug"]["route_action"] in {"CONTINUE", "BRANCH", "SHIFT_UP", "REOPEN", "CLOSE", "META"}
    assert payload["debug"]["frontier"]["turn_index"] == 1


def test_frontier_endpoint_reads_written_state() -> None:
    user_id = "stage-user-2"
    date_key = "2026-04-15"

    client.post(
        "/api/chat/round",
        json={
            "user_id": user_id,
            "date_key": date_key,
            "message": "I had coffee at a cafe after work and felt calm.",
        },
    )

    response = client.get(
        "/api/daycapture/frontier",
        params={"user_id": user_id, "date_key": date_key},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["frontier"] is not None
    assert payload["frontier"]["active_anchor_id"] is not None
    assert len(payload["anchors"]) >= 1
