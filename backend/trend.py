"""趋势总结生成 - 基于规则"""

import pandas as pd


def generate_trend(df: pd.DataFrame, technical: dict, risk: dict) -> str:
    """根据技术指标和风险指标生成趋势总结"""

    parts = []
    close = float(df["close"].iloc[-1])

    # MA 趋势判断
    ma = technical.get("ma", {})
    ma20 = ma.get("ma20")
    ma60 = ma.get("ma60")
    ma5 = ma.get("ma5")

    above_ma20 = ma20 is not None and close > ma20
    above_ma60 = ma60 is not None and close > ma60

    if above_ma20 and above_ma60:
        parts.append("中期上涨趋势")
    elif not above_ma20 and not above_ma60:
        parts.append("中期下跌趋势")
    elif above_ma20 and not above_ma60:
        parts.append("短期反弹，中期仍偏弱")
    else:
        parts.append("短期回调，中期趋势尚可")

    if ma20 is not None:
        dist = ((close - ma20) / ma20) * 100
        if abs(dist) < 1:
            parts.append("价格贴近MA20")
        elif dist > 3:
            parts.append("短期偏离MA20较大")

    # RSI
    rsi = technical.get("rsi", {}).get("rsi14")
    if rsi is not None:
        if rsi > 70:
            parts.append("RSI超买")
        elif rsi < 30:
            parts.append("RSI超卖")
        elif rsi > 55:
            parts.append("动量偏强")
        elif rsi < 45:
            parts.append("动量偏弱")

    # MACD
    macd_signal = technical.get("macd", {}).get("signal")
    if macd_signal == "golden_cross":
        parts.append("MACD刚出现金叉")
    elif macd_signal == "death_cross":
        parts.append("MACD刚出现死叉")

    # 波动率
    vol = risk.get("volatility_20d", 0)
    if vol > 0.35:
        parts.append("波动率偏高")
    elif vol < 0.15:
        parts.append("波动率较低")

    return "，".join(parts) + "。" if parts else "数据不足，无法判断趋势。"
