"""数据获取层 - AKShare 新浪/腾讯源

资产类型识别规则:
- 港股: 4~5位数字 (00700, 09988)
- 沪市ETF: 51xxxx → sh + code
- 深市ETF: 15xxxx → sz + code
- 沪市股票: 60xxxx/68xxxx → sh + code
- 深市股票: 00xxxx/30xxxx → sz + code
- 指数: 白名单

K线数据源:
- 港股: stock_hk_daily (新浪)
- ETF: fund_etf_hist_sina (新浪)
- 股票: stock_zh_a_hist_tx (腾讯)
- 指数: stock_zh_index_daily_tx (腾讯)
"""

import os

os.environ["NO_PROXY"] = "*"

import pandas as pd
import akshare as ak

from cache import get as cache_get, set as cache_set


def _forward_adjust(df: pd.DataFrame) -> pd.DataFrame:
    """前复权：以最新价格为基准，将除权日之前的价格缩放使序列连续。
    新浪数据不复权，除权时 open 相对 prev_close 跳变 >30%。
    从后往前扫描，累积因子只作用于除权点之前的数据。
    """
    if len(df) < 2:
        return df

    # 找到所有除权点，累积因子
    cumulative_factor = 1.0
    earliest_ex = len(df)
    for i in range(len(df) - 1, 0, -1):
        prev_close = df.loc[i - 1, "close"]
        curr_open = df.loc[i, "open"]
        ratio = curr_open / prev_close if prev_close > 0 else 1.0
        if ratio < 0.7 or ratio > 1.5:
            factor = curr_open / prev_close if prev_close > 0 else 1.0
            cumulative_factor *= factor
            earliest_ex = min(earliest_ex, i)

    if earliest_ex >= len(df):
        return df

    # 把除权日之前的价格乘以累积因子（往下拉）
    for col in ["open", "high", "low", "close"]:
        df.loc[:earliest_ex - 1, col] = (df.loc[:earliest_ex - 1, col] * cumulative_factor).round(4)

    return df


def detect_asset_type(symbol: str) -> tuple[str, str, str]:
    """返回 (asset_type, prefix, akshare_symbol)

    识别优先级: 指数 > ETF > 股票
    """
    # 港股: 4~5位纯数字 (00700, 09988)
    if len(symbol) <= 5 and symbol.isdigit():
        hk_code = symbol.zfill(5)
        return "hk_stock", "hk", hk_code
    # 已知指数代码白名单
    INDEX_CODES = {"000001", "000300", "000905", "000852", "000016", "000688",
                   "399001", "399006", "399005", "399673"}
    if symbol in INDEX_CODES:
        prefix = "sh" if symbol.startswith(("0", "9")) else "sz"
        return "index", prefix, f"{prefix}{symbol}"
    # 沪深300等: 9xxxxx (上证其他指数)
    if len(symbol) == 6 and symbol.startswith("9"):
        return "index", "sh", f"sh{symbol}"
    if len(symbol) == 6 and symbol.startswith("9"):
        return "index", "sh", f"sh{symbol}"
    # 沪市ETF: 51xxxx
    if symbol.startswith("51") and len(symbol) == 6:
        return "etf", "sh", f"sh{symbol}"
    # 深市ETF: 15xxxx
    if symbol.startswith("15") and len(symbol) == 6:
        return "etf", "sz", f"sz{symbol}"
    # 沪市股票: 60xxxx/68xxxx
    if symbol.startswith("60") or symbol.startswith("68"):
        return "stock", "sh", f"sh{symbol}"
    # 深市股票: 00xxxx(排除已识别的指数)/30xxxx
    if symbol.startswith("00") or symbol.startswith("30"):
        return "stock", "sz", f"sz{symbol}"
    return "unknown", "", symbol


def fetch_kline(symbol: str, asset_type: str, ak_symbol: str) -> pd.DataFrame:
    """获取K线数据，返回标准化 DataFrame"""
    cache_key = f"kline_{symbol}"
    cached = cache_get(cache_key, ttl=300)
    if cached is not None:
        return pd.DataFrame(cached)

    if asset_type == "hk_stock":
        df = ak.stock_hk_daily(symbol=ak_symbol)
        df = df[["date", "open", "high", "low", "close", "volume"]]
    elif asset_type == "etf":
        df = ak.fund_etf_hist_sina(symbol=ak_symbol)
        cols = ["date", "open", "high", "low", "close", "volume"]
        available = [c for c in cols if c in df.columns]
        df = df[available]
    elif asset_type == "stock":
        df = ak.stock_zh_a_hist_tx(symbol=ak_symbol)
        df = df.rename(columns={"amount": "volume"})
        df = df[["date", "open", "high", "low", "close", "volume"]]
    elif asset_type == "index":
        df = ak.stock_zh_index_daily_tx(symbol=ak_symbol)
        df = df.rename(columns={"amount": "volume"})
        df = df[["date", "open", "high", "low", "close", "volume"]]
    else:
        raise ValueError(f"不支持的代码: {symbol}")

    df = df.dropna(subset=["close"])
    df = df.sort_values("date").reset_index(drop=True)

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 前复权: 检测除权缺口并修补
    df = _forward_adjust(df)

    cache_set(cache_key, df.to_dict("records"))
    return df


def fetch_realtime(symbol: str, asset_type: str) -> dict:
    """获取实时行情摘要 - 从K线最后一天取"""
    cache_key = f"realtime_{symbol}"
    cached = cache_get(cache_key, ttl=60)
    if cached is not None:
        return cached

    _, _, ak_symbol = detect_asset_type(symbol)
    df = fetch_kline(symbol, asset_type, ak_symbol)
    if len(df) < 2:
        return {}

    last = df.iloc[-1]
    prev = df.iloc[-2]

    change_pct = ((last["close"] - prev["close"]) / prev["close"]) * 100

    result = {
        "price": float(last["close"]),
        "open": float(last["open"]),
        "high": float(last["high"]),
        "low": float(last["low"]),
        "prev_close": float(prev["close"]),
        "change_pct": round(change_pct, 2),
        "volume": float(last["volume"]),
        "date": str(last["date"]),
    }

    cache_set(cache_key, result)
    return result


def fetch_name(symbol: str, asset_type: str) -> str:
    """获取证券名称"""
    cache_key = f"name_{symbol}"
    cached = cache_get(cache_key, ttl=86400)
    if cached is not None:
        return cached

    try:
        if asset_type == "hk_stock":
            try:
                df = ak.stock_hk_main_board_spot_em()
                row = df[df["代码"] == symbol.zfill(5)]
                if len(row) > 0:
                    name = str(row.iloc[0]["名称"])
                    cache_set(cache_key, name)
                    return name
            except Exception:
                pass
            try:
                df = ak.stock_hk_spot()
                row = df[df.iloc[:, 1].astype(str) == symbol.zfill(5)]
                if len(row) > 0:
                    name = str(row.iloc[0].iloc[2])
                    cache_set(cache_key, name)
                    return name
            except Exception:
                pass
        elif asset_type == "etf":
            df = ak.fund_etf_spot_em()
            row = df[df["代码"] == symbol]
            if len(row) > 0:
                name = str(row.iloc[0]["名称"])
                cache_set(cache_key, name)
                return name
        elif asset_type == "stock":
            df = ak.stock_info_a_code_name()
            row = df[df["code"] == symbol]
            if len(row) > 0:
                name = str(row.iloc[0]["name"])
                cache_set(cache_key, name)
                return name
        elif asset_type == "index":
            name_map = {
                "000001": "上证指数",
                "000300": "沪深300",
                "000905": "中证500",
                "000852": "中证1000",
            }
            name = name_map.get(symbol, f"指数{symbol}")
            cache_set(cache_key, name)
            return name
    except Exception:
        pass

    return symbol
