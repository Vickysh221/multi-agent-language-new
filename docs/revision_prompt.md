# Revision Prompt

Use this prompt for the next execution pass. Read [AGENTS.md](/Users/vickyshou/Documents/trae_projects/language-crewai/AGENTS.md), [current_stage_plan.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/current_stage_plan.md), [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md), [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md), [crewai-rewrite-migration-definition.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-rewrite-migration-definition.md), and [crewai-architecture-skeleton.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-architecture-skeleton.md) before revising.

## Executor Prompt

Revise only the current migration definition, architecture skeleton, and contract boundaries for the first-stage migration loop. Do not implement product features. Do not move to the next stage. Do not expand beyond DayCapture Core Migration. Fix current blocking issues only.

Required blocking themes to resolve:

1. Canonical schema convergence
- Frontier vs anchor boundary must match the frozen migration definition.
- Do not embed anchors back into `SessionFrontierRecord` if anchor remains a separate record and repo source of truth.
- Keep canonical record ownership consistent across migration docs.

2. Slice scope convergence
- Pull the first vertical slice back to DayCapture Core Migration.
- Do not prematurely include Life-Memory Consolidation in the first slice contract.
- Keep any longer-term memory consolidation questions explicitly outside this pass.

3. Anti-hijack tightening
- `recent_turn_quotes` must have an explicit upper bound.
- Injection conditions must be explicit and legal only when the active anchor summary is insufficient.
- State clearly that `recent_turn_quotes` is bounded support only and cannot become the foreground driver.

4. FlowStateRepo clarification
- Define whether it is request-scoped transient state, rebuildable cache, or a persistent layer.
- If not decided, keep it as an open design question rather than silently freezing a new persistence contract.

Execution constraints:

- Revise only docs and contract wording needed to remove current blockers.
- Preserve behavior parity over implementation parity.
- Do not silently redefine canonical schema.
- Do not create a second competing plan.
- Do not introduce Grammar / Morning / Night / Knowledge expansion.
- Run the relevant program/tests for this pass and watch the output carefully.
- If a failure occurs, debug and rerun.
- Continue iterating within the current stage until the pass is review-ready or truly blocked.
- If creating a local review-ready commit, prefer [scripts/auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/auto_commit_current_pass.sh) so verification runs before commit creation.
- For repeated local auto-commit runs, prefer the stable wrapper [scripts/run_auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/run_auto_commit_current_pass.sh) with [.codex/auto_commit_current_pass.env](/Users/vickyshou/Documents/trae_projects/language-crewai/.codex/auto_commit_current_pass.env) and [.codex/auto_commit_message.txt](/Users/vickyshou/Documents/trae_projects/language-crewai/.codex/auto_commit_message.txt).
- Before stopping, update [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md) and [issue_ledger.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/issue_ledger.md).
- Carry forward unresolved issues using their existing IDs and current status.
- Do not silently reopen deferred issues unless they directly block current batch parity.
- If a boundary cannot be safely frozen, mark it as an open question with the minimum necessary rationale.

Required output:

- Revised doc summary
- Updated open questions
- Updated review findings classifications
- Pass-readiness checklist
- Commit gate status
- Proposed commit scope summary
- Proposed commit message
- Explicit list of what was not changed
