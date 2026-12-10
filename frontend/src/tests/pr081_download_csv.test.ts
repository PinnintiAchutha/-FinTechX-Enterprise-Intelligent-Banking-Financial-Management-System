import { describe, expect, it } from "vitest";
import { buildCsvContent, escapeCsvCell } from "../utils/downloadCsv";

describe("CSV export builder", () => {
  it("escapes formula prefixes and quotes commas cleanly", () => {
    expect(escapeCsvCell("=SUM(A1)")).toBe("'=SUM(A1)");
    expect(escapeCsvCell("Acme, Inc")).toBe('"Acme, Inc"');
    const csv = buildCsvContent(["Ref", "Memo"], [["TRF-1", "Payment, Jan"]]);
    expect(csv).toBe('Ref,Memo\nTRF-1,"Payment, Jan"');
  });
});
