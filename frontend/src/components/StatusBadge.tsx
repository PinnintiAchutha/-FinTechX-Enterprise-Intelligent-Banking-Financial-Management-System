import React from "react";

const TONE_MAP: Record<string, string> = {
  ACTIVE: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  VERIFIED: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  COMPLETED: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  CAPTURED: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  PAID: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  PAID_OFF: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  MATCHED: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  RESOLVED: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  ON_TRACK: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  LOW: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  PENDING: "bg-amber-500/15 text-amber-600 dark:text-amber-400",
  UNDER_REVIEW: "bg-amber-500/15 text-amber-600 dark:text-amber-400",
  WARNING: "bg-amber-500/15 text-amber-600 dark:text-amber-400",
  MEDIUM: "bg-amber-500/15 text-amber-600 dark:text-amber-400",
  IN_PROGRESS: "bg-blue-500/15 text-blue-600 dark:text-blue-400",
  UPCOMING: "bg-blue-500/15 text-blue-600 dark:text-blue-400",
  DISBURSED: "bg-indigo-500/15 text-indigo-600 dark:text-indigo-400",
  FROZEN: "bg-rose-500/15 text-rose-600 dark:text-rose-400",
  BLOCKED: "bg-rose-500/15 text-rose-600 dark:text-rose-400",
  REJECTED: "bg-rose-500/15 text-rose-600 dark:text-rose-400",
  EXCEEDED: "bg-rose-500/15 text-rose-600 dark:text-rose-400",
  HIGH: "bg-rose-500/15 text-rose-600 dark:text-rose-400",
  CRITICAL: "bg-rose-600/20 text-rose-500",
  CONFIRMED_FRAUD: "bg-rose-600/20 text-rose-500",
  OVERDUE: "bg-rose-500/15 text-rose-600 dark:text-rose-400",
  REFUNDED: "bg-purple-500/15 text-purple-600 dark:text-purple-400",
};

export const StatusBadge: React.FC<{ value: string }> = ({ value }) => {
  const cls =
    TONE_MAP[value] || "bg-slate-500/15 text-slate-600 dark:text-slate-300";
  return (
    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold ${cls}`}>
      {value.replace(/_/g, " ")}
    </span>
  );
};
