# -*- coding: utf-8 -*-
"""内置向量化回测引擎。仅依赖 numpy / pandas（Apache/BSD 宽松许可，可商用打包）。

设计刻意保持 GPL-free：不 import backtrader / backtesting.py。
需要事件驱动时由用户自行安装那些引擎（见 references/engines.md）。
"""
from __future__ import annotations
import numpy as np
import pandas as pd


def run(prices: pd.DataFrame, weights: pd.DataFrame,
        fee_bps: float = 5.0, slippage_bps: float = 5.0) -> dict:
    """向量化回测。

    prices:  index=date, columns=symbol 的收盘价
    weights: index=date, columns=symbol 的目标权重（每行和建议 <=1）
    fee_bps / slippage_bps: 单边手续费 / 滑点（基点，1bps=0.01%）

    返回 dict：净值曲线、日收益、换手、成本占比。

    时点约定（Timing convention，标准无前视口径；PR-06 明确并由测试锁定，
    本约定为零行为变更、成本与收益时点自洽，非 bug）：
      - ``weights[t]``  = 在 t 时点（收盘后）决策/调仓后的目标权重；
      - ``returns[t]``  = t-1 → t 的资产收益（``prices.pct_change()``）；
      - 组合在 t 的收益使用 ``weights[t-1]``（``weights.shift(1)``）：仓位由 t-1 设定、
        持有穿越 t，避免用当期尚未生效的权重产生前视收益；
      - ``turnover``/``cost[t]`` = 在 t 从 ``weights[t-1]`` 调整到 ``weights[t]`` 的换手成本，
        记在调仓当日 t；
      - 新权重 ``weights[t]`` 自 t+1 起产生收益；
      - 首日 t0：无前一持仓，``turnover[t0] = |weights[t0]|`` 为从现金(0)建仓的成本（见 PR-03）。
    """
    prices = prices.sort_index()
    weights = weights.reindex(prices.index).ffill().fillna(0.0)

    asset_ret = prices.pct_change().fillna(0.0)
    # T 期权重作用于 T+1 收益，避免前视
    lagged_w = weights.shift(1).fillna(0.0)
    gross_ret = (lagged_w * asset_ret).sum(axis=1)

    # 换手 = 权重变化绝对值之和；成本 = 换手 * (费率+滑点)
    # 首日从现金(0)建仓，turnover = 首行权重绝对值之和（与 positions_backtest 口径一致）
    turnover = weights.diff().abs().sum(axis=1)
    if not turnover.empty:
        turnover.iloc[0] = weights.iloc[0].abs().sum()
    turnover = turnover.fillna(0.0)
    cost_rate = (fee_bps + slippage_bps) / 1e4
    cost = turnover * cost_rate
    net_ret = gross_ret - cost

    equity = (1 + net_ret).cumprod()
    return {
        "net_returns": net_ret,
        "equity_curve": equity,
        "turnover": turnover,
        "total_cost_pct": round(cost.sum() * 100, 3),
        "final_equity": round(float(equity.iloc[-1]), 4),
    }


if __name__ == "__main__":
    # 冒烟测试：两资产等权
    idx = pd.date_range("2023-01-01", periods=250, freq="B")
    rng = np.random.default_rng(0)
    px = pd.DataFrame((1 + rng.normal(0.0004, 0.01, (250, 2))).cumprod(axis=0),
                      index=idx, columns=["A", "B"])
    w = pd.DataFrame(0.5, index=idx, columns=["A", "B"])
    res = run(px, w)
    print("final_equity =", res["final_equity"], "| cost% =", res["total_cost_pct"])
