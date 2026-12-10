import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Landmark } from "lucide-react";
import { StatusBadge } from "../components/StatusBadge";
import { StatCard } from "../components/StatCard";
import { DataTable } from "../components/DataTable";
import { ThemeProvider, useTheme } from "../context/ThemeContext";
import { AuthProvider } from "../context/AuthContext";
import { LoginPage } from "../pages/LoginPage";
import { RegisterPage } from "../pages/RegisterPage";

const ThemeProbe: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  return (
    <div>
      <span data-testid="theme-val">{theme}</span>
      <button type="button" onClick={toggleTheme}>
        Switch Theme
      </button>
    </div>
  );
};

describe("FinTechX UI Components", () => {
  it.each([
    ["ACTIVE", "ACTIVE"],
    ["UNDER_REVIEW", "UNDER REVIEW"],
    ["PAID_OFF", "PAID OFF"],
    ["CONFIRMED_FRAUD", "CONFIRMED FRAUD"],
    ["ON_TRACK", "ON TRACK"],
    ["EXCEEDED", "EXCEEDED"],
    ["DISBURSED", "DISBURSED"],
    ["FROZEN", "FROZEN"],
    ["BLOCKED", "BLOCKED"],
    ["REFUNDED", "REFUNDED"],
  ])("renders StatusBadge cleanly for %s", (input, expected) => {
    render(<StatusBadge value={input} />);
    expect(screen.getByText(expected)).toBeInTheDocument();
  });

  it("renders StatCard title, value, and subtitle", () => {
    render(
      <StatCard
        title="Total Liquidity"
        value="$52,400.00"
        subtitle="3 active accounts"
        icon={Landmark}
        accent="emerald"
      />
    );
    expect(screen.getByText("Total Liquidity")).toBeInTheDocument();
    expect(screen.getByText("$52,400.00")).toBeInTheDocument();
    expect(screen.getByText("3 active accounts")).toBeInTheDocument();
  });

  it("renders DataTable rows, empty state, search, and pagination", () => {
    const onSearch = vi.fn();
    const onPage = vi.fn();
    const { rerender } = render(
      <DataTable
        data={[{ id: "1", ref: "TRF-001", amount: "250.00" }]}
        columns={[
          { header: "Ref", render: (r) => r.ref },
          { header: "Amount", render: (r) => `$${r.amount}` },
        ]}
        searchValue=""
        onSearchChange={onSearch}
        page={1}
        totalPages={3}
        onPageChange={onPage}
      />
    );
    expect(screen.getByText("TRF-001")).toBeInTheDocument();
    expect(screen.getByText("$250.00")).toBeInTheDocument();

    fireEvent.change(screen.getByPlaceholderText("Search records..."), {
      target: { value: "TRF" },
    });
    expect(onSearch).toHaveBeenCalledWith("TRF");

    fireEvent.click(screen.getByText(/Next/i));
    expect(onPage).toHaveBeenCalledWith(2);

    rerender(
      <DataTable
        data={[]}
        columns={[{ header: "Ref", render: (r: any) => r.ref }]}
        emptyText="No transactions"
      />
    );
    expect(screen.getByText("No transactions")).toBeInTheDocument();
  });

  it("toggles between dark and light theme via ThemeProvider", () => {
    render(
      <ThemeProvider>
        <ThemeProbe />
      </ThemeProvider>
    );
    expect(screen.getByTestId("theme-val").textContent).toBe("dark");
    fireEvent.click(screen.getByText("Switch Theme"));
    expect(screen.getByTestId("theme-val").textContent).toBe("light");
  });

  it("renders LoginPage with quick-fill role buttons", () => {
    render(
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter>
            <LoginPage />
          </MemoryRouter>
        </AuthProvider>
      </ThemeProvider>
    );
    expect(screen.getByText("FinTechX Banking")).toBeInTheDocument();
    expect(screen.getByText("Admin")).toBeInTheDocument();
    expect(screen.getByText("Risk Analyst")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Admin"));
    const emailInput = screen.getByDisplayValue("admin@fintechx.demo");
    expect(emailInput).toBeInTheDocument();
  });

  it("renders RegisterPage form fields", () => {
    render(
      <ThemeProvider>
        <AuthProvider>
          <MemoryRouter>
            <RegisterPage />
          </MemoryRouter>
        </AuthProvider>
      </ThemeProvider>
    );
    expect(screen.getByText("Create FinTechX Account")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Register/i })).toBeInTheDocument();
  });
});
