# -*- coding: utf-8 -*-
"""财务比率与趋势(确定性)。输入标准化三表，仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def ratios(fin: dict) -> dict:
    """给定单期财务字典，算常用比率。缺项返回 None。

    fin 键(任意子集): revenue, cogs, operating_income, net_income, total_assets,
    total_equity, total_debt, current_assets, current_liabilities, cfo, capex
    """
    g = lambda k: fin.get(k)
    def div(a, b): return round(a / b, 4) if (a is not None and b) else None
    rev = g("revenue")
    fcf = (g("cfo") - g("capex")) if (g("cfo") is not None and g("capex") is not None) else None
    return {
        "gross_margin": div(rev - g("cogs"), rev) if (rev and g("cogs") is not None) else None,
        "operating_margin": div(g("operating_income"), rev),
        "net_margin": div(g("net_income"), rev),
        "roe": div(g("net_income"), g("total_equity")),
        "roa": div(g("net_income"), g("total_assets")),
        "current_ratio": div(g("current_assets"), g("current_liabilities")),
        "debt_to_equity": div(g("total_debt"), g("total_equity")),
        "fcf": round(fcf, 2) if fcf is not None else None,
        "fcf_margin": div(fcf, rev) if (fcf is not None and rev) else None,
    }


def trend(series: dict) -> dict:
    """多期趋势。series: {指标:[按期值]}。算 YoY 与 CAGR。"""
    out = {}
    for k, vals in series.items():
        v = pd.Series(vals, dtype=float).dropna()
        if len(v) < 2:
            continue
        yoy = (v.iloc[-1] / v.iloc[-2] - 1) if v.iloc[-2] else np.nan
        cagr = (v.iloc[-1] / v.iloc[0]) ** (1 / (len(v) - 1)) - 1 if v.iloc[0] > 0 else np.nan
        out[k] = {"yoy": round(float(yoy), 4), "cagr": round(float(cagr), 4)}
    return out


if __name__ == "__main__":
    fin = {"revenue": 1000, "cogs": 600, "operating_income": 250, "net_income": 180,
           "total_assets": 2000, "total_equity": 1200, "total_debt": 400,
           "current_assets": 800, "current_liabilities": 500, "cfo": 300, "capex": 120}
    print("比率:", ratios(fin))
    print("趋势:", trend({"revenue": [800, 900, 1000], "net_income": [120, 150, 180]}))
