# -*- coding: utf-8 -*-
"""预期收益与协方差估计辅助（含 Ledoit-Wolf 收缩）。仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def expected_returns(returns: pd.DataFrame, periods: int = 252) -> np.ndarray:
    """年化历史均值(仅作起点，注意其估计误差大)。"""
    return returns.mean().values * periods


def sample_cov(returns: pd.DataFrame, periods: int = 252) -> np.ndarray:
    return returns.cov().values * periods


def ledoit_wolf_cov(returns: pd.DataFrame, periods: int = 252) -> np.ndarray:
    """Ledoit-Wolf 向常数相关目标收缩，避免样本协方差病态。"""
    X = returns.values
    n, p = X.shape
    S = np.cov(X, rowvar=False)
    var = np.diag(S)
    std = np.sqrt(var)
    r_bar = (S / np.outer(std, std))[np.triu_indices(p, 1)].mean()
    F = r_bar * np.outer(std, std)
    np.fill_diagonal(F, var)
    Xc = X - X.mean(0)
    phi = sum((np.outer(Xc[i], Xc[i]) - S) ** 2 for i in range(n)).sum() / n
    gamma = np.linalg.norm(S - F, "fro") ** 2
    shrink = max(0.0, min(1.0, (phi / gamma) / n)) if gamma > 0 else 0.0
    return (shrink * F + (1 - shrink) * S) * periods


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    r = pd.DataFrame(rng.normal(0.0005, 0.01, (250, 3)), columns=list("ABC"))
    print("年化预期收益:", np.round(expected_returns(r), 4))
    print("LW收缩协方差对角:", np.round(np.diag(ledoit_wolf_cov(r)), 4))
