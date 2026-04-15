# Codex Operating Constitution

This document is the expanded operating constitution for Codex execution in this repository. [AGENTS.md](/Users/vickyshou/Documents/trae_projects/language-crewai/AGENTS.md) is the short-form authoritative rule set. This file stores the full version of the same operating policy.

## 1. Repository Mission

- The current mission is to migrate `language app multiagent` into CrewAI.
- The migration is code-to-code migration, not product redesign.
- The goal is to preserve legacy behavior and operating semantics while changing the execution framework.

## 2. Source of Truth Hierarchy

- Primary source of truth:
  - legacy code
  - legacy orchestrators
  - legacy agents
  - legacy services
  - legacy repos
  - legacy prompts
  - legacy tests
  - legacy call chains
  - legacy write-back chains
- Secondary source of truth:
  - explanatory docs
  - research notes
  - future-direction docs
  - schema sketches
  - framework suggestion docs
- Conflict resolution order:
  - code-proven behavior
  - legacy project docs
  - later research/design docs
- If a concept, object, or framework exists only in supplemental docs and not in legacy code, classify it explicitly as:
  - `not implemented in legacy code`
  - or `future design only`

## 3. Naming and Abstraction Rules

- Preserve legacy naming during migration.
- Do not use explanatory labels such as `Life memory`, `Learning memory`, `Grammar`, `Night diary`, `Morning recall`, or `Knowledge` as mandatory module names unless the legacy code already uses those module boundaries.
- Migrate legacy responsibilities before introducing new abstractions.
- Respect distributed implementation facts. If a responsibility is distributed across multiple legacy modules, keep that fact visible during migration.
- Do not consolidate distributed legacy behavior into a new manager or ontology-first abstraction only for cleanliness.

## 4. Migration Strategy

- Use code-to-code migration into CrewAI.
- Preserve:
  - behavior parity
  - route parity
  - call-order parity
  - write-back parity
  - entry-point responsibility parity
- Do not optimize first for:
  - file-shape parity
  - aesthetic architecture cleanup
  - new conceptual taxonomies
- Do not introduce LangChain, LangGraph, Mem0, Zep, DSPy, or any other new framework abstraction stack into the migration path.

## 5. Current First-Stage Scope

- The current first stage is `DayCapture Core Migration`.
- First-stage focus:
  - `Orchestrator` daytime branch
  - `DaytimeCaptureAgent`
  - `EventFrontierManager`
  - `parseEventFrame`
  - `AnchorRouter`
  - `RetrievalPlanner`
  - `buildDayCapturePromptState`
  - `SessionStore`
  - `eventAnchorRepo`
  - `eventAnchorService`
  - minimal `messageRoutes` DayCapture path
- During the first stage, the following may exist only as shell, stub, or placeholder unless explicitly brought into scope:
  - `GrammarTeachingOrchestrator`
  - `KnowledgeAgent`
  - `MorningWakeAgent`
  - `MorningToDayCaptureBridgeService`
  - `EveningReviewAgent`
  - `DiaryAgent`
  - `NightWrapupAgent`
  - `AutoMemoryCaptureService`
  - `MemoryFactRepo`

## 6. Autonomy Boundary

- Large goals are allowed, but execution must be constrained to the active stage, current batch, current parity checkpoints, and current done-when contract.
- Worker autonomy means:
  - audit the current batch backlog
  - run relevant code, tests, and traces
  - debug failures
  - rerun verification
  - update review packet and issue ledger
  - continue until review-ready or truly blocked
- Stop and ask for human input only when:
  - the current batch contract cannot be determined
  - legacy behavior conflicts
  - key legacy evidence is missing
  - a deferred issue becomes a real blocker
  - continuing would require cross-batch or cross-stage scope expansion

## 7. Stage and Batch Rules

- Execution unit = batch
- Review gate unit = batch
- Done-when unit = stage
- Do not work multiple batches in parallel.
- Do not start the next batch until the current batch is `Ready for review` or `Blocked`.
- Recommended first-stage batch split:
  - Batch A: `Orchestrator` shell, `eventFrontier.ts`, `dateKey.ts`, `SessionStore`
  - Batch B: `parseEventFrame`, `AnchorRouter`, `EventFrontierManager`
  - Batch C: `RetrievalPlanner`, `buildDayCapturePromptState`, `DaytimeCaptureAgent`
  - Batch D: `eventAnchorRepo`, `eventAnchorService`, `messageRoutes` minimal path, minimal end-to-end trace

## 8. Review Rules

- Review is gatekeeping, not replanning.
- Review against current diff, current batch, and active stage plan only.
- Schema drift is blocking.
- Slice expansion is blocking.
- Anti-hijack regression is blocking.
- Undocumented persistence layers are blocking.
- Silent merging of canonical records and flow-scoped state is blocking.
- Reviewer must not redesign the system.
- Reviewer must output `Required revision prompt` for blocking findings.

## 9. Bookkeeping Rules

- Not every finding is a current-pass blocker.
- Every finding must be classified as:
  - `Blocking now`
  - `Must-fix in current stage`
  - `Deferred issue`
  - `Accepted deviation`
- `Must-fix in current stage` findings should carry a target batch when known.
- Deferred issues must include:
  - deferral reason
  - deferred target
  - reopen trigger
  - proposed by
  - confirmed by
  - confirmation status
- Accepted deviations must include:
  - reason accepted
  - revisit condition
  - proposed by
  - confirmed by
  - confirmation status
- Open questions remain separate from issues.
- If a boundary cannot be safely frozen, record an open question instead of freezing an arbitrary implementation.
- Use the simple status model:
  - `proposed`
  - `confirmed`
  - `resolved`

## 10. Current Invariants

- DayCapture owns the main conversational turn.
- Grammar may intervene only in bounded teaching windows.
- Life memory and learning memory remain separate stores.
- Night diary remains evidence-based.
- Frontier and anchor preserve a single source-of-truth boundary.
- History quotes may be bounded support only and may not become the foreground driver.
- No hidden persistence layer may be introduced without explicit definition.

## 11. Commit and Delivery Rules

- Treat any automated commit as a traceable delivery unit.
- One branch serves one approved goal.
- One commit should represent one logical unit that can be explained and reverted on its own.
- Do not mix:
  - unrelated fixes
  - refactors
  - formatting-only changes
  - dependency changes
  - generated-file updates
  - scope expansion
- Before creating a review-ready commit:
  - run the relevant checks
  - record what was actually verified
- If verification fails, debug and rerun unless the batch is truly blocked.
- Keep commit messages explicit and machine-auditable, preferably `type(scope): summary`.
- Use the gated local auto-commit scripts when appropriate:
  - [scripts/auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/auto_commit_current_pass.sh)
  - [scripts/run_auto_commit_current_pass.sh](/Users/vickyshou/Documents/trae_projects/language-crewai/scripts/run_auto_commit_current_pass.sh)
