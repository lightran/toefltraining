import { formatSeconds } from "../utils/format";

interface TimerDisplayProps {
  remainingSeconds: number;
}

export function TimerDisplay({ remainingSeconds }: TimerDisplayProps) {
  const urgent = remainingSeconds <= 10;

  return (
    <section className={`timer-card ${urgent ? "urgent" : ""}`} aria-live="polite">
      <span>Time remaining</span>
      <strong>{formatSeconds(remainingSeconds)}</strong>
      <small>45-second TOEFL-style pressure</small>
    </section>
  );
}
