"use client";

import { useRef, useEffect, useState, useCallback } from "react";
import {
  createChart,
  CandlestickSeries,
  LineSeries,
  HistogramSeries,
  type IChartApi,
  type ISeriesApi,
  ColorType,
  type LineData,
  type Time,
} from "lightweight-charts";
import type { KlinePoint } from "@/lib/types";

interface KlineChartProps {
  kline: KlinePoint[];
}

interface LineConfig {
  key: string;
  label: string;
  color: string;
  getData: (k: KlinePoint) => number | null | undefined;
  priceScaleId?: string;
}

const MA_KEYS = ["ma5", "ma10", "ma20", "ma60", "ma120"];

const MA_LINES: LineConfig[] = MA_KEYS.map((key) => ({
  key,
  label: key.replace("ma", "MA"),
  color: { ma5: "#f59e0b", ma10: "#3b82f6", ma20: "#a855f7", ma60: "#22c55e", ma120: "#ef4444" }[key] as string,
  getData: (k: KlinePoint) => k.ma?.[key] ?? null,
}));

const MACD_LINES: LineConfig[] = [
  { key: "dif", label: "DIF", color: "#f59e0b", getData: (k: KlinePoint) => k.macd?.dif ?? null, priceScaleId: "macd" },
  { key: "dea", label: "DEA", color: "#3b82f6", getData: (k: KlinePoint) => k.macd?.dea ?? null, priceScaleId: "macd" },
];

const ALL_LINES = [...MA_LINES, ...MACD_LINES];
const defaultVisible = Object.fromEntries(ALL_LINES.map((l) => [l.key, true]));

export function KlineChart({ kline }: KlineChartProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<Map<string, ISeriesApi<"Line" | "Histogram", Time>>>(new Map());
  const [visible, setVisible] = useState<Record<string, boolean>>(defaultVisible);

  const toggleLine = useCallback((key: string) => {
    setVisible((prev) => ({ ...prev, [key]: !prev[key] }));
  }, []);

  useEffect(() => {
    if (!containerRef.current || kline.length === 0) return;

    if (chartRef.current) {
      chartRef.current.remove();
      chartRef.current = null;
      seriesRef.current.clear();
    }

    const chart = createChart(containerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: "#0d1117" },
        textColor: "#8b949e",
        fontSize: 11,
      },
      grid: {
        vertLines: { color: "#1b2028" },
        horzLines: { color: "#1b2028" },
      },
      crosshair: {
        mode: 0,
        vertLine: { color: "#30363d", labelBackgroundColor: "#1f6feb" },
        horzLine: { color: "#30363d", labelBackgroundColor: "#1f6feb" },
      },
      rightPriceScale: {
        borderColor: "#30363d",
        scaleMargins: { top: 0.05, bottom: 0.35 },
      },
      localization: {
        timeFormatter: (time: string) => time,
      },
      timeScale: {
        borderColor: "#30363d",
        rightOffset: 5,
        minBarSpacing: 3,
        fixLeftEdge: true,
        fixRightEdge: false,
      },
      width: containerRef.current.clientWidth,
      height: 480,
    });
    chartRef.current = chart;

    // K-line
    const candleSeries = chart.addSeries(CandlestickSeries, {
      upColor: "#ef4444",
      downColor: "#22c55e",
      borderUpColor: "#ef4444",
      borderDownColor: "#22c55e",
      wickUpColor: "#ef4444",
      wickDownColor: "#22c55e",
    });
    candleSeries.setData(
      kline.map((k) => ({ time: k.date as Time, open: k.open, high: k.high, low: k.low, close: k.close }))
    );

    // MA lines (share main price scale)
    for (const line of MA_LINES) {
      const series = chart.addSeries(LineSeries, {
        color: line.color,
        lineWidth: 1,
        priceLineVisible: false,
        lastValueVisible: false,
        crosshairMarkerVisible: false,
        visible: visible[line.key],
      });
      series.setData(
        kline.filter((k) => line.getData(k) != null).map((k) => ({ time: k.date as Time, value: line.getData(k)! }))
      );
      seriesRef.current.set(line.key, series);
    }

    // Volume sub-area
    const volumeSeries = chart.addSeries(HistogramSeries, {
      priceFormat: { type: "volume" },
      priceScaleId: "volume",
    });
    chart.priceScale("volume").applyOptions({
      scaleMargins: { top: 0.7, bottom: 0.22 },
      visible: false,
    });
    volumeSeries.setData(
      kline.map((k) => ({
        time: k.date as Time,
        value: k.volume,
        color: k.close >= k.open ? "rgba(239,68,68,0.3)" : "rgba(34,197,94,0.3)",
      }))
    );

    // MACD sub-area (DIF/DEA/Histogram share "macd" price scale, bottom 20%)
    const histSeries = chart.addSeries(HistogramSeries, {
      priceScaleId: "macd",
      priceLineVisible: false,
      lastValueVisible: false,
    });
    // Configure after series creates the scale
    chart.priceScale("macd").applyOptions({
      scaleMargins: { top: 0.8, bottom: 0 },
      borderColor: "#30363d",
    });
    histSeries.setData(
      kline
        .filter((k) => k.macd?.macd_hist != null)
        .map((k) => ({
          time: k.date as Time,
          value: k.macd!.macd_hist!,
          color: k.macd!.macd_hist! >= 0 ? "rgba(239,68,68,0.5)" : "rgba(34,197,94,0.5)",
        }))
    );

    for (const line of MACD_LINES) {
      const series = chart.addSeries(LineSeries, {
        color: line.color,
        lineWidth: 1,
        priceLineVisible: false,
        lastValueVisible: false,
        crosshairMarkerVisible: false,
        priceScaleId: line.priceScaleId,
        visible: visible[line.key],
      });
      series.setData(
        kline.filter((k) => line.getData(k) != null).map((k) => ({ time: k.date as Time, value: line.getData(k)! }))
      );
      seriesRef.current.set(line.key, series);
    }

    chart.timeScale().fitContent();

    // Block zooming beyond data boundaries
    const ts = chart.timeScale();
    const totalBars = kline.length;
    if (totalBars > 0) {
      const maxRight = totalBars - 1 + 10;
      const minLeft = -5;
      ts.subscribeVisibleLogicalRangeChange((range) => {
        if (!range) return;
        const rFrom = range.from as number;
        const rTo = range.to as number;
        const clampedFrom = Math.max(rFrom, minLeft) as unknown as import("lightweight-charts").Logical;
        const clampedTo = Math.min(rTo, maxRight) as unknown as import("lightweight-charts").Logical;
        if (clampedFrom !== range.from || clampedTo !== range.to) {
          ts.setVisibleLogicalRange({ from: clampedFrom, to: clampedTo });
        }
      });
    }

    const onResize = () => {
      if (containerRef.current) chart.applyOptions({ width: containerRef.current.clientWidth });
    };
    window.addEventListener("resize", onResize);

    return () => {
      window.removeEventListener("resize", onResize);
      chart.remove();
      chartRef.current = null;
      seriesRef.current.clear();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [kline]);

  useEffect(() => {
    for (const line of ALL_LINES) {
      const series = seriesRef.current.get(line.key);
      if (series) series.applyOptions({ visible: visible[line.key] });
    }
  }, [visible]);

  return (
    <div className="rounded border border-[#30363d] bg-[#161b22] overflow-hidden">
      <div className="flex items-center gap-3 px-4 py-2 border-b border-[#30363d] flex-wrap">
        <span className="text-xs font-medium text-[#8b949e]">均线</span>
        {MA_LINES.map((line) => (
          <label key={line.key} className="flex items-center gap-1.5 cursor-pointer select-none">
            <input type="checkbox" checked={visible[line.key]} onChange={() => toggleLine(line.key)} className="sr-only" />
            <span
              className={`inline-block w-3 h-0.5 transition-opacity ${visible[line.key] ? "opacity-100" : "opacity-30"}`}
              style={{ backgroundColor: line.color }}
            />
            <span className={`text-xs ${visible[line.key] ? "text-[#c9d1d9]" : "text-[#6e7681]"}`}>{line.label}</span>
          </label>
        ))}
        <span className="text-xs font-medium text-[#8b949e] ml-3 border-l border-[#30363d] pl-3">MACD</span>
        {MACD_LINES.map((line) => (
          <label key={line.key} className="flex items-center gap-1.5 cursor-pointer select-none">
            <input type="checkbox" checked={visible[line.key]} onChange={() => toggleLine(line.key)} className="sr-only" />
            <span
              className={`inline-block w-3 h-0.5 transition-opacity ${visible[line.key] ? "opacity-100" : "opacity-30"}`}
              style={{ backgroundColor: line.color }}
            />
            <span className={`text-xs ${visible[line.key] ? "text-[#c9d1d9]" : "text-[#6e7681]"}`}>{line.label}</span>
          </label>
        ))}
      </div>
      <div ref={containerRef} />
    </div>
  );
}
