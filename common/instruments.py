# -*- coding: utf-8 -*-
"""兼容垫片：请改用 finquant_common.instruments。"""
from finquant_common.instruments import *  # noqa: F401,F403
from finquant_common.instruments import (  # noqa: F401  # 显式列出关键符号，防 * 遗漏
    Instrument, DEFAULT_MULTIPLIER, ALL_KINDS,
    STOCK, FUTURES, OPTION, CRYPTO_SPOT, CRYPTO_PERP, BOND, FX, FUND,
)
