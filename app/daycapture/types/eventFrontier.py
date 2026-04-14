from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


AnchorRelationToPrev = Literal["after", "before", "because", "contrast", "continuation"]
AnchorStatus = Literal["active", "parked", "revisitable", "closed"]
NextMoveType = Literal["continue", "soft_close", "pivot", "reopen"]
RouteAction = Literal["CONTINUE", "BRANCH", "SHIFT_UP", "REOPEN", "CLOSE", "META"]


class EventFrame(BaseModel):
    action: str | None = None
    people: list[str] = Field(default_factory=list)
    place: str | None = None
    time: str | None = None
    feeling: list[str] = Field(default_factory=list)
    purpose: str | None = None
    outcome: str | None = None
    focusTail: str | None = None
    branchCandidate: dict | None = None


class EventAnchorSlots(BaseModel):
    action: str | None = None
    people: list[str] = Field(default_factory=list)
    place: str | None = None
    time: str | None = None
    feeling: list[str] = Field(default_factory=list)
    purpose: str | None = None
    outcome: str | None = None


class EventAnchor(BaseModel):
    id: str
    level: Literal["moment", "episode", "thread"] = "moment"
    title: str
    dateKey: str
    parentId: str | None = None
    linkedThreadIds: list[str] | None = None
    relationToPrev: AnchorRelationToPrev | None = None
    slots: EventAnchorSlots
    evidenceTurnIds: list[str] = Field(default_factory=list)
    lastTouchedTurn: int
    turnCount: int = 1
    followUpCount: int = 0
    coverageScore: float = 0.0
    saturationScore: float = 0.0
    salienceScore: float = 0.55
    status: AnchorStatus = "active"
    probeBudgetRemaining: int = 2


class SessionFrontier(BaseModel):
    activeAnchorId: str | None = None
    parkedQueue: list[str] = Field(default_factory=list)
    revisitQueue: list[str] = Field(default_factory=list)
    targetCoverageCount: int = 3
    turnIndex: int = 0


class AnchorRouteDecision(BaseModel):
    action: RouteAction
    targetAnchorId: str | None = None
    relationToPrev: AnchorRelationToPrev | None = None
    reason: str | None = None


class NextMove(BaseModel):
    type: NextMoveType
    reason: str
    targetAnchorId: str | None = None


class FrontierUpdateResult(BaseModel):
    frontier: SessionFrontier
    activeAnchor: EventAnchor | None = None
    nextMove: NextMove
    mutatedAnchorIds: list[str] = Field(default_factory=list)


class DayCaptureTurnState(BaseModel):
    turnId: str
    userId: str
    dateKey: str
    activeAnchorId: str | None = None
    frontierSnapshot: SessionFrontier
    routeDecision: AnchorRouteDecision
    nextMove: NextMove
    memoryPack: dict | None = None
