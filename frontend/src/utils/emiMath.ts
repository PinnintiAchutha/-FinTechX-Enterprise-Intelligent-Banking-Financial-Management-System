export interface EmiPreviewResult {
  monthlyEmi: number;
  totalInterest: number;
  totalPayable: number;
}

export function calculateClientEmi(
  principal: number,
  annualRatePercent: number,
  tenureMonths: number
): EmiPreviewResult {
  if (principal <= 0 || tenureMonths <= 0 || annualRatePercent < 0) {
    return { monthlyEmi: 0, totalInterest: 0, totalPayable: 0 };
  }
  const monthlyRate = annualRatePercent / 100 / 12;
  if (monthlyRate === 0) {
    const emi = Math.round((principal / tenureMonths) * 100) / 100;
    return { monthlyEmi: emi, totalInterest: 0, totalPayable: principal };
  }
  const factor = Math.pow(1 + monthlyRate, tenureMonths);
  const emi = Math.round(((principal * monthlyRate * factor) / (factor - 1)) * 100) / 100;
  const totalPayable = Math.round(emi * tenureMonths * 100) / 100;
  const totalInterest = Math.round((totalPayable - principal) * 100) / 100;
  return { monthlyEmi: emi, totalInterest, totalPayable };
}
