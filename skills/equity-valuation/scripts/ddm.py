# -*- coding: utf-8 -*-
"""股利折现模型 DDM：Gordon 单阶段 + 两阶段。仅 numpy。"""
from __future__ import annotations
import numpy as np


def gordon(d1: float, r: float, g: float) -> float:
    """Gordon 永续增长：P = D1 / (r − g)。要求 r > g。"""
    if r <= g:
        raise ValueError("要求折现率 r > 永续增长 g")
    return d1 / (r - g)


def two_stage(d0: float, g_high: float, n_high: int, g_term: float, r: float) -> dict:
    """两阶段 DDM：前 n 年高增长 g_high，之后永续 g_term。"""
    if r <= g_term:
        raise ValueError("要求 r > 永续增长 g_term")
    pv_high, d = 0.0, d0
    for t in range(1, n_high + 1):
        d = d * (1 + g_high)
        pv_high += d / (1 + r) ** t
    d_term1 = d * (1 + g_term)
    tv = d_term1 / (r - g_term)
    pv_tv = tv / (1 + r) ** n_high
    return {"value": round(pv_high + pv_tv, 4),
            "pv_high_growth": round(pv_high, 4),
            "pv_terminal": round(pv_tv, 4)}


if __name__ == "__main__":
    print("Gordon(应=40):", gordon(2.0, 0.08, 0.03))
    print("两阶段:", two_stage(2.0, 0.10, 5, 0.03, 0.08))
