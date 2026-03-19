import { act, render, screen } from "@testing-library/react";
import { vi } from "vitest";

import { useCountdown } from "../hooks/useCountdown";

function CountdownHarness({ onExpire }: { onExpire: () => void }) {
  const remainingSeconds = useCountdown({
    durationSeconds: 3,
    isRunning: true,
    resetKey: 1,
    onExpire,
  });

  return <div>{remainingSeconds}</div>;
}

describe("useCountdown", () => {
  beforeEach(() => {
    vi.useFakeTimers();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("counts down and fires once on expiry", async () => {
    const onExpire = vi.fn();
    render(<CountdownHarness onExpire={onExpire} />);

    expect(screen.getByText("3")).toBeInTheDocument();

    await act(async () => {
      await vi.advanceTimersByTimeAsync(2000);
    });
    expect(screen.getByText("1")).toBeInTheDocument();

    await act(async () => {
      await vi.advanceTimersByTimeAsync(1000);
    });
    expect(screen.getByText("0")).toBeInTheDocument();
    expect(onExpire).toHaveBeenCalledTimes(1);
  });
});
