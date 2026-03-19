import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import { PracticePage } from "../pages/PracticePage";
import { renderWithRouter } from "./test-utils";

vi.mock("../api/client", () => ({
  startSession: vi.fn(),
  submitSessionQuestion: vi.fn(),
}));

const { startSession, submitSessionQuestion } = await import("../api/client");

describe("PracticePage submission", () => {
  beforeEach(() => {
    vi.mocked(startSession).mockResolvedValue({
      session_id: "session-1",
      total_questions: 1,
      questions: [
        {
          exercise_id: "exercise-submit",
          question_number: 1,
          difficulty: "hard",
          reference_sentence: "The new student center opened earlier this month.",
          shuffled_chunks: ["The", "new", "student", "center", "stays", "open", "later"],
          canonical_correct_order: ["The", "new", "student", "center", "stays", "open", "later"],
          sentence_end: ".",
          metadata: {
            grammar_pattern: "simple present statement",
            topic: "campus services",
            estimated_difficulty: 1,
            difficulty_level: 1,
          },
        },
      ],
    });
    vi.mocked(submitSessionQuestion).mockResolvedValue({
      attempt_id: 4,
      exercise_id: "exercise-submit",
      question_number: 1,
      is_correct: true,
      user_sentence: "The new student center stays open later.",
      correct_sentence: "The new student center stays open later.",
      feedback: {
        grammar_correctness: "The sentence is grammatically correct and matches the intended TOEFL-style structure.",
        word_order_issues: "Chunk order is fully correct.",
        punctuation_issues: "Punctuation placement matches the expected sentence.",
        time_spent_seconds: 12.4,
        timed_out: false,
      },
      session_completed: true,
      session_summary: {
        session_id: "session-1",
        total_questions: 1,
        correct_answers: 1,
        score_percent: 100,
        total_time_seconds: 12.4,
        average_time_seconds: 12.4,
        completed_at: null,
      },
    });
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it("submits the built sentence and shows the session summary", async () => {
    const user = userEvent.setup();
    renderWithRouter(<PracticePage />);

    await screen.findByText(/Make an appropriate sentence./i);

    await user.click(screen.getByRole("button", { name: "the" }));
    await user.click(screen.getByRole("button", { name: "new" }));
    await user.click(screen.getByRole("button", { name: "student" }));
    await user.click(screen.getByRole("button", { name: "center" }));
    await user.click(screen.getByRole("button", { name: "stays" }));
    await user.click(screen.getByRole("button", { name: "open" }));
    await user.click(screen.getByRole("button", { name: "later" }));
    await user.click(screen.getByRole("button", { name: /Submit answer/i }));

    expect(await screen.findByText(/Correct structure/i)).toBeInTheDocument();
    expect(await screen.findByText(/Session summary/i)).toBeInTheDocument();
    expect(submitSessionQuestion).toHaveBeenCalledWith(
      "session-1",
      1,
      expect.objectContaining({
        ordered_chunks: ["The", "new", "student", "center", "stays", "open", "later"],
        timed_out: false,
      }),
    );
  });
});
