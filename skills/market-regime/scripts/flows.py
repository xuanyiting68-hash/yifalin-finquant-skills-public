# -*- coding: utf-8 -*-
"""资金流框架：净流向强度 + 价量背离。需用户接入授权流向数据。仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def flow_regime(net_flows: pd.Series, price: pd.Series, n: int = 20) -> dict:
    """资金流状态：既给强度分也给标签。

    net_flows: 净流入序列(如北向/主力净买额)；price: 同期价格。
    检测流向强度与价量背离(资金流与价格走势相反=潜在拐点)。
    """
    nf = net_flows.dropna()
    cum = nf.cumsum()
    recent = nf.iloc[-n:]
    # 强度分：近 n 日净流入在历史分位(0-100)
    roll_sum = nf.rolling(n).sum().dropna()
    pct = float((roll_sum <= roll_sum.iloc[-1]).mean()) if len(roll_sum) else np.nan
    score = round(pct * 100, 1)
    # 价量背离：价格与累计资金流近 n 日方向相反
    price_chg = price.iloc[-1] / price.iloc[-n] - 1 if len(price) > n else 0
    flow_chg = recent.sum()
    divergence = (price_chg > 0 and flow_chg < 0) or (price_chg < 0 and flow_chg > 0)
    if divergence:
        label = "价量背离" + ("(价涨资金撤)" if price_chg > 0 else "(价跌资金进)")
    else:
        label = "资金流入" if flow_chg > 0 else "资金流出"
    return {"flow_score": score, "cum_flow": round(float(cum.iloc[-1]), 2),
            "recent_net": round(float(flow_chg), 2), "divergence": bool(divergence),
            "label": label}


def breadth(advancers: pd.Series, decliners: pd.Series) -> dict:
    """市场宽度：上涨家数占比。<0.3 普跌，>0.7 普涨。"""
    ratio = advancers / (advancers + decliners)
    r = float(ratio.iloc[-1])
    label = "普涨" if r > 0.7 else "普跌" if r < 0.3 else "分化"
    return {"advance_pct": round(r, 3), "breadth_score": round(r * 100, 1), "label": label}


if __name__ == "__main__":
    rng = np.random.default_rng(8)
    idx = pd.date_range("2024-01-01", periods=60, freq="B")
    # 价涨但资金流出 → 背离
    price = pd.Series((1 + rng.normal(0.002, 0.01, 60)).cumprod() * 100, index=idx)
    flows = pd.Series(rng.normal(-2, 5, 60), index=idx)  # 净流出
    print("资金流:", flow_regime(flows, price))
    adv = pd.Series(rng.integers(200, 400, 60), index=idx)
    dec = pd.Series(rng.integers(600, 800, 60), index=idx)
    print("宽度(普跌):", breadth(adv, dec))
