import React from "react";
import { describe, expect, it } from "vitest";
import { render } from "@testing-library/react";
import { SkeletonCard, SkeletonTable } from "../components/Skeleton";

describe("Skeleton loading placeholders", () => {
  it("renders accessible busy skeleton card and table", () => {
    const { container } = render(
      <>
        <SkeletonCard lines={4} />
        <SkeletonTable rows={3} />
      </>
    );
    expect(container.querySelectorAll('[aria-busy="true"]').length).toBe(2);
  });
});
