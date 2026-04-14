from app.services.chat_simulator import load_prompts


def test_load_prompts_reads_doc_aligned_prompt_files() -> None:
    prompts = load_prompts()

    assert "You are **Daycapture**." in prompts.daycapture
    assert "You are **Knowledge**." in prompts.knowledge
    assert "Do not correct grammar directly." in prompts.daycapture
    assert "Silence is a valid output." in prompts.knowledge
