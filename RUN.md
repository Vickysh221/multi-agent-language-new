# Run Guide

This file is the quick start checklist for running the project later.

## One-Time Setup

### Backend

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai
source .venv/bin/activate
uv sync --group dev
```

### Frontend

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai/frontend
npm install
```

## Start The Project

Open two terminals.

### Terminal 1: Backend

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai
source .venv/bin/activate
uv run uvicorn app.main:app --reload
```

Backend URLs:

- API root: `http://127.0.0.1:8000/`
- API docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### Terminal 2: Frontend

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai/frontend
npm run dev
```

Frontend URL:

- App: `http://127.0.0.1:5173`

## If You Want Real CrewAI Output

Set your API key before starting the backend.

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai
cp .env.example .env
```

Then edit `.env` and set:

```env
GOOGLE_API_KEY=your_key_here
LLM_MODEL=gemini/gemini-2.5-flash-lite
```

You can also use `GEMINI_API_KEY` instead of `GOOGLE_API_KEY`.

If both Gemini key fields are empty, the backend still runs in `stub` mode.

## Run Tests

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai
source .venv/bin/activate
uv run pytest
```

## Rebuild Frontend

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai/frontend
npm run build
```

## Common Recovery Steps

If backend dependencies look missing:

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai
source .venv/bin/activate
uv sync --group dev
```

If frontend dependencies look missing:

```bash
cd /Users/vickyshou/Documents/trae_projects/language-crewai/frontend
npm install
```
