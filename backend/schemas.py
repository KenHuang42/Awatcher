"""响应结构定义"""

from typing import Optional


def make_market_data(
    name: str,
    symbol: str,
    asset_type: str,
    price: float,
    change_pct: float,
    volume: float,
    turnover_rate: float,
    turnover: float = 0.0,
    open_price: float = 0.0,
    high: float = 0.0,
    low: float = 0.0,
    prev_close: float = 0.0,
) -> dict:
    return {
        "name": name,
        "symbol": symbol,
        "asset_type": asset_type,
        "price": round(price, 4),
        "open": round(open_price, 4),
        "high": round(high, 4),
        "low": round(low, 4),
        "prev_close": round(prev_close, 4),
        "change_pct": round(change_pct, 2),
        "volume": volume,
        "turnover": turnover,
        "turnover_rate": round(turnover_rate, 2),
    }


def make_kline_point(date: str, open_: float, high: float, low: float, close: float, volume: float, ma: dict | None = None, macd: dict | None = None) -> dict:
    point = {
        "date": date,
        "open": round(open_, 4),
        "high": round(high, 4),
        "low": round(low, 4),
        "close": round(close, 4),
        "volume": volume,
    }
    if ma is not None:
        point["ma"] = ma
    if macd is not None:
        point["macd"] = macd
    return point


def make_technical(
    ma: dict,
    rsi: dict,
    macd: dict,
    boll: dict,
) -> dict:
    return {"ma": ma, "rsi": rsi, "macd": macd, "boll": boll}


def make_risk(volatility_20d: float, max_drawdown: float, atr: float) -> dict:
    return {
        "volatility_20d": round(volatility_20d, 4),
        "max_drawdown": round(max_drawdown, 4),
        "atr": round(atr, 4),
    }


def make_valuation(
    pe_ttm: Optional[float] = None,
    pb: Optional[float] = None,
    pe_percentile: Optional[float] = None,
) -> dict:
    return {
        "pe_ttm": round(pe_ttm, 2) if pe_ttm is not None else None,
        "pb": round(pb, 2) if pb is not None else None,
        "pe_percentile": round(pe_percentile, 2) if pe_percentile is not None else None,
    }


def make_trend(summary: str) -> dict:
    return {"summary": summary}


def make_response(
    market_data: dict,
    kline: list[dict],
    technical: dict,
    risk: dict,
    valuation: dict,
    trend: dict,
) -> dict:
    return {
        "market_data": market_data,
        "kline": kline,
        "technical": technical,
        "risk": risk,
        "valuation": valuation,
        "trend": trend,
    }
