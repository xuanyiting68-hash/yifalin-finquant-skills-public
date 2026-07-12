# -*- coding: utf-8 -*-
"""组合风险：VaR、期望损失(ES/CVaR)、压力测试。仅 numpy/pandas/scipy。"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.stats import norm


def historical_var(returns: pd.Series, alpha: float = 0.05) -> float:
    """历史模拟 VaR(正数表示损失)。alpha=0.05 即 95% 置信。"""
    return float(-np.percentile(returns.dropna(), alpha * 100))


def parametric_var(returns: pd.Series, alpha: float = 0.05) -> float:
    """方差-协方差(正态)VaR。"""
    mu, sd = returns.mean(), returns.std(ddof=1)
    return float(-(mu + norm.ppf(alpha) * sd))


def expected_shortfall(returns: pd.Series, alpha: float = 0.05) -> float:
    """期望损失 ES/CVaR：超过 VaR 的平均损失。"""
    r = returns.dropna()
    var = -historical_var(r, alpha)
    tail = r[r <= var]
    return float(-tail.mean()) if len(tail) else historical_var(r, alpha)


def stress_test(position_values: dict, scenarios: dict) -> pd.DataFrame:
    """情景压力测试。

    position_values: {资产: 当前市值}
    scenarios: {情景名: {资产: 冲击百分比}}，如 {'股灾':{'股票':-0.2,'债券':0.05}}
    返回各情景下的组合盈亏。
    """
    rows = []
    for name, shocks in scenarios.items():
        pnl = sum(position_values.get(a, 0) * shocks.get(a, 0) for a in position_values)
        rows.append({"scenario": name, "pnl": round(pnl, 2),
                     "pnl_pct": round(pnl / sum(position_values.values()), 4)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    rng = np.random.default_rng(4)
    r = pd.Series(rng.normal(0.0003, 0.012, 1000))
    print("历史VaR(95%):", round(historical_var(r), 4),
          "| 参数VaR:", round(parametric_var(r), 4),
          "| ES:", round(expected_shortfall(r), 4))
    st = stress_test({"股票": 600000, "债券": 400000},
                     {"股灾": {"股票": -0.2, "债券": 0.05},
                      "加息": {"股票": -0.05, "债券": -0.08}})
    print(st.to_dict("records"))
