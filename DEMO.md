# Demo

## User

The current demo user is a language learner who speaks in short, real-life messages the way they would text a friend or say something in a chat room.

## Input

The user sends one message such as:

```json
{
  "message": "I very like this kind of small cafe. It makes me feel calm."
}
```

## System Flow

1. The user sends one turn.
2. Daycapture responds first and must keep the conversation natural.
3. The backend checks a conservative Knowledge gate first.
4. Knowledge looks at the same user turn plus the current moment and decides whether to intervene.
5. If the user explicitly mentions `@knowledge`, the turn is allowed to reach Knowledge even if it would normally stay silent.
6. If Knowledge speaks, Daycapture may add one short follow-up to return the flow to conversation.
7. The API returns a debug-friendly JSON shape so role boundaries are visible.

## Output Shape

Current output:

```json
{
  "user": "...",
  "daycapture": "...",
  "knowledge": "... or null",
  "daycapture_followup": "... or null",
  "reflection": {
    "conversationAlive": true,
    "languageGainOccurred": true
  }
}
```

## Known Gaps

- The real CrewAI path still depends on the model call behaving consistently with structured outputs.
- The fallback stub path is intentionally small and only covers the documented demo directions, not general conversation quality.
- Reflection is still derived from the turn result, not from a separate evaluator.
- There is no memory, no session state, and no longer conversation loop yet.
- The explicit `@knowledge` path currently forces participation, but not a different teaching style beyond the same single-point constraint.
