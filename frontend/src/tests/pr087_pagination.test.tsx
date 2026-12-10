import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { PaginationControls } from "../components/PaginationControls";

describe("PaginationControls", () => {
  it("disables Previous on page 1 and calls onPageChange on Next", () => {
    const onPageChange = vi.fn();
    render(
      <PaginationControls page={1} totalPages={4} totalCount={75} onPageChange={onPageChange} />
    );
    expect(screen.getByText("Previous")).toBeDisabled();
    fireEvent.click(screen.getByText("Next"));
    expect(onPageChange).toHaveBeenCalledWith(2);
  });
});
