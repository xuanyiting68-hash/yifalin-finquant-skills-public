# -*- coding: utf-8 -*-
"""数据源路由：按 品种×区域 选择 Provider。核心仅标准库。"""
from __future__ import annotations

# 品种 → 区域 → 首选源（可选安装；数据授权自负）
ROUTES = {
    "stock":       {"us": "yfinance", "cn": "akshare", "hk": "yfinance",
                    "eu": "yfinance", "jp": "yfinance", "in": "yfinance"},
    "fund":        {"us": "yfinance", "cn": "akshare"},
    "futures":     {"us": "openbb", "cn": "tqsdk"},
    "option":      {"us": "openbb", "cn": "akshare"},
    "bond":        {"us": "openbb", "cn": "akshare", "eu": "openbb"},
    "fx":          {"us": "openbb", "cn": "openbb"},
    "crypto_spot": {"crypto": "ccxt"},
    "crypto_perp": {"crypto": "ccxt"},
}


def route(kind: str, region: str, prefer: str | None = None) -> str:
    """选择数据源。"""
    kmap = ROUTES.get(kind)
    if not kmap:
        raise ValueError(f"未知品种 {kind}，支持 {list(ROUTES)}")
    if prefer:
        return prefer
    prov = kmap.get(region.lower())
    if not prov:
        raise ValueError(f"品种 {kind} 暂无区域 {region} 的默认源，支持 {list(kmap)}；或用 prefer 指定。")
    return prov


def available(name: str) -> bool:
    import importlib.util
    return importlib.util.find_spec(name) is not None
