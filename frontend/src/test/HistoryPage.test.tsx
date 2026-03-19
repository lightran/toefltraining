import { screen } from "@testing-library/react";
import { vi } from "vitest";

import { HistoryPage } from "../pages/HistoryPage";
import { renderWithRouter } from "./test-utils";

vi.mock("../api/client", () => ({
  fetchHistory: vi.fn(),
}));

const { fetchHistory } = await import("../api/client");

describe("HistoryPage", () => {
  beforeEach(() => {
    vi.mocked(fetchHistory).mockResolvedValue([
      {
        id: 1,
        exercise_id: "attempt-1",
        attempted_at: "2026-03-19T13:00:00Z",
        reference_sentence: "The committee reviewed the report before announcing its decision.",
        target_correct_sentence: "If the survey had included part-time students, the committee would have drawn a broader conclusion.",
        shuffled_chunks: ["If the survey", "had included part-time students,", "the committee would have", "drawn a broader", "conclusion."],
        user_answer: "If the survey had included part-time students, the committee would have drawn a broader conclusion.",
        ordered_chunks: ["If the survey", "had included part-time students,", "the committee would have", "drawn a broader", "conclusion."],
        is_correct: true,
        timed_out: false,
        time_spent_seconds: 17.2,
        grammar_pattern: "if + past/perfect structures",
        topic: "research",
        difficulty: "hard",
      },
    ]);
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it("renders the recent attempts table", async () => {
    renderWithRouter(<HistoryPage />, ["/history"]);

    expect(await screen.findByText(/if \+ past\/perfect structures/i)).toBeInTheDocument();
    expect(screen.getByText(/Correct/i)).toBeInTheDocument();
    expect(screen.getByText(/17.2s/i)).toBeInTheDocument();
  });
});
