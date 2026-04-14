from fastapi.testclient import TestClient

import app.main as app_main


client = TestClient(app_main.app)


def test_temporal_shift_creates_new_active_anchor_instead_of_old_topic_hijack() -> None:
    user_id = "dialogue-user-1"
    date_key = "2026-04-16"

    first = client.post(
        "/api/chat/round",
        json={
            "user_id": user_id,
            "date_key": date_key,
            "message": "I went to flamenco class after work and it felt intense.",
        },
    )
    second = client.post(
        "/api/chat/round",
        json={
            "user_id": user_id,
            "date_key": date_key,
            "message": "After that I ate pizza and finally felt calm.",
        },
    )

    assert first.status_code == 200
    assert second.status_code == 200

    first_payload = first.json()
    second_payload = second.json()
    assert first_payload["debug"]["active_anchor_id"] != second_payload["debug"]["active_anchor_id"]
    assert second_payload["debug"]["route_action"] == "BRANCH"
    assert "pizza" in second_payload["daycapture"].lower() or "calm" in second_payload["daycapture"].lower()


def test_frontier_turn_index_increases_across_same_day_dialogue() -> None:
    user_id = "dialogue-user-2"
    date_key = "2026-04-16"

    first = client.post(
        "/api/chat/round",
        json={"user_id": user_id, "date_key": date_key, "message": "I walked home slowly and felt tired."},
    )
    second = client.post(
        "/api/chat/round",
        json={"user_id": user_id, "date_key": date_key, "message": "Then I made coffee at home."},
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["debug"]["frontier"]["turn_index"] == 1
    assert second.json()["debug"]["frontier"]["turn_index"] == 2
