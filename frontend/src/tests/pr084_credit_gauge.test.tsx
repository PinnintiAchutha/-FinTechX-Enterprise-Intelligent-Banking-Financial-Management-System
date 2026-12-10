import React from "react";
import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { CreditScoreGauge } from "../components/CreditScoreGauge";

describe("CreditScoreGauge", () => {
  it("renders score, band, and accessible progressbar bounds", () => {
    render(<CreditScoreGauge score={780} band="EXCELLENT" />);
    expect(screen.getByText("780")).toBeInTheDocument();
    expect(screen.getByText("EXCELLENT")).toBeInTheDocument();
    const bar = screen.getByRole("progressbar");
    expect(bar.getAttribute("aria-valuenow")).toBe("780");
  });
});
