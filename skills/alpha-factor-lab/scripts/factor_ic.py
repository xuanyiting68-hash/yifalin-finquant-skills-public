# -*- coding: utf-8 -*-
"""因子有效性检验：IC / RankIC / 分层收益。仅依赖 pandas / numpy / scipy（宽松许可）。"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats


def information_coefficient(factor: pd.Series, forward_ret: pd.Series,
                            rank: bool = True) -> float:
    """单期 IC。rank=True 用 Spearman(RankIC)，对异常值稳健。

    factor / forward_ret 需按同一 index（标的）对齐；forward_ret 应为 T+1 收益。
    """
    df = pd.concat([factor, forward_ret], axis=1).dropna()
    if len(df) < 3:
        return np.nan
    x, y = df.iloc[:, 0], df.iloc[:, 1]
    if rank:
        return stats.spearmanr(x, y).correlation
    return stats.pearsonr(x, y)[0]


def ic_series(panel: pd.DataFrame, factor_col: str, ret_col: str,
              rank: bool = True) -> pd.Series:
    """按日期分组的 IC 时间序列。panel 需含 [date, symbol, factor_col, ret_col]。"""
    return panel.groupby("date").apply(
        lambda g: information_coefficient(g[factor_col], g[ret_col], rank)
    ).dropna()


def ic_summary(ic: pd.Series) -> dict:
    """IC 摘要：均值、标准差、IR、t 值、胜率。"""
    mean, std = ic.mean(), ic.std(ddof=1)
    n = ic.count()
    ir = mean / std if std else np.nan
    t = ir * np.sqrt(n) if not np.isnan(ir) else np.nan
    return {"ic_mean": round(mean, 4), "ic_std": round(std, 4),
            "ir": round(ir, 3), "t_stat": round(t, 2),
            "win_rate": round((ic > 0).mean(), 3), "periods": int(n)}


def quantile_returns(panel: pd.DataFrame, factor_col: str, ret_col: str,
                     n_groups: int = 5) -> pd.Series:
    """分层收益：按因子分 N 组，返回各组平均 T+1 收益（观察单调性/多空）。

    等权跨日期：先算每日各组均值，再对日期取平均（Alphalens 口径），版本稳定。
    """
    def _daily(g):
        g = g.dropna(subset=[factor_col, ret_col])
        if len(g) < n_groups:
            return None
        grp = pd.qcut(g[factor_col], n_groups, labels=False, duplicates="drop")
        return g[ret_col].groupby(grp).mean()

    daily = {d: s for d, s in ((d, _daily(g)) for d, g in panel.groupby("date"))
             if s is not None}
    if not daily:
        return pd.Series(dtype=float)
    return pd.DataFrame(daily).T.mean().rename("mean_fwd_return")


if __name__ == "__main__":
    print("alpha-factor-lab: 从 Agent 调用 ic_series/ic_summary/quantile_returns。")
