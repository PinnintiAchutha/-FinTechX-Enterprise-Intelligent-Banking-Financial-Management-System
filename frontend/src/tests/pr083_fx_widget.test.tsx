import React from "react";
import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { FXConverterWidget } from "../components/FXConverterWidget";

describe("FXConverterWidget", () => {
  it("converts simulated USD to EUR and updates on input change", () => {
    render(<FXConverterWidget />);
    expect(screen.getByTestId("fx-converted-output").textContent).toContain("92.00 EUR");
    fireEvent.change(screen.getByLabelText("FX Amount"), { target: { value: "200" } });
    expect(screen.getByTestId("fx-converted-output").textContent).toContain("184.00 EUR");
  });
});
