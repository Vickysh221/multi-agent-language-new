# Review Packet

This is a legacy filled example from an earlier pass. Before reuse, regenerate it against the current [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md), [issue_ledger.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/issue_ledger.md), and [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md) templates so findings are classified as `Blocking now`, `Must-fix in current stage`, `Deferred issues`, `Accepted deviations`, and `Open questions`.

Use this packet together with [AGENTS.md](/Users/vickyshou/Documents/trae_projects/language-crewai/AGENTS.md), [current_stage_plan.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/current_stage_plan.md), and [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md).

## Current stage

DayCapture Core Migration (first vertical slice)

## Goal of this pass

Revise only the migration definition, architecture skeleton, and contract boundaries so the current stage can re-enter review without schema drift, slice expansion, anti-hijack regression, or an undocumented persistence layer.

## Target files / diff

- [crewai-rewrite-migration-definition.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-rewrite-migration-definition.md)
- [crewai-architecture-skeleton.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-architecture-skeleton.md)
- [review_packet_filled.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet_filled.md)

## Relevant invariants

- DayCapture keeps main route ownership.
- Frontier and anchor must have a single source-of-truth boundary.
- History quotes are bounded support only, not the main driver.
- Life memory and learning memory remain separate.
- No hidden persistence layer introduced without explicit definition.

## Acceptance criteria

- Frontier / anchor boundary is explicitly unified with the frozen migration definition.
- First slice scope is pulled back to DayCapture Core Migration only.
- `recent_turn_quotes` has strict usage constraints, explicit upper bound, and bounded-support wording.
- `FlowStateRepo` is clearly classified or explicitly left open instead of silently frozen.
- Reviewer-facing materials require a `Required revision prompt`.

## Changes made in this pass

- Tightened the migration definition so `SessionFrontierRecord` only stores frontier state and ids, while `EventAnchorRepo` is the sole canonical holder of full `EventAnchorRecord`.
- Explicitly marked `MemoryFactRecord` as outside the first vertical slice canonical contract and kept Life-Memory Consolidation in a later slice.
- Revised the architecture skeleton so the first vertical slice is `DayCapture + Event Frontier + EventAnchor-backed minimal life-memory support`, not broad Life Memory consolidation.
- Removed first-slice references to `MemoryFactRepo`, `MemoryFactExtractionTool`, `recent_memory_facts`, and `MemoryFactRecord` persistence from the architecture skeleton.
- Tightened `LifeMemoryPack.recent_turn_quotes` with an upper bound of 1, legal injection sources, and bounded-support-only wording.
- Clarified that `FlowContext` is request-scoped transient state and that `FlowStateRepo` is not being frozen as a new persistence layer in the current stage.
- Tightened contract-test boundaries so the current slice validates frontier/anchor truth, anti-hijack limits, and DayCapture core flow only.

## Behavior/contracts touched

- Canonical frontier vs anchor ownership contract
- First vertical slice scope boundary
- Anti-hijack retrieval contract for `LifeMemoryPack`
- Request-scoped flow state vs persisted canonical records boundary
- Reviewer gate readiness for the current stage only

## Evidence anchors

- Frontier/anchor boundary tightened in [crewai-rewrite-migration-definition.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-rewrite-migration-definition.md) under `3.3 SessionFrontierRecord` and `3.4 EventAnchorRecord`.
- First-slice scope tightened in [crewai-rewrite-migration-definition.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-rewrite-migration-definition.md) under `Slice 2: DayCapture Core Migration`.
- Architecture slice narrowed in [crewai-architecture-skeleton.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-architecture-skeleton.md) sections `0`, `1.3`, `2.5`, `4.2`, `4.3`, `5.3`, `6.3`, and `7.3`.
- `recent_turn_quotes` constraints are explicit in [crewai-architecture-skeleton.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-architecture-skeleton.md) section `5.3 EventAnchor-backed Minimal Life Memory`.
- `FlowStateRepo` remains an open design question in [crewai-rewrite-migration-definition.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-rewrite-migration-definition.md) open questions and [crewai-architecture-skeleton.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-architecture-skeleton.md) section `7.4`.

## Unresolved questions

- Should `FlowStateRepo` ever exist as a named module, or should the current stage continue to use only request-scoped `FlowContext` rebuilt from canonical records?
- Are `EventAnchorRecord` and `MemoryFactRecord` permanent parallel records, or will one become primary in later life-memory consolidation?
- Does the frozen migration definition need any further wording to make “frontier stores ids only, anchor repo stores full anchors” impossible to reinterpret?

## Risks / suspected regressions

- The current slice now intentionally excludes `MemoryFactRecord`; if a reviewer expects broader life-memory coverage, that would be a scope misunderstanding rather than a missing implementation.
- `recent_turn_quotes` remains present as a bounded support field; reviewers should verify the anti-hijack wording is treated as a hard contract, not as optional guidance.
- `FlowStateRepo` is not implemented or frozen; future passes must not silently reintroduce it as persistence without first resolving the open question.

## Reviewer instructions

- Review only whether this pass can enter the next stage.
- Do not redesign the system.
- If evidence is missing, mark it as insufficient.
- Output Pass/Revise.
- Must include `Required revision prompt`.
