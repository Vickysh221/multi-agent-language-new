# Review Packet

Use this template together with [AGENTS.md](/Users/vickyshou/Documents/trae_projects/language-crewai/AGENTS.md), [current_stage_plan.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/current_stage_plan.md), [issue_ledger.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/issue_ledger.md), and [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md).

This file serves two roles in each execute -> review -> modify pass:

- pass summary for the current execution pass
- issue classification / review ledger for current and carried-forward findings

## 1. Current stage

- Stage:
- Current batch:
- Goal of this pass:

## 2. Scope for this pass

- In scope:
- Out of scope:
- Files changed:
- Files intentionally untouched:

## 3. Relevant invariants

- [ ]
- [ ]
- [ ]

## 4. Acceptance criteria for this pass

- [ ]
- [ ]
- [ ]

## 5. Changes made in this pass

- 
- 

## 6. Evidence anchors

- file:
- test:
- trace:
- log:

## 7. Review findings ledger

### 7.1 Blocking now

| ID | Issue | Why blocking | Evidence | Must fix by |
| --- | --- | --- | --- | --- |
| B-001 |  |  |  |  |

### 7.2 Must-fix in current stage

| ID | Issue | Why not blocking now | Evidence | Target batch | Must fix before stage end |
| --- | --- | --- | --- | --- | --- |
| S-001 |  |  |  |  |  |

### 7.3 Deferred issues

| ID | Issue | Deferral reason | Deferred to | Trigger to reopen | Owner | Proposed by | Confirmed by | Confirmation status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D-001 |  |  |  |  |  |  |  | proposed |

### 7.4 Accepted deviations

| ID | Deviation | Why accepted | Evidence | Revisit condition | Proposed by | Confirmed by | Confirmation status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A-001 |  |  |  |  |  |  | proposed |

## 8. Open questions

| ID | Question | Why unresolved | Blocks current pass? | Needs human decision? |
| --- | --- | --- | --- | --- |
| Q-001 |  |  |  |  |

## 9. Risks / suspected regressions

- 
- 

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
