from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.exercise import ExerciseMetadata, SubmissionFeedback


class SessionQuestionResponse(BaseModel):
    exercise_id: str
    question_number: int
    difficulty: str
    reference_sentence: str
    shuffled_chunks: list[str]
    canonical_correct_order: list[str]
    sentence_end: str = "."
    metadata: ExerciseMetadata


class SessionStartResponse(BaseModel):
    session_id: str
    total_questions: int
    questions: list[SessionQuestionResponse]


class SessionSummary(BaseModel):
    session_id: str
    total_questions: int
    correct_answers: int
    score_percent: float
    total_time_seconds: float
    average_time_seconds: float
    completed_at: datetime | None = None


class SessionQuestionSubmissionRequest(BaseModel):
    ordered_chunks: list[str] = Field(default_factory=list)
    time_spent_seconds: float = Field(ge=0, le=120)
    timed_out: bool = False


class SessionQuestionSubmissionResponse(BaseModel):
    attempt_id: int
    exercise_id: str
    question_number: int
    is_correct: bool
    user_sentence: str
    correct_sentence: str
    feedback: SubmissionFeedback
    session_completed: bool
    session_summary: SessionSummary | None = None
