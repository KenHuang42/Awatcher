"""风险指标计算"""

import pandas as pd
import ta.volatility


def calc_volatility(df: pd.DataFrame, window: int = 20) -> float:
    """20日年化波动率"""
    returns = df["close"].pct_change().dropna()
    if len(returns) < window:
        window = len(returns)
    if window < 2:
        return 0.0
    vol = returns.rolling(window).std().iloc[-1]
    return round(float(vol) * (252**0.5), 4) if pd.notna(vol) else 0.0


def calc_max_drawdown(df: pd.DataFrame) -> float:
    """最大回撤"""
    cummax = df["close"].cummax()
    drawdown = (df["close"] - cummax) / cummax
    mdd = drawdown.min()
    return round(float(mdd), 4) if pd.notna(mdd) else 0.0


def calc_atr(df: pd.DataFrame, period: int = 14) -> float:
    """ATR (Average True Range)"""
    atr = ta.volatility.AverageTrueRange(df["high"], df["low"], df["close"], window=period)
    val = atr.average_true_range().iloc[-1]
    return round(float(val), 4) if pd.notna(val) else 0.0


def calc_all(df: pd.DataFrame) -> dict:
    return {
        "volatility_20d": calc_volatility(df),
        "max_drawdown": calc_max_drawdown(df),
        "atr": calc_atr(df),
    }
