import React from "react";

export const SkeletonCard: React.FC<{ lines?: number }> = ({ lines = 3 }) => (
  <div aria-busy="true" className="fx-card animate-pulse space-y-3">
    <div className="h-4 w-1/3 rounded bg-slate-200 dark:bg-slate-800" />
    {Array.from({ length: lines }).map((_, idx) => (
      <div key={idx} className="h-3 w-full rounded bg-slate-200 dark:bg-slate-800" />
    ))}
  </div>
);

export const SkeletonTable: React.FC<{ rows?: number }> = ({ rows = 4 }) => (
  <div aria-busy="true" className="fx-card animate-pulse space-y-2.5">
    <div className="h-5 w-1/4 rounded bg-slate-200 dark:bg-slate-800" />
    {Array.from({ length: rows }).map((_, idx) => (
      <div key={idx} className="h-8 w-full rounded bg-slate-100 dark:bg-slate-800/70" />
    ))}
  </div>
);
