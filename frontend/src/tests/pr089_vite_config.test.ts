import { describe, expect, it } from "vitest";
import viteConfigRaw from "../../vite.config.ts?raw";

describe("Vite production chunk configuration", () => {
  it("defines manualChunks for vendor, charts, and icons", () => {
    expect(viteConfigRaw).toContain("manualChunks");
    expect(viteConfigRaw).toContain("charts");
    expect(viteConfigRaw).toContain("recharts");
    expect(viteConfigRaw).toContain("react-router-dom");
  });
});
