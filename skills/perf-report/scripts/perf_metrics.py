# -*- coding: utf-8 -*-
"""绩效风险指标全套（品种/市场日历感知）。仅 numpy/pandas，宽松许可可商用。"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
import numpy as np
import pandas as pd
from finquant_common.calendars import ann_factor


def metrics(returns: pd.Series, rf: float = 0.0,
            kind: str | None = None, market: str | None = None,
            periods: int | None = None) -> dict:
    """从收益序列计算全套指标。年化因子按 市场>品种>默认 自动确定。

    加密传 kind='crypto_perp' 或 market='crypto' → 365；A股 market='cn' → 244。
    衍生品的 returns 应为「盈亏/资本基数」口径（见 backtest-runner）。
    """
    r = returns.dropna()
    if r.empty:
        return {}
    p = periods or ann_factor(kind, market)
    ann_ret = (1 + r).prod() ** (p / len(r)) - 1
    ann_vol = r.std(ddof=1) * np.sqrt(p)
    rf_p = rf / p
    sd = r.std(ddof=1)
    sharpe = (r.mean() - rf_p) / sd * np.sqrt(p) if sd else np.nan
    downside = r[r < rf_p].std(ddof=1)
    sortino = (r.mean() - rf_p) / downside * np.sqrt(p) if downside else np.nan
    equity = (1 + r).cumprod()
    max_dd = (equity / equity.cummax() - 1).min()
    calmar = ann_ret / abs(max_dd) if max_dd else np.nan
    return {"annual_return": round(ann_ret, 4), "annual_vol": round(ann_vol, 4),
            "sharpe": round(sharpe, 3), "sortino": round(sortino, 3),
            "max_drawdown": round(max_dd, 4), "calmar": round(calmar, 3),
            "win_rate": round((r > 0).mean(), 3),
            "ann_factor_used": p, "periods": int(len(r))}


def drawdown_series(returns: pd.Series) -> pd.Series:
    equity = (1 + returns.dropna()).cumprod()
    return equity / equity.cummax() - 1


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    r = pd.Series(rng.normal(0.0005, 0.01, 300))
    print("股票(252):", metrics(r, market="us")["ann_factor_used"],
          "| 加密(365):", metrics(r, kind="crypto_perp")["ann_factor_used"],
          "| A股(244):", metrics(r, market="cn")["ann_factor_used"])
