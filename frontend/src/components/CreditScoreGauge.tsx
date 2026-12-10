import React from "react";

interface CreditScoreGaugeProps {
  score: number;
  band?: string;
}

export const CreditScoreGauge: React.FC<CreditScoreGaugeProps> = ({ score, band }) => {
  const clamped = Math.max(300, Math.min(850, score));
  const pct = Math.round(((clamped - 300) / 550) * 100);
  const color =
    clamped >= 750
      ? "bg-emerald-500"
      : clamped >= 680
      ? "bg-blue-500"
      : clamped >= 600
      ? "bg-amber-500"
      : "bg-rose-500";

  return (
    <div className="fx-card space-y-2">
      <div className="flex items-baseline justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          AI Credit Score
        </span>
        <span className="text-xs font-bold text-blue-500">{band || "SCORED"}</span>
      </div>
      <p className="text-3xl font-extrabold">{clamped}</p>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
        <div role="progressbar" aria-valuenow={clamped} aria-valuemin={300} aria-valuemax={850} className={`h-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
      <div className="flex justify-between text-[10px] text-slate-400">
        <span>300</span>
        <span>850</span>
      </div>
    </div>
  );
};
