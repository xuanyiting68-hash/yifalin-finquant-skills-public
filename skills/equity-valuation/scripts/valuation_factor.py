# -*- coding: utf-8 -*-
"""估值因子化：批量算内在价值与安全边际，供 alpha-factor-lab 做选股因子。仅 numpy/pandas。"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import numpy as np
import pandas as pd
from dcf import dcf_value


def intrinsic_value_batch(fund: pd.DataFrame, years: int = 5) -> pd.Series:
    """横截面批量 DCF。fund 每行一只股票，需含列：

    symbol, fcff0(基期自由现金流), growth(预测期增长), wacc, terminal_g, net_debt, shares
    返回：index=symbol 的每股内在价值。
    """
    def _one(row):
        fcff = [row["fcff0"] * (1 + row["growth"]) ** t for t in range(1, years + 1)]
        try:
            return dcf_value(fcff, row["wacc"], row["terminal_g"],
                             row["net_debt"], row["shares"])["intrinsic_per_share"]
        except (ValueError, ZeroDivisionError):
            return np.nan
    return fund.set_index("symbol").apply(
        lambda r: _one(r), axis=1).rename("intrinsic_per_share")


def margin_of_safety(price: pd.Series, intrinsic: pd.Series) -> pd.Series:
    """安全边际因子 =(内在价值−价格)/内在价值。>0 低估，越大越便宜。"""
    df = pd.concat([price.rename("px"), intrinsic.rename("iv")], axis=1).dropna()
    return ((df["iv"] - df["px"]) / df["iv"]).rename("margin_of_safety")


if __name__ == "__main__":
    fund = pd.DataFrame({
        "symbol": ["A", "B", "C"],
        "fcff0": [100, 80, 120], "growth": [0.10, 0.05, 0.08],
        "wacc": [0.10, 0.09, 0.11], "terminal_g": [0.03, 0.02, 0.03],
        "net_debt": [300, 100, 500], "shares": [100, 50, 200],
    })
    iv = intrinsic_value_batch(fund)
    px = pd.Series({"A": 15, "B": 40, "C": 8})
    mos = margin_of_safety(px, iv)
    print("内在价值:", iv.round(2).to_dict())
    print("安全边际因子:", mos.round(3).to_dict())
