# -*- coding: utf-8 -*-
"""DCF 现金流折现（FCFF 口径）。仅 numpy。"""
from __future__ import annotations
import numpy as np


def wacc(cost_equity: float, cost_debt: float, equity_val: float,
         debt_val: float, tax_rate: float) -> float:
    """加权平均资本成本。债务成本按税盾调整。"""
    v = equity_val + debt_val
    return equity_val / v * cost_equity + debt_val / v * cost_debt * (1 - tax_rate)


def terminal_value(last_fcff: float, discount: float, g: float) -> float:
    """永续增长终值(Gordon)。要求 discount > g。"""
    if discount <= g:
        raise ValueError("WACC 必须大于终值增长率 g，否则终值发散")
    return last_fcff * (1 + g) / (discount - g)


def dcf_value(fcff_forecast: list[float], discount: float, terminal_g: float,
              net_debt: float, shares: float) -> dict:
    """给定 FCFF 预测序列，返回企业价值/股权价值/每股内在价值及终值占比。"""
    fcff = np.asarray(fcff_forecast, dtype=float)
    n = len(fcff)
    disc = np.array([(1 + discount) ** t for t in range(1, n + 1)])
    pv_fcff = float((fcff / disc).sum())

    tv = terminal_value(fcff[-1], discount, terminal_g)
    pv_tv = tv / (1 + discount) ** n

    ev = pv_fcff + pv_tv
    equity = ev - net_debt
    return {
        "enterprise_value": round(ev, 2),
        "equity_value": round(equity, 2),
        "intrinsic_per_share": round(equity / shares, 4) if shares else np.nan,
        "pv_explicit_fcff": round(pv_fcff, 2),
        "pv_terminal": round(pv_tv, 2),
        "terminal_pct": round(pv_tv / ev, 3),  # 终值占比，越高越依赖假设
    }


def sensitivity(fcff_forecast, net_debt, shares,
                wacc_grid, g_grid) -> dict:
    """每股内在价值对 WACC × 终值增长 的敏感性网格。"""
    out = {}
    for w in wacc_grid:
        for g in g_grid:
            try:
                v = dcf_value(fcff_forecast, w, g, net_debt, shares)["intrinsic_per_share"]
            except ValueError:
                v = None
            out[(round(w, 4), round(g, 4))] = v
    return out


if __name__ == "__main__":
    print("WACC:", round(wacc(0.12, 0.06, 800, 200, 0.25), 4), "(应=0.105)")
    fcff = [100 * 1.1 ** t for t in range(5)]  # 100 起，10% 增长 5 年
    r = dcf_value(fcff, 0.10, 0.03, net_debt=300, shares=100)
    print("DCF:", r)
