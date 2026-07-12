# -*- coding: utf-8 -*-
"""品种模型：统一描述股票/期货/期权/加密/债券/外汇的关键属性。仅标准库。"""
from __future__ import annotations
from dataclasses import dataclass

STOCK, FUTURES, OPTION = "stock", "futures", "option"
CRYPTO_SPOT, CRYPTO_PERP = "crypto_spot", "crypto_perp"
BOND, FX, FUND = "bond", "fx", "fund"
ALL_KINDS = (STOCK, FUTURES, OPTION, CRYPTO_SPOT, CRYPTO_PERP, BOND, FX, FUND)

# 默认合约乘数：期权常见 100，期货因合约而异（须显式传入），其余 1
DEFAULT_MULTIPLIER = {STOCK: 1.0, FUTURES: 1.0, OPTION: 100.0,
                      CRYPTO_SPOT: 1.0, CRYPTO_PERP: 1.0, BOND: 1.0, FX: 1.0, FUND: 1.0}


@dataclass
class Instrument:
    """一个可交易品种。多数字段仅特定品种需要。"""
    symbol: str
    kind: str = STOCK
    multiplier: float | None = None      # 合约乘数（期货/期权必填）
    currency: str = "USD"
    strike: float | None = None          # 期权行权价
    option_type: str | None = None       # "call" / "put"
    expiry: str | None = None            # ISO 到期日
    margin_rate: float | None = None     # 期货保证金率（用于收益率口径）

    def __post_init__(self):
        if self.kind not in ALL_KINDS:
            raise ValueError(f"未知品种 {self.kind}，支持 {ALL_KINDS}")
        if self.multiplier is None:
            self.multiplier = DEFAULT_MULTIPLIER[self.kind]
        if self.kind == OPTION and (self.strike is None or self.option_type not in ("call", "put")):
            raise ValueError("期权必须提供 strike 与 option_type(call/put)")


def option_intrinsic(spot: float, strike: float, option_type: str) -> float:
    """期权内在价值（到期行权收益，未乘乘数）。"""
    if option_type == "call":
        return max(spot - strike, 0.0)
    if option_type == "put":
        return max(strike - spot, 0.0)
    raise ValueError("option_type 必须为 call 或 put")


def moneyness(spot: float, strike: float, option_type: str) -> float:
    """价内程度：>1 价内，=1 平值，<1 价外。用于期权因子分桶。"""
    m = spot / strike
    return m if option_type == "call" else 1.0 / m
