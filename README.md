# HirePulse AI Interview Agent

A modular AI mock-interview feature built with FastAPI, PydanticAI, Pydantic, and React/Vite. It supports resume, job-description, topic, and combined interviews in practice or realistic mode.

## Structure

```text
backend/
  main.py
  requirements.txt
  interview/
    agent.py, prompts.py, schemas.py, service.py
    session_manager.py, resume_parser.py, evaluator.py
    router.py, config.py, exceptions.py
    tests/
frontend/
  src/interview/
    InterviewPage.jsx, InterviewSetup.jsx, InterviewChat.jsx
    InterviewReport.jsx, interviewApi.js, interview.css
.env.example
```

## Install

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ..\.env.example ..\.env

cd ..\frontend
npm install
```

## Environment

Set `OPENAI_API_KEY` or `OPENROUTER_API_KEY`. Optionally set `INTERVIEW_MODEL` (default `openai:gpt-4o-mini`) and `MAX_UPLOAD_BYTES` (default 10 MB). No API key is committed.

## Run

```powershell
cd backend
uvicorn main:app --reload --port 8000
```

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`. API docs are at `http://localhost:8000/docs`.

## API

- `POST /api/interview/start` - create a session and return the first question
- `POST /api/interview/{session_id}/answer` - evaluate an answer and return the session with the next question
- `GET /api/interview/{session_id}` - recover session state and history
- `POST /api/interview/{session_id}/end` - end immediately and create a report
- `GET /api/interview/{session_id}/report` - retrieve a completed report
- `GET /api/health` - health check

The `start` endpoint uses `multipart/form-data` fields: `interview_type`, `resume_text`, `job_description`, `topics`, `difficulty`, `number_of_questions`, `interview_mode`, and optional `resume` file. The answer endpoint accepts JSON `{"answer":"..."}`.

## PydanticAI and sessions

`interview/agent.py` creates a PydanticAI agent with structured Pydantic output for questions and evaluations. It uses the existing environment-based provider configuration. If no provider key or SDK is available, deterministic local fallback questions and evaluations allow the app and tests to run without API credits.

At interview start, the agent creates a structured source analysis containing role, candidate skills, resume project evidence, education, explicit JD requirements, topic areas, possible gaps, and prioritized focus areas. This analysis is attached to the session and included in question and answer-evaluation prompts. The system prompt requires resume claims to stay grounded in the supplied text and labels requirements not mentioned in a resume as "not found" rather than assuming the candidate lacks them. A configured OpenAI or OpenRouter key is required for semantic, deep LLM analysis. Without a key, local extraction only detects known skill names and matching project/education lines; it is a limited fallback, not equivalent to AI analysis.

The session store is deliberately isolated and process-local. It is suitable for local development and one-worker demos, not distributed production. Use a database or Redis-backed implementation before horizontal deployment.

Scores use a 0-10 rubric across technical accuracy, conceptual understanding, completeness, and clarity. Scores are practice feedback, not hiring judgments.

## Test

```powershell
cd backend
pytest -q
```

Frontend build:

```powershell
cd frontend
npm run build
```
