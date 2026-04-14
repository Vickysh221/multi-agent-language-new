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


def test_emotional_turn_keeps_knowledge_silent() -> None:
    result = make_simulator().run_round(
        "I had a fight with my mom today and now I don't even want to talk to anyone."
    )

    assert result.knowledge is None
    assert result.daycapture_followup is None
    assert result.reflection.conversationAlive is True
    assert result.reflection.languageGainOccurred is False


def test_short_fragment_does_not_trigger_teaching() -> None:
    result = make_simulator().run_round("Today was kinda weird.")

    assert result.knowledge is None
    assert "weird how" in result.daycapture.lower()
    assert result.reflection.languageGainOccurred is False


def test_complete_expression_can_get_one_light_upgrade() -> None:
    result = make_simulator().run_round(
        "I very like this kind of small cafe. It makes me feel calm."
    )

    assert result.knowledge is not None
    assert "i really like" in result.knowledge.lower()
    assert result.daycapture_followup is not None
    assert result.reflection.languageGainOccurred is True


def test_word_search_turn_gets_phrase_help() -> None:
    result = make_simulator().run_round(
        "I don't know how to say it... like when you are tired of people and want to stay alone for a while."
    )

    assert result.knowledge is not None
    assert (
        "alone time" in result.knowledge.lower()
        or "social battery" in result.knowledge.lower()
    )
    assert result.daycapture_followup is not None


def test_explicit_knowledge_mention_forces_intervention() -> None:
    result = make_simulator().run_round(
        "@knowledge Today was kinda weird."
    )

    assert result.user == "Today was kinda weird."
    assert result.knowledge is not None
    assert result.reflection.languageGainOccurred is True


def test_story_turn_without_mention_keeps_knowledge_silent() -> None:
    result = make_simulator().run_round(
        "This morning I missed my stop because I was thinking about a message I shouldn't have sent."
    )

    assert result.knowledge is None
    assert result.daycapture_followup is None


def test_short_but_clear_single_step_upgrade_can_trigger_knowledge() -> None:
    result = make_simulator().run_round("I dislike rainy. I run no.")

    assert result.knowledge is not None
    assert (
        "rainy days" in result.knowledge.lower()
        or "don't run when it rains" in result.knowledge.lower()
    )
    assert result.daycapture_followup is not None
