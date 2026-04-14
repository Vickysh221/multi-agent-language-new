from fastapi.testclient import TestClient

import app.main as app_main


client = TestClient(app_main.app)


def test_daycapture_keeps_main_route_ownership_without_teaching_surface() -> None:
    response = client.post(
        "/api/chat/round",
        json={
            "user_id": "failure-user-1",
            "date_key": "2026-04-17",
            "message": "I went to a bookstore after work and just walked around for an hour.",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    lowered = payload["daycapture"].lower()
    assert "grammar" not in lowered
    assert "better way to say" not in lowered
    assert "small tweak" not in lowered
    assert payload["knowledge"] is None


def test_recent_turn_quotes_stay_bounded_support_only() -> None:
    response = client.post(
        "/api/chat/round",
        json={
            "user_id": "failure-user-2",
            "date_key": "2026-04-17",
            "message": "Cafe. Calm.",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    quotes = payload["debug"]["memory_pack"]["recent_turn_quotes"]
    assert len(quotes) <= 1
    assert payload["debug"]["memory_pack"]["active_anchor"] is not None


def test_frontier_response_never_embeds_anchor_map_inside_frontier() -> None:
    user_id = "failure-user-3"
    date_key = "2026-04-17"

    client.post(
        "/api/chat/round",
        json={"user_id": user_id, "date_key": date_key, "message": "I had coffee at a cafe."},
    )
    response = client.get(
        "/api/daycapture/frontier",
        params={"user_id": user_id, "date_key": date_key},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["frontier"] is not None
    assert "anchors" not in payload["frontier"]
