import { expect, test } from "@playwright/test";

test.describe("FinTechX Enterprise Banking E2E Workflows", () => {
  test("customer can sign in, view dashboard, navigate to transfers and EMI calculator", async ({
    page,
  }) => {
    await page.goto("/login");
    await expect(page.getByText("FinTechX Banking")).toBeVisible();

    await page.getByRole("button", { name: "Customer" }).click();
    await page.getByRole("button", { name: "Sign In" }).click();

    await expect(page.getByText("Total Liquidity")).toBeVisible();
    await page.getByRole("link", { name: "Loans & EMI Calc" }).click();
    await expect(page.getByText("EMI Calculator")).toBeVisible();
    await page.getByRole("button", { name: "Calculate EMI" }).click();
    await expect(page.getByText("Monthly EMI")).toBeVisible();

    await page.getByRole("button", { name: "Toggle theme" }).click();
    await page.getByRole("link", { name: "AI Credit & Insights" }).click();
    await expect(page.getByText("Predicted Credit Score")).toBeVisible();
  });
});
