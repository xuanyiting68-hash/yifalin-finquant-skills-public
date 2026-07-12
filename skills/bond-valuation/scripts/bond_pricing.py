# -*- coding: utf-8 -*-
"""债券估值：价格/YTM/久期/凸性/信用利差。仅 numpy + scipy(求根)。"""
from __future__ import annotations
import numpy as np
from scipy.optimize import brentq


def _cashflows(face, coupon_rate, periods, freq):
    """每期现金流：息票 periods-1 期 + 末期(息票+本金)。"""
    c = face * coupon_rate / freq
    cf = np.full(periods, c, dtype=float)
    cf[-1] += face
    return cf


def price_from_yield(face: float, coupon_rate: float, ytm: float,
                     periods: int, freq: int = 2) -> float:
    """给定年化 YTM，算债券全价。freq=每年付息次数(默认半年)。"""
    cf = _cashflows(face, coupon_rate, periods, freq)
    t = np.arange(1, periods + 1)
    return float((cf / (1 + ytm / freq) ** t).sum())


def ytm_from_price(price: float, face: float, coupon_rate: float,
                   periods: int, freq: int = 2) -> float:
    """由市价数值求解年化 YTM。"""
    f = lambda y: price_from_yield(face, coupon_rate, y, periods, freq) - price
    return float(brentq(f, -0.5, 2.0, xtol=1e-10))


def macaulay_duration(face, coupon_rate, ytm, periods, freq=2) -> float:
    """Macaulay 久期(年)。"""
    cf = _cashflows(face, coupon_rate, periods, freq)
    t = np.arange(1, periods + 1)
    pv = cf / (1 + ytm / freq) ** t
    return float((t / freq * pv).sum() / pv.sum())


def modified_duration(face, coupon_rate, ytm, periods, freq=2) -> float:
    """修正久期 = Macaulay /(1+y/freq)。价格对收益率的一阶敏感度。"""
    return macaulay_duration(face, coupon_rate, ytm, periods, freq) / (1 + ytm / freq)


def convexity(face, coupon_rate, ytm, periods, freq=2) -> float:
    """凸性(二阶)。"""
    cf = _cashflows(face, coupon_rate, periods, freq)
    t = np.arange(1, periods + 1)
    pv = cf / (1 + ytm / freq) ** t
    price = pv.sum()
    return float(((t / freq) * (t / freq + 1 / freq) * pv).sum()
                 / ((1 + ytm / freq) ** 2 * price))


def credit_spread(bond_ytm: float, benchmark_ytm: float) -> float:
    """信用利差(bps) = 债券 YTM − 同期限基准(国债)YTM。"""
    return round((bond_ytm - benchmark_ytm) * 1e4, 1)


def price_change_estimate(mod_dur: float, conv: float, dy: float) -> float:
    """久期+凸性估价格变动百分比：ΔP/P ≈ −D*Δy + 0.5*C*Δy²。"""
    return -mod_dur * dy + 0.5 * conv * dy ** 2


if __name__ == "__main__":
    # 10年期5%半年付息, YTM=5% → 应≈平价100
    p = price_from_yield(100, 0.05, 0.05, 20, 2)
    print("平价债定价(应≈100):", round(p, 4))
    # 反算 round-trip：市价98 → YTM → 再定价应回98
    y = ytm_from_price(98, 100, 0.05, 20, 2)
    print("反算YTM:", round(y, 5), "| 回代定价:", round(price_from_yield(100, 0.05, y, 20, 2), 4))
    print("修正久期:", round(modified_duration(100, 0.05, y, 20, 2), 3),
          "| 凸性:", round(convexity(100, 0.05, y, 20, 2), 2))
    print("信用利差(bps):", credit_spread(0.062, 0.045))
