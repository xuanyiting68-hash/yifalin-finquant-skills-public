---
name: fin-data-connector
description: 统一接入全球多市场、多品种金融数据。当用户需要拉取股票/ETF/基金/期货/期权/债券/外汇/加密的历史或实时数据、需要跨美国/中国/港股/欧洲/日本/加密等市场取数、或为因子研究与回测准备数据时，务必使用本 Skill。它按「品种类型 × 市场区域」路由到对应数据源，输出带品种元信息的标准化数据；数据源为可选安装的适配器，用户接入自己有授权的源。
---

# 金融数据接入 Skill（多品种 · 全球）

按 **品种(kind) × 区域(region)** 路由取数，输出标准化数据 + `Instrument` 品种元信息，
喂给下游因子/回测/报告。开源侧以 OpenBB / AKShare / ccxt 等适配器为基座，用户接入自己有授权的源。

## 覆盖矩阵

| 品种 kind | 支持区域 region | 首选数据源(可选安装) |
|---|---|---|
| stock / fund | us, cn, hk, eu, jp, in | yfinance, akshare, OpenBB |
| futures | us, cn | ctpbee/tqsdk(CN), OpenBB(US) |
| option | us, cn | 券商 API / OpenBB |
| crypto_spot / crypto_perp | crypto(全球100+所) | ccxt |
| bond | us, cn, eu | OpenBB / rateslib 数据 |
| fx | 全球 | OpenBB / 券商 |

> **机制已就绪，数据源需接入**：路由、标准化、品种元信息、期货连续合约、永续资金费字段均为真代码；
> 各源适配器是标准接口，由你接入自行合法授权的数据（见 `references/providers.md`）。

## 依赖与许可

- 核心：`pandas`（BSD）。宽松许可，可商用。
- 可选源：`yfinance`(Apache) / `akshare`(宽松) / `ccxt`(MIT) / `tushare`(需 token) 等，用户自装。

## 工作流

1. 定义 `Instrument(symbol, kind, multiplier=..., expiry=..., strike=...)`。
2. `scripts/fetch_prices.py::fetch(inst, start, end, region)` 取数并标准化。
3. 期货连续合约用 `build_continuous()` 做回溯复权；永续合约随价格带 `funding_rate` 列。
4. 输出标准表 + Instrument，交给下游。

## 输出格式

标准表：`date, symbol, open, high, low, close, volume`（+ 永续多一列 `funding_rate`）；
另附 `Instrument` 对象携带乘数/行权价/到期/保证金率等，价格表不塞元信息。

## 护栏

- **非授权数据不得商用/再分发**；各源服务条款先核。
- 期货防连续合约拼接失真；期权对齐标的与合约；防幸存者偏差。
- token 走环境变量，不落盘明文。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
