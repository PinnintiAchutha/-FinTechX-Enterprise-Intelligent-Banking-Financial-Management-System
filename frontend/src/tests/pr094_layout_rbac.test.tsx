import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Layout } from "../components/Layout";
import { ThemeProvider } from "../context/ThemeContext";
import * as AuthMod from "../context/AuthContext";

describe("Layout role-based navigation", () => {
  it("hides staff routes for CUSTOMER and shows them for ADMIN", () => {
    vi.spyOn(AuthMod, "useAuth").mockReturnValue({
      user: {
        id: "1",
        email: "cust@test.com",
        username: "cust",
        first_name: "Alex",
        last_name: "Morgan",
        full_name: "Alex Morgan",
        phone_number: "",
        role: "CUSTOMER",
        is_active: true,
        is_email_verified: true,
        mfa_enabled: false,
        preferred_theme: "dark",
        created_at: "",
      },
      loading: false,
      login: vi.fn(),
      register: vi.fn(),
      logout: vi.fn(),
      refreshUser: vi.fn(),
    });

    const { unmount } = render(
      <ThemeProvider>
        <MemoryRouter>
          <Layout />
        </MemoryRouter>
      </ThemeProvider>
    );
    expect(screen.getByText("Accounts & Deposits")).toBeInTheDocument();
    expect(screen.queryByText("Ledger & Reconcile")).not.toBeInTheDocument();
    unmount();

    vi.spyOn(AuthMod, "useAuth").mockReturnValue({
      user: {
        id: "2",
        email: "admin@test.com",
        username: "admin",
        first_name: "Elena",
        last_name: "Vance",
        full_name: "Elena Vance",
        phone_number: "",
        role: "ADMIN",
        is_active: true,
        is_email_verified: true,
        mfa_enabled: false,
        preferred_theme: "dark",
        created_at: "",
      },
      loading: false,
      login: vi.fn(),
      register: vi.fn(),
      logout: vi.fn(),
      refreshUser: vi.fn(),
    });

    render(
      <ThemeProvider>
        <MemoryRouter>
          <Layout />
        </MemoryRouter>
      </ThemeProvider>
    );
    expect(screen.getByText("Ledger & Reconcile")).toBeInTheDocument();
    expect(screen.getByText("Fraud & Compliance")).toBeInTheDocument();
  });
});
