import React from "react";
import { describe, expect, it } from "vitest";
import { act, render, screen } from "@testing-library/react";
import { useDebounce } from "../hooks/useDebounce";

const DebounceProbe: React.FC<{ value: string }> = ({ value }) => {
  const debounced = useDebounce(value, 200);
  return <span data-testid="debounced">{debounced}</span>;
};

describe("useDebounce hook", () => {
  it("delays updates until debounce window expires", () => {
    vi.useFakeTimers();
    const { rerender } = render(<DebounceProbe value="a" />);
    expect(screen.getByTestId("debounced").textContent).toBe("a");

    rerender(<DebounceProbe value="abc" />);
    expect(screen.getByTestId("debounced").textContent).toBe("a");

    act(() => {
      vi.advanceTimersByTime(250);
    });
    expect(screen.getByTestId("debounced").textContent).toBe("abc");
    vi.useRealTimers();
  });
});
