import type { SubmissionResult } from "../types/api";

interface FeedbackPanelProps {
  result: SubmissionResult;
}

export function FeedbackPanel({ result }: FeedbackPanelProps) {
  return (
    <section className={`feedback-panel ${result.is_correct ? "correct" : "incorrect"}`}>
      <h2>{result.is_correct ? "Correct structure" : "Review needed"}</h2>
      <p>{result.feedback.grammar_correctness}</p>
      <p>{result.feedback.word_order_issues}</p>
      <p>{result.feedback.punctuation_issues}</p>
      <dl>
        <div>
          <dt>Your sentence</dt>
          <dd>{result.user_sentence || "No completed sentence submitted."}</dd>
        </div>
        <div>
          <dt>Correct sentence</dt>
          <dd>{result.correct_sentence}</dd>
        </div>
        <div>
          <dt>Time spent</dt>
          <dd>{result.feedback.time_spent_seconds.toFixed(1)} seconds</dd>
        </div>
        <div>
          <dt>Status</dt>
          <dd>{result.feedback.timed_out ? "Timed out" : "Submitted"}</dd>
        </div>
      </dl>
    </section>
  );
}
