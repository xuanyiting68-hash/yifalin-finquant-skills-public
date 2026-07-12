# -*- coding: utf-8 -*-
"""情景传导：给部分资产冲击，用协方差条件期望推其余资产。仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def propagate_shock(returns: pd.DataFrame, shocks: dict) -> pd.Series:
    """跨资产冲击传导(多元正态条件期望)。

    returns: 各资产历史收益(列=资产)。shocks: {资产: 冲击幅度}。
    返回每个资产在该情景下的预期变动(被冲击的保持给定值，其余为条件期望)。
    E[r_T | r_S = s] = Σ_TS · Σ_SS⁻¹ · s
    """
    cov = returns.cov()
    assets = list(returns.columns)
    S = [a for a in shocks if a in assets]
    if not S:
        raise ValueError("shocks 中的资产需存在于 returns 列中")
    T = [a for a in assets if a not in S]
    s = np.array([shocks[a] for a in S], float)
    sig_ss = cov.loc[S, S].values
    sig_ts = cov.loc[T, S].values
    beta = sig_ts @ np.linalg.pinv(sig_ss)
    exp_t = beta @ s
    out = dict(zip(S, s)); out.update(dict(zip(T, exp_t)))
    return pd.Series(out).reindex(assets).rename("scenario_return")


def portfolio_scenario(returns: pd.DataFrame, weights: dict, shocks: dict) -> dict:
    """情景下组合预期收益。weights: {资产: 权重}。"""
    moves = propagate_shock(returns, shocks)
    w = pd.Series(weights).reindex(moves.index).fillna(0.0)
    port = float((w * moves).sum())
    return {"portfolio_return": round(port, 4),
            "asset_moves": moves.round(4).to_dict(),
            "top_contributors": (w * moves).round(4).sort_values().to_dict()}


def historical_scenario(returns: pd.DataFrame, start: str, end: str) -> dict:
    """取历史区间的真实累计变动作为冲击模板(如 2008-09/2020-02 等)。"""
    win = returns.loc[start:end]
    cum = (1 + win).prod() - 1
    return cum.round(4).to_dict()


if __name__ == "__main__":
    rng = np.random.default_rng(9)
    n = 500
    # 构造相关资产：股票与信用正相关，与债券负相关
    mkt = rng.normal(0, 0.01, n)
    rets = pd.DataFrame({
        "股票": mkt + rng.normal(0, 0.003, n),
        "信用债": 0.6 * mkt + rng.normal(0, 0.004, n),
        "利率债": -0.4 * mkt + rng.normal(0, 0.003, n),
        "黄金": -0.2 * mkt + rng.normal(0, 0.008, n),
    }, index=pd.date_range("2022-01-01", periods=n, freq="B"))
    print("股票-10%冲击 → 各资产预期变动:")
    print(propagate_shock(rets, {"股票": -0.10}).round(4).to_dict())
    ps = portfolio_scenario(rets, {"股票": 0.5, "利率债": 0.3, "黄金": 0.2}, {"股票": -0.10})
    print("组合情景收益:", ps["portfolio_return"], "| 贡献:", ps["top_contributors"])
