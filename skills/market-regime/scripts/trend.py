# -*- coding: utf-8 -*-
"""趋势/震荡识别：ADX 强度 + 均线方向。纯价格。仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def adx(high, low, close, n=14) -> pd.DataFrame:
    """ADX 及 +DI/-DI。ADX>25 趋势，<20 震荡。"""
    up, dn = high.diff(), -low.diff()
    plus_dm = np.where((up > dn) & (up > 0), up, 0.0)
    minus_dm = np.where((dn > up) & (dn > 0), dn, 0.0)
    prev = close.shift(1)
    tr = pd.concat([high - low, (high - prev).abs(), (low - prev).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / n, adjust=False).mean()
    pdi = 100 * pd.Series(plus_dm, index=high.index).ewm(alpha=1 / n, adjust=False).mean() / atr
    mdi = 100 * pd.Series(minus_dm, index=high.index).ewm(alpha=1 / n, adjust=False).mean() / atr
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)
    return pd.DataFrame({"adx": dx.ewm(alpha=1 / n, adjust=False).mean(), "plus_di": pdi, "minus_di": mdi})


def ma_slope(close, n=50) -> float:
    """均线斜率(年化%)：近 n 日均线的线性回归斜率 / 价格。"""
    ma = close.rolling(n).mean().dropna()
    if len(ma) < n:
        ma = close.rolling(min(n, len(close))).mean().dropna()
    y = ma.iloc[-n:].values if len(ma) >= n else ma.values
    x = np.arange(len(y))
    slope = np.polyfit(x, y, 1)[0]
    return float(slope / y.mean() * 252 * 100)


def trend_regime(high, low, close) -> dict:
    """趋势状态：既给强度分(0-100)也给标签。综合 ADX 与均线斜率——
    ADX 对平滑低波动趋势不敏感，故取二者较强者，避免把慢牛判成震荡。"""
    a = float(adx(high, low, close)["adx"].iloc[-1])
    slope = ma_slope(close)
    sma50 = close.rolling(50).mean().iloc[-1]
    sma200 = close.rolling(min(200, len(close))).mean().iloc[-1]
    direction = "up" if slope > 0 else "down"
    slope_score = min(100.0, abs(slope) / 30 * 100)   # 30%/年斜率→满分
    score = max(min(a, 100.0), slope_score)           # 二者较强者作趋势强度
    if score >= 40:
        strength = "强趋势"
    elif score >= 25:
        strength = "趋势"
    elif score >= 15:
        strength = "弱趋势"
    else:
        strength = "震荡"
    if strength == "震荡":
        label = "震荡"
    else:
        bull_bear = ("牛市" if (direction == "up" and sma50 >= sma200)
                     else "熊市" if (direction == "down" and sma50 < sma200) else "")
        label = f"{bull_bear}{strength}".strip()
    return {"trend_score": round(score, 1), "direction": direction,
            "adx": round(a, 1), "ma_slope_ann_pct": round(slope, 2),
            "label": label}


if __name__ == "__main__":
    rng = np.random.default_rng(5)
    idx = pd.date_range("2022-01-01", periods=300, freq="B")
    # 强上升趋势
    up = pd.Series((1 + rng.normal(0.0015, 0.008, 300)).cumprod() * 100, index=idx)
    r = trend_regime(up * 1.005, up * 0.995, up)
    print("上升趋势:", r)
    # 震荡
    osc = pd.Series(100 + 5 * np.sin(np.arange(300) / 8) + rng.normal(0, 1, 300), index=idx)
    print("震荡:", trend_regime(osc * 1.005, osc * 0.995, osc))
