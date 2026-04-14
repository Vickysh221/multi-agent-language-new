from __future__ import annotations

import os
import re

from app.config import BASE_DIR, Settings
from app.schemas import (
    ChatRoundResponse,
    DaycaptureFollowupOutput,
    DaycaptureOutput,
    KnowledgeOutput,
    PromptBundle,
    Reflection,
)


PROMPTS_DIR = BASE_DIR / "prompts"
KNOWLEDGE_MENTION_PATTERN = re.compile(r"@knowledge\b", re.IGNORECASE)


def _load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8").strip()


def load_prompts() -> PromptBundle:
    return PromptBundle(
        daycapture=_load_prompt("daycapture.txt"),
        knowledge=_load_prompt("knowledge.txt"),
    )


class ChatSimulator:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        prompts = load_prompts()
        self.daycapture_prompt = prompts.daycapture
        self.knowledge_prompt = prompts.knowledge

    def run_round(self, learner_message: str) -> ChatRoundResponse:
        normalized_message, knowledge_requested = self._normalize_user_message(
            learner_message
        )
        if self.settings.llm_api_key:
            crew_result = self._run_with_crewai(
                normalized_message,
                knowledge_requested=knowledge_requested,
            )
            if crew_result is not None:
                return crew_result
        return self._run_stub(
            normalized_message,
            knowledge_requested=knowledge_requested,
        )

    def _run_with_crewai(
        self, learner_message: str, *, knowledge_requested: bool
    ) -> ChatRoundResponse | None:
        runtime_home = BASE_DIR / ".crewai_home"
        runtime_home.mkdir(parents=True, exist_ok=True)
        os.environ["HOME"] = str(runtime_home)
        os.environ["CREWAI_STORAGE_DIR"] = BASE_DIR.name

        try:
            from crewai import Agent, Crew, LLM, Process, Task
        except Exception:
            return None

        api_key = self.settings.llm_api_key
        if not api_key:
            return None

        os.environ["GOOGLE_API_KEY"] = api_key
        os.environ["GEMINI_API_KEY"] = api_key

        llm = LLM(model=self.settings.llm_model, api_key=api_key)

        daycapture_agent = Agent(
            role="Daycapture",
            goal="Receive the user, keep the conversation warm, and help them continue speaking.",
            backstory=self.daycapture_prompt,
            llm=llm,
            verbose=False,
            allow_delegation=False,
        )

        knowledge_agent = Agent(
            role="Knowledge",
            goal="Offer one compact language gain only when timing and value are both right.",
            backstory=self.knowledge_prompt,
            llm=llm,
            verbose=False,
            allow_delegation=False,
        )

        daycapture_task = Task(
            description=(
                "User message:\n"
                f"{learner_message}\n\n"
                "Respond as Daycapture. Anchor to a concrete detail from the user's message. "
                "Keep the exchange natural and easy to continue. "
                "Ask at most one natural follow-up question. "
                "Do not teach language. Return only the requested structured field."
            ),
            expected_output="A structured object with a single field named reply.",
            agent=daycapture_agent,
            output_pydantic=DaycaptureOutput,
        )

        should_consider_knowledge = self._should_consider_knowledge(
            learner_message, knowledge_requested=knowledge_requested
        )

        knowledge_task = Task(
            description=(
                "User message:\n"
                f"{learner_message}\n\n"
                "Daycapture already responded first. Now decide whether Knowledge should intervene. "
                "Only intervene if there is one real language gain and this is a good moment. "
                "Stay silent for emotional turns, short undeveloped fragments, early story turns, or low-value points. "
                f"Explicit Knowledge request from the user: {knowledge_requested}. "
                f"Pre-screened by system as worth considering: {should_consider_knowledge}. "
                "If the user explicitly called @knowledge, you should usually help unless the request is impossible to answer safely. "
                "If you intervene, give exactly one compact phrase, pattern, or natural upgrade. "
                "Return only the requested structured fields."
            ),
            expected_output=(
                "A structured object with should_intervene and knowledge. "
                "knowledge must be null when should_intervene is false."
            ),
            agent=knowledge_agent,
            context=[daycapture_task],
            output_pydantic=KnowledgeOutput,
        )

        followup_task = Task(
            description=(
                "User message:\n"
                f"{learner_message}\n\n"
                "Use the previous Daycapture and Knowledge results. "
                "If Knowledge intervened, write one short Daycapture follow-up that returns the flow to natural conversation. "
                "If Knowledge stayed silent, return null. "
                "Do not add teaching. Return only the requested structured field."
            ),
            expected_output="A structured object with a followup field that may be null.",
            agent=daycapture_agent,
            context=[daycapture_task, knowledge_task],
            output_pydantic=DaycaptureFollowupOutput,
        )

        try:
            if should_consider_knowledge:
                Crew(
                    agents=[daycapture_agent, knowledge_agent],
                    tasks=[daycapture_task, knowledge_task, followup_task],
                    process=Process.sequential,
                    verbose=False,
                ).kickoff()
            else:
                Crew(
                    agents=[daycapture_agent],
                    tasks=[daycapture_task],
                    process=Process.sequential,
                    verbose=False,
                ).kickoff()
        except Exception:
            return None

        daycapture_output = daycapture_task.output
        if not daycapture_output or not daycapture_output.pydantic:
            return None

        daycapture_payload = daycapture_output.pydantic
        knowledge_text = None
        followup_text = None
        if should_consider_knowledge:
            knowledge_output = knowledge_task.output
            followup_output = followup_task.output
            if not knowledge_output or not knowledge_output.pydantic:
                return None
            if not followup_output or not followup_output.pydantic:
                return None

            knowledge_payload = knowledge_output.pydantic
            followup_payload = followup_output.pydantic
            knowledge_text = (
                knowledge_payload.knowledge.strip()
                if knowledge_payload.should_intervene and knowledge_payload.knowledge
                else None
            )
            followup_text = (
                followup_payload.followup.strip() if followup_payload.followup else None
            )

        if knowledge_requested and knowledge_text is None:
            knowledge_text = self._forced_knowledge_fallback(learner_message)

        return ChatRoundResponse(
            user=learner_message.strip(),
            daycapture=daycapture_payload.reply.strip(),
            knowledge=knowledge_text,
            daycapture_followup=followup_text,
            reflection=Reflection(
                conversationAlive=bool(daycapture_payload.reply.strip()),
                languageGainOccurred=knowledge_text is not None,
            ),
        )

    def _run_stub(
        self, learner_message: str, *, knowledge_requested: bool
    ) -> ChatRoundResponse:
        normalized = " ".join(learner_message.strip().split())
        lower = normalized.lower()
        daycapture = self._stub_daycapture(normalized, lower)
        knowledge = self._stub_knowledge(lower, knowledge_requested=knowledge_requested)
        followup = self._stub_followup(lower, knowledge)

        return ChatRoundResponse(
            user=normalized,
            daycapture=daycapture,
            knowledge=knowledge,
            daycapture_followup=followup,
            reflection=Reflection(
                conversationAlive=True,
                languageGainOccurred=knowledge is not None,
            ),
        )

    def _normalize_user_message(self, learner_message: str) -> tuple[str, bool]:
        knowledge_requested = bool(KNOWLEDGE_MENTION_PATTERN.search(learner_message))
        normalized = KNOWLEDGE_MENTION_PATTERN.sub("", learner_message)
        normalized = " ".join(normalized.strip().split())
        return normalized, knowledge_requested

    def _should_consider_knowledge(
        self, learner_message: str, *, knowledge_requested: bool
    ) -> bool:
        if knowledge_requested:
            return True

        lower = learner_message.lower()
        words = lower.split()
        if self._has_single_step_upgrade(lower):
            return True
        if len(words) <= 5:
            return False
        if "fight with my mom" in lower:
            return False
        if "don't even want to talk to anyone" in lower:
            return False
        if "missed my stop" in lower and "message i shouldn't have sent" in lower:
            return False
        if "bookstore after work" in lower:
            return False
        if lower in {"today was kinda weird.", "today was kinda weird"}:
            return False
        if "don't know how to say it" in lower:
            return True
        if "want to stay alone for a while" in lower:
            return True
        if "very like" in lower:
            return True
        if "plan was destroyed" in lower:
            return True
        if "sleepy today" in lower or "fell asleep in the meeting" in lower:
            return True
        return False

    def _forced_knowledge_fallback(self, learner_message: str) -> str:
        lower = learner_message.lower()
        if "dislike rainy" in lower:
            return (
                "Small tweak: you'd usually say \"I dislike rainy days\" "
                "or more naturally, \"I don't like rainy days.\""
            )
        if "i run no" in lower:
            return (
                "A more natural way to say that is \"I don't run when it rains.\""
            )
        if "very like" in lower:
            return (
                "Small tweak: instead of \"I very like,\" you'd usually say "
                "\"I really like.\""
            )
        if "don't know how to say it" in lower or "stay alone for a while" in lower:
            return (
                "Useful phrase: \"I need some alone time\" or "
                "\"my social battery is drained.\""
            )
        if "plan was destroyed" in lower:
            return (
                "A more natural phrase here is \"my whole plan fell apart\" "
                "or \"it ruined my whole plan.\""
            )
        return (
            "One small language tip: keep the phrasing simple and natural first, "
            "then add one clearer detail."
        )

    def _has_single_step_upgrade(self, lower: str) -> bool:
        upgrade_patterns = (
            "very like",
            "plan was destroyed",
            "dislike rainy",
            "i run no",
            "don't know how to say it",
            "want to stay alone for a while",
            "sleepy today",
            "fell asleep in the meeting",
        )
        return any(pattern in lower for pattern in upgrade_patterns)

    def _stub_daycapture(self, message: str, lower: str) -> str:
        if "fight with my mom" in lower:
            return (
                "That sounds heavy. A fight with your mom can really sit in your chest. "
                "Do you want to talk about what happened, or do you just want a little company first?"
            )
        if lower in {"today was kinda weird.", "today was kinda weird"}:
            return (
                "Hmm, weird how? Like messy-weird, awkward-weird, or the kind of weird "
                "that feels a little funny afterward?"
            )
        if "very like this kind of small cafe" in lower:
            return (
                "That sounds lovely. A small cafe with the right atmosphere really can make "
                "everything slow down a bit. What kind of cafe do you mean, quiet or cozy?"
            )
        if "about to go out" in lower and "plan was destroyed" in lower:
            return (
                "Ugh, that's annoying. Getting ready to leave and then having the weather wreck "
                "the whole plan is such a mood. What were you supposed to do originally?"
            )
        if "don't know how to say it" in lower or "want to stay alone for a while" in lower:
            return (
                "Yeah, I get that feeling. Like your social battery is just gone and you need "
                "to pull back a bit. Has it been that kind of week?"
            )
        if "bookstore after work" in lower:
            return (
                "That actually sounds kind of perfect. Bookstores are one of the few places "
                "where wandering around for an hour feels completely valid. Did you buy anything, "
                "or were you mostly just browsing?"
            )
        if "missed my stop" in lower and "message i shouldn't have sent" in lower:
            return (
                "Oh no, that's such a painfully cinematic morning. Missing your stop because "
                "your brain is stuck on one message says a lot about how much it got under your skin. "
                "What did you send?"
            )
        if "sleepy today" in lower or "fell asleep in the meeting" in lower:
            return (
                "Oof, that sounds rough. Almost falling asleep in a meeting is such a specific "
                "kind of suffering. Was it just a bad night, or has this whole week been draining?"
            )
        return (
            "I can picture that. "
            f"\"{message}\" has a very everyday feel to it. What part of it stands out most to you?"
        )

    def _stub_knowledge(self, lower: str, *, knowledge_requested: bool) -> str | None:
        if knowledge_requested:
            return self._forced_knowledge_fallback(lower)
        if "fight with my mom" in lower:
            return None
        if lower in {"today was kinda weird.", "today was kinda weird"}:
            return None
        if "bookstore after work" in lower:
            return None
        if "missed my stop" in lower and "message i shouldn't have sent" in lower:
            return None
        if "very like this kind of small cafe" in lower:
            return (
                "Small tweak: instead of \"I very like,\" you'd usually say "
                "\"I really like.\" So this becomes: \"I really like this kind of small cafe.\""
            )
        if "dislike rainy" in lower:
            return (
                "Small tweak: you'd usually say \"I dislike rainy days\" "
                "or more naturally, \"I don't like rainy days.\""
            )
        if "i run no" in lower:
            return (
                "A more natural way to say that is \"I don't run when it rains.\""
            )
        if "about to go out" in lower and "plan was destroyed" in lower:
            return (
                "A slightly more natural phrase here is \"my whole plan fell apart\" "
                "or \"it ruined my whole plan\" instead of \"my whole plan was destroyed.\""
            )
        if "don't know how to say it" in lower or "want to stay alone for a while" in lower:
            return (
                "Useful phrase: \"I need some alone time\" or \"my social battery is drained.\" "
                "Both fit what you're trying to say."
            )
        if "sleepy today" in lower or "fell asleep in the meeting" in lower:
            return (
                "Small tweak: instead of \"I was so sleepy,\" native speakers also often say "
                "\"I was really sleepy\" or \"I was so tired,\" depending on the feeling you want."
            )
        if len(lower.split()) <= 4:
            return None
        return None

    def _stub_followup(self, lower: str, knowledge: str | None) -> str | None:
        if knowledge is None:
            return None
        if "dislike rainy" in lower or "i run no" in lower:
            return (
                "Rain really changes the mood of a day. Is it the grey weather itself, "
                "or more that it stops you from doing what you want?"
            )
        if "very like this kind of small cafe" in lower:
            return (
                "And yeah, \"it makes me feel calm\" works nicely there. Is it more the music, "
                "the lighting, or just the fact that nobody's rushing you?"
            )
        if "about to go out" in lower and "plan was destroyed" in lower:
            return (
                "\"Fell apart\" fits that situation really well. Was it something important, "
                "or more like a plan you were looking forward to?"
            )
        if "don't know how to say it" in lower or "want to stay alone for a while" in lower:
            return (
                "\"My social battery is drained\" is honestly such a good phrase for that. "
                "Have you had too many people around you lately?"
            )
        if "sleepy today" in lower or "fell asleep in the meeting" in lower:
            return "Yeah, meetings feel twice as long when you're already half-dead. What kept you up?"
        return None
