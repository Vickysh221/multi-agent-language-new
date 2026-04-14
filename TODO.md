# TODO

## Now

- Keep the two-agent boundary stable: Daycapture first, Knowledge optional.
- Keep the API aligned with the minimal chat protocol JSON.
- Keep demo-dialogue behavior covered by tests.
- Keep Knowledge conservative by default, with explicit `@knowledge` override.

## Next

- Improve real CrewAI output stability for silent Knowledge turns and nullable follow-ups.
- Add one small integration check that exercises the CrewAI path when keys are available.
- Tighten prompt-to-output formatting so structured fields are more robust.

## Later

- Add multi-turn state only after the single-turn loop stays reliable.
- Add a lightweight evaluation rubric for successful and failed turns.
- Explore richer UI only after the core interaction feels right.
