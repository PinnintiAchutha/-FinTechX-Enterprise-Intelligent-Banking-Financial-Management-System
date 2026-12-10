import { expect, test } from "@playwright/test";

test.describe("FinTechX Staff & Risk Role E2E Workflows", () => {
  test("admin can sign in and inspect ledger and reconciliation", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Admin" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();

    await expect(page.getByText("System Administrator Dashboard")).toBeVisible();
    await page.getByRole("link", { name: "Ledger & Reconcile" }).click();
    await expect(page.getByText("Double-Entry Ledger & Reconciliation")).toBeVisible();
  });

  test("risk analyst can sign in and inspect fraud alerts", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "Risk Analyst" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();

    await expect(page.getByText("Risk & Fraud Analyst Command Center")).toBeVisible();
    await page.getByRole("link", { name: "Fraud & Compliance" }).click();
    await expect(page.getByText("Fraud Alerts & Regulatory Compliance")).toBeVisible();
  });
});
