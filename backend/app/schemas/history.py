from datetime import datetime

from pydantic import BaseModel


class HistoryItem(BaseModel):
    id: int
    exercise_id: str
    attempted_at: datetime
    reference_sentence: str
    target_correct_sentence: str
    shuffled_chunks: list[str]
    user_answer: str
    ordered_chunks: list[str]
    is_correct: bool
    timed_out: bool
    time_spent_seconds: float
    grammar_pattern: str
    topic: str
    difficulty: str

    model_config = {"from_attributes": True}
