# -*- coding: utf-8 -*-
"""多品种取数：按 kind×region 路由，输出标准化 OHLCV + Instrument。核心仅 pandas。"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
import pandas as pd
from finquant_common.instruments import Instrument, STOCK, FUTURES, CRYPTO_SPOT, CRYPTO_PERP, FUND

STD_COLS = ["date", "symbol", "open", "high", "low", "close", "volume"]


def _standardize(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    df = df.rename(columns=str.lower).copy()
    if "symbol" not in df.columns:
        df["symbol"] = symbol
    for c in STD_COLS:
        if c not in df.columns:
            df[c] = pd.NA
    keep = STD_COLS + (["funding_rate"] if "funding_rate" in df.columns else [])
    df = df[keep].dropna(subset=["date", "close"])
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values("date").drop_duplicates(["date", "symbol"]).reset_index(drop=True)


def fetch(inst: Instrument, start: str, end: str, region: str = "us",
          prefer: str | None = None) -> pd.DataFrame:
    """按品种与区域取数。inst 携带品种元信息，region 决定数据源。

    示例:
        from finquant_common.instruments import Instrument
        df = fetch(Instrument("AAPL", "stock"), "2023-01-01", "2024-01-01", region="us")
    """
    from providers import route, available  # noqa
    prov = route(inst.kind, region, prefer)
    if not available(prov):
        raise ImportError(f"数据源 '{prov}' 未安装，请 `pip install {prov}`，并核对其数据授权。")

    if inst.kind in (STOCK, FUND) and prov == "yfinance":
        import yfinance as yf
        raw = yf.download(inst.symbol, start=start, end=end, progress=False).reset_index()
        return _standardize(raw, inst.symbol)
    if inst.kind in (STOCK, FUND) and prov == "akshare":
        import akshare as ak
        raw = ak.stock_zh_a_hist(symbol=inst.symbol, start_date=start.replace("-", ""),
                                 end_date=end.replace("-", ""), adjust="qfq")
        raw = raw.rename(columns={"日期": "date", "开盘": "open", "最高": "high",
                                  "最低": "low", "收盘": "close", "成交量": "volume"})
        return _standardize(raw, inst.symbol)
    if inst.kind in (CRYPTO_SPOT, CRYPTO_PERP) and prov == "ccxt":
        import ccxt  # noqa
        raise NotImplementedError(
            "接入 ccxt：用 exchange.fetch_ohlcv 取 K 线；永续再取 fetch_funding_rate_history 填 funding_rate 列。")
    # 期货/期权/债券/FX：标准接口待接入你自行授权的数据源
    raise NotImplementedError(
        f"{inst.kind}@{region} 适配器待接入（见 references/providers.md 的接口约定）。")


def build_continuous(contracts: list[tuple[str, pd.Series]],
                     roll_dates: list) -> tuple[pd.Series, list]:
    """期货连续合约（回溯复权 Panama）：按到期顺序拼接，消除移仓跳空。

    contracts: [(合约代码, 收盘价Series按日期索引), ...]，近到远排序。
    roll_dates: 每次从前合约切到后合约的日期（长度 = len(contracts)-1）。
    返回: (连续价格Series, 移仓日期列表)
    """
    contracts = [(c, s.sort_index()) for c, s in contracts]
    segments, adj = [], 0.0
    for i, (code, s) in enumerate(contracts):
        if i < len(contracts) - 1:
            rd = pd.Timestamp(roll_dates[i])
            seg = s[s.index <= rd]
        else:
            seg = s[s.index > pd.Timestamp(roll_dates[i - 1])] if i > 0 else s
        segments.append(seg + adj)
        # 计算相邻合约在移仓日的价差，作为下一段的复权量
        if i < len(contracts) - 1:
            rd = pd.Timestamp(roll_dates[i])
            nxt = contracts[i + 1][1]
            if rd in s.index and rd in nxt.index:
                adj += (s.loc[rd] - nxt.loc[rd])
    cont = pd.concat(segments).sort_index()
    cont = cont[~cont.index.duplicated(keep="last")]
    return cont.rename("continuous"), [pd.Timestamp(d) for d in roll_dates]


if __name__ == "__main__":
    # 连续合约冒烟测试：两张合约有 5 点跳空，复权后应连续
    idx = pd.date_range("2024-01-01", periods=10, freq="B")
    front = pd.Series(range(100, 110), index=idx, dtype=float)
    back = pd.Series(range(95, 105), index=idx, dtype=float)  # 移仓日低 5 点
    cont, rolls = build_continuous([("F1", front), ("F2", back)], [idx[5]])
    print("连续合约(无跳空):", cont.round(1).tolist())
