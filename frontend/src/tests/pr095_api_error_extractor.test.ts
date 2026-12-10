import { describe, expect, it } from "vitest";
import { AxiosError, AxiosHeaders } from "axios";
import { extractErrorMessage } from "../api/client";

describe("extractErrorMessage", () => {
  it("extracts domain error detail from AxiosError payloads", () => {
    const err = new AxiosError(
      "Bad Request",
      "400",
      undefined,
      undefined,
      {
        status: 400,
        statusText: "Bad Request",
        headers: {},
        config: { headers: new AxiosHeaders() },
        data: { error: { detail: "Insufficient available balance." } },
      }
    );
    expect(extractErrorMessage(err)).toBe("Insufficient available balance.");
  });

  it("returns fallback message for non-Axios errors", () => {
    expect(extractErrorMessage(new Error("boom"))).toBe("An unexpected error occurred.");
  });
});
