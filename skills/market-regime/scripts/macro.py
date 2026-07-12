# -*- coding: utf-8 -*-
"""宏观régime 框架：衰退概率 + 经济周期象限。需用户接入宏观数据。仅 numpy/pandas。"""
from __future__ import annotations
import numpy as np
import pandas as pd


def yield_curve_signal(spread_10y_2y: float) -> dict:
    """收益率曲线信号。倒挂(负)是历史最强衰退前兆之一。"""
    if spread_10y_2y < 0:
        state, flag = "倒挂", True
    elif spread_10y_2y < 0.5:
        state, flag = "趋平", False
    else:
        state, flag = "正常", False
    return {"spread": round(spread_10y_2y, 3), "state": state, "recession_warning": flag}


def recession_probability(features: dict, weights: dict | None = None) -> dict:
    """衰退概率(0-1)。features 为标准化后的宏观指标 z 分，如：

    {'yield_curve': -1.5(倒挂,负值高危), 'unemployment_chg': 0.8, 'pmi': -1.2(荣枯线下),
     'credit_spread': 1.0}。用逻辑函数合成，权重可调。
    """
    w = weights or {"yield_curve": -1.2, "unemployment_chg": 1.0, "pmi": -1.0, "credit_spread": 0.8}
    z = sum(w.get(k, 0) * v for k, v in features.items())
    prob = 1 / (1 + np.exp(-z))
    label = "高衰退风险" if prob > 0.6 else "中性" if prob > 0.35 else "扩张概率高"
    return {"recession_prob": round(float(prob), 3), "composite_z": round(float(z), 3), "label": label}


def cycle_phase(growth_trend: float, inflation_trend: float) -> dict:
    """投资时钟象限：增长×通胀 的方向组合。

    growth_trend / inflation_trend: 环比变化方向(正=上行)。
    """
    if growth_trend > 0 and inflation_trend <= 0:
        phase, favor = "复苏", "股票"
    elif growth_trend > 0 and inflation_trend > 0:
        phase, favor = "过热", "商品"
    elif growth_trend <= 0 and inflation_trend > 0:
        phase, favor = "滞胀", "现金"
    else:
        phase, favor = "衰退", "债券"
    return {"phase": phase, "favored_asset": favor,
            "growth": "上行" if growth_trend > 0 else "下行",
            "inflation": "上行" if inflation_trend > 0 else "下行"}


if __name__ == "__main__":
    print("曲线倒挂:", yield_curve_signal(-0.3))
    print("衰退概率:", recession_probability(
        {"yield_curve": -1.5, "unemployment_chg": 0.8, "pmi": -1.2, "credit_spread": 1.0}))
    print("周期(增长上/通胀下→复苏):", cycle_phase(0.5, -0.2))
