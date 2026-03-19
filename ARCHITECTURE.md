# TOEFL Sentence Trainer Architecture

## Overview

This monorepo contains a fully local TOEFL iBT 2026 Build a Sentence practice app with:

- `frontend`: React + TypeScript + Vite SPA
- `backend`: FastAPI service with exercise generation, evaluation, and history APIs
- `sqlite` persistence through a mounted backend data volume

## Service Boundaries

### Frontend

- Fetches new exercises from the backend
- Manages the 45-second attempt timer
- Supports chunk ordering with drag-and-drop and keyboard-accessible move controls
- Submits the ordered sentence for evaluation
- Shows history and stats views

### Backend

- Generates original hard-difficulty TOEFL-style sentence-building items
- Evaluates ordered chunk submissions with strict normalized matching
- Persists exercise attempts and returns history/statistics
- Exposes REST endpoints consumed by the frontend

## Data Flow

1. Frontend requests `GET /api/exercises/new`
2. Backend generates an exercise from advanced grammar templates and returns exercise content
3. Frontend starts a 45-second timer and lets the learner reorder chunks
4. Frontend submits `POST /api/exercises/{id}/submit`
5. Backend evaluates the answer, stores the attempt, and returns feedback
6. Frontend refreshes history and stats as needed

## Persistence Model

SQLite stores one row per attempt including exercise metadata, user answer, correctness, timeout, and timing.

## Extensibility

The app is organized to make it straightforward to add authentication, scoring analytics, exercise authoring, and alternate storage engines later.
