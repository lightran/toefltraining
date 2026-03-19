from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class ExerciseRecord(Base):
    __tablename__ = "exercises"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    difficulty: Mapped[str] = mapped_column(String(24), default="hard")
    reference_sentence: Mapped[str] = mapped_column(String(500))
    target_sentence: Mapped[str] = mapped_column(String(500))
    shuffled_chunks: Mapped[list[str]] = mapped_column(JSON)
    canonical_chunks: Mapped[list[str]] = mapped_column(JSON)
    grammar_pattern: Mapped[str] = mapped_column(String(120))
    topic: Mapped[str] = mapped_column(String(80))
    estimated_difficulty: Mapped[float] = mapped_column(Float, default=4.8)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
