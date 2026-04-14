# Issue Ledger

Use this file as the persistent cross-pass issue ledger for the execute -> review -> modify loop. Unlike [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md), this file accumulates findings across passes and carries forward their current status.

## Blocking now

| ID | Issue | Current batch | Evidence | Status |
| --- | --- | --- | --- | --- |
| B-001 |  |  |  | proposed |

## Must-fix in current stage

| ID | Issue | Target batch | Target before | Evidence | Status |
| --- | --- | --- | --- | --- | --- |
| S-001 |  |  |  |  | proposed |

## Deferred issues

| ID | Issue | Deferral reason | Deferred to | Reopen trigger | Proposed by | Confirmed by | Confirmation status | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D-001 |  |  |  |  |  |  | proposed | proposed |

## Accepted deviations

| ID | Deviation | Reason accepted | Revisit condition | Proposed by | Confirmed by | Confirmation status | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A-001 |  |  |  |  |  | proposed | proposed |

## Resolved

| ID | Issue | Resolved in batch/pass | Status | Notes |
| --- | --- | --- | --- | --- |
| R-001 |  |  | resolved |  |

## Ledger Rules

- Deferred issues must not be silently reopened.
- Accepted deviations must not reappear as blockers unless the revisit condition is met.
- Issue status values use the simple model: `proposed`, `confirmed`, `resolved`.
- This file is the persistent state of review bookkeeping across the execute -> review -> modify loop.
