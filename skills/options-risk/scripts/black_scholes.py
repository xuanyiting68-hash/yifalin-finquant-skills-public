# -*- coding: utf-8 -*-
"""Black-Scholes 定价与希腊字母、隐含波动率。仅 numpy/scipy。"""
from __future__ import annotations
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq


def _d1d2(S, K, T, r, sigma, q=0.0):
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    return d1, d1 - sigma * np.sqrt(T)


def bs_price(S, K, T, r, sigma, option_type="call", q=0.0) -> float:
    """欧式期权 BS 价格。q=连续股息率。"""
    d1, d2 = _d1d2(S, K, T, r, sigma, q)
    if option_type == "call":
        return float(S * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2))
    return float(K * np.exp(-r * T) * norm.cdf(-d2) - S * np.exp(-q * T) * norm.cdf(-d1))


def bs_greeks(S, K, T, r, sigma, option_type="call", q=0.0) -> dict:
    """希腊字母。vega/theta/rho 按常见缩放(vega per 1% vol, theta per day)。"""
    d1, d2 = _d1d2(S, K, T, r, sigma, q)
    pdf = norm.pdf(d1)
    disc_q = np.exp(-q * T)
    delta = disc_q * norm.cdf(d1) if option_type == "call" else disc_q * (norm.cdf(d1) - 1)
    gamma = disc_q * pdf / (S * sigma * np.sqrt(T))
    vega = S * disc_q * pdf * np.sqrt(T) / 100
    if option_type == "call":
        theta = (-S * disc_q * pdf * sigma / (2 * np.sqrt(T))
                 - r * K * np.exp(-r * T) * norm.cdf(d2) + q * S * disc_q * norm.cdf(d1)) / 365
        rho = K * T * np.exp(-r * T) * norm.cdf(d2) / 100
    else:
        theta = (-S * disc_q * pdf * sigma / (2 * np.sqrt(T))
                 + r * K * np.exp(-r * T) * norm.cdf(-d2) - q * S * disc_q * norm.cdf(-d1)) / 365
        rho = -K * T * np.exp(-r * T) * norm.cdf(-d2) / 100
    return {"delta": round(float(delta), 4), "gamma": round(float(gamma), 5),
            "vega": round(float(vega), 4), "theta": round(float(theta), 4),
            "rho": round(float(rho), 4)}


def implied_vol(price, S, K, T, r, option_type="call", q=0.0) -> float:
    """由市价反算隐含波动率。"""
    f = lambda s: bs_price(S, K, T, r, s, option_type, q) - price
    try:
        return float(brentq(f, 1e-6, 5.0, xtol=1e-8))
    except ValueError:
        return float("nan")


if __name__ == "__main__":
    c = bs_price(100, 100, 1, 0.05, 0.2, "call")
    p = bs_price(100, 100, 1, 0.05, 0.2, "put")
    print("Call(应≈10.45):", round(c, 4), "| Put(应≈5.57):", round(p, 4))
    print("希腊字母(call):", bs_greeks(100, 100, 1, 0.05, 0.2, "call"))
    print("隐含波动率(应≈0.2):", round(implied_vol(c, 100, 100, 1, 0.05, "call"), 4))
