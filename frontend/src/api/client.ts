import type {
  Exercise,
  HistoryItem,
  SessionQuestionSubmissionResponse,
  SessionStartResponse,
  SessionSummary,
  StatsResponse,
  SubmissionPayload,
  SubmissionResult,
} from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function fetchNewExercise(): Promise<Exercise> {
  return requestJson<Exercise>("/api/exercises/new");
}

export function submitExercise(exerciseId: string, payload: SubmissionPayload): Promise<SubmissionResult> {
  return requestJson<SubmissionResult>(`/api/exercises/${exerciseId}/submit`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function startSession(): Promise<SessionStartResponse> {
  return requestJson<SessionStartResponse>("/api/sessions/new", {
    method: "POST",
  });
}

export function submitSessionQuestion(
  sessionId: string,
  questionNumber: number,
  payload: SubmissionPayload,
): Promise<SessionQuestionSubmissionResponse> {
  return requestJson<SessionQuestionSubmissionResponse>(`/api/sessions/${sessionId}/questions/${questionNumber}/submit`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchSessionSummary(sessionId: string): Promise<SessionSummary> {
  return requestJson<SessionSummary>(`/api/sessions/${sessionId}/summary`);
}

export function fetchHistory(): Promise<HistoryItem[]> {
  return requestJson<HistoryItem[]>("/api/history");
}

export function fetchStats(): Promise<StatsResponse> {
  return requestJson<StatsResponse>("/api/stats");
}
