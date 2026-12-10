import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { EmptyState } from "../components/EmptyState";

describe("EmptyState", () => {
  it("renders title, description, and optional CTA action", () => {
    const onAction = vi.fn();
    render(
      <EmptyState
        title="No Beneficiaries"
        description="Add a trusted recipient to send transfers quickly."
        actionLabel="Add Beneficiary"
        onAction={onAction}
      />
    );
    expect(screen.getByText("No Beneficiaries")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Add Beneficiary"));
    expect(onAction).toHaveBeenCalledTimes(1);
  });
});
