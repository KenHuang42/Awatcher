"use client";

interface TrendSummaryProps {
  summary: string;
}

export function TrendSummary({ summary }: TrendSummaryProps) {
  return (
    <div className="rounded border border-[#30363d] bg-[#161b22] p-4">
      <div className="text-xs font-medium text-[#6e7681] mb-2 uppercase tracking-wide">趋势总结</div>
      <p className="text-sm leading-relaxed text-[#c9d1d9]">{summary}</p>
    </div>
  );
}
