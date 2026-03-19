export interface ExerciseMetadata {
  grammar_pattern: string;
  topic: string;
  estimated_difficulty: number;
  difficulty_level?: number | null;
}

export interface Exercise {
  exercise_id: string;
  difficulty: string;
  question_number?: number | null;
  reference_sentence: string;
  shuffled_chunks: string[];
  canonical_correct_order: string[];
  sentence_end: string;
  metadata: ExerciseMetadata;
}

export interface SubmissionPayload {
  ordered_chunks: string[];
  time_spent_seconds: number;
  timed_out: boolean;
}

export interface SubmissionFeedback {
  grammar_correctness: string;
  word_order_issues: string;
  punctuation_issues: string;
  time_spent_seconds: number;
  timed_out: boolean;
}

export interface SubmissionResult {
  attempt_id: number;
  exercise_id: string;
  is_correct: boolean;
  user_sentence: string;
  correct_sentence: string;
  feedback: SubmissionFeedback;
}

export interface SessionQuestion extends Exercise {
  question_number: number;
}

export interface SessionStartResponse {
  session_id: string;
  total_questions: number;
  questions: SessionQuestion[];
}

export interface SessionSummary {
  session_id: string;
  total_questions: number;
  correct_answers: number;
  score_percent: number;
  total_time_seconds: number;
  average_time_seconds: number;
  completed_at?: string | null;
}

export interface SessionQuestionSubmissionResponse extends SubmissionResult {
  question_number: number;
  session_completed: boolean;
  session_summary: SessionSummary | null;
}

export interface HistoryItem {
  id: number;
  exercise_id: string;
  attempted_at: string;
  reference_sentence: string;
  target_correct_sentence: string;
  shuffled_chunks: string[];
  user_answer: string;
  ordered_chunks: string[];
  is_correct: boolean;
  timed_out: boolean;
  time_spent_seconds: number;
  grammar_pattern: string;
  topic: string;
  difficulty: string;
}

export interface GrammarMistakeStat {
  grammar_pattern: string;
  mistakes: number;
}

export interface StatsResponse {
  total_attempts: number;
  correct_rate: number;
  average_time_seconds: number;
  most_frequent_grammar_pattern_mistakes: GrammarMistakeStat[];
}
