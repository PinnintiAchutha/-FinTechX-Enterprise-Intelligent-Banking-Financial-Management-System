import React, { useEffect, useState } from "react";
import { Sparkles, RefreshCw } from "lucide-react";
import { riskApi } from "../api/endpoints";
import { StatusBadge } from "../components/StatusBadge";

export const CreditInsightsPage: React.FC = () => {
  const [insights, setInsights] = useState<Record<string, any> | null>(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const res = await riskApi.mlInsights();
      setInsights(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const refreshModels = async () => {
    await Promise.all([riskApi.predictCreditScore(), riskApi.runAssessment()]);
    await load();
  };

  if (loading || !insights) {
    return <div className="p-8 text-sm text-slate-500">Running local Scikit-learn inference...</div>;
  }

  const cs = insights.credit_score || {};
  const ra = insights.risk_assessment || {};
  const br = insights.budget_recommendations || {};
  const metrics = insights.model_metrics || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold">
            <Sparkles className="h-6 w-6 text-blue-500" /> AI Credit, Risk & Financial Insights
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Powered by local Scikit-learn models trained on synthetic banking datasets (zero external APIs).
          </p>
        </div>
        <button type="button" onClick={refreshModels} className="fx-btn-primary">
          <RefreshCw className="h-4 w-4" /> Recalculate AI Scores
        </button>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="fx-card space-y-2">
          <p className="text-xs uppercase tracking-wider text-slate-500">Predicted Credit Score</p>
          <p className="text-4xl font-extrabold text-blue-500">{cs.score}</p>
          <div className="flex items-center gap-2">
            <StatusBadge value={cs.credit_band || "GOOD"} />
            <span className="text-xs text-slate-500">
              Default Risk: {(Number(cs.default_probability || 0) * 100).toFixed(2)}%
            </span>
          </div>
        </div>

        <div className="fx-card space-y-2">
          <p className="text-xs uppercase tracking-wider text-slate-500">Behavioral Segment</p>
          <p className="text-xl font-bold">{ra.segment_label}</p>
          <div className="flex items-center gap-2">
            <StatusBadge value={ra.risk_tier || "LOW"} />
            <span className="text-xs text-slate-500">Risk Index: {ra.overall_risk_score}/100</span>
          </div>
        </div>

        <div className="fx-card space-y-2">
          <p className="text-xs uppercase tracking-wider text-slate-500">Savings & Spend Health</p>
          <p className="text-3xl font-bold text-emerald-500">{br.savings_rate_percent}%</p>
          <p className="text-xs text-slate-500">
            Est. Monthly Income: ${br.monthly_income} · Spend: ${br.total_spend}
          </p>
        </div>
      </div>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Personalized Budgeting Recommendations</h2>
        <div className="space-y-2">
          {(br.recommendations || []).map((rec: any, idx: number) => (
            <div key={idx} className="flex items-start justify-between gap-3 rounded-lg border border-slate-200 p-3 dark:border-slate-800">
              <div>
                <p className="text-xs font-semibold text-blue-500">{rec.category}</p>
                <p className="text-sm">{rec.advice}</p>
              </div>
              <StatusBadge value={rec.priority} />
            </div>
          ))}
        </div>
      </div>

      <div className="fx-card space-y-3">
        <h2 className="text-base font-semibold">Local Scikit-Learn Model Benchmarks</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {Object.entries(metrics).map(([k, v]) => (
            <div key={k} className="rounded-lg bg-slate-100 p-3 dark:bg-slate-800">
              <p className="text-[11px] uppercase text-slate-500">{k.replace(/_/g, " ")}</p>
              <p className="mt-1 text-lg font-bold">{String(v)}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
