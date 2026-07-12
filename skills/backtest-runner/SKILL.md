---
name: backtest-runner
description: 对交易策略做多品种回测。当用户有信号/持仓/权重、想验证股票/期货/期权/加密永续等品种的历史表现、需要计入成本滑点(以及期货移仓、保证金、永续资金费、期权到期行权)时，务必使用本 Skill。它内置宽松许可(可商用)的盯市引擎覆盖多品种；复杂事件驱动可接入 backtrader/LEAN 等可选引擎(GPL 引擎不打包)。
---

# 回测引擎 Skill（多品种盯市 · 可商用）

两套引擎：`scripts/vectorized_backtest.py` 按**权重**算（适合股票组合）；
`scripts/positions_backtest.py` 按**持仓盯市**算货币盈亏（统一覆盖期货/期权/加密永续）。
默认引擎自带、宽松许可、不被 GPL/AGPL 传染。

## 品种覆盖

| 品种 | 处理要点 | 入口 |
|---|---|---|
| 股票/ETF/基金 | 乘数1，权重或持仓 | run / run_positions |
| 期货 | 合约乘数、保证金收益率口径、连续合约移仓 | run_positions + connector.build_continuous |
| 期权 | 乘数(默认100)、到期按内在价值结算 | run_positions(inst.expiry) |
| 加密永续 | 资金费(多头付费)、7×24 日历 | run_positions(funding=...) |
| 加密现货 | 乘数1、365 年化 | run_positions |

## 引擎选择（许可决策）

| 引擎 | 许可 | 打包 |
|---|---|---|
| 内置盯市/向量化 | Apache-2.0 | ✅ 随包 |
| vectorbt | Apache-2.0 | 🟢 可选 |
| backtrader | **GPL-3.0** | 🔴 用户自装，不打包 |
| backtesting.py | **AGPL-3.0** | 🔴 用户自装，不打包 |

## 工作流

1. 定义 `Instrument`（乘数/到期/行权/保证金率）。
2. 组合权重 → `vectorized_backtest.run`；单/多品种持仓 → `positions_backtest.run_positions/run_portfolio`。
3. 期货先用 connector 的 `build_continuous` 生成连续价；永续传 `funding`。
4. 输出收益/盈亏序列交 `perf-report`。

## 护栏

- 默认**不接实盘下单**，仅历史模拟。
- 必须计入并披露成本、滑点、（衍生品）保证金与资金费假设。
- 期货连续合约、期权到期、前视/幸存者偏差都要说明。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
