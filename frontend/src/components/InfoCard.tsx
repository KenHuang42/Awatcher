"use client";

import type { MarketData, Technical } from "@/lib/types";

interface InfoCardProps {
  data: MarketData;
  technical: Technical;
}

const typeLabel: Record<string, string> = {
  etf: "ETF",
  stock: "股票",
  index: "指数",
  hk_stock: "港股",
};

function formatVolume(v: number): string {
  if (v >= 1e8) return (v / 1e8).toFixed(2) + "亿";
  if (v >= 1e4) return (v / 1e4).toFixed(2) + "万";
  return v.toFixed(0);
}

export function InfoCard({ data, technical }: InfoCardProps) {
  const isUp = data.change_pct >= 0;
  const color = data.change_pct === 0 ? "text-[#8b949e]" : isUp ? "text-[#ef4444]" : "text-[#22c55e]";

  const ma = technical.ma;
  const price = data.price;

  const tags: { label: string; active: boolean }[] = [
    { label: `高于MA20`, active: ma.ma20 !== null && price > ma.ma20 },
    { label: `高于MA60`, active: ma.ma60 !== null && price > ma.ma60 },
    { label: `MA5 > MA20`, active: ma.ma5 !== null && ma.ma20 !== null && ma.ma5 > ma.ma20 },
    { label: `MA20 > MA60`, active: ma.ma20 !== null && ma.ma60 !== null && ma.ma20 > ma.ma60 },
  ];

  return (
    <div className="rounded border border-[#30363d] bg-[#161b22] p-4">
      {/* 头部: 名称+代码+类型 */}
      <div className="flex items-baseline gap-3 mb-3">
        <h1 className="text-lg font-semibold text-[#c9d1d9]">{data.name}</h1>
        <span className="text-sm text-[#8b949e]">{data.symbol}</span>
        <span className="rounded bg-[#1f6feb]/20 px-1.5 py-0.5 text-xs text-[#58a6ff]">
          {typeLabel[data.asset_type] || data.asset_type}
        </span>
      </div>

      {/* 价格行 */}
      <div className="flex items-end gap-6 mb-4">
        <div>
          <span className={`text-3xl font-bold tabular-nums ${color}`}>
            {data.price.toFixed(data.price >= 100 ? 2 : 4)}
          </span>
        </div>
        <div className="flex flex-col">
          <span className={`text-sm font-medium ${color}`}>
            {isUp ? "+" : ""}{data.change_pct.toFixed(2)}%
          </span>
          <span className={`text-xs tabular-nums ${color}`}>
            {isUp ? "+" : ""}{(data.price - data.prev_close).toFixed(data.price >= 100 ? 2 : 4)}
          </span>
        </div>
      </div>

      {/* 指标行 */}
      <div className="flex gap-6 text-xs text-[#8b949e] mb-3">
        <span>开 {data.open.toFixed(data.price >= 100 ? 2 : 4)}</span>
        <span>高 {data.high.toFixed(data.price >= 100 ? 2 : 4)}</span>
        <span>低 {data.low.toFixed(data.price >= 100 ? 2 : 4)}</span>
        <span>量 {formatVolume(data.volume)}</span>
        <span>换手 {data.turnover_rate.toFixed(2)}%</span>
      </div>

      {/* 趋势标签 */}
      <div className="flex gap-2">
        {tags.map((tag) => (
          <span
            key={tag.label}
            className={`rounded px-2 py-0.5 text-xs ${
              tag.active
                ? "bg-[#22c55e]/15 text-[#22c55e] border border-[#22c55e]/30"
                : "bg-[#30363d]/50 text-[#6e7681] border border-[#30363d]"
            }`}
          >
            {tag.label}
          </span>
        ))}
      </div>
    </div>
  );
}
