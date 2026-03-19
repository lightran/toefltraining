from pydantic import BaseModel, Field


class ExerciseMetadata(BaseModel):
    grammar_pattern: str
    topic: str
    estimated_difficulty: float
    difficulty_level: int | None = None


class ExerciseResponse(BaseModel):
    exercise_id: str
    difficulty: str
    question_number: int | None = None
    reference_sentence: str
    shuffled_chunks: list[str]
    canonical_correct_order: list[str]
    sentence_end: str = "."
    metadata: ExerciseMetadata


class SubmissionRequest(BaseModel):
    ordered_chunks: list[str] = Field(default_factory=list)
    time_spent_seconds: float = Field(ge=0, le=120)
    timed_out: bool = False


class SubmissionFeedback(BaseModel):
    grammar_correctness: str
    word_order_issues: str
    punctuation_issues: str
    time_spent_seconds: float
    timed_out: bool


class SubmissionResponse(BaseModel):
    attempt_id: int
    exercise_id: str
    is_correct: bool
    user_sentence: str
    correct_sentence: str
    feedback: SubmissionFeedback
