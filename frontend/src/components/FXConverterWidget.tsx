import React, { useState } from "react";

const RATES: Record<string, number> = {
  USD: 1.0,
  EUR: 0.92,
  GBP: 0.79,
  INR: 84.5,
  CAD: 1.39,
};

export const FXConverterWidget: React.FC = () => {
  const [amount, setAmount] = useState("100");
  const [fromCur, setFromCur] = useState("USD");
  const [toCur, setToCur] = useState("EUR");

  const numeric = parseFloat(amount) || 0;
  const converted = ((numeric / RATES[fromCur]) * RATES[toCur]).toFixed(2);

  return (
    <div className="fx-card space-y-3">
      <h3 className="text-sm font-semibold">Simulated FX Currency Converter</h3>
      <div className="grid grid-cols-3 gap-2">
        <input
          type="number"
          aria-label="FX Amount"
          value={amount}
          onChange={(e) => setAmount(e.target.value)}
          className="fx-input"
        />
        <select aria-label="From Currency" value={fromCur} onChange={(e) => setFromCur(e.target.value)} className="fx-input">
          {Object.keys(RATES).map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
        <select aria-label="To Currency" value={toCur} onChange={(e) => setToCur(e.target.value)} className="fx-input">
          {Object.keys(RATES).map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      </div>
      <p data-testid="fx-converted-output" className="text-sm font-bold text-blue-500">
        {numeric.toFixed(2)} {fromCur} = {converted} {toCur}
      </p>
    </div>
  );
};
