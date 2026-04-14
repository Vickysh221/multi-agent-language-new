from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field

from app.config import Settings


def utc_now() -> datetime:
    return datetime.now(UTC)


def default_date_key(now: datetime | None = None) -> str:
    return (now or utc_now()).date().isoformat()


def make_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


STOPWORDS = {
    "the",
    "and",
    "that",
    "this",
    "with",
    "have",
    "just",
    "really",
    "very",
    "from",
    "your",
    "after",
    "before",
    "then",
    "later",
    "today",
    "went",
    "felt",
    "like",
    "kind",
    "work",
}

ACTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("eat", re.compile(r"\b(eat|ate|pizza|dinner|lunch|breakfast|coffee|cafe)\b", re.I)),
    ("dance", re.compile(r"\b(flamenco|dance|danced|class)\b", re.I)),
    ("walk", re.compile(r"\b(walk|walked|stroll|strolled)\b", re.I)),
    ("run", re.compile(r"\b(run|ran|jog|jogged)\b", re.I)),
    ("work", re.compile(r"\b(work|worked|meeting|office)\b", re.I)),
    ("shop", re.compile(r"\b(bookstore|shop|bought|store)\b", re.I)),
    ("rest", re.compile(r"\b(rest|rested|sleep|slept|nap)\b", re.I)),
]
PLACE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("cafe", re.compile(r"\b(cafe|coffee shop)\b", re.I)),
    ("bookstore", re.compile(r"\b(bookstore|book shop)\b", re.I)),
    ("office", re.compile(r"\b(office|meeting room)\b", re.I)),
    ("home", re.compile(r"\b(home|house|apartment)\b", re.I)),
]
FEELING_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("calm", re.compile(r"\b(calm|peaceful|relaxed)\b", re.I)),
    ("tired", re.compile(r"\b(tired|exhausted|sleepy)\b", re.I)),
    ("happy", re.compile(r"\b(happy|glad|good)\b", re.I)),
    ("frustrated", re.compile(r"\b(frustrated|annoyed|upset)\b", re.I)),
]
TEMPORAL_SHIFT_PATTERN = re.compile(
    r"\b(after|afterwards|then|later|after that|eventually|danach|später|然后|后来)\b",
    re.I,
)
REOPEN_PATTERN = re.compile(r"\b(remember|earlier|before that|back to)\b", re.I)


class IncomingTurn(BaseModel):
    turn_id: str
    user_id: str
    date_key: str
    stage: Literal["daytime-capture"] = "daytime-capture"
    message_id: str
    user_text: str
    created_at: datetime
    request_meta: dict[str, Any] | None = None


class EventFrameDraft(BaseModel):
    utterance: str
    action: str | None = None
    people: list[str] = Field(default_factory=list)
    place: str | None = None
    time: str | None = None
    feeling: list[str] = Field(default_factory=list)
    purpose: str | None = None
    outcome: str | None = None
    focus_tail: str | None = None
    branch_candidate_action: str | None = None
    confidence: float = 0.0


class AnchorRouteDecision(BaseModel):
    action: Literal["CONTINUE", "BRANCH", "SHIFT_UP", "REOPEN", "CLOSE", "META"]
    target_anchor_id: str | None = None
    relation_to_prev: Literal["after", "before", "because", "contrast", "continuation"] | None = None
    reason: str


class NextMove(BaseModel):
    type: Literal["continue", "soft_close", "pivot", "reopen"]
    reason: str
    target_anchor_id: str | None = None


class SourceRef(BaseModel):
    source_type: Literal["message", "diary", "knowledge", "word"]
    source_id: str
    stage: str | None = None
    excerpt: str | None = None
    created_at: datetime


class EventAnchorSlots(BaseModel):
    action: str | None = None
    people: list[str] = Field(default_factory=list)
    place: str | None = None
    time: str | None = None
    feeling: list[str] = Field(default_factory=list)
    purpose: str | None = None
    outcome: str | None = None


class EventAnchorEntities(BaseModel):
    people: list[str] = Field(default_factory=list)
    places: list[str] = Field(default_factory=list)
    objects: list[str] = Field(default_factory=list)
    activities: list[str] = Field(default_factory=list)


class EventAnchorRecord(BaseModel):
    anchor_id: str
    user_id: str
    scope: Literal["moment", "episode", "thread"] = "moment"
    anchor_date: str
    title: str
    summary: str
    relation_to_prev: str | None = None
    parent_anchor_id: str | None = None
    linked_thread_ids: list[str] = Field(default_factory=list)
    slots: EventAnchorSlots
    entities: EventAnchorEntities
    tags: list[str] = Field(default_factory=list)
    source_refs: list[SourceRef] = Field(default_factory=list)
    coverage_score: float = 0.0
    saturation_score: float = 0.0
    salience_score: float = 0.55
    reusability_score: float = 0.55
    turn_count: int = 1
    follow_up_count: int = 0
    probe_budget_remaining: int = 2
    recall_count: int = 0
    linked_knowledge_ids: list[str] = Field(default_factory=list)
    linked_word_ids: list[str] = Field(default_factory=list)
    linked_grammar_point_ids: list[str] = Field(default_factory=list)
    status: Literal["active", "parked", "revisitable", "closed", "archived"] = "active"
    created_at: datetime
    updated_at: datetime


class SessionFrontierRecord(BaseModel):
    frontier_id: str
    user_id: str
    date_key: str
    stage: Literal["daytime-capture"] = "daytime-capture"
    active_anchor_id: str | None = None
    parked_anchor_ids: list[str] = Field(default_factory=list)
    revisit_anchor_ids: list[str] = Field(default_factory=list)
    target_coverage_count: int = 3
    turn_index: int = 0
    updated_at: datetime


class LifeMemoryPack(BaseModel):
    active_anchor: EventAnchorRecord | None = None
    supporting_anchor: EventAnchorRecord | None = None
    recent_turn_quotes: list[str] = Field(default_factory=list, max_length=1)
    retrieval_reason_codes: list[str] = Field(default_factory=list)


class DayCaptureReplyDraft(BaseModel):
    reply_text: str
    references_active_anchor: bool
    question_count: int
    used_memory_pack_items: list[str] = Field(default_factory=list)


class DayCaptureTurnRecord(BaseModel):
    turn_id: str
    user_id: str
    date_key: str
    stage: Literal["daytime-capture"] = "daytime-capture"
    user_message_id: str
    agent_message_id: str
    user_text: str
    agent_text: str
    event_frame: EventFrameDraft
    route_decision: AnchorRouteDecision
    active_anchor_id: str | None = None
    next_move: NextMove
    life_memory_pack: LifeMemoryPack
    mutated_anchor_ids: list[str] = Field(default_factory=list)
    created_at: datetime


class FrontendRoundResult(BaseModel):
    user: str
    daycapture: str
    knowledge: str | None = None
    daycapture_followup: str | None = None
    conversation_alive: bool
    language_gain_occurred: bool = False
    route_action: str
    next_move: str
    active_anchor_id: str | None = None
    mutated_anchor_ids: list[str] = Field(default_factory=list)
    memory_pack: LifeMemoryPack
    frontier: SessionFrontierRecord


class EventFrameTool:
    def build(self, user_text: str) -> EventFrameDraft:
        normalized = " ".join(user_text.strip().split())
        lowered = normalized.lower()
        action = None
        for candidate, pattern in ACTION_PATTERNS:
            if pattern.search(normalized):
                action = candidate
                break

        place = None
        for candidate, pattern in PLACE_PATTERNS:
            if pattern.search(normalized):
                place = candidate
                break

        feelings = [name for name, pattern in FEELING_PATTERNS if pattern.search(normalized)]
        tokens = re.findall(r"[A-Za-z][A-Za-z'-]+", normalized)
        useful = [
            token.lower()
            for token in tokens
            if token.lower() not in STOPWORDS and len(token) > 2
        ]
        focus_tail = " ".join(useful[-4:]) if useful else None
        branch_candidate_action = action if TEMPORAL_SHIFT_PATTERN.search(lowered) else None
        confidence = 0.3
        if action:
            confidence += 0.25
        if place:
            confidence += 0.15
        if feelings:
            confidence += 0.15
        if focus_tail:
            confidence += 0.1

        entities = [token.lower() for token in useful[:6]]
        return EventFrameDraft(
            utterance=normalized,
            action=action,
            place=place,
            feeling=feelings[:3],
            focus_tail=focus_tail,
            branch_candidate_action=branch_candidate_action,
            confidence=min(confidence, 0.95),
            people=[],
            purpose=None,
            outcome=None,
            time="later" if TEMPORAL_SHIFT_PATTERN.search(lowered) else None,
        )


class AnchorRoutingTool:
    def decide(
        self,
        frame: EventFrameDraft,
        frontier: SessionFrontierRecord | None,
        active_anchor: EventAnchorRecord | None,
    ) -> AnchorRouteDecision:
        if active_anchor is None:
            return AnchorRouteDecision(
                action="CONTINUE",
                reason="no_active_anchor",
                relation_to_prev=None,
            )
        if REOPEN_PATTERN.search(frame.utterance) and frontier and frontier.parked_anchor_ids:
            return AnchorRouteDecision(
                action="REOPEN",
                target_anchor_id=frontier.parked_anchor_ids[0],
                reason="explicit_reopen_signal",
                relation_to_prev="continuation",
            )
        if (
            frame.branch_candidate_action
            and frame.branch_candidate_action != active_anchor.slots.action
        ):
            return AnchorRouteDecision(
                action="BRANCH",
                reason="temporal_shift_with_new_action",
                relation_to_prev="after",
            )
        return AnchorRouteDecision(
            action="CONTINUE",
            reason="stay_on_current_anchor",
            relation_to_prev="continuation",
        )


class EventAnchorRepo:
    def __init__(self) -> None:
        self._records: dict[str, EventAnchorRecord] = {}
        self._by_user: dict[tuple[str, str], list[str]] = {}

    def list_by_user_date(self, user_id: str, date_key: str) -> list[EventAnchorRecord]:
        ids = self._by_user.get((user_id, date_key), [])
        return [self._records[anchor_id] for anchor_id in ids]

    def get(self, anchor_id: str | None) -> EventAnchorRecord | None:
        if not anchor_id:
            return None
        return self._records.get(anchor_id)

    def upsert_from_frame(
        self,
        *,
        user_id: str,
        date_key: str,
        turn_id: str,
        frame: EventFrameDraft,
        route_decision: AnchorRouteDecision,
        active_anchor: EventAnchorRecord | None,
    ) -> tuple[EventAnchorRecord, list[str]]:
        now = utc_now()
        mutated: list[str] = []
        if active_anchor is None or route_decision.action == "BRANCH":
            if active_anchor is not None:
                active_anchor.status = "parked"
                active_anchor.updated_at = now
                self._records[active_anchor.anchor_id] = active_anchor
                mutated.append(active_anchor.anchor_id)
            created = self._create_anchor(user_id, date_key, turn_id, frame, route_decision, now)
            self._records[created.anchor_id] = created
            self._by_user.setdefault((user_id, date_key), []).append(created.anchor_id)
            mutated.append(created.anchor_id)
            return created, mutated

        updated = active_anchor.model_copy(deep=True)
        updated.turn_count += 1
        updated.updated_at = now
        updated.slots.action = frame.action or updated.slots.action
        updated.slots.place = frame.place or updated.slots.place
        updated.slots.time = frame.time or updated.slots.time
        updated.slots.feeling = list(dict.fromkeys([*updated.slots.feeling, *frame.feeling]))
        updated.tags = list(dict.fromkeys([*updated.tags, *self._tags_for_frame(frame)]))[:8]
        updated.entities.objects = list(
            dict.fromkeys([*updated.entities.objects, *(frame.focus_tail or "").split()])
        )[:8]
        updated.follow_up_count += 1
        updated.probe_budget_remaining = max(updated.probe_budget_remaining - 1, 0)
        updated.coverage_score = self._coverage_score(updated)
        updated.saturation_score = self._saturation_score(updated, frame)
        updated.title = self._anchor_title(frame, updated)
        updated.summary = self._anchor_summary(frame, updated)
        self._records[updated.anchor_id] = updated
        mutated.append(updated.anchor_id)
        return updated, mutated

    def _create_anchor(
        self,
        user_id: str,
        date_key: str,
        turn_id: str,
        frame: EventFrameDraft,
        route_decision: AnchorRouteDecision,
        now: datetime,
    ) -> EventAnchorRecord:
        anchor = EventAnchorRecord(
            anchor_id=make_id("anchor"),
            user_id=user_id,
            anchor_date=date_key,
            title=self._anchor_title(frame, None),
            summary=self._anchor_summary(frame, None),
            relation_to_prev=route_decision.relation_to_prev,
            slots=EventAnchorSlots(
                action=frame.action,
                people=frame.people,
                place=frame.place,
                time=frame.time,
                feeling=frame.feeling,
                purpose=frame.purpose,
                outcome=frame.outcome,
            ),
            entities=EventAnchorEntities(
                people=frame.people,
                places=[frame.place] if frame.place else [],
                objects=(frame.focus_tail or "").split()[:4],
                activities=[frame.action] if frame.action else [],
            ),
            tags=self._tags_for_frame(frame),
            source_refs=[
                SourceRef(
                    source_type="message",
                    source_id=turn_id,
                    stage="daytime-capture",
                    excerpt=self._clip(frame.utterance, 100),
                    created_at=now,
                )
            ],
            coverage_score=0.0,
            saturation_score=0.0,
            created_at=now,
            updated_at=now,
        )
        anchor.coverage_score = self._coverage_score(anchor)
        anchor.saturation_score = self._saturation_score(anchor, frame)
        return anchor

    def _anchor_title(self, frame: EventFrameDraft, anchor: EventAnchorRecord | None) -> str:
        action = frame.action or (anchor.slots.action if anchor else None)
        place = frame.place or (anchor.slots.place if anchor else None)
        if action and place:
            return f"{action} @ {place}"
        if action and frame.focus_tail:
            return f"{action} {frame.focus_tail}".strip()
        if action:
            return action
        return frame.focus_tail or (anchor.title if anchor else "daily moment")

    def _anchor_summary(self, frame: EventFrameDraft, anchor: EventAnchorRecord | None) -> str:
        summary = frame.utterance.strip()
        if len(summary) > 140:
            summary = f"{summary[:137]}..."
        if summary:
            return summary
        return anchor.summary if anchor else "daily moment"

    def _tags_for_frame(self, frame: EventFrameDraft) -> list[str]:
        values = [frame.action or "", frame.place or "", *(frame.feeling or []), frame.focus_tail or ""]
        tags: list[str] = []
        for value in values:
            for token in re.findall(r"[A-Za-z][A-Za-z'-]+", value):
                lowered = token.lower()
                if lowered not in STOPWORDS and lowered not in tags:
                    tags.append(lowered)
        return tags[:8]

    def _coverage_score(self, anchor: EventAnchorRecord) -> float:
        score = 0.15
        if anchor.slots.action:
            score += 0.35
        if anchor.slots.place or anchor.slots.people:
            score += 0.2
        if anchor.slots.feeling:
            score += 0.15
        if anchor.summary:
            score += 0.15
        return min(score, 1.0)

    def _saturation_score(self, anchor: EventAnchorRecord, frame: EventFrameDraft) -> float:
        score = 0.0
        if anchor.turn_count >= 3:
            score += 0.35
        if anchor.follow_up_count >= 2:
            score += 0.2
        if frame.action == anchor.slots.action and not frame.place and not frame.feeling:
            score += 0.2
        if anchor.coverage_score >= 0.7:
            score += 0.1
        return min(score, 1.0)

    def _clip(self, text: str, max_len: int) -> str:
        return text if len(text) <= max_len else f"{text[: max_len - 3]}..."


class FrontierRepo:
    def __init__(self) -> None:
        self._records: dict[tuple[str, str], SessionFrontierRecord] = {}

    def get(self, user_id: str, date_key: str) -> SessionFrontierRecord | None:
        return self._records.get((user_id, date_key))

    def save(self, frontier: SessionFrontierRecord) -> SessionFrontierRecord:
        frontier.updated_at = utc_now()
        self._records[(frontier.user_id, frontier.date_key)] = frontier
        return frontier


class TurnRecordRepo:
    def __init__(self) -> None:
        self._records: dict[tuple[str, str], list[DayCaptureTurnRecord]] = {}

    def list(self, user_id: str, date_key: str) -> list[DayCaptureTurnRecord]:
        return list(self._records.get((user_id, date_key), []))

    def append(self, turn: DayCaptureTurnRecord) -> DayCaptureTurnRecord:
        self._records.setdefault((turn.user_id, turn.date_key), []).append(turn)
        return turn


class FrontierUpdateTool:
    def update(
        self,
        *,
        user_id: str,
        date_key: str,
        frontier: SessionFrontierRecord | None,
        active_anchor: EventAnchorRecord | None,
        updated_anchor: EventAnchorRecord,
        mutated_anchor_ids: list[str],
        route_decision: AnchorRouteDecision,
    ) -> tuple[SessionFrontierRecord, NextMove]:
        next_frontier = frontier.model_copy(deep=True) if frontier else SessionFrontierRecord(
            frontier_id=make_id("frontier"),
            user_id=user_id,
            date_key=date_key,
            updated_at=utc_now(),
        )
        next_frontier.turn_index += 1

        if route_decision.action == "BRANCH" and active_anchor is not None:
            if active_anchor.anchor_id not in next_frontier.parked_anchor_ids:
                next_frontier.parked_anchor_ids.append(active_anchor.anchor_id)
        if route_decision.action == "REOPEN" and route_decision.target_anchor_id:
            next_frontier.parked_anchor_ids = [
                anchor_id
                for anchor_id in next_frontier.parked_anchor_ids
                if anchor_id != route_decision.target_anchor_id
            ]
        next_frontier.active_anchor_id = updated_anchor.anchor_id

        if updated_anchor.saturation_score > 0.7:
            next_move = NextMove(
                type="soft_close",
                reason="saturated_anchor",
                target_anchor_id=updated_anchor.anchor_id,
            )
            if updated_anchor.anchor_id not in next_frontier.revisit_anchor_ids:
                next_frontier.revisit_anchor_ids.append(updated_anchor.anchor_id)
        else:
            next_move = NextMove(
                type="continue",
                reason="follow_current_anchor",
                target_anchor_id=updated_anchor.anchor_id,
            )
        return next_frontier, next_move


class LifeMemoryRetrievalTool:
    def build_pack(
        self,
        *,
        incoming_turn: IncomingTurn,
        frontier: SessionFrontierRecord,
        anchor_repo: EventAnchorRepo,
    ) -> LifeMemoryPack:
        active_anchor = anchor_repo.get(frontier.active_anchor_id)
        supporting_anchor = None
        for anchor_id in frontier.parked_anchor_ids[:1]:
            candidate = anchor_repo.get(anchor_id)
            if candidate is not None:
                supporting_anchor = candidate
                break

        quotes: list[str] = []
        reasons = ["active_anchor_priority"]
        if active_anchor is not None and len(active_anchor.summary) < 30:
            excerpt = None
            if active_anchor.source_refs:
                excerpt = active_anchor.source_refs[-1].excerpt
            candidate_quote = excerpt or incoming_turn.user_text
            quotes = [candidate_quote[:100]]
            reasons.append("active_anchor_summary_insufficient")

        if supporting_anchor is not None:
            reasons.append("bounded_supporting_anchor")

        return LifeMemoryPack(
            active_anchor=active_anchor,
            supporting_anchor=supporting_anchor,
            recent_turn_quotes=quotes[:1],
            retrieval_reason_codes=reasons,
        )


class DayCaptureAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def generate(
        self,
        *,
        incoming_turn: IncomingTurn,
        memory_pack: LifeMemoryPack,
        next_move: NextMove,
    ) -> DayCaptureReplyDraft:
        user_text = incoming_turn.user_text.strip()
        active_anchor = memory_pack.active_anchor
        detail = None
        if active_anchor is not None:
            detail = active_anchor.summary
        elif memory_pack.recent_turn_quotes:
            detail = memory_pack.recent_turn_quotes[0]
        else:
            detail = user_text

        clipped_detail = detail if len(detail) <= 72 else f"{detail[:69]}..."
        opener = self._pick_opener(user_text, clipped_detail)
        question = self._pick_question(next_move, active_anchor)
        reply = f"{opener} {question}".strip()
        return DayCaptureReplyDraft(
            reply_text=reply,
            references_active_anchor=active_anchor is not None,
            question_count=1 if "?" in reply else 0,
            used_memory_pack_items=[
                item
                for item, present in {
                    "active_anchor": active_anchor is not None,
                    "supporting_anchor": memory_pack.supporting_anchor is not None,
                    "recent_turn_quote": bool(memory_pack.recent_turn_quotes),
                }.items()
                if present
            ],
        )

    def _pick_opener(self, user_text: str, detail: str) -> str:
        lowered = user_text.lower()
        if any(word in lowered for word in ("calm", "relaxed", "peaceful")):
            return f"That calm part stands out to me, especially {detail}."
        if any(word in lowered for word in ("pizza", "cafe", "coffee")):
            return f"I can picture that shift clearly in {detail}."
        if any(word in lowered for word in ("bookstore", "book")):
            return f"That feels like a very concrete moment: {detail}."
        return f"I'm with you on {detail}."

    def _pick_question(
        self, next_move: NextMove, active_anchor: EventAnchorRecord | None
    ) -> str:
        if next_move.type == "soft_close":
            return "What feels like the next small part of the day after that?"
        if active_anchor and active_anchor.slots.feeling:
            return "What part of that feeling stayed with you the most?"
        return "What happened next there?"


@dataclass
class DayCaptureCoreStores:
    frontier_repo: FrontierRepo
    anchor_repo: EventAnchorRepo
    turn_repo: TurnRecordRepo


class DayCaptureFlowRunner:
    def __init__(self, settings: Settings, stores: DayCaptureCoreStores) -> None:
        self.settings = settings
        self.stores = stores
        self.event_frame_tool = EventFrameTool()
        self.anchor_routing_tool = AnchorRoutingTool()
        self.frontier_update_tool = FrontierUpdateTool()
        self.life_memory_retrieval_tool = LifeMemoryRetrievalTool()
        self.daycapture_agent = DayCaptureAgent(settings)

    def run_round(
        self,
        *,
        user_id: str,
        message: str,
        date_key: str | None = None,
    ) -> FrontendRoundResult:
        resolved_date_key = date_key or default_date_key()
        incoming_turn = IncomingTurn(
            turn_id=make_id("turn"),
            user_id=user_id,
            date_key=resolved_date_key,
            message_id=make_id("msg-user"),
            user_text=" ".join(message.strip().split()),
            created_at=utc_now(),
        )
        frontier = self.stores.frontier_repo.get(user_id, resolved_date_key)
        active_anchor = self.stores.anchor_repo.get(frontier.active_anchor_id if frontier else None)
        event_frame = self.event_frame_tool.build(incoming_turn.user_text)
        route_decision = self.anchor_routing_tool.decide(event_frame, frontier, active_anchor)
        updated_anchor, mutated_anchor_ids = self.stores.anchor_repo.upsert_from_frame(
            user_id=user_id,
            date_key=resolved_date_key,
            turn_id=incoming_turn.message_id,
            frame=event_frame,
            route_decision=route_decision,
            active_anchor=active_anchor,
        )
        next_frontier, next_move = self.frontier_update_tool.update(
            user_id=user_id,
            date_key=resolved_date_key,
            frontier=frontier,
            active_anchor=active_anchor,
            updated_anchor=updated_anchor,
            mutated_anchor_ids=mutated_anchor_ids,
            route_decision=route_decision,
        )
        self.stores.frontier_repo.save(next_frontier)
        memory_pack = self.life_memory_retrieval_tool.build_pack(
            incoming_turn=incoming_turn,
            frontier=next_frontier,
            anchor_repo=self.stores.anchor_repo,
        )
        daycapture_reply = self.daycapture_agent.generate(
            incoming_turn=incoming_turn,
            memory_pack=memory_pack,
            next_move=next_move,
        )
        turn_record = DayCaptureTurnRecord(
            turn_id=incoming_turn.turn_id,
            user_id=user_id,
            date_key=resolved_date_key,
            user_message_id=incoming_turn.message_id,
            agent_message_id=make_id("msg-agent"),
            user_text=incoming_turn.user_text,
            agent_text=daycapture_reply.reply_text,
            event_frame=event_frame,
            route_decision=route_decision,
            active_anchor_id=next_frontier.active_anchor_id,
            next_move=next_move,
            life_memory_pack=memory_pack,
            mutated_anchor_ids=mutated_anchor_ids,
            created_at=utc_now(),
        )
        self.stores.turn_repo.append(turn_record)
        return FrontendRoundResult(
            user=incoming_turn.user_text,
            daycapture=daycapture_reply.reply_text,
            conversation_alive=bool(daycapture_reply.reply_text.strip()),
            route_action=route_decision.action,
            next_move=next_move.type,
            active_anchor_id=next_frontier.active_anchor_id,
            mutated_anchor_ids=mutated_anchor_ids,
            memory_pack=memory_pack,
            frontier=next_frontier,
        )

    def get_frontier(self, *, user_id: str, date_key: str | None = None) -> tuple[SessionFrontierRecord | None, list[EventAnchorRecord]]:
        resolved_date_key = date_key or default_date_key()
        frontier = self.stores.frontier_repo.get(user_id, resolved_date_key)
        anchors = self.stores.anchor_repo.list_by_user_date(user_id, resolved_date_key)
        return frontier, anchors


def stable_anchor_signature(anchor: EventAnchorRecord) -> str:
    payload = f"{anchor.title}|{anchor.summary}|{','.join(anchor.tags)}|{anchor.status}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12]
