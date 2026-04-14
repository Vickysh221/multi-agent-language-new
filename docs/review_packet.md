# Review Packet

Use this template together with [AGENTS.md](/Users/vickyshou/Documents/trae_projects/language-crewai/AGENTS.md), [current_stage_plan.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/current_stage_plan.md), and [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md).

## Current stage

DayCapture Core Migration (first vertical slice)

## Current batch

Batch A

## Goal of this pass

Recreate the minimal CrewAI-side code structure for the first legacy DayCapture batch only:

- `src/online/orchestrator/Orchestrator.ts`
- `src/online/daycapture/types/eventFrontier.ts`
- `src/online/session/dateKey.ts`
- `src/online/session/sessionStore.ts`

while preserving original naming, original stage semantics, and original responsibility boundaries.

## Target files / diff

- [app/orchestrator/Orchestrator.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/orchestrator/Orchestrator.py)
- [app/daycapture/types/eventFrontier.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/daycapture/types/eventFrontier.py)
- [app/session/dateKey.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/dateKey.py)
- [app/session/sessionStore.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/sessionStore.py)
- [docs/review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md)

## Relevant invariants

- Legacy code remains the source of truth.
- This pass stays inside Batch A only.
- `Orchestrator` keeps original stage semantics and only implements the `daytime-capture` branch.
- Grammar / knowledge / morning / night remain signatures or stubs only.
- No LangChain / LangGraph-style memory abstractions are introduced.
- Original naming and responsibility boundaries are preserved.

## Acceptance criteria

- Batch A files exist in CrewAI-side code with legacy naming preserved.
- `Orchestrator` can run the `daytime-capture` branch against an injected `DaytimeCaptureAgent` stub.
- `eventFrontier` types can be imported and instantiated.
- `getDateKey` works with explicit datetime input.
- `SessionStore` can append and read stage-scoped history.
- No Batch B or later files are modified.

## Changes made in this pass

- Added `app/orchestrator/Orchestrator.py` with legacy `Orchestrator` naming, stage handling, `setStage/getCurrentStage/updateStage`, and daytime-only implemented branch.
- Added `app/daycapture/types/eventFrontier.py` with legacy-named state/types: `EventFrame`, `EventAnchor`, `SessionFrontier`, `AnchorRouteDecision`, `NextMove`, `FrontierUpdateResult`, `DayCaptureTurnState`.
- Added `app/session/dateKey.py` with legacy `getDateKey`.
- Added `app/session/sessionStore.py` with legacy `SessionStore`, `makeKey`, `appendMessage`, `getHistory`, `resetUser`, `resetAll`, `resetUserDate`.
- Kept `SessionFrontier` free of embedded anchor records so frontier remains separate from canonical anchor ownership.
- Kept grammar / knowledge / morning / night out of scope in code by leaving them as constructor slots only, and making non-`daytime-capture` execution fail closed in `Orchestrator`.

## Behavior/contracts touched

- Stage semantics in `Orchestrator`
- Legacy event frontier type surface
- Legacy date-key generation helper
- Legacy stage-scoped message history storage
- Daytime-only call boundary from `Orchestrator` to injected `DaytimeCaptureAgent`
- Fail-closed behavior for out-of-scope `morning-recall` / `night-wrapup` stages

## Evidence anchors

- `Orchestrator` daytime-only implementation: [Orchestrator.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/orchestrator/Orchestrator.py)
- Legacy frontier type surface recreated: [eventFrontier.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/daycapture/types/eventFrontier.py)
- Legacy date helper recreated: [dateKey.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/dateKey.py)
- Legacy history store recreated: [sessionStore.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/sessionStore.py)

## Verification run

Ran:

```bash
./.venv/bin/python - <<'PY'
from datetime import UTC, datetime

from app.daycapture.types.eventFrontier import (
    AnchorRouteDecision,
    DayCaptureTurnState,
    EventAnchor,
    EventAnchorSlots,
    NextMove,
    SessionFrontier,
)
from app.orchestrator.Orchestrator import Orchestrator
from app.session.dateKey import getDateKey
from app.session.sessionStore import SessionStore

assert getDateKey(datetime(2026, 4, 15, tzinfo=UTC)) == '2026-04-15'

store = SessionStore()
msg = {'id': 'm1', 'content': 'hello', 'type': 'user'}
store.appendMessage('u1', msg, '2026-04-15', 'daytime-capture')
hist = store.getHistory('u1', '2026-04-15', 'daytime-capture')
assert hist == [msg]

frontier = SessionFrontier(activeAnchorId=None)
anchor = EventAnchor(
    id='a1',
    title='pizza',
    dateKey='2026-04-15',
    slots=EventAnchorSlots(action='eat'),
    lastTouchedTurn=1,
)
assert anchor.title == 'pizza'

decision = AnchorRouteDecision(action='CONTINUE', reason='ok')
move = NextMove(type='continue', reason='ok')
state = DayCaptureTurnState(
    turnId='t1',
    userId='u1',
    dateKey='2026-04-15',
    frontierSnapshot=frontier,
    routeDecision=decision,
    nextMove=move,
)
assert state.turnId == 't1'

class StubDaytimeCaptureAgent:
    def generateResponse(self, user, message, optimizeOnly=False, conversationHistory=None, personaIdFromRequest=None):
        return {
            'message': {
                'id': 'reply-1',
                'content': 'stub daytime reply',
                'type': 'agent',
                'agentType': 'daytime-capture',
            }
        }

orch = Orchestrator(daytimeCaptureAgent=StubDaytimeCaptureAgent())
orch.setStage('daytime-capture')
result = orch.handleUserMessage({'id': 'u1'}, {'id': 'm2', 'content': 'hello'})
assert result['response']['content'] == 'stub daytime reply'

orch.setStage('morning-recall')
try:
    orch.handleUserMessage({'id': 'u1'}, {'id': 'm3', 'content': 'hello'})
    raise AssertionError('morning-recall should fail closed in Batch A')
except RuntimeError as exc:
    assert "not implemented in Batch A" in str(exc)

orch.setStage('night-wrapup')
try:
    orch.handleUserMessage({'id': 'u1'}, {'id': 'm4', 'content': 'hello'})
    raise AssertionError('night-wrapup should fail closed in Batch A')
except RuntimeError as exc:
    assert "not implemented in Batch A" in str(exc)

print('batch-a-ok')
PY
```

Observed output:

```text
batch-a-ok
```

## Commit gate checklist

- [x] Changes stay inside the active stage plan and current pass scope.
- [x] Diff is a single logical unit and does not mix unrelated fixes or expansions.
- [x] Relevant program/tests for this pass were run.
- [x] Any failing run was debugged and rerun, or the pass is explicitly marked blocked.
- [x] Verified results are stated concretely; unverified items are called out explicitly.
- [x] Proposed commit can be explained and reverted as one unit.
- [x] Commit message shape is clear and reviewable, preferably `type(scope): summary`.

## Unresolved questions

- `RitualStage`, `User`, `Message`, and `SRSItem` are still represented minimally inside / around `Orchestrator`; the canonical Python-side location for these legacy types is not decided in Batch A.
- The remaining legacy collaborators referenced by `Orchestrator` exist only as constructor slots/stubs in this batch and are intentionally not implemented yet.

## Risks / suspected regressions

- `Orchestrator` currently implements only the `daytime-capture` branch and intentionally fails closed for `morning-recall` / `night-wrapup`; this is correct for Batch A but would block broader routing until later batches land.
- `eventFrontier` types are recreated from legacy structure surface only; they are not yet connected to migrated Batch B behavior.
- No attempt was made to reconcile current repo-wide Python schemas with these new legacy-shaped modules in Batch A.

## Reviewer instructions

- Review only whether this pass can enter the next stage.
- Do not redesign the system.
- If evidence is missing, mark it as insufficient.
- Output Pass/Revise.
- Must include `Required revision prompt`.
