# -*- coding: utf-8 -*-
"""常用技术指标，自实现。仅 numpy/pandas。输入为 pandas Series/DataFrame。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def sma(s: pd.Series, n: int = 20) -> pd.Series:
    return s.rolling(n).mean()


def ema(s: pd.Series, n: int = 20) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def rsi(close: pd.Series, n: int = 14) -> pd.Series:
    """Wilder RSI。"""
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = up / dn.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(100)


def macd(close: pd.Series, fast=12, slow=26, signal=9) -> pd.DataFrame:
    line = ema(close, fast) - ema(close, slow)
    sig = line.ewm(span=signal, adjust=False).mean()
    return pd.DataFrame({"macd": line, "signal": sig, "hist": line - sig})


def bollinger(close: pd.Series, n=20, k=2.0) -> pd.DataFrame:
    mid = sma(close, n)
    sd = close.rolling(n).std(ddof=0)
    upper, lower = mid + k * sd, mid - k * sd
    pctb = (close - lower) / (upper - lower)
    return pd.DataFrame({"mid": mid, "upper": upper, "lower": lower, "pct_b": pctb})


def atr(high: pd.Series, low: pd.Series, close: pd.Series, n=14) -> pd.Series:
    prev = close.shift(1)
    tr = pd.concat([high - low, (high - prev).abs(), (low - prev).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def stochastic(high, low, close, k=14, d=3) -> pd.DataFrame:
    ll, hh = low.rolling(k).min(), high.rolling(k).max()
    kv = 100 * (close - ll) / (hh - ll)
    return pd.DataFrame({"k": kv, "d": kv.rolling(d).mean()})


def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    return (np.sign(close.diff().fillna(0)) * volume).cumsum()


def roc(close: pd.Series, n: int = 12) -> pd.Series:
    return close.pct_change(n) * 100


def momentum(close: pd.Series, n: int = 10) -> pd.Series:
    return close - close.shift(n)


if __name__ == "__main__":
    rng = np.random.default_rng(2)
    idx = pd.date_range("2023-01-01", periods=100, freq="B")
    close = pd.Series((1 + rng.normal(0.0005, 0.015, 100)).cumprod() * 100, index=idx)
    high, low = close * 1.01, close * 0.99
    vol = pd.Series(rng.integers(1e5, 5e5, 100), index=idx)
    print("RSI 末值(0-100):", round(rsi(close).iloc[-1], 1))
    print("MACD 末值:", macd(close).iloc[-1].round(3).to_dict())
    print("布林 %b 末值:", round(bollinger(close)["pct_b"].iloc[-1], 3))
    print("ATR 末值:", round(atr(high, low, close).iloc[-1], 3))
    print("OBV 末值:", int(obv(close, vol).iloc[-1]))
