# AGENTS

This repository is governed by the operating constitution in [docs/codex-operating-constitution.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/codex-operating-constitution.md). Apply the rules below as repository-level execution policy.

## Required Reads

Before any execution, review, or revision pass, read:

- [docs/current_stage_plan.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/current_stage_plan.md)
- [docs/review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md)
- [docs/issue_ledger.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/issue_ledger.md)
- [docs/reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md)
- [docs/revision_prompt.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/revision_prompt.md)

## Repository Constitution

- Migrate the legacy project into CrewAI by code-to-code migration. Do not redesign the product or architecture first.
- Treat legacy code, legacy prompts, legacy repos, legacy services, legacy orchestrators, and legacy tests as the primary source of truth.
- Treat research docs, future-design docs, and supplemental strategy docs as secondary material only. Do not let them override code-proven behavior.
- When sources conflict, follow: code-proven behavior > legacy project docs > later research/design docs.
- Preserve legacy naming, legacy responsibility boundaries, legacy call order, and legacy write-back order unless the legacy code already defines a different boundary.
- Do not introduce LangChain, LangGraph, Mem0, Zep, DSPy, or any other new abstraction stack as part of this migration.
- Do not rename legacy responsibilities into cleaner product-layer concepts during migration.
- Respect distributed implementation facts. Do not prematurely merge distributed legacy responsibilities into new manager objects.

## Execution Rules

- Work only inside the active stage and current batch contract.
- Batch is the execution and review unit. Do not start the next batch until the current batch is `Ready for review` or truly `Blocked`.
- Prefer behavior parity, call-order parity, route parity, and write-order parity over code-shape parity.
- Keep work small and batch-scoped. Do not expand scope to solve unrelated future work.
- Continue autonomously within the current batch: audit remaining work, run checks, debug failures, rerun, and update bookkeeping.
- Stop only when the current batch contract cannot be determined, legacy evidence is insufficient, legacy behavior conflicts, a deferred issue becomes a true blocker, or continuing would require scope expansion.

## Review and Bookkeeping Rules

- Treat schema drift as blocking.
- Treat slice or batch expansion as blocking.
- Treat anti-hijack regressions as blocking.
- Treat undocumented persistence layers or silent record/state merging as blocking.
- Review only against the current batch and stage plan. Reviewer must not redesign the system.
- Every finding must be classified as one of:
  - `Blocking now`
  - `Must-fix in current stage`
  - `Deferred issue`
  - `Accepted deviation`
- Use stable IDs in [docs/review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md) and [docs/issue_ledger.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/issue_ledger.md).
- Deferred issues must include deferral reason, deferred target, reopen trigger, proposed by, confirmed by, and confirmation status.
- Accepted deviations must include reason accepted, revisit condition, proposed by, confirmed by, and confirmation status.
- If a boundary cannot be safely frozen, record it as an open question instead of freezing an arbitrary implementation.
- Reviewer output must include `Required revision prompt` for blocking findings.

## Current Stage Invariants

- DayCapture keeps the main conversational route.
- Grammar may intervene only in bounded windows.
- Life memory and learning memory remain separate.
- Night diary must remain evidence-based.
- Frontier and anchor must preserve a single source-of-truth boundary.
- History quotes may be bounded support only, never the main driver.

## Commit Rules

- Commit only one logical unit at a time.
- Do not mix unrelated fixes, scope expansion, refactors, formatting-only edits, generated files, or dependency churn in one commit.
- Run the relevant checks for the current pass before creating a review-ready commit.
- If verification fails, debug and rerun unless the batch is truly blocked.
- Keep commit messages explicit and reviewable, preferably `type(scope): summary`.
- Use [scripts/auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/auto_commit_current_pass.sh) or [scripts/run_auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/run_auto_commit_current_pass.sh) for gated local auto-commit flows.
