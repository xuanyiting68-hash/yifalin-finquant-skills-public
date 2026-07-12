# -*- coding: utf-8 -*-
"""市场情绪：波动率régime + 恐贪综合分。纯价格/波动。仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def _pct_rank(s: pd.Series, window: int = 252) -> float:
    """末值在近 window 期的分位(0-1)。"""
    w = s.dropna().iloc[-window:]
    return float((w <= w.iloc[-1]).mean()) if len(w) else np.nan


def realized_vol(close: pd.Series, n: int = 20, periods: int = 252) -> pd.Series:
    return close.pct_change().rolling(n).std() * np.sqrt(periods)


def vol_regime(close: pd.Series) -> dict:
    """波动率régime：当前年化波动率及其历史分位。"""
    rv = realized_vol(close)
    pct = _pct_rank(rv)
    label = ("极高波动" if pct > 0.9 else "高波动" if pct > 0.7 else
             "低波动" if pct < 0.3 else "正常波动")
    return {"realized_vol": round(float(rv.iloc[-1]), 4), "vol_percentile": round(pct, 3), "label": label}


def fear_greed(close: pd.Series) -> dict:
    """恐贪综合分(0=极恐,100=极贪)，合成动量/波动/回撤三项子分。
    子分用可解释的绝对映射(而非自身分位)，避免平稳序列退化为噪声。"""
    # 动量：价格相对 125 日均线偏离，-10%→0,+10%→100
    dev = float((close / close.rolling(125).mean() - 1).iloc[-1])
    mom_score = float(np.clip((dev + 0.10) / 0.20, 0, 1)) * 100
    # 波动：年化实现波动率，10%→100(贪),35%→0(恐)
    rv = float(realized_vol(close).iloc[-1])
    vol_score = float(np.clip((0.35 - rv) / (0.35 - 0.10), 0, 1)) * 100
    # 回撤：距 1 年高点，0→100,-20%→0
    high1y = close.rolling(252, min_periods=20).max()
    dd = float((close / high1y - 1).iloc[-1])
    dd_score = float(np.clip(dd / 0.20 + 1, 0, 1)) * 100
    comp = float(np.nanmean([mom_score, vol_score, dd_score]))
    label = ("极度贪婪" if comp > 75 else "贪婪" if comp > 55 else
             "极度恐慌" if comp < 25 else "恐慌" if comp < 45 else "中性")
    risk = "risk-on" if comp > 55 else "risk-off" if comp < 45 else "neutral"
    return {"fear_greed_score": round(comp, 1), "risk_state": risk, "label": label,
            "sub_scores": {"momentum": round(mom_score, 1),
                           "volatility": round(vol_score, 1),
                           "drawdown": round(dd_score, 1)}}


def sentiment_regime(close: pd.Series) -> dict:
    return {"fear_greed": fear_greed(close), "volatility": vol_regime(close)}


if __name__ == "__main__":
    rng = np.random.default_rng(6)
    idx = pd.date_range("2022-01-01", periods=400, freq="B")
    bull = pd.Series((1 + rng.normal(0.001, 0.008, 400)).cumprod() * 100, index=idx)
    print("牛市情绪:", fear_greed(bull))
    crash = bull.copy(); crash.iloc[-30:] = crash.iloc[-31] * (0.98 ** np.arange(1, 31))
    print("暴跌情绪:", fear_greed(crash))
