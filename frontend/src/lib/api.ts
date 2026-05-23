import type { AnalyzeResponse } from "./types";

const API_BASE = "http://127.0.0.1:8000";

export async function fetchAnalyze(symbol: string): Promise<AnalyzeResponse> {
  const res = await fetch(`${API_BASE}/api/analyze/${symbol}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "请求失败" }));
    throw new Error(err.detail || "请求失败");
  }
  return res.json();
}
