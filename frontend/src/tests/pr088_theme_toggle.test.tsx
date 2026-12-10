import React from "react";
import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { ThemeProvider } from "../context/ThemeContext";
import { ThemeToggleButton } from "../components/ThemeToggleButton";

describe("ThemeToggleButton", () => {
  it("switches accessible theme label when clicked", () => {
    render(
      <ThemeProvider>
        <ThemeToggleButton />
      </ThemeProvider>
    );
    const btn = screen.getByRole("button");
    expect(btn).toHaveAttribute("aria-label", "Switch to light theme");
    fireEvent.click(btn);
    expect(btn).toHaveAttribute("aria-label", "Switch to dark theme");
  });
});
