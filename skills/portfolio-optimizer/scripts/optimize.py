# -*- coding: utf-8 -*-
"""组合优化核心。仅 numpy / scipy。"""
from __future__ import annotations
import numpy as np
from scipy.optimize import minimize


def port_return(w, mu): return float(w @ mu)
def port_vol(w, cov): return float(np.sqrt(w @ cov @ w))
def sharpe(w, mu, cov, rf=0.0): return (port_return(w, mu) - rf) / port_vol(w, cov)


def _solve(obj, n, long_only=True, extra_cons=None):
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    if extra_cons:
        cons += extra_cons
    bounds = [(0, 1)] * n if long_only else [(-1, 1)] * n
    res = minimize(obj, np.ones(n) / n, method="SLSQP", bounds=bounds, constraints=cons)
    return res.x


def min_variance(cov, long_only=True) -> np.ndarray:
    cov = np.asarray(cov, float)
    return _solve(lambda w: w @ cov @ w, len(cov), long_only)


def max_sharpe(mu, cov, rf=0.0, long_only=True) -> np.ndarray:
    mu, cov = np.asarray(mu, float), np.asarray(cov, float)
    return _solve(lambda w: -sharpe(w, mu, cov, rf), len(mu), long_only)


def mean_variance(mu, cov, target_return, long_only=True) -> np.ndarray:
    mu, cov = np.asarray(mu, float), np.asarray(cov, float)
    cons = [{"type": "eq", "fun": lambda w: w @ mu - target_return}]
    return _solve(lambda w: w @ cov @ w, len(mu), long_only, cons)


def risk_parity(cov) -> np.ndarray:
    """各资产风险贡献相等。用标准对数障碍凸形式求解，收敛稳定。

    min 0.5·w'Σw − (1/n)·Σ ln(w_i)，再归一化到权重和=1。
    """
    cov = np.asarray(cov, float)
    n = len(cov)
    b = np.ones(n) / n
    res = minimize(lambda w: 0.5 * (w @ cov @ w) - b @ np.log(w),
                   np.ones(n) / n, method="SLSQP",
                   bounds=[(1e-8, None)] * n,
                   options={"ftol": 1e-12, "maxiter": 500})
    w = res.x
    return w / w.sum()


def risk_contributions(w, cov) -> np.ndarray:
    """各资产对组合方差的风险贡献占比。"""
    w, cov = np.asarray(w, float), np.asarray(cov, float)
    rc = w * (cov @ w)
    return rc / rc.sum()


def black_litterman(cov, market_weights, P, Q, risk_aversion=2.5,
                    tau=0.05, omega=None) -> dict:
    """Black-Litterman 后验预期收益。

    market_weights: 市值权重; P: 观点矩阵(k×n); Q: 观点收益(k,)
    返回后验预期收益 posterior_returns 与隐含均衡收益 pi。
    """
    cov = np.asarray(cov, float)
    w_mkt = np.asarray(market_weights, float)
    P, Q = np.atleast_2d(P).astype(float), np.asarray(Q, float)
    pi = risk_aversion * cov @ w_mkt                       # 隐含均衡收益
    if omega is None:
        omega = np.diag(np.diag(P @ (tau * cov) @ P.T))    # 观点不确定性
    tau_cov_inv = np.linalg.inv(tau * cov)
    omega_inv = np.linalg.inv(np.atleast_2d(omega))
    post = np.linalg.inv(tau_cov_inv + P.T @ omega_inv @ P) @ \
           (tau_cov_inv @ pi + P.T @ omega_inv @ Q)
    return {"posterior_returns": post, "equilibrium_returns": pi}


def efficient_frontier(mu, cov, n_points=15, long_only=True) -> list[dict]:
    mu, cov = np.asarray(mu, float), np.asarray(cov, float)
    targets = np.linspace(mu.min(), mu.max(), n_points)
    out = []
    for t in targets:
        w = mean_variance(mu, cov, t, long_only)
        out.append({"target_return": round(float(t), 4),
                    "vol": round(port_vol(w, cov), 4),
                    "weights": np.round(w, 4)})
    return out


if __name__ == "__main__":
    mu = np.array([0.10, 0.12, 0.08])
    cov = np.array([[0.04, 0.006, 0.004],
                    [0.006, 0.09, 0.008],
                    [0.004, 0.008, 0.0225]])
    print("最小方差:", np.round(min_variance(cov), 3))
    ms = max_sharpe(mu, cov, rf=0.02)
    print("最大夏普:", np.round(ms, 3), "| Sharpe:", round(sharpe(ms, mu, cov, 0.02), 3))
    rp = risk_parity(cov)
    print("风险平价:", np.round(rp, 3), "| 风险贡献(应≈相等):", np.round(risk_contributions(rp, cov), 3))
    bl = black_litterman(cov, [0.4, 0.4, 0.2], P=[[1, 0, -1]], Q=[0.03])
    print("BL后验收益:", np.round(bl["posterior_returns"], 4))
