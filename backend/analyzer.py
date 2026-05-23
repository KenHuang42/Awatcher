"""核心分析接口 - 统一入口"""

from data_fetcher import detect_asset_type, fetch_kline, fetch_realtime, fetch_name
from indicators import calc_all as calc_technical, calc_ma_series, calc_macd_series
from risk import calc_all as calc_risk
from valuation import calc_valuation
from trend import generate_trend
from schemas import (
    make_market_data,
    make_kline_point,
    make_response,
    make_trend,
)


def analyze(symbol: str) -> dict:
    asset_type, prefix, ak_symbol = detect_asset_type(symbol)
    if asset_type == "unknown":
        raise ValueError(f"无法识别代码: {symbol}")

    df = fetch_kline(symbol, asset_type, ak_symbol)
    if len(df) < 120:
        raise ValueError(f"数据不足 (仅{len(df)}条)，无法完成分析")

    # 实时行情
    rt = fetch_realtime(symbol, asset_type)
    name = fetch_name(symbol, asset_type)

    # 指标计算
    technical = calc_technical(df)
    risk = calc_risk(df)
    valuation = calc_valuation(symbol, asset_type)
    trend_text = generate_trend(df, technical, risk)

    # 全量 MA 序列
    ma_series = calc_ma_series(df)
    macd_series = calc_macd_series(df)

    # 构建 K线数据 (最多返回 250 条给前端，MA/MACD 值已预计算)
    kline_df = df.tail(250)
    offset = len(df) - len(kline_df)
    kline = []
    for i, (_, row) in enumerate(kline_df.iterrows()):
        ma_idx = offset + i
        point_ma = {
            key: series[ma_idx] for key, series in ma_series.items()
        }
        point_macd = {
            key: series[ma_idx] for key, series in macd_series.items()
        }
        kline.append(make_kline_point(
            date=str(row["date"]),
            open_=float(row["open"]),
            high=float(row["high"]),
            low=float(row["low"]),
            close=float(row["close"]),
            volume=float(row["volume"]),
            ma=point_ma,
            macd=point_macd,
        ))

    # 计算换手率 (简化: 从成交量估算)
    turnover_rate = 0.0
    if rt.get("volume") and len(df) >= 2:
        avg_vol = df["volume"].rolling(20).mean().iloc[-1]
        if pd.notna(avg_vol) and avg_vol > 0:
            turnover_rate = round((rt["volume"] / avg_vol - 1) * 100, 2)
            turnover_rate = max(0, min(turnover_rate, 100))

    market_data = make_market_data(
        name=name,
        symbol=symbol,
        asset_type=asset_type,
        price=rt.get("price", 0),
        change_pct=rt.get("change_pct", 0),
        volume=rt.get("volume", 0),
        turnover_rate=turnover_rate,
        turnover=0.0,
        open_price=rt.get("open", 0),
        high=rt.get("high", 0),
        low=rt.get("low", 0),
        prev_close=rt.get("prev_close", 0),
    )

    return make_response(
        market_data=market_data,
        kline=kline,
        technical=technical,
        risk=risk,
        valuation=valuation,
        trend=make_trend(trend_text),
    )


import pandas as pd
