import { useEffect, useRef, useState } from "react";

interface UseCountdownOptions {
  durationSeconds: number;
  isRunning: boolean;
  resetKey: string | number;
  onExpire: () => void;
}

export function useCountdown({ durationSeconds, isRunning, resetKey, onExpire }: UseCountdownOptions) {
  const [remainingSeconds, setRemainingSeconds] = useState(durationSeconds);
  const hasExpiredRef = useRef(false);

  useEffect(() => {
    setRemainingSeconds(durationSeconds);
    hasExpiredRef.current = false;
  }, [durationSeconds, resetKey]);

  useEffect(() => {
    if (!isRunning) {
      return undefined;
    }

    if (remainingSeconds <= 0) {
      if (!hasExpiredRef.current) {
        hasExpiredRef.current = true;
        onExpire();
      }
      return undefined;
    }

    const intervalId = window.setInterval(() => {
      setRemainingSeconds((current) => Math.max(0, current - 1));
    }, 1000);

    return () => window.clearInterval(intervalId);
  }, [isRunning, onExpire, remainingSeconds]);

  return remainingSeconds;
}
