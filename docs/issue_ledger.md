# Issue Ledger

Use this file as the persistent cross-pass issue ledger for the execute -> review -> modify loop. Unlike [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md), this file accumulates findings across passes and carries forward their current status.

## Blocking now

| ID | Issue | Current batch | Evidence | Status |
| --- | --- | --- | --- | --- |
| B-001 | `Orchestrator.determineCurrentStage()` currently routes by UTC hour rather than business-local hour, which can send users into the wrong stage | Batch A revision | [Orchestrator.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/orchestrator/Orchestrator.py), Batch B blocker trace in [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md) | confirmed |
| B-002 | `getDateKey()` converts explicit localized datetimes to UTC before taking the date, shifting business-day keys for non-UTC inputs | Batch A revision | [dateKey.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/session/dateKey.py), Batch B blocker trace in [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md) | confirmed |
| B-003 | `SessionFrontier` is missing `frontier_id / user_id / date_key / stage`, so Batch B cannot safely align with the repo-backed frontier record contract | Batch A revision | [eventFrontier.py](/Users/vickyshou/Documents/trae_projects/language-crewai/app/daycapture/types/eventFrontier.py), Batch B blocker trace in [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md) | confirmed |

## Must-fix in current stage

| ID | Issue | Target batch | Target before | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| S-001 | Legacy Batch B modules (`parseEventFrame`, `AnchorRouter`, `EventFrontierManager`) remain to be implemented once the carried-forward Batch A blockers are resolved | Batch B | DayCapture stage end | Legacy Batch B source files plus current absence in `app/` | proposed |

## Deferred issues

| ID | Issue | Deferral reason | Deferred to | Reopen trigger | Proposed by | Confirmed by | Confirmation status | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D-001 | Grammar / knowledge / morning / night business logic remain unimplemented | Outside current DayCapture batch scope | Later DayCapture or post-DayCapture stage | A batch explicitly includes those chains | executor | human | proposed | proposed |

## Accepted deviations

| ID | Deviation | Reason accepted | Revisit condition | Proposed by | Confirmed by | Confirmation status | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A-001 | Batch B pass produced no product-code diff | Current pass found real blockers in carried-forward Batch A contracts; adding Batch B code would freeze implementation on an invalid base | Revisit after `B-001/B-002/B-003` are resolved | executor | human | proposed | proposed |

## Resolved

| ID | Issue | Resolved in batch/pass | Status | Notes |
| --- | --- | --- | --- | --- |
| R-001 | Batch A placeholder morning/night replies were removed in favor of fail-closed behavior | Batch A revision pass | resolved | Kept out-of-scope stages from producing user-visible fake replies. |

## Ledger Rules

- Deferred issues must not be silently reopened.
- Accepted deviations must not reappear as blockers unless the revisit condition is met.
- Issue status values use the simple model: `proposed`, `confirmed`, `resolved`.
- This file is the persistent state of review bookkeeping across the execute -> review -> modify loop.
