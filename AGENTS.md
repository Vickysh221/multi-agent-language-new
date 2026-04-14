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

## Execution Rules

- Current work must stay inside the active stage plan.
- Revision passes should tighten contracts before adding functionality.
- If a decision is unresolved, mark it as an open question instead of freezing an arbitrary implementation.
