from __future__ import annotations

from pydantic import BaseModel, Field


class ChatRoundRequest(BaseModel):
    message: str = Field(..., min_length=1, description="The learner's latest message.")
    user_id: str = Field(default="user-1", description="Stable user id for the current session.")
    date_key: str | None = Field(default=None, description="Optional YYYY-MM-DD business date.")


class Reflection(BaseModel):
    conversationAlive: bool
    languageGainOccurred: bool


class SourceRefView(BaseModel):
    source_type: str
    source_id: str
    excerpt: str | None = None


class EventAnchorView(BaseModel):
    anchor_id: str
    title: str
    summary: str
    tags: list[str]
    status: str
    coverage_score: float
    saturation_score: float
    turn_count: int
    source_refs: list[SourceRefView] = Field(default_factory=list)


class LifeMemoryPackView(BaseModel):
    active_anchor: EventAnchorView | None = None
    supporting_anchor: EventAnchorView | None = None
    recent_turn_quotes: list[str] = Field(default_factory=list)
    retrieval_reason_codes: list[str] = Field(default_factory=list)


class FrontierStateView(BaseModel):
    active_anchor_id: str | None = None
    parked_anchor_ids: list[str] = Field(default_factory=list)
    revisit_anchor_ids: list[str] = Field(default_factory=list)
    target_coverage_count: int
    turn_index: int


class DayCaptureDebugView(BaseModel):
    route_action: str
    next_move: str
    active_anchor_id: str | None = None
    mutated_anchor_ids: list[str] = Field(default_factory=list)
    memory_pack: LifeMemoryPackView
    frontier: FrontierStateView


class ChatRoundResponse(BaseModel):
    user: str
    daycapture: str
    knowledge: str | None
    daycapture_followup: str | None
    reflection: Reflection
    debug: DayCaptureDebugView


class FrontierResponse(BaseModel):
    user_id: str
    date_key: str
    frontier: FrontierStateView | None
    anchors: list[EventAnchorView] = Field(default_factory=list)


class DaycaptureOutput(BaseModel):
    reply: str = Field(..., description="A short natural reply to the learner.")


class KnowledgeOutput(BaseModel):
    should_intervene: bool = Field(
        ..., description="Whether Knowledge should speak this turn."
    )
    knowledge: str | None = Field(
        ..., description="A compact intervention, or null if Knowledge stays silent."
    )


class DaycaptureFollowupOutput(BaseModel):
    followup: str | None = Field(
        ..., description="A short follow-up to return to conversation, or null."
    )


class PromptBundle(BaseModel):
    daycapture: str
    knowledge: str
