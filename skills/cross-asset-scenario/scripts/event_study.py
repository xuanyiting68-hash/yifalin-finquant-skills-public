# -*- coding: utf-8 -*-
"""事件研究 + 历史类比。仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def event_study(asset: pd.Series, market: pd.Series, event_dates: list,
                pre: int = 5, post: int = 20, est: int = 120) -> dict:
    """市场模型事件研究：估计窗回归 α/β，事件窗算异常收益 AR 与累计 CAR。"""
    a = asset.pct_change().dropna()
    m = market.pct_change().dropna()
    df = pd.concat([a.rename("a"), m.rename("m")], axis=1).dropna()
    cars = []
    for d in event_dates:
        d = pd.Timestamp(d)
        if d not in df.index:
            nearest = df.index[df.index.get_indexer([d], method="nearest")[0]]
            d = nearest
        pos = df.index.get_loc(d)
        if pos - est - pre < 0 or pos + post >= len(df):
            continue
        est_win = df.iloc[pos - est - pre: pos - pre]
        beta, alpha = np.polyfit(est_win["m"], est_win["a"], 1)
        evt = df.iloc[pos - pre: pos + post + 1]
        ar = evt["a"] - (alpha + beta * evt["m"])
        cars.append(ar.cumsum().values)
    if not cars:
        return {"n_events": 0, "note": "无足够窗口的事件"}
    car = np.mean(cars, axis=0)
    return {"n_events": len(cars), "car_end": round(float(car[-1]), 4),
            "car_path": np.round(car, 4).tolist(),
            "window": f"[-{pre}, +{post}]"}


def find_analogs(series: pd.Series, lookback: int = 20, forward: int = 20, k: int = 5) -> dict:
    """历史类比：当前 lookback 走势最像历史哪 k 段，之后 forward 日平均发生了什么。"""
    r = series.pct_change().dropna().values
    if len(r) < lookback + forward + k:
        return {"note": "样本不足"}
    cur = r[-lookback:]
    dists, ends = [], []
    for i in range(lookback, len(r) - forward):
        past = r[i - lookback:i]
        dists.append(np.linalg.norm(past - cur))
        ends.append(i)
    order = np.argsort(dists)[:k]
    fwd = [np.prod(1 + r[ends[o]: ends[o] + forward]) - 1 for o in order]
    return {"k": k, "avg_forward_return": round(float(np.mean(fwd)), 4),
            "forward_dispersion": round(float(np.std(fwd)), 4),
            "analog_forward_returns": [round(x, 4) for x in fwd]}


if __name__ == "__main__":
    rng = np.random.default_rng(10)
    idx = pd.date_range("2020-01-01", periods=600, freq="B")
    mkt = pd.Series((1 + rng.normal(0.0003, 0.01, 600)).cumprod() * 100, index=idx)
    stock = pd.Series((1 + rng.normal(0.0004, 0.012, 600)).cumprod() * 100, index=idx)
    # 在几个事件日后人为制造负向异常
    events = [idx[150], idx[300], idx[450]]
    for e in events:
        p = idx.get_loc(e)
        stock.iloc[p:p + 10] *= np.linspace(1, 0.95, 10)
    print("事件研究(事件后应负CAR):", {k: event_study(stock, mkt, events)[k] for k in ["n_events", "car_end", "window"]})
    print("历史类比:", find_analogs(mkt))
