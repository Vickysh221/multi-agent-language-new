# Language CrewAI Prototype

Minimal multi-agent discussion room prototype for language learning.

## Why This Shape

- Frontend: Vite + React + TypeScript + Tailwind. This keeps the UI modern but still minimal, and avoids the extra framework weight of Next.js for a small prototype.
- Python dependency manager: `uv` for a light setup and fast install flow.
- Backend: FastAPI with one sample endpoint that simulates a single round of:
  - `Daycapture` for natural conversation
  - `Knowledge` for optional lightweight language feedback

This version intentionally does not include memory, auth, payments, or deployment setup.

## Project Structure

```text
.
├── app/
│   ├── config.py
│   ├── main.py
│   ├── schemas.py
│   └── services/
│       └── chat_simulator.py
├── frontend/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── vite.config.ts
├── prompts/
│   ├── daycapture.txt
│   └── knowledge.txt
├── .env.example
├── .python-version
├── pyproject.toml
└── README.md
```

## Prerequisites

- Python `3.11`
- `uv` installed locally
- Node.js `20+`

## Setup

1. Create and use a Python 3.11 environment.
2. Copy `.env.example` to `.env`.
3. Install dependencies:

```bash
uv sync
```

If you want real LLM output, set `GOOGLE_API_KEY` or `GEMINI_API_KEY` in `.env`.

Without an API key, the sample endpoint still runs using a deterministic local fallback so you can inspect the full flow.

## Run Backend

```bash
uv run uvicorn app.main:app --reload
```

Open:

- API docs: `http://127.0.0.1:8000/docs`

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

- Frontend: `http://127.0.0.1:5173`

## Sample Request

```bash
curl -X POST http://127.0.0.1:8000/api/chat/round \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I very like this kind of small cafe. It makes me feel calm."
  }'
```

You can explicitly ask for a language point by mentioning `@knowledge` in the user message.
Example:

```json
{
  "message": "@knowledge Today was kinda weird."
}
```

## Sample Response Shape

```json
{
  "user": "I very like this kind of small cafe. It makes me feel calm.",
  "daycapture": "That sounds lovely...",
  "knowledge": "Small tweak: instead of \"I very like,\" you'd usually say \"I really like.\"",
  "daycapture_followup": "And yeah, \"it makes me feel calm\" works nicely there...",
  "reflection": {
    "conversationAlive": true,
    "languageGainOccurred": true
  }
}
```

## Notes On CrewAI Usage

- The service runs one minimal sequential CrewAI flow when `GOOGLE_API_KEY` or `GEMINI_API_KEY` is configured.
- Daycapture always responds first.
- Knowledge may stay silent if the moment is low-value or too interruptive.
- `@knowledge` explicitly asks the system to bring Knowledge in for that turn.
- Before the real CrewAI Knowledge step runs, the backend applies a conservative gate so obvious emotional, short-fragment, and early-story turns do not trigger it by accident.
- If Knowledge speaks, Daycapture can add one short follow-up to return the flow to natural conversation.
- If the key is missing, it falls back to a local stub response so the project remains runnable during setup.
- Prompt text is kept in `prompts/` instead of inline Python strings for easy inspection.

## Tests

```bash
uv run pytest
```

## Next Iteration Ideas

1. Replace the stub fallback with stricter structured CrewAI task outputs.
2. Add conversation history and short-term session state.
3. Add tests for the API contract and prompt-loading logic.
