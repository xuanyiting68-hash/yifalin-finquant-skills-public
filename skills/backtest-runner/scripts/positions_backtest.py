# -*- coding: utf-8 -*-
"""多品种盯市(mark-to-market)回测引擎。仅 numpy/pandas（宽松许可，可商用打包）。

覆盖：股票(乘数1)、期货(乘数+保证金收益率口径)、期权(乘数100+到期行权)、
加密永续(资金费)。以「持仓×价格变动×乘数」计货币盈亏，统一各品种。
不 import 任何 GPL/AGPL 回测库。
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
import numpy as np
import pandas as pd
from finquant_common.instruments import Instrument, CRYPTO_PERP, FUTURES, OPTION, option_intrinsic


def run_positions(prices: pd.Series, positions: pd.Series, inst: Instrument,
                  fee_bps: float = 5.0, slippage_bps: float = 5.0,
                  funding: pd.Series | None = None,
                  capital: float | None = None) -> dict:
    """单品种盯市回测（货币盈亏）。

    prices:    收盘价，index=date
    positions: 目标持仓（张/股/币），index=date，T 期持仓作用于 T→T+1 盯市
    inst:      Instrument（提供 multiplier / kind / margin_rate）
    funding:   永续资金费率序列（仅 crypto_perp；正值=多头付费）
    capital:   计收益率的资本基数；缺省时期货用保证金、其余用初始名义
    """
    prices = prices.sort_index()
    m = inst.multiplier
    pos = positions.reindex(prices.index).ffill().fillna(0.0)
    lag = pos.shift(1).fillna(0.0)

    price_pnl = lag * prices.diff().fillna(0.0) * m           # 盯市盈亏
    trades = pos.diff().fillna(pos)                            # 首日=建仓
    cost = trades.abs() * prices * m * (fee_bps + slippage_bps) / 1e4
    pnl = price_pnl - cost

    if inst.kind == CRYPTO_PERP and funding is not None:
        f = funding.reindex(prices.index).fillna(0.0)
        pnl = pnl - lag * prices * m * f                      # 多头付资金费

    # 注：期权按权利金(premium)盯市时，到期内在价值已含在末日权利金中，无需另加结算。
    # 若只有标的价、持有到期，改用 settle_option_at_expiry() 单独结算。

    # 收益率口径
    if capital is None:
        if inst.kind == FUTURES and inst.margin_rate:
            capital = abs(pos.iloc[0] if len(pos) else 0) * prices.iloc[0] * m * inst.margin_rate
        capital = capital or (abs(pos.replace(0, np.nan).dropna().iloc[0]) * prices.iloc[0] * m
                              if (pos != 0).any() else prices.iloc[0] * m)
    capital = capital or 1.0
    ret = pnl / capital

    return {"pnl": pnl, "cum_pnl": pnl.cumsum(), "returns": ret,
            "equity_curve": (1 + ret).cumprod(),
            "total_cost": round(float(cost.sum()), 4),
            "capital_base": round(float(capital), 2),
            "final_pnl": round(float(pnl.sum()), 4)}


def settle_option_at_expiry(underlying_at_expiry: float, inst: Instrument,
                            contracts: float, premium_paid: float) -> float:
    """仅有标的、持有期权到期时的结算盈亏（货币）。

    = 张数 × 乘数 × 内在价值 − 已付权利金总额。
    """
    intrinsic = option_intrinsic(underlying_at_expiry, inst.strike, inst.option_type)
    return contracts * inst.multiplier * intrinsic - premium_paid


def run_portfolio(prices: pd.DataFrame, positions: pd.DataFrame,
                  instruments: dict[str, Instrument],
                  fee_bps: float = 5.0, slippage_bps: float = 5.0,
                  capital: float = 1_000_000.0,
                  fundings: dict[str, pd.Series] | None = None) -> dict:
    """多品种组合盯市：逐标的算货币盈亏后汇总，按统一资本基数转收益率。"""
    fundings = fundings or {}
    total_pnl = pd.Series(0.0, index=prices.sort_index().index)
    per = {}
    for sym, inst in instruments.items():
        r = run_positions(prices[sym], positions[sym], inst, fee_bps, slippage_bps,
                          funding=fundings.get(sym), capital=capital)
        per[sym] = r["final_pnl"]
        total_pnl = total_pnl.add(r["pnl"], fill_value=0.0)
    ret = total_pnl / capital
    return {"pnl": total_pnl, "returns": ret, "equity_curve": (1 + ret).cumprod(),
            "per_instrument_pnl": per, "capital_base": capital,
            "final_equity": round(float((1 + ret).cumprod().iloc[-1]), 4)}


if __name__ == "__main__":
    idx = pd.date_range("2024-01-01", periods=20, freq="B")
    # 期货：乘数50，持1张，价从100涨到119 → 盈亏≈(119-100)*50=950（扣成本）
    fut = Instrument("ESmini", FUTURES, multiplier=50, margin_rate=0.1)
    px = pd.Series(range(100, 120), index=idx, dtype=float)
    pos = pd.Series(1.0, index=idx)
    r = run_positions(px, pos, fut)
    print("期货 final_pnl≈950:", r["final_pnl"], "| 保证金基数:", r["capital_base"])
    # 永续：资金费 0.01/日，多头应被扣费
    perp = Instrument("BTC-PERP", CRYPTO_PERP)
    fpx = pd.Series([100]*20, index=idx, dtype=float)
    fund = pd.Series(0.01, index=idx)
    rp = run_positions(fpx, pd.Series(1.0, index=idx), perp, funding=fund, capital=100)
    print("永续 价格不动+资金费 → 亏损:", round(rp["final_pnl"], 2))
    # 期权(按权利金盯市)：买 call 权利金 5→8，每份赚(8-5)*100=300，扣建仓成本
    opt = Instrument("C100", OPTION, strike=100, option_type="call", expiry=str(idx[-1].date()))
    opx = pd.Series([5]*19 + [8], index=idx, dtype=float)  # 期权权利金序列
    ro = run_positions(opx, pd.Series(1.0, index=idx), opt, capital=500)
    print("期权(权利金盯市) final_pnl≈300:", round(ro["final_pnl"], 2))
    # 期权(只有标的,持有到期)：标的到期110,K=100,付权利金500 → (110-100)*100-500=500
    print("期权(标的到期结算)≈500:",
          settle_option_at_expiry(110, opt, contracts=1, premium_paid=500))
