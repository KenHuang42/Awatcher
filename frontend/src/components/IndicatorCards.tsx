"use client";

import type { Technical, Risk, Valuation } from "@/lib/types";

interface IndicatorCardsProps {
  technical: Technical;
  risk: Risk;
  valuation: Valuation;
  price: number;
}

function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="rounded border border-[#30363d] bg-[#161b22] p-3">
      <div className="text-xs font-medium text-[#6e7681] mb-2 uppercase tracking-wide">{title}</div>
      {children}
    </div>
  );
}

function Row({ label, value, color }: { label: string; value: string; color?: string }) {
  return (
    <div className="flex justify-between items-center py-0.5">
      <span className="text-xs text-[#8b949e]">{label}</span>
      <span className={`text-sm tabular-nums font-medium ${color || "text-[#c9d1d9]"}`}>{value}</span>
    </div>
  );
}

const macdSignalLabel: Record<string, { text: string; color: string }> = {
  golden_cross: { text: "金叉", color: "text-[#ef4444]" },
  death_cross: { text: "死叉", color: "text-[#22c55e]" },
  bullish: { text: "多头", color: "text-[#ef4444]" },
  bearish: { text: "空头", color: "text-[#22c55e]" },
  neutral: { text: "中性", color: "text-[#8b949e]" },
};

export function IndicatorCards({ technical, risk, valuation, price }: IndicatorCardsProps) {
  const ma = technical.ma;
  const macd = technical.macd;
  const signal = macdSignalLabel[macd.signal] || macdSignalLabel.neutral;

  const distMa20 = ma.ma20 !== null ? ((price - ma.ma20) / ma.ma20 * 100).toFixed(2) + "%" : "--";
  const distMa20Color = ma.ma20 !== null
    ? price > ma.ma20 ? "text-[#ef4444]" : "text-[#22c55e]"
    : undefined;

  const rsi = technical.rsi.rsi14;
  const rsiColor = rsi !== null
    ? rsi > 70 ? "text-[#ef4444]" : rsi < 30 ? "text-[#22c55e]" : "text-[#c9d1d9]"
    : undefined;

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
      {/* 趋势卡 */}
      <Card title="趋势">
        <Row label="MA5 趋势" value={ma.ma5 !== null ? (price > ma.ma5 ? "上方" : "下方") : "--"}
          color={ma.ma5 !== null ? (price > ma.ma5 ? "text-[#ef4444]" : "text-[#22c55e]") : undefined} />
        <Row label="MA20 趋势" value={ma.ma20 !== null ? (price > ma.ma20 ? "上方" : "下方") : "--"}
          color={ma.ma20 !== null ? (price > ma.ma20 ? "text-[#ef4444]" : "text-[#22c55e]") : undefined} />
        <Row label="MA60 趋势" value={ma.ma60 !== null ? (price > ma.ma60 ? "上方" : "下方") : "--"}
          color={ma.ma60 !== null ? (price > ma.ma60 ? "text-[#ef4444]" : "text-[#22c55e]") : undefined} />
        <Row label="距 MA20" value={distMa20} color={distMa20Color} />
      </Card>

      {/* 动量卡 */}
      <Card title="动量">
        <Row label="RSI(14)" value={rsi !== null ? rsi.toFixed(1) : "--"} color={rsiColor} />
        <Row label="MACD 信号" value={signal.text} color={signal.color} />
        <Row label="DIF" value={macd.dif !== null ? macd.dif.toFixed(4) : "--"} />
        <Row label="DEA" value={macd.dea !== null ? macd.dea.toFixed(4) : "--"} />
        <Row label="MACD 柱" value={macd.macd !== null ? macd.macd.toFixed(4) : "--"}
          color={macd.macd !== null ? (macd.macd >= 0 ? "text-[#ef4444]" : "text-[#22c55e]") : undefined} />
      </Card>

      {/* 风险卡 */}
      <Card title="风险">
        <Row label="20日波动率" value={(risk.volatility_20d * 100).toFixed(2) + "%"} />
        <Row label="最大回撤" value={(risk.max_drawdown * 100).toFixed(2) + "%"} color="text-[#22c55e]" />
        <Row label="ATR" value={risk.atr.toFixed(4)} />
      </Card>

      {/* 估值卡 */}
      <Card title="估值">
        <Row label="PE(TTM)" value={valuation.pe_ttm !== null ? valuation.pe_ttm.toFixed(2) : "--"} />
        <Row label="PB" value={valuation.pb !== null ? valuation.pb.toFixed(2) : "--"} />
        <Row label="PE 分位" value={valuation.pe_percentile !== null ? valuation.pe_percentile.toFixed(1) + "%" : "--"} />
      </Card>
    </div>
  );
}
