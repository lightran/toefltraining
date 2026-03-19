import type { HistoryItem } from "../types/api";
import { formatDate } from "../utils/format";

interface HistoryTableProps {
  items: HistoryItem[];
}

export function HistoryTable({ items }: HistoryTableProps) {
  if (items.length === 0) {
    return <p className="empty-state">No attempts yet. Complete a practice item to build your history.</p>;
  }

  return (
    <div className="table-shell">
      <table>
        <thead>
          <tr>
            <th>When</th>
            <th>Pattern</th>
            <th>Topic</th>
            <th>Result</th>
            <th>Time</th>
            <th>User answer</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td>{formatDate(item.attempted_at)}</td>
              <td>{item.grammar_pattern}</td>
              <td>{item.topic}</td>
              <td>{item.is_correct ? "Correct" : item.timed_out ? "Timed out" : "Incorrect"}</td>
              <td>{item.time_spent_seconds.toFixed(1)}s</td>
              <td>{item.user_answer || "No completed response"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
