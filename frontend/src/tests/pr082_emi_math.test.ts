import { describe, expect, it } from "vitest";
import { calculateClientEmi } from "../utils/emiMath";

describe("Client EMI Math", () => {
  it("computes reducing balance EMI and zero-interest EMI accurately", () => {
    const zeroRate = calculateClientEmi(12000, 0, 12);
    expect(zeroRate.monthlyEmi).toBe(1000);
    expect(zeroRate.totalInterest).toBe(0);

    const std = calculateClientEmi(10000, 12, 12);
    expect(std.monthlyEmi).toBeCloseTo(888.49, 2);
    expect(std.totalInterest).toBeGreaterThan(600);
  });
});
