from collections import defaultdict
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.attempt import AttemptRecord
from app.models.exercise import ExerciseRecord
from app.models.session import ExamSessionRecord
from app.models.session_question import SessionQuestionRecord
from app.schemas.exercise import (
    ExerciseMetadata,
    ExerciseResponse,
    SubmissionFeedback,
    SubmissionRequest,
    SubmissionResponse,
)
from app.schemas.history import HistoryItem
from app.schemas.session import (
    SessionQuestionResponse,
    SessionQuestionSubmissionRequest,
    SessionQuestionSubmissionResponse,
    SessionStartResponse,
    SessionSummary,
)
from app.schemas.stats import GrammarMistakeStat, StatsResponse
from app.services.evaluator import SentenceEvaluator
from app.services.exercise_generator import ExerciseGenerator

router = APIRouter(prefix="/api")
generator = ExerciseGenerator()
evaluator = SentenceEvaluator()


def detect_sentence_end(sentence: str) -> str:
    if sentence and sentence[-1] in ".?!":
        return sentence[-1]
    return ""


def build_session_summary(session: ExamSessionRecord, questions: list[SessionQuestionRecord]) -> SessionSummary:
    total_questions = session.total_questions
    correct_answers = sum(1 for question in questions if question.is_correct)
    total_time_seconds = round(sum(question.time_spent_seconds for question in questions), 2)
    average_time_seconds = round(total_time_seconds / total_questions, 2) if total_questions else 0.0
    score_percent = round((correct_answers / total_questions) * 100, 2) if total_questions else 0.0
    return SessionSummary(
        session_id=session.id,
        total_questions=total_questions,
        correct_answers=correct_answers,
        score_percent=score_percent,
        total_time_seconds=total_time_seconds,
        average_time_seconds=average_time_seconds,
        completed_at=session.completed_at,
    )


@router.get("/exercises/new", response_model=ExerciseResponse)
def new_exercise(db: Session = Depends(get_db)) -> ExerciseResponse:
    exercise = generator.generate()
    db.add(
        ExerciseRecord(
            id=exercise.exercise_id,
            difficulty=exercise.difficulty,
            reference_sentence=exercise.reference_sentence,
            target_sentence=exercise.target_sentence,
            shuffled_chunks=exercise.shuffled_chunks,
            canonical_chunks=exercise.canonical_chunks,
            grammar_pattern=exercise.grammar_pattern,
            topic=exercise.topic,
            estimated_difficulty=exercise.estimated_difficulty,
        )
    )
    db.commit()
    return ExerciseResponse(
        exercise_id=exercise.exercise_id,
        difficulty=exercise.difficulty,
        question_number=exercise.question_number,
        reference_sentence=exercise.reference_sentence,
        shuffled_chunks=exercise.shuffled_chunks,
        canonical_correct_order=exercise.canonical_chunks,
        sentence_end=exercise.sentence_end,
        metadata=ExerciseMetadata(
            grammar_pattern=exercise.grammar_pattern,
            topic=exercise.topic,
            estimated_difficulty=exercise.estimated_difficulty,
            difficulty_level=exercise.difficulty_level,
        ),
    )


@router.post("/sessions/new", response_model=SessionStartResponse)
def start_session(db: Session = Depends(get_db)) -> SessionStartResponse:
    questions = generator.generate_session(total_questions=10)
    session = ExamSessionRecord(id=uuid4().hex, total_questions=len(questions))
    db.add(session)

    response_questions: list[SessionQuestionResponse] = []
    for question in questions:
        db.add(
            ExerciseRecord(
                id=question.exercise_id,
                difficulty=question.difficulty,
                reference_sentence=question.reference_sentence,
                target_sentence=question.target_sentence,
                shuffled_chunks=question.shuffled_chunks,
                canonical_chunks=question.canonical_chunks,
                grammar_pattern=question.grammar_pattern,
                topic=question.topic,
                estimated_difficulty=question.estimated_difficulty,
            )
        )
        db.add(
            SessionQuestionRecord(
                session_id=session.id,
                exercise_id=question.exercise_id,
                question_number=question.question_number or question.difficulty_level,
                difficulty_level=question.difficulty_level,
            )
        )
        response_questions.append(
            SessionQuestionResponse(
                exercise_id=question.exercise_id,
                question_number=question.question_number or question.difficulty_level,
                difficulty=question.difficulty,
                reference_sentence=question.reference_sentence,
                shuffled_chunks=question.shuffled_chunks,
                canonical_correct_order=question.canonical_chunks,
                sentence_end=question.sentence_end,
                metadata=ExerciseMetadata(
                    grammar_pattern=question.grammar_pattern,
                    topic=question.topic,
                    estimated_difficulty=question.estimated_difficulty,
                    difficulty_level=question.difficulty_level,
                ),
            )
        )

    db.commit()
    return SessionStartResponse(session_id=session.id, total_questions=len(response_questions), questions=response_questions)


@router.post("/sessions/{session_id}/questions/{question_number}/submit", response_model=SessionQuestionSubmissionResponse)
def submit_session_question(
    session_id: str,
    question_number: int,
    payload: SessionQuestionSubmissionRequest,
    db: Session = Depends(get_db),
) -> SessionQuestionSubmissionResponse:
    session = db.get(ExamSessionRecord, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    question = db.scalar(
        select(SessionQuestionRecord).where(
            SessionQuestionRecord.session_id == session_id,
            SessionQuestionRecord.question_number == question_number,
        )
    )
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")
    if question.submitted:
        raise HTTPException(status_code=409, detail="Question already submitted")

    exercise = db.get(ExerciseRecord, question.exercise_id)
    if exercise is None:
        raise HTTPException(status_code=404, detail="Exercise not found")

    sentence_end = detect_sentence_end(exercise.target_sentence)
    result = evaluator.evaluate(payload.ordered_chunks, exercise.canonical_chunks, sentence_end=sentence_end)

    question.submitted = True
    question.is_correct = result.is_correct
    question.timed_out = payload.timed_out
    question.time_spent_seconds = payload.time_spent_seconds
    question.user_answer = result.user_sentence
    question.ordered_chunks = payload.ordered_chunks

    attempt = AttemptRecord(
        exercise_id=exercise.id,
        reference_sentence=exercise.reference_sentence,
        target_correct_sentence=exercise.target_sentence,
        shuffled_chunks=exercise.shuffled_chunks,
        user_answer=result.user_sentence,
        ordered_chunks=payload.ordered_chunks,
        is_correct=result.is_correct,
        timed_out=payload.timed_out,
        time_spent_seconds=payload.time_spent_seconds,
        grammar_pattern=exercise.grammar_pattern,
        topic=exercise.topic,
        difficulty=f"level-{question.difficulty_level}",
        feedback_grammar=result.grammar_correctness,
        feedback_word_order=result.word_order_issues,
        feedback_punctuation=result.punctuation_issues,
    )
    db.add(attempt)
    db.flush()

    session_questions = db.scalars(
        select(SessionQuestionRecord).where(SessionQuestionRecord.session_id == session_id).order_by(SessionQuestionRecord.question_number)
    ).all()
    session_completed = all(item.submitted for item in session_questions)
    session_summary = None
    if session_completed:
        session.completed_at = datetime.now(timezone.utc)
        session_summary = build_session_summary(session, session_questions)

    db.commit()
    db.refresh(attempt)

    return SessionQuestionSubmissionResponse(
        attempt_id=attempt.id,
        exercise_id=exercise.id,
        question_number=question_number,
        is_correct=result.is_correct,
        user_sentence=result.user_sentence,
        correct_sentence=result.correct_sentence,
        feedback=SubmissionFeedback(
            grammar_correctness=result.grammar_correctness,
            word_order_issues=result.word_order_issues,
            punctuation_issues=result.punctuation_issues,
            time_spent_seconds=payload.time_spent_seconds,
            timed_out=payload.timed_out,
        ),
        session_completed=session_completed,
        session_summary=session_summary,
    )


@router.get("/sessions/{session_id}/summary", response_model=SessionSummary)
def get_session_summary(session_id: str, db: Session = Depends(get_db)) -> SessionSummary:
    session = db.get(ExamSessionRecord, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    questions = db.scalars(
        select(SessionQuestionRecord).where(SessionQuestionRecord.session_id == session_id).order_by(SessionQuestionRecord.question_number)
    ).all()
    return build_session_summary(session, questions)


@router.post("/exercises/{exercise_id}/submit", response_model=SubmissionResponse)
def submit_exercise(exercise_id: str, payload: SubmissionRequest, db: Session = Depends(get_db)) -> SubmissionResponse:
    exercise = db.get(ExerciseRecord, exercise_id)
    if exercise is None:
        raise HTTPException(status_code=404, detail="Exercise not found")

    sentence_end = detect_sentence_end(exercise.target_sentence)
    result = evaluator.evaluate(payload.ordered_chunks, exercise.canonical_chunks, sentence_end=sentence_end)
    attempt = AttemptRecord(
        exercise_id=exercise.id,
        reference_sentence=exercise.reference_sentence,
        target_correct_sentence=exercise.target_sentence,
        shuffled_chunks=exercise.shuffled_chunks,
        user_answer=result.user_sentence,
        ordered_chunks=payload.ordered_chunks,
        is_correct=result.is_correct,
        timed_out=payload.timed_out,
        time_spent_seconds=payload.time_spent_seconds,
        grammar_pattern=exercise.grammar_pattern,
        topic=exercise.topic,
        difficulty=exercise.difficulty,
        feedback_grammar=result.grammar_correctness,
        feedback_word_order=result.word_order_issues,
        feedback_punctuation=result.punctuation_issues,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return SubmissionResponse(
        attempt_id=attempt.id,
        exercise_id=exercise.id,
        is_correct=result.is_correct,
        user_sentence=result.user_sentence,
        correct_sentence=result.correct_sentence,
        feedback=SubmissionFeedback(
            grammar_correctness=result.grammar_correctness,
            word_order_issues=result.word_order_issues,
            punctuation_issues=result.punctuation_issues,
            time_spent_seconds=payload.time_spent_seconds,
            timed_out=payload.timed_out,
        ),
    )


@router.get("/history", response_model=list[HistoryItem])
def list_history(limit: int = Query(default=20, ge=1, le=100), db: Session = Depends(get_db)) -> list[HistoryItem]:
    attempts = db.scalars(select(AttemptRecord).order_by(desc(AttemptRecord.attempted_at)).limit(limit)).all()
    return [HistoryItem.model_validate(attempt) for attempt in attempts]


@router.get("/history/{attempt_id}", response_model=HistoryItem)
def get_history_item(attempt_id: int, db: Session = Depends(get_db)) -> HistoryItem:
    attempt = db.get(AttemptRecord, attempt_id)
    if attempt is None:
        raise HTTPException(status_code=404, detail="Attempt not found")
    return HistoryItem.model_validate(attempt)


@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)) -> StatsResponse:
    attempts = db.scalars(select(AttemptRecord)).all()
    total_attempts = len(attempts)
    correct_attempts = sum(1 for attempt in attempts if attempt.is_correct)
    average_time = round(sum(attempt.time_spent_seconds for attempt in attempts) / total_attempts, 2) if total_attempts else 0.0

    mistake_counter: defaultdict[str, int] = defaultdict(int)
    for attempt in attempts:
        if not attempt.is_correct:
            mistake_counter[attempt.grammar_pattern] += 1

    most_frequent = sorted(
        (GrammarMistakeStat(grammar_pattern=pattern, mistakes=count) for pattern, count in mistake_counter.items()),
        key=lambda item: item.mistakes,
        reverse=True,
    )[:5]

    return StatsResponse(
        total_attempts=total_attempts,
        correct_rate=round((correct_attempts / total_attempts) * 100, 2) if total_attempts else 0.0,
        average_time_seconds=average_time,
        most_frequent_grammar_pattern_mistakes=most_frequent,
    )
