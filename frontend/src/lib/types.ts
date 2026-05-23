export interface MarketData {
  name: string;
  symbol: string;
  asset_type: "etf" | "stock" | "index" | "hk_stock";
  price: number;
  open: number;
  high: number;
  low: number;
  prev_close: number;
  change_pct: number;
  volume: number;
  turnover: number;
  turnover_rate: number;
}

export interface KlinePoint {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  ma?: Record<string, number | null>;
  macd?: {
    dif: number | null;
    dea: number | null;
    macd_hist: number | null;
  };
}

export interface Technical {
  ma: Record<string, number | null>;
  rsi: { rsi14: number | null };
  macd: {
    dif: number | null;
    dea: number | null;
    macd: number | null;
    signal: string;
  };
  boll: {
    upper: number | null;
    middle: number | null;
    lower: number | null;
  };
}

export interface Risk {
  volatility_20d: number;
  max_drawdown: number;
  atr: number;
}

export interface Valuation {
  pe_ttm: number | null;
  pb: number | null;
  pe_percentile: number | null;
}

export interface Trend {
  summary: string;
}

export interface AnalyzeResponse {
  market_data: MarketData;
  kline: KlinePoint[];
  technical: Technical;
  risk: Risk;
  valuation: Valuation;
  trend: Trend;
}
