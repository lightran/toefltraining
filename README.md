# TOEFL Sentence Trainer

A fully local TOEFL iBT 2026 Build a Sentence practice app centered on a TOEFL-style 10-question set. Each session moves from level 1 to level 10, uses natural daily and campus conversations, gives 45 seconds per item, and ends with a score and total time summary.

## Overview

The app is built around the new Build a Sentence format:

- one short conversation prompt shown as the reference line
- one reply sentence broken into shuffled chunks
- a 45-second countdown for each question
- one 10-question session ordered from easier to harder
- strict answer evaluation with light formatting tolerance only
- persistent history and aggregate stats in SQLite

The exercise text is original. It is inspired by the public TOEFL 2026 task format and by the official sample set the user provided, but it does not copy proprietary item text.

## Architecture

- `frontend`: React + TypeScript + Vite single-page app
- `backend`: FastAPI + SQLAlchemy + Pydantic API
- `database`: SQLite stored in a mounted Docker volume for persistence
- `development`: two containers managed with `docker compose`

### Backend responsibilities

- generate TOEFL-style 10-question sessions
- keep the difficulty progression from level 1 through level 10
- evaluate submissions against canonical chunk order
- store generated exercises, session attempts, and summaries
- expose health, session, exercise, history, and stats endpoints

### Frontend responsibilities

- start a fresh 10-question session
- render the conversation-style prompt and chunk builder UI
- manage the 45-second countdown on every question
- support drag-and-drop and click-based chunk ordering
- show immediate feedback after each answer
- show the final score and total time after question 10
- show recent history and stats pages

## Project Structure

```text
/toefl-sentence-trainer
  /backend
    /app
    /tests
  /frontend
    /src
  docker-compose.yml
  README.md
```

## TOEFL-Style Content Model

The current session generator follows the kind of progression seen in official Build a Sentence sets:

- levels 1-3: short, natural daily statements and embedded yes-no ideas
- levels 4-7: indirect questions and embedded clauses in common conversations
- levels 8-10: relative clauses, noun clauses, and more complex service or recommendation responses

Conversation topics stay close to typical TOEFL usage:

- plans and schedules
- phone calls and messages
- roommates and apartment rules
- office hours and store hours
- rides and borrowed items
- lost belongings
- moving and internships
- neighbors and classmates
- work schedules and group projects
- personal services and repair services

## API Summary

### Core endpoints

- `GET /health`
- `GET /api/exercises/new`
- `POST /api/exercises/{id}/submit`
- `GET /api/history`
- `GET /api/history/{id}`
- `GET /api/stats`

### 10-question session endpoints

- `POST /api/sessions/new`
- `POST /api/sessions/{session_id}/questions/{question_number}/submit`
- `GET /api/sessions/{session_id}/summary`

### Example session start response

```json
{
  "session_id": "a0c8d7d85f9f4f5b86d8d5d6f2c4f2f8",
  "total_questions": 10,
  "questions": [
    {
      "exercise_id": "66d84736f3864e97a49d0a9932f688c0",
      "question_number": 1,
      "difficulty": "hard",
      "reference_sentence": "We should leave soon if we want good seats.",
      "shuffled_chunks": [
        "more",
        "The movie starts",
        "ten",
        "minutes.",
        "in about"
      ],
      "canonical_correct_order": [
        "The movie starts",
        "in about",
        "ten",
        "more",
        "minutes."
      ],
      "metadata": {
        "grammar_pattern": "simple future time statement",
        "topic": "plans",
        "estimated_difficulty": 1.0,
        "difficulty_level": 1
      }
    }
  ]
}
```

### Example final session summary

```json
{
  "session_id": "a0c8d7d85f9f4f5b86d8d5d6f2c4f2f8",
  "total_questions": 10,
  "correct_answers": 8,
  "score_percent": 80.0,
  "total_time_seconds": 241.5,
  "average_time_seconds": 24.15,
  "completed_at": "2026-03-19T15:41:20.000000Z"
}
```

## Environment Variables

### Backend

- `TOEFL_DATABASE_URL`
  Default: `sqlite:///./data/toefl_sentence_trainer.db`
- `TOEFL_FRONTEND_ORIGIN`
  Default: `http://localhost:5173`

### Frontend

- `VITE_API_BASE_URL`
  Default: `http://localhost:8000`

Example files are included in:

- `backend/.env.example`
- `frontend/.env.example`

## Run Locally With Docker

### Prerequisites

- Docker Desktop with Compose support

### Start the app

```bash
docker compose up --build
```

Then open:

- Frontend: `http://localhost:5173`
- Backend docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

The SQLite database persists in the named Docker volume `backend_data`.

## Run Without Docker

### Backend

```bash
python -m pip install -e "backend[dev]"
uvicorn app.main:app --app-dir backend --reload
```

### Frontend

```bash
npm --prefix frontend install
npm --prefix frontend run dev
```

## Testing

### Backend tests

```bash
python -m pytest backend/tests -q
```

### Frontend tests

```bash
npm --prefix frontend test
```

### Frontend production build

```bash
npm --prefix frontend run build
```

## Example Fixtures

A small validation fixture set lives in:

- `backend/tests/fixtures/example_exercises.json`

This makes it easy to inspect expected exercise shape and verify the chunk format quickly.

## Extension Points

The codebase is organized to make later additions straightforward:

- user authentication
- per-user scoring analytics
- adaptive difficulty tuning
- authored exam packs and scoring bands
- PostgreSQL or another production database

## Future Improvements

- richer grammar-specific coaching instead of generic order feedback
- official-style audio or speaker labels for dialogue context
- saved full exam sessions and progress trends
- item pools large enough to avoid repeated prompts across many sessions
- per-level analytics to show where sentence-building performance drops
