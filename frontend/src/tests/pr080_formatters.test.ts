import { describe, expect, it } from "vitest";
import { formatCurrency, formatPercent, truncateMiddle } from "../utils/formatters";

describe("Frontend formatters", () => {
  it("formats currency, percentages, and middle-truncated strings", () => {
    expect(formatCurrency("12500.5")).toBe("$12,500.50");
    expect(formatCurrency("invalid")).toBe("$0.00");
    expect(formatPercent(87.456, 2)).toBe("87.46%");
    expect(truncateMiddle("FX109876543210")).toBe("FX1098...3210");
  });
});
