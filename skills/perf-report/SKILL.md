---
name: perf-report
description: 生成投资绩效与风险分析报告。当用户有了收益/净值序列（来自回测或实盘）、想计算 Sharpe/最大回撤/年化等指标、或需要一份可交付的绩效证据报告时，务必使用本 Skill。它计算全套风险收益指标并按标准模板出报告，核心只用 numpy/pandas，可商用。
---

# 绩效归因报告 Skill

把一条收益序列变成可交付的绩效报告。核心指标自实现，只依赖 numpy/pandas，可商用
（指标口径可参考开源的 QuantStats / Pyfolio / Empyrical）。

## 何时用

- 拿到回测或实盘的日收益/净值，想量化表现
- 需要 Sharpe、Sortino、最大回撤、年化、胜率等
- 要产出可对外交付的绩效报告

## 依赖与许可

- 核心：`numpy`、`pandas`（宽松许可，可商用）。
- 可选：`quantstats`（做更花哨的 HTML 报告，注意其许可）。

## 工作流

1. 输入日收益序列（可来自 `backtest-runner` 的 `net_returns`）。
2. `scripts/perf_metrics.py`：计算全套指标。
3. 按 `references/report_template.md` 组织成报告，**必附假设与局限**。

## 护栏

- 报告必须标注：样本区间、无风险利率假设、成本是否已计入、数据口径。
- 历史业绩不代表未来；不输出投资建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
- 年化用真实交易日频率(默认 252)，勿混淆日/周/月频。
