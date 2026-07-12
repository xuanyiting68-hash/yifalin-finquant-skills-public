# -*- coding: utf-8 -*-
"""vectorized_backtest 首日建仓成本回归测试。

覆盖 PR-03 修复：day-0 从现金(0)建仓的换手/成本不再为零。
断言使用真实返回字段名：`turnover`、`total_cost_pct`；真实成本参数 `fee_bps` / `slippage_bps`。
无 conftest，按仓库既有方式用 sys.path 注入脚本目录后导入。
"""
import os
import sys

import numpy as np
import pandas as pd
import pytest

_SCRIPTS = os.path.join(os.path.dirname(__file__), "..",
                        "skills", "backtest-runner", "scripts")
sys.path.insert(0, os.path.abspath(_SCRIPTS))

from vectorized_backtest import run  # noqa: E402


def _const_weights(periods=10, cols=("A",), w=1.0):
    idx = pd.date_range("2024-01-01", periods=periods, freq="B")
    prices = pd.DataFrame(100.0, index=idx, columns=list(cols))
    weights = pd.DataFrame(float(w), index=idx, columns=list(cols))
    return prices, weights


def test_case1_first_day_cost_nonzero():
    """Case 1：恒定满仓(首行=1.0且保持)，成本参数为正 → 首日与总成本 > 0。"""
    prices, weights = _const_weights(periods=10, cols=("A",), w=1.0)
    res = run(prices, weights, fee_bps=5.0, slippage_bps=5.0)
    assert res["turnover"].iloc[0] > 0
    assert res["total_cost_pct"] > 0


def test_case2_numeric_anchor():
    """Case 2 数值锚点：单资产、首行=1.0恒定、fee+slippage=25bps。

    手算：day-0 turnover = |1.0| = 1.0；后续 diff=0 → turnover=0。
    rate = (10+15)/1e4 = 0.0025；总成本 = 1.0 * 0.0025 = 0.0025。
    total_cost_pct = 0.0025 * 100 = 0.25。
    """
    prices, weights = _const_weights(periods=10, cols=("A",), w=1.0)
    res = run(prices, weights, fee_bps=10.0, slippage_bps=15.0)

    # 首日 turnover 精确 = 1.0
    assert abs(res["turnover"].iloc[0] - 1.0) < 1e-12
    # 仅首日有成本，其余为 0
    assert abs(res["turnover"].iloc[1:].sum() - 0.0) < 1e-12

    expected_total_cost_pct = 0.25  # 手算，见 docstring
    assert abs(res["total_cost_pct"] - expected_total_cost_pct) < 1e-9


def test_case3_better_than_old_bug_baseline():
    """Case 3：旧逻辑 day-0 turnover=0 → 首日成本被漏计。

    构造：首日建仓 1.0，中途调仓一次 → day-2+ 也有换手。
    旧 bug 基线 = 仅从第二天起累计的成本（丢掉首日那笔）；
    修复后总成本 = 含首日的成本，应严格更大，差额恰为首日那笔。
    """
    idx = pd.date_range("2024-01-01", periods=6, freq="B")
    prices = pd.DataFrame(100.0, index=idx, columns=["A"])
    # 首日建仓到 1.0，第 4 天减到 0.4（制造 day-2+ 换手）
    weights = pd.DataFrame([1.0, 1.0, 1.0, 0.4, 0.4, 0.4], index=idx, columns=["A"])

    fee_bps, slippage_bps = 5.0, 5.0
    rate = (fee_bps + slippage_bps) / 1e4
    res = run(prices, weights, fee_bps=fee_bps, slippage_bps=slippage_bps)
    turn = res["turnover"]

    cost_incl_first = turn.sum() * rate            # 修复后：含首日
    cost_excl_first = turn.iloc[1:].sum() * rate   # 旧 bug：首日=0 被漏

    assert turn.iloc[0] > 0
    assert cost_excl_first < cost_incl_first
    # 差额恰为首日那笔建仓成本
    assert (cost_incl_first - cost_excl_first) == pytest.approx(turn.iloc[0] * rate)


def test_case4_all_cash_zero_cost():
    """Case 4：weights 全为 0（全现金）→ 换手与成本均为 0。"""
    prices, weights = _const_weights(periods=10, cols=("A", "B"), w=0.0)
    res = run(prices, weights, fee_bps=5.0, slippage_bps=5.0)
    assert res["turnover"].abs().sum() < 1e-12
    assert res["total_cost_pct"] < 1e-12


# ---------------------------------------------------------------------------
# PR-06 时点约定语义锁定（期望值均从约定独立手算，禁止从代码输出反推）：
#   weights[t] = t 时点调仓后目标权重；returns[t] = t-1→t 资产收益；
#   组合在 t 的收益用 weights[t-1]；turnover/cost[t] 记在调仓当日 t；
#   新权重 weights[t] 自 t+1 起产生收益。
# ---------------------------------------------------------------------------

def test_case5_midseries_rebalance_cost_lands_on_rebalance_day():
    """Case 5：mid-series 一次调仓，成本落在调仓当日、数值=手算值。

    两资产、6 个交易日；前 3 日 50/50，自第 4 日（iloc=3）起 70/30。
    手算 turnover（|Δw| 逐资产求和）：
      - iloc[0] = |0.5| + |0.5|         = 1.0   （首日从现金建仓）
      - iloc[1] = |0.5-0.5|+|0.5-0.5|   = 0.0
      - iloc[2] = 0.0
      - iloc[3] = |0.7-0.5|+|0.3-0.5|   = 0.2 + 0.2 = 0.4   （调仓当日）
      - iloc[4] = 0.0
      - iloc[5] = 0.0
    fee+slippage = 10bps → rate = 10/1e4 = 0.001。
    sum(turnover) = 1.4 → total_cost_pct = round(1.4*0.001*100, 3) = 0.14。
    """
    idx = pd.date_range("2024-01-01", periods=6, freq="B")
    prices = pd.DataFrame(100.0, index=idx, columns=["A", "B"])
    weights = pd.DataFrame(
        [[0.5, 0.5], [0.5, 0.5], [0.5, 0.5], [0.7, 0.3], [0.7, 0.3], [0.7, 0.3]],
        index=idx, columns=["A", "B"],
    )
    fee_bps, slippage_bps = 5.0, 5.0
    rate = (fee_bps + slippage_bps) / 1e4  # 0.001
    res = run(prices, weights, fee_bps=fee_bps, slippage_bps=slippage_bps)
    turn = res["turnover"]

    # 成本落在调仓当日 iloc=3，且数值恰为手算的 0.4；其余非首日应为 0
    assert abs(turn.iloc[3] - 0.4) < 1e-9
    assert abs(turn.iloc[0] - 1.0) < 1e-12
    for i in (1, 2, 4, 5):
        assert abs(turn.iloc[i] - 0.0) < 1e-12

    # total_cost_pct 手算 = 0.14
    assert abs(res["total_cost_pct"] - 0.14) < 1e-9
    # 口径一致性：total_cost_pct == round(sum(turnover)*rate*100, 3)
    assert abs(res["total_cost_pct"] - round(turn.sum() * rate * 100, 3)) < 1e-12


def test_case6_return_uses_prior_period_weights_not_current():
    """Case 6：新权重在其生效期之前不影响收益（可证伪）。

    构造让"错记成当期权重"必然得到不同结果：
      资产 A 价格 [100,100,110] → returns = [0, 0, 0.10]；B 恒 100 → returns=0。
      weights：t0,t1 = (A=1,B=0)；t2（iloc=2）调仓为 (A=0,B=1)。
    约定下组合在 t2 的收益 = weights[t1]·returns[t2] = 1.0*0.10 = 0.10。
      若错误地用当期 weights[t2]=(0,1) → 0.0（与 0.10 明显不同，故可证伪）。
    设 fee=slippage=0 隔离成本，净收益即毛收益。
    """
    idx = pd.date_range("2024-01-01", periods=3, freq="B")
    prices = pd.DataFrame(
        {"A": [100.0, 100.0, 110.0], "B": [100.0, 100.0, 100.0]}, index=idx
    )
    weights = pd.DataFrame(
        [[1.0, 0.0], [1.0, 0.0], [0.0, 1.0]], index=idx, columns=["A", "B"]
    )
    res = run(prices, weights, fee_bps=0.0, slippage_bps=0.0)
    nr = res["net_returns"]

    # 手算：t2 收益由前一期权重 weights[t1]=(A=1) 决定 = 0.10
    assert abs(nr.iloc[2] - 0.10) < 1e-9
    # t0、t1 无前一持仓收益（returns=0 或无前值）
    assert abs(nr.iloc[0] - 0.0) < 1e-12
    assert abs(nr.iloc[1] - 0.0) < 1e-12
