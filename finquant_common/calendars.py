# -*- coding: utf-8 -*-
"""年化日历：不同品种/市场交易日不同，年化因子必须对口，否则 Sharpe 全错。"""
from __future__ import annotations

# 按市场的年交易日
MARKET_PERIODS = {"us": 252, "cn": 244, "hk": 248, "eu": 255, "jp": 245,
                  "in": 250, "crypto": 365, "fx": 260}
# 按品种的兜底年化因子
KIND_PERIODS = {"stock": 252, "futures": 252, "option": 252, "fund": 252,
                "bond": 252, "fx": 260, "crypto_spot": 365, "crypto_perp": 365}


def ann_factor(kind: str | None = None, market: str | None = None,
               default: int = 252) -> int:
    """确定年化因子。市场优先于品种。加密默认 365（7×24）。"""
    if market and market.lower() in MARKET_PERIODS:
        return MARKET_PERIODS[market.lower()]
    if kind and kind.lower() in KIND_PERIODS:
        return KIND_PERIODS[kind.lower()]
    return default
