# Review Packet

Use this template together with [AGENTS.md](/Users/vickyshou/Documents/trae_projects/language-crewai/AGENTS.md), [current_stage_plan.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/current_stage_plan.md), [issue_ledger.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/issue_ledger.md), and [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md).

This file serves two roles in each execute -> review -> modify pass:

- pass summary for the current execution pass
- issue classification / review ledger for current and carried-forward findings

## 1. Current stage

- Stage: DayCapture Core Migration (first vertical slice)
- Current batch: Batch B
- Goal of this pass: Audit Batch B readiness, identify only the remaining work inside `parseEventFrame / AnchorRouter / EventFrontierManager`, and either implement Batch B or stop at the first true blocker without expanding scope.

## 2. Scope for this pass

- In scope:
  - Batch B audit
  - blocker confirmation for Batch B dependencies
  - review bookkeeping updates
- Out of scope:
  - Batch C
  - Batch D
  - fixes to Batch A files
  - grammar / knowledge / morning / night business logic
- Files changed:
  - [docs/review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md)
  - [docs/issue_ledger.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/issue_ledger.md)
- Files intentionally untouched:
  - [app/daycapture/types/eventFrontier.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/daycapture/types/eventFrontier.py)
  - [app/orchestrator/Orchestrator.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/orchestrator/Orchestrator.py)
  - [app/session/dateKey.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/dateKey.py)
  - Batch B code files are not created yet because current blockers sit in Batch A dependencies

## 3. Relevant invariants

- [x] Legacy code remains the source of truth.
- [x] Current work stays inside DayCapture Core Migration.
- [x] Frontier and anchor must keep a single source-of-truth boundary.
- [x] No batch may proceed on top of schema drift or wrong stage/date semantics.

## 4. Acceptance criteria for this pass

- [x] Batch B dependency blockers were audited against current code, not guessed.
- [x] Blocking findings were classified and carried into the persistent ledger with stable IDs.
- [x] No Batch B implementation started on top of a known-invalid Batch A contract.

## 5. Changes made in this pass

- Audited the legacy Batch B files in the source project:
  - `parseEventFrame.ts`
  - `AnchorRouter.ts`
  - `EventFrontierManager.ts`
- Confirmed that Batch B depends on frontier/date/stage contracts that are still broken in Batch A.
- Did not create Batch B code files because doing so would freeze implementation on top of known-invalid contract surfaces.
- Updated review bookkeeping to mark Batch B as blocked by carried-forward Batch A issues.

## 6. Evidence anchors

- legacy file: `/Users/vickyshou/language app multiagent/src/online/daycapture/parse/parseEventFrame.ts`
- legacy file: `/Users/vickyshou/language app multiagent/src/online/daycapture/router/AnchorRouter.ts`
- legacy file: `/Users/vickyshou/language app multiagent/src/online/daycapture/frontier/EventFrontierManager.ts`
- file: [app/daycapture/types/eventFrontier.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/daycapture/types/eventFrontier.py)
- file: [app/orchestrator/Orchestrator.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/orchestrator/Orchestrator.py)
- file: [app/session/dateKey.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/dateKey.py)
- trace:

```bash
./.venv/bin/python - <<'PY'
from datetime import UTC, datetime, timedelta, timezone
from unittest.mock import patch

from app.daycapture.types.eventFrontier import SessionFrontier
from app.orchestrator.Orchestrator import Orchestrator
from app.session.dateKey import getDateKey

cn_tz = timezone(timedelta(hours=8))
localized = datetime(2026, 4, 15, 0, 30, tzinfo=cn_tz)
print('date_key_for_utc_plus_8_midnightish=', getDateKey(localized))

with patch('app.orchestrator.Orchestrator.datetime') as mocked_datetime:
    mocked_datetime.now.return_value = datetime(2026, 4, 15, 13, 0, tzinfo=UTC)
    orch = Orchestrator()
    print('stage_for_utc_13=', orch.getCurrentStage()['stage'])

frontier = SessionFrontier()
print('frontier_has_frontier_id=', hasattr(frontier, 'frontier_id'))
print('frontier_has_user_id=', hasattr(frontier, 'user_id'))
print('frontier_has_date_key=', hasattr(frontier, 'date_key'))
print('frontier_has_stage=', hasattr(frontier, 'stage'))
PY
```

- log:

```text
date_key_for_utc_plus_8_midnightish= 2026-04-14
stage_for_utc_13= daytime-capture
frontier_has_frontier_id= False
frontier_has_user_id= False
frontier_has_date_key= False
frontier_has_stage= False
```

## 7. Review findings ledger

### 7.1 Blocking now

| ID | Issue | Why blocking | Evidence | Must fix by |
| --- | --- | --- | --- | --- |
| B-001 | `Orchestrator.determineCurrentStage()` routes by UTC hour instead of business-local hour | Batch B should preserve legacy stage semantics; using UTC means downstream DayCapture routing can start under the wrong slice for non-UTC deployments | [Orchestrator.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/orchestrator/Orchestrator.py), trace output `stage_for_utc_13= daytime-capture` | Batch A revision |
| B-002 | `getDateKey()` normalizes explicit localized datetimes to UTC before choosing the date | Batch B frontier/update paths depend on stable business `dateKey`; current helper can shift a localized same-day turn into the previous date | [dateKey.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/dateKey.py), trace output `date_key_for_utc_plus_8_midnightish= 2026-04-14` | Batch A revision |
| B-003 | `SessionFrontier` is missing identity fields required by repo-backed frontier records | Batch B cannot safely implement `AnchorRouter` / `EventFrontierManager` against an anonymous frontier shape when the existing DayCapture repo path relies on `frontier_id / user_id / date_key / stage` | [eventFrontier.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/daycapture/types/eventFrontier.py), trace output showing all four fields absent | Batch A revision |

### 7.2 Must-fix in current stage

| ID | Issue | Why not blocking now | Evidence | Target batch | Must fix before stage end |
| --- | --- | --- | --- | --- | --- |
| S-001 | Batch B legacy modules (`parseEventFrame`, `AnchorRouter`, `EventFrontierManager`) are not created yet | Not implemented yet, but this is not separately actionable until `B-001/B-002/B-003` are fixed | legacy Batch B source files listed above | Batch B | yes |

### 7.3 Deferred issues

| ID | Issue | Deferral reason | Deferred to | Trigger to reopen | Owner | Proposed by | Confirmed by | Confirmation status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D-001 | Grammar / knowledge / morning / night business logic remain stubs or unimplemented | Outside current DayCapture batch scope | Later DayCapture or post-DayCapture stage | When a batch explicitly includes those chains | executor | executor | human | proposed |

### 7.4 Accepted deviations

| ID | Deviation | Why accepted | Evidence | Revisit condition | Proposed by | Confirmed by | Confirmation status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A-001 | No Batch B code was added in this pass | Current pass proved that Batch B is blocked by carried-forward Batch A contract issues; implementing on top of invalid contracts would create schema drift | review findings above and trace output | Revisit when `B-001/B-002/B-003` are resolved | executor | human | proposed |

## 8. Open questions

| ID | Question | Why unresolved | Blocks current pass? | Needs human decision? |
| --- | --- | --- | --- | --- |
| Q-001 | Should the Batch A timezone semantics follow the legacy runtime locale directly, or should business timezone become an explicit config input before later batches proceed? | Review established that UTC is wrong, but current Batch B pass does not decide the exact configuration mechanism | no | yes |

## 9. Risks / suspected regressions

- If Batch B is implemented before `B-001/B-002/B-003` are resolved, the resulting frontier/update path will encode the wrong stage/date boundary and the wrong frontier record shape.
- The current repo still contains earlier prototype code in [app/services/daycapture_core.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/services/daycapture_core.py); Batch B should not silently align to that prototype where it conflicts with the legacy migration contract.

## 10. Reviewer instructions

- Review only against current batch and current stage plan.
- Do not redesign the system.
- If evidence is missing, mark it as insufficient.
- Classify findings into:
- `Blocking now`
- `Must-fix in current stage`
- `Deferred issues`
- `Accepted deviations`
- Must output a `Required revision prompt` for `Blocking now` only.

## Review-Packet Rules

- Every issue must have a stable ID.
- Use prefixes:
- `B-xxx` = `Blocking now`
- `S-xxx` = `Must-fix in current stage`
- `D-xxx` = `Deferred`
- `A-xxx` = `Accepted deviation`
- `Q-xxx` = `Open question`
- Deferred issues must always include:
- deferral reason
- target batch/stage
- reopen trigger
- proposed by
- confirmed by
- confirmation status
- Accepted deviations must always include:
- why accepted
- revisit condition
- proposed by
- confirmed by
- confirmation status
- Open questions must remain separate from issues.
