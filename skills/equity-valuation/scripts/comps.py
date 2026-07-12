# -*- coding: utf-8 -*-
"""可比公司相对估值：P/E、EV/EBITDA、P/B。仅 numpy。"""
from __future__ import annotations
import numpy as np


def multiple_stats(peer_multiples: list[float]) -> dict:
    """同业倍数的分位统计，用于估值区间。"""
    a = np.asarray(peer_multiples, dtype=float)
    return {"min": float(np.min(a)), "p25": float(np.percentile(a, 25)),
            "median": float(np.median(a)), "p75": float(np.percentile(a, 75)),
            "max": float(np.max(a))}


def value_by_pe(eps: float, peer_pe: list[float]) -> dict:
    """P/E 法：每股价值 = EPS × 同业 P/E。"""
    s = multiple_stats(peer_pe)
    return {k: round(eps * v, 4) for k, v in s.items()}


def value_by_ev_ebitda(ebitda: float, net_debt: float, shares: float,
                       peer_multiple: list[float]) -> dict:
    """EV/EBITDA 法：EV=EBITDA×倍数 → 股权价值=EV−净债 → 每股。"""
    s = multiple_stats(peer_multiple)
    return {k: round((ebitda * v - net_debt) / shares, 4) for k, v in s.items()}


def value_by_pb(bvps: float, peer_pb: list[float]) -> dict:
    """P/B 法：每股价值 = 每股净资产 × 同业 P/B。"""
    s = multiple_stats(peer_pb)
    return {k: round(bvps * v, 4) for k, v in s.items()}


if __name__ == "__main__":
    print("EV/EBITDA:", value_by_ev_ebitda(200, 300, 100, [6, 7, 8, 9, 10]))
    print("P/E:", value_by_pe(2.5, [12, 15, 18, 20]))
