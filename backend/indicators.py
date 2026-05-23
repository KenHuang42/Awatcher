"""技术指标计算 - 使用 ta 库"""

import pandas as pd
import ta.trend
import ta.momentum
import ta.volatility


def calc_ma_series(df: pd.DataFrame) -> dict[str, list[float | None]]:
    """计算全量 MA 序列，用于附加到 K 线数据"""
    close = df["close"]
    result = {}
    for period in [5, 10, 20, 60, 120]:
        ma = ta.trend.sma_indicator(close, window=period)
        result[f"ma{period}"] = [
            round(float(v), 4) if pd.notna(v) else None
            for v in ma
        ]
    return result


def calc_macd_series(df: pd.DataFrame) -> dict[str, list[float | None]]:
    """计算全量 MACD 序列，用于附加到 K 线数据"""
    macd = ta.trend.MACD(df["close"])
    dif_s = macd.macd()
    dea_s = macd.macd_signal()
    hist_s = macd.macd_diff()
    return {
        "dif": [round(float(v), 4) if pd.notna(v) else None for v in dif_s],
        "dea": [round(float(v), 4) if pd.notna(v) else None for v in dea_s],
        "macd_hist": [round(float(v), 4) if pd.notna(v) else None for v in hist_s],
    }


def calc_ma(df: pd.DataFrame) -> dict:
    """计算均线系统 MA5/10/20/60/120"""
    close = df["close"]
    result = {}
    for period in [5, 10, 20, 60, 120]:
        ma = ta.trend.sma_indicator(close, window=period)
        val = ma.iloc[-1]
        result[f"ma{period}"] = round(float(val), 4) if pd.notna(val) else None
    return result


def calc_rsi(df: pd.DataFrame, period: int = 14) -> dict:
    """计算 RSI"""
    rsi = ta.momentum.rsi(df["close"], window=period)
    val = rsi.iloc[-1]
    return {"rsi14": round(float(val), 2) if pd.notna(val) else None}


def calc_macd(df: pd.DataFrame) -> dict:
    """计算 MACD"""
    macd = ta.trend.MACD(df["close"])
    dif = macd.macd().iloc[-1]
    dea = macd.macd_signal().iloc[-1]
    hist = macd.macd_diff().iloc[-1]

    prev_hist = macd.macd_diff().iloc[-2] if len(df) > 1 else 0

    if pd.notna(hist) and pd.notna(prev_hist):
        if hist > 0 and prev_hist <= 0:
            signal = "golden_cross"
        elif hist < 0 and prev_hist >= 0:
            signal = "death_cross"
        elif hist > 0:
            signal = "bullish"
        else:
            signal = "bearish"
    else:
        signal = "neutral"

    return {
        "dif": round(float(dif), 4) if pd.notna(dif) else None,
        "dea": round(float(dea), 4) if pd.notna(dea) else None,
        "macd": round(float(hist), 4) if pd.notna(hist) else None,
        "signal": signal,
    }


def calc_boll(df: pd.DataFrame, period: int = 20) -> dict:
    """计算布林带"""
    boll = ta.volatility.BollingerBands(df["close"], window=period)
    upper = boll.bollinger_hband().iloc[-1]
    middle = boll.bollinger_mavg().iloc[-1]
    lower = boll.bollinger_lband().iloc[-1]

    return {
        "upper": round(float(upper), 4) if pd.notna(upper) else None,
        "middle": round(float(middle), 4) if pd.notna(middle) else None,
        "lower": round(float(lower), 4) if pd.notna(lower) else None,
    }


def calc_all(df: pd.DataFrame) -> dict:
    """计算所有技术指标"""
    return {
        "ma": calc_ma(df),
        "rsi": calc_rsi(df),
        "macd": calc_macd(df),
        "boll": calc_boll(df),
    }
