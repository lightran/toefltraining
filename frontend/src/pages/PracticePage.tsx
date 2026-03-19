import { useEffect, useMemo, useRef, useState } from "react";

import { startSession, submitSessionQuestion } from "../api/client";
import { FeedbackPanel } from "../components/FeedbackPanel";
import { SentenceBuilder } from "../components/SentenceBuilder";
import { TimerDisplay } from "../components/TimerDisplay";
import { useCountdown } from "../hooks/useCountdown";
import { formatSeconds } from "../utils/format";
import type { SessionQuestion, SessionQuestionSubmissionResponse, SessionSummary } from "../types/api";

const EXERCISE_DURATION_SECONDS = 45;

type PracticeStatus = "loading" | "active" | "submitted" | "completed" | "error";

export function PracticePage() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [questions, setQuestions] = useState<SessionQuestion[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [availableChunks, setAvailableChunks] = useState<string[]>([]);
  const [answerChunks, setAnswerChunks] = useState<string[]>([]);
  const [submission, setSubmission] = useState<SessionQuestionSubmissionResponse | null>(null);
  const [summary, setSummary] = useState<SessionSummary | null>(null);
  const [status, setStatus] = useState<PracticeStatus>("loading");
  const [error, setError] = useState<string | null>(null);
  const [resetKey, setResetKey] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const autoSubmittingRef = useRef(false);

  const currentQuestion = useMemo(() => questions[currentIndex] ?? null, [questions, currentIndex]);

  function prepareQuestion(question: SessionQuestion) {
    setAvailableChunks(question.shuffled_chunks);
    setAnswerChunks([]);
    setSubmission(null);
    setResetKey((current) => current + 1);
    autoSubmittingRef.current = false;
    setStatus("active");
  }

  async function loadSession() {
    setStatus("loading");
    setError(null);
    setSummary(null);
    setSubmission(null);
    setSubmitting(false);
    autoSubmittingRef.current = false;

    try {
      const nextSession = await startSession();
      setSessionId(nextSession.session_id);
      setQuestions(nextSession.questions);
      setCurrentIndex(0);
      prepareQuestion(nextSession.questions[0]);
    } catch (requestError) {
      setStatus("error");
      setError(requestError instanceof Error ? requestError.message : "Unable to start a TOEFL-style session.");
    }
  }

  useEffect(() => {
    void loadSession();
  }, []);

  async function finalizeAttempt(timedOut: boolean) {
    if (!sessionId || !currentQuestion || status !== "active" || submitting) {
      return;
    }

    setSubmitting(true);
    const timeSpentSeconds = EXERCISE_DURATION_SECONDS - remainingSeconds;

    try {
      const result = await submitSessionQuestion(sessionId, currentQuestion.question_number, {
        ordered_chunks: answerChunks,
        time_spent_seconds: timeSpentSeconds,
        timed_out: timedOut,
      });
      setSubmission(result);
      if (result.session_completed) {
        setSummary(result.session_summary);
        setStatus("completed");
      } else {
        setStatus("submitted");
      }
    } catch (requestError) {
      setStatus("error");
      setError(requestError instanceof Error ? requestError.message : "Unable to submit this question.");
    } finally {
      setSubmitting(false);
    }
  }

  const remainingSeconds = useCountdown({
    durationSeconds: EXERCISE_DURATION_SECONDS,
    isRunning: status === "active",
    resetKey,
    onExpire: () => {
      if (autoSubmittingRef.current) {
        return;
      }
      autoSubmittingRef.current = true;
      void finalizeAttempt(true);
    },
  });

  function addChunk(index: number) {
    const chunk = availableChunks[index];
    setAvailableChunks((current) => current.filter((_, currentIndex) => currentIndex !== index));
    setAnswerChunks((current) => [...current, chunk]);
  }

  function insertChunk(targetIndex: number, source: { index: number; zone: "available" | "answer" }) {
    if (source.zone === "available") {
      const chunk = availableChunks[source.index];
      setAvailableChunks((current) => current.filter((_, currentIndex) => currentIndex !== source.index));
      setAnswerChunks((current) => {
        const next = [...current];
        next.splice(targetIndex, 0, chunk);
        return next;
      });
      return;
    }

    setAnswerChunks((current) => {
      const next = [...current];
      const [chunk] = next.splice(source.index, 1);
      const adjustedTarget = source.index < targetIndex ? targetIndex - 1 : targetIndex;
      next.splice(adjustedTarget, 0, chunk);
      return next;
    });
  }

  function moveChunk(index: number, direction: -1 | 1) {
    setAnswerChunks((current) => {
      const next = [...current];
      const targetIndex = index + direction;
      [next[index], next[targetIndex]] = [next[targetIndex], next[index]];
      return next;
    });
  }

  function removeChunk(index: number) {
    setAnswerChunks((current) => {
      const next = [...current];
      const [removed] = next.splice(index, 1);
      setAvailableChunks((available) => [...available, removed]);
      return next;
    });
  }

  function resetAttempt() {
    if (!currentQuestion || status !== "active") {
      return;
    }
    setAvailableChunks(currentQuestion.shuffled_chunks);
    setAnswerChunks([]);
  }

  function goToNextQuestion() {
    const nextIndex = currentIndex + 1;
    const nextQuestion = questions[nextIndex];
    if (!nextQuestion) {
      return;
    }
    setCurrentIndex(nextIndex);
    prepareQuestion(nextQuestion);
  }

  return (
    <div className="practice-screen">
      <section className="exercise-stage">
        <div className="exercise-topline">
          <div>
            <p className="prompt-title">Make an appropriate sentence.</p>
            <div className="session-progress">
              <span>Question {currentQuestion?.question_number ?? 0} of {questions.length || 10}</span>
              <span>Level {currentQuestion?.metadata.difficulty_level ?? "-"}</span>
            </div>
          </div>
          <TimerDisplay remainingSeconds={remainingSeconds} />
        </div>

        {error ? <p className="error-banner">{error}</p> : null}

        <div className="prompt-row">
          <div className="speaker-avatar" aria-hidden="true">
            T
          </div>
          <div className="reference-bubble">
            <p className="reference-sentence">{currentQuestion?.reference_sentence ?? "Loading conversation..."}</p>
          </div>
        </div>

        {currentQuestion ? (
          <SentenceBuilder
            availableChunks={availableChunks}
            answerChunks={answerChunks}
            slotCount={currentQuestion.canonical_correct_order.length}
            disabled={status !== "active" || submitting}
            sentenceEnd={currentQuestion.sentence_end}
            sentenceStartChunk={currentQuestion.canonical_correct_order[0]}
            onAddChunk={addChunk}
            onInsertChunk={insertChunk}
            onMoveChunk={moveChunk}
            onRemoveChunk={removeChunk}
          />
        ) : null}

        <div className="exercise-footer">
          <div className="exercise-meta minimal">
            <span>{currentQuestion?.metadata.grammar_pattern ?? "Loading pattern"}</span>
            <span>{currentQuestion?.metadata.topic ?? "Loading topic"}</span>
          </div>
          <div className="action-row">
            <button type="button" onClick={() => void finalizeAttempt(false)} disabled={status !== "active" || submitting}>
              Submit answer
            </button>
            <button type="button" className="secondary" onClick={resetAttempt} disabled={status !== "active" || submitting}>
              Reset attempt
            </button>
            {status === "submitted" ? (
              <button type="button" className="secondary" onClick={goToNextQuestion}>
                Next question
              </button>
            ) : null}
            <button type="button" className="secondary" onClick={() => void loadSession()} disabled={submitting}>
              Restart 10-question set
            </button>
          </div>
        </div>
      </section>

      {submission ? <FeedbackPanel result={submission} /> : null}

      {summary ? (
        <section className="feedback-panel correct summary-panel">
          <h2>Session summary</h2>
          <div className="summary-grid">
            <article className="stat-card">
              <span>Score</span>
              <strong>{summary.correct_answers}/{summary.total_questions}</strong>
            </article>
            <article className="stat-card">
              <span>Percentage</span>
              <strong>{summary.score_percent.toFixed(0)}%</strong>
            </article>
            <article className="stat-card">
              <span>Total time</span>
              <strong>{formatSeconds(summary.total_time_seconds)}</strong>
            </article>
            <article className="stat-card">
              <span>Average per question</span>
              <strong>{summary.average_time_seconds.toFixed(1)}s</strong>
            </article>
          </div>
        </section>
      ) : null}
    </div>
  );
}
