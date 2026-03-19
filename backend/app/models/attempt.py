from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class AttemptRecord(Base):
    __tablename__ = "attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exercise_id: Mapped[str] = mapped_column(ForeignKey("exercises.id"), index=True)
    attempted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    reference_sentence: Mapped[str] = mapped_column(String(500))
    target_correct_sentence: Mapped[str] = mapped_column(String(500))
    shuffled_chunks: Mapped[list[str]] = mapped_column(JSON)
    user_answer: Mapped[str] = mapped_column(Text)
    ordered_chunks: Mapped[list[str]] = mapped_column(JSON)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    timed_out: Mapped[bool] = mapped_column(Boolean, default=False)
    time_spent_seconds: Mapped[float] = mapped_column(Float)
    grammar_pattern: Mapped[str] = mapped_column(String(120))
    topic: Mapped[str] = mapped_column(String(80))
    difficulty: Mapped[str] = mapped_column(String(24))
    feedback_grammar: Mapped[str] = mapped_column(Text)
    feedback_word_order: Mapped[str] = mapped_column(Text)
    feedback_punctuation: Mapped[str] = mapped_column(Text)
