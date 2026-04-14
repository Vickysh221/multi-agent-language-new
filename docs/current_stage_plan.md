# Current Stage Plan

Related docs: [AGENTS.md](/Users/vickyshou/Documents/trae_projects/language-crewai/AGENTS.md), [review_packet.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/review_packet.md), [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md), [revision_prompt.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/revision_prompt.md), [crewai-rewrite-migration-definition.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-rewrite-migration-definition.md), [crewai-architecture-skeleton.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-architecture-skeleton.md)

## Stage Name

DayCapture Core Migration (first vertical slice)

## Goal

Stabilize the first-stage execution -> review -> revise loop for the DayCapture core path so the migration can fix current blocking contract issues before any additional functionality is attempted.

## In-Scope

- DayCapture core flow boundary clarification
- Event frontier / anchor boundary clarification
- Life memory read/write contract at current slice level only
- Anti-hijack contract tightening
- Documentation and contract alignment needed to pass review

## Out-of-Scope

- Full Life-Memory Consolidation
- Grammar system migration
- Morning / Night flow migration
- Knowledge card pipeline
- Broad multi-agent negotiation design

## Invariants / Parity Contract

- DayCapture keeps main route ownership.
- Frontier and anchor must have a single source-of-truth boundary.
- History quotes are bounded support only, not the main driver.
- Life memory and learning memory remain separate.
- No hidden persistence layer introduced without explicit definition.

## Acceptance Criteria

- Frontier / anchor boundary is explicitly unified with the frozen migration definition.
- First slice scope is pulled back to DayCapture Core Migration only.
- `recent_turn_quotes` has strict usage constraints, explicit upper bound, and bounded-support wording.
- `FlowStateRepo` is clearly classified or explicitly left open instead of silently frozen.
- Reviewer-facing materials require a `Required revision prompt`.

## Review Gate

- A pass may proceed only if the current diff stays within this stage and preserves the invariants above.
- Any schema drift, anti-hijack regression, slice expansion, or undocumented persistence layer is blocking.
- Review output must follow [reviewer_instructions.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/reviewer_instructions.md).

## Open Questions

- Should `FlowStateRepo` ever exist as a named module, or should the current stage continue to use only request-scoped `FlowContext` rebuilt from canonical records?
- Does the frozen migration definition need an explicit sentence tying `SessionFrontierRecord` and `EventAnchorRecord` to a single canonical boundary in the first slice, beyond the current repo separation language?

## Done-When Checklist

- [ ] DayCapture remains the only main-turn owner in the current slice docs.
- [ ] Frontier and anchor source-of-truth wording matches across migration docs.
- [ ] Anti-hijack rules for `recent_turn_quotes` are explicit and bounded.
- [ ] `FlowStateRepo` is either classified or carried as an open question.
- [ ] Review packet and reviewer instructions both require `Required revision prompt`.
- [ ] Revision prompt is revision-only and blocks scope expansion.
