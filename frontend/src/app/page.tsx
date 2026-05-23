"use client";

import { useState } from "react";
import { SearchBar } from "@/components/SearchBar";
import { InfoCard } from "@/components/InfoCard";
import { KlineChart } from "@/components/KlineChart";
import { IndicatorCards } from "@/components/IndicatorCards";
import { TrendSummary } from "@/components/TrendSummary";
import { fetchAnalyze } from "@/lib/api";
import type { AnalyzeResponse } from "@/lib/types";

export default function Home() {
  const [data, setData] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (symbol: string) => {
    setLoading(true);
    setError(null);
    setData(null);
    try {
      const result = await fetchAnalyze(symbol);
      setData(result);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "查询失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen">
      <div className="max-w-6xl mx-auto px-4 py-6 flex flex-col gap-4">
        {/* 顶栏 */}
        <header className="flex items-center gap-4">
          <span className="text-base font-bold text-[#58a6ff] tracking-tight">Awatcher</span>
          <span className="text-xs text-[#6e7681]">量化终端</span>
        </header>

        {/* 搜索栏 */}
        <SearchBar onSearch={handleSearch} loading={loading} />

        {/* 错误提示 */}
        {error && (
          <div className="rounded border border-[#ef4444]/30 bg-[#ef4444]/10 px-4 py-2 text-sm text-[#ef4444]">
            {error}
          </div>
        )}

        {/* 空状态 */}
        {!data && !loading && !error && (
          <div className="flex flex-col items-center justify-center py-32 text-[#6e7681]">
            <div className="text-4xl font-light mb-3 tracking-widest text-[#30363d]">AW</div>
            <div className="text-sm">输入证券代码开始查询</div>
          </div>
        )}

        {/* 加载状态 */}
        {loading && (
          <div className="flex items-center justify-center py-32">
            <div className="text-sm text-[#6e7681]">加载中...</div>
          </div>
        )}

        {/* 数据区 */}
        {data && (
          <>
            <InfoCard data={data.market_data} technical={data.technical} />
            <KlineChart kline={data.kline} />
            <IndicatorCards
              technical={data.technical}
              risk={data.risk}
              valuation={data.valuation}
              price={data.market_data.price}
            />
            <TrendSummary summary={data.trend.summary} />
          </>
        )}
      </div>
    </div>
  );
}
