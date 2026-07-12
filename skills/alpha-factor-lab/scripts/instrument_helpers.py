# -*- coding: utf-8 -*-
"""因子研究的品种辅助：连续合约收益、期权价内分桶。仅 pandas。"""
from __future__ import annotations
import pandas as pd
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from finquant_common.instruments import moneyness


def continuous_returns(continuous_price: pd.Series) -> pd.Series:
    """对期货连续(已复权)价格算收益，避免移仓跳空污染因子。"""
    return continuous_price.sort_index().pct_change()


def moneyness_bucket(spot: float, strike: float, option_type: str,
                     bands=(0.95, 1.05)) -> str:
    """期权按价内程度分桶：OTM / ATM / ITM，供因子分层。"""
    m = moneyness(spot, strike, option_type)
    lo, hi = bands
    return "OTM" if m < lo else ("ITM" if m > hi else "ATM")
