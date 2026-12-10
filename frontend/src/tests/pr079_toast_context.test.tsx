import React from "react";
import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { ToastProvider, useToast } from "../context/ToastContext";

const Probe: React.FC = () => {
  const { pushToast } = useToast();
  return (
    <button type="button" onClick={() => pushToast("Transfer succeeded", "success")}>
      Notify
    </button>
  );
};

describe("ToastProvider", () => {
  it("pushes and dismisses toast notifications", () => {
    render(
      <ToastProvider>
        <Probe />
      </ToastProvider>
    );
    fireEvent.click(screen.getByText("Notify"));
    expect(screen.getByText("Transfer succeeded")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Dismiss"));
    expect(screen.queryByText("Transfer succeeded")).not.toBeInTheDocument();
  });
});
