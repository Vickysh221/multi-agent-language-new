from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.schemas import (
    ChatRoundRequest,
    ChatRoundResponse,
    DayCaptureDebugView,
    EventAnchorView,
    FrontierResponse,
    FrontierStateView,
    LifeMemoryPackView,
    Reflection,
    SourceRefView,
)
from app.services.daycapture_core import (
    DayCaptureCoreStores,
    DayCaptureFlowRunner,
    EventAnchorRecord,
    EventAnchorRepo,
    FrontierRepo,
    LifeMemoryPack,
    SessionFrontierRecord,
    TurnRecordRepo,
    default_date_key,
)


app = FastAPI(title="Language CrewAI Prototype", version="0.1.0")

stores = DayCaptureCoreStores(
    frontier_repo=FrontierRepo(),
    anchor_repo=EventAnchorRepo(),
    turn_repo=TurnRecordRepo(),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Language CrewAI Prototype",
        "frontend_dev_url": "http://127.0.0.1:5173",
        "docs_url": "http://127.0.0.1:8000/docs",
    }


def _make_runner() -> DayCaptureFlowRunner:
    return DayCaptureFlowRunner(get_settings(), stores)


def _to_anchor_view(anchor: EventAnchorRecord) -> EventAnchorView:
    return EventAnchorView(
        anchor_id=anchor.anchor_id,
        title=anchor.title,
        summary=anchor.summary,
        tags=anchor.tags,
        status=anchor.status,
        coverage_score=anchor.coverage_score,
        saturation_score=anchor.saturation_score,
        turn_count=anchor.turn_count,
        source_refs=[
            SourceRefView(
                source_type=source_ref.source_type,
                source_id=source_ref.source_id,
                excerpt=source_ref.excerpt,
            )
            for source_ref in anchor.source_refs
        ],
    )


def _to_memory_pack_view(pack: LifeMemoryPack) -> LifeMemoryPackView:
    return LifeMemoryPackView(
        active_anchor=_to_anchor_view(pack.active_anchor) if pack.active_anchor else None,
        supporting_anchor=_to_anchor_view(pack.supporting_anchor)
        if pack.supporting_anchor
        else None,
        recent_turn_quotes=pack.recent_turn_quotes,
        retrieval_reason_codes=pack.retrieval_reason_codes,
    )


def _to_frontier_view(frontier: SessionFrontierRecord) -> FrontierStateView:
    return FrontierStateView(
        active_anchor_id=frontier.active_anchor_id,
        parked_anchor_ids=frontier.parked_anchor_ids,
        revisit_anchor_ids=frontier.revisit_anchor_ids,
        target_coverage_count=frontier.target_coverage_count,
        turn_index=frontier.turn_index,
    )


@app.post("/api/chat/round", response_model=ChatRoundResponse)
def run_chat_round(payload: ChatRoundRequest) -> ChatRoundResponse:
    result = _make_runner().run_round(
        user_id=payload.user_id,
        message=payload.message,
        date_key=payload.date_key,
    )
    return ChatRoundResponse(
        user=result.user,
        daycapture=result.daycapture,
        knowledge=None,
        daycapture_followup=None,
        reflection=Reflection(
            conversationAlive=result.conversation_alive,
            languageGainOccurred=False,
        ),
        debug=DayCaptureDebugView(
            route_action=result.route_action,
            next_move=result.next_move,
            active_anchor_id=result.active_anchor_id,
            mutated_anchor_ids=result.mutated_anchor_ids,
            memory_pack=_to_memory_pack_view(result.memory_pack),
            frontier=_to_frontier_view(result.frontier),
        ),
    )


@app.get("/api/daycapture/frontier", response_model=FrontierResponse)
def get_frontier(user_id: str = "user-1", date_key: str | None = None) -> FrontierResponse:
    frontier, anchors = _make_runner().get_frontier(user_id=user_id, date_key=date_key)
    resolved_date_key = date_key or (frontier.date_key if frontier else default_date_key())
    return FrontierResponse(
        user_id=user_id,
        date_key=resolved_date_key,
        frontier=_to_frontier_view(frontier) if frontier else None,
        anchors=[_to_anchor_view(anchor) for anchor in anchors],
    )
