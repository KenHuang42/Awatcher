"""估值指标 - A 股用百度源，港股用东方财富 EM"""

import akshare as ak

from cache import get as cache_get, set as cache_set


def _calc_stock_valuation(symbol: str) -> dict:
    """A 股估值：百度源 PE(TTM) 近三年 + PB"""
    result = {"pe_ttm": None, "pb": None, "pe_percentile": None}

    try:
        pe_df = ak.stock_zh_valuation_baidu(
            symbol=symbol, indicator="市盈率(TTM)", period="近三年",
        )
        if pe_df is not None and len(pe_df) > 0:
            result["pe_ttm"] = round(float(pe_df.iloc[-1]["value"]), 2)
            current = pe_df.iloc[-1]["value"]
            result["pe_percentile"] = round(
                (pe_df["value"] < current).sum() / len(pe_df) * 100, 1
            )
    except Exception:
        pass

    try:
        pb_df = ak.stock_zh_valuation_baidu(
            symbol=symbol, indicator="市净率", period="近一年",
        )
        if pb_df is not None and len(pb_df) > 0:
            result["pb"] = round(float(pb_df.iloc[-1]["value"]), 2)
    except Exception:
        pass

    return result


def _calc_hk_valuation(symbol: str) -> dict:
    """港股估值：东方财富 EM（PE TTM + PB + 行业排名）"""
    result = {"pe_ttm": None, "pb": None, "pe_percentile": None}

    try:
        df = ak.stock_hk_valuation_comparison_em(symbol=symbol.zfill(5))
        if df is not None and len(df) > 0:
            row = df.iloc[0]
            # 按列索引取值（避免中文列名编码问题）
            vals = row.tolist()
            # 列顺序: 代码, 名称, 市盈率-TTM, 市盈率-TTM行业, 市盈率-LYR, ...
            if len(vals) > 2:
                result["pe_ttm"] = round(float(vals[2]), 2)
            if len(vals) > 3:
                result["pe_percentile"] = round(float(vals[3]), 1)
            # 市净率-MRQ = col index 6
            if len(vals) > 6:
                result["pb"] = round(float(vals[6]), 2)
    except Exception:
        pass

    return result


def calc_valuation(symbol: str, asset_type: str) -> dict:
    """计算估值指标"""
    if asset_type not in ("stock", "hk_stock"):
        return {"pe_ttm": None, "pb": None, "pe_percentile": None}

    cache_key = f"valuation_{symbol}"
    cached = cache_get(cache_key, ttl=3600)
    if cached is not None:
        return cached

    if asset_type == "hk_stock":
        result = _calc_hk_valuation(symbol)
    else:
        result = _calc_stock_valuation(symbol)

    cache_set(cache_key, result)
    return result
