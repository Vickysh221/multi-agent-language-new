# AGENTS

This repo is currently migrating the DayCapture loop in controlled slices. Read [docs/current_stage_plan.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/current_stage_plan.md), [docs/reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md), and [docs/review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md) before expanding or reviewing any migration pass.

## Working Agreements

- Preserve behavior parity over implementation parity.
- DayCapture owns the main conversational turn.
- Grammar may intervene only in bounded teaching windows.
- Life memory and learning memory must remain separate stores.
- Night diary must be evidence-based.
- Do not expand slice scope without explicit approval.
- Do not silently merge canonical records and flow-scoped state.
- Prefer code-proven behavior over undocumented interpretation when code/docs conflict.

## Review Rules

- Treat schema drift as blocking.
- Treat slice expansion as blocking.
- Treat anti-hijack regression as blocking.
- Treat undocumented new persistence layers as blocking.
- Reviewer must not redesign the system.
- Reviewer must output `Required revision prompt`.

## Review Bookkeeping Rules

- Not every review finding is a current-pass blocker.
- Findings must be classified into:
- `Blocking now`
- `Must-fix in current stage`
- `Deferred issue`
- `Accepted deviation`
- `Must-fix in current stage` findings should carry a target batch when known.
- Deferred issues must include a deferral reason, target batch/stage, and reopen trigger.
- Deferred issues and accepted deviations should record proposed by, confirmed by, and confirmation status.
- Accepted deviations must include an explicit reason and revisit condition.
- Review bookkeeping status values use the simple model: `proposed`, `confirmed`, `resolved`.
- Reviewer should propose classifications, but final deferral or acceptance is decided by the human or orchestration layer.

## Execution Rules

- Current work must stay inside the active stage plan.
- Revision passes should tighten contracts before adding functionality.
- If a decision is unresolved, mark it as an open question instead of freezing an arbitrary implementation.

## Git Automation Principles

- Treat any automated git commit as a traceable delivery unit, not as a scratchpad checkpoint.
- One branch should serve one approved goal; do not mix unrelated fixes, refactors, and scope expansion in the same branch.
- One commit should express one logical unit that can be explained and reverted on its own.
- Do not mix behavior changes, schema changes, formatting-only edits, dependency changes, and generated-file updates in one commit.
- Keep exploratory work separate from review-ready history; clean up or isolate experiments before proposing merge.
- Commit only work that stays inside the active stage plan and current pass scope.
- Before creating an automated commit, run the relevant checks for that pass and record what was actually verified.
- If verification fails, debug and rerun before creating the next review-ready commit unless the pass is truly blocked.
- Commit messages should stay explicit and machine-auditable, preferably `type(scope): summary`.
- Protected branches must not receive direct automated pushes; use reviewable branches and diffs.
- If a change is too large to review coherently, split it or keep it in draft rather than hiding multiple decisions inside one commit.
- Use [scripts/auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/auto_commit_current_pass.sh) when you want a gated local auto-commit for the current pass.
- Prefer the stable wrapper [scripts/run_auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/run_auto_commit_current_pass.sh) for repeated local auto-commit runs; update [.codex/auto_commit_current_pass.env](/Users/vickyshou/Documents/trae_projects/language-crewai/.codex/auto_commit_current_pass.env) and [.codex/auto_commit_message.txt](/Users/vickyshou/Documents/trae_projects/language-crewai/.codex/auto_commit_message.txt) instead of varying the escalated command line.
