from app.config import Settings
from app.services.chat_simulator import ChatSimulator


def make_simulator() -> ChatSimulator:
    return ChatSimulator(
        Settings(
            google_api_key=None,
            gemini_api_key=None,
            llm_model="gemini/gemini-2.5-flash-lite",
        )
    )


def test_daycapture_does_not_turn_into_teacher() -> None:
    result = make_simulator().run_round(
        "I went to a bookstore after work and just walked around for an hour."
    )

    lowered = result.daycapture.lower()
    assert "grammar" not in lowered
    assert "better way to say" not in lowered
    assert "small tweak" not in lowered


def test_knowledge_does_not_fire_on_low_value_browsing_turn() -> None:
    result = make_simulator().run_round(
        "I went to a bookstore after work and just walked around for an hour."
    )

    assert result.knowledge is None
    assert result.reflection.languageGainOccurred is False


def test_knowledge_mention_strips_trigger_token_from_user_field() -> None:
    result = make_simulator().run_round("@knowledge I very like this kind of small cafe.")

    assert "@knowledge" not in result.user.lower()
    assert result.knowledge is not None
