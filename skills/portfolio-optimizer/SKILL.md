---
name: portfolio-optimizer
description: 组合优化与资产配置——均值方差(Markowitz)、最大夏普、最小方差、风险平价、Black-Litterman、有效前沿。当用户有多资产的预期收益与协方差(或历史收益)、想求最优权重、做风险平价或加入观点做 BL、或画有效前沿时，务必使用本 Skill。输出的权重可直接喂给 backtest-runner 回测。
---

# 组合优化 Skill（Markowitz · 风险平价 · Black-Litterman）

从预期收益+协方差到最优权重。补齐"研究→组合构建"的闭环：因子/估值选出标的后，本 Skill 定配比，
权重再交 `backtest-runner`。开源侧参考 PyPortfolioOpt / Riskfolio。
只用 numpy/scipy，宽松许可可商用。

## 方法

| 方法 | 函数 | 适用 |
|---|---|---|
| 最小方差 | `min_variance` | 只降风险，不看收益 |
| 最大夏普(切点) | `max_sharpe` | 风险调整后收益最优 |
| 均值方差(目标收益) | `mean_variance` | 给定目标收益求最小风险 |
| 风险平价 | `risk_parity` | 各资产风险贡献相等，抗集中 |
| Black-Litterman | `black_litterman` | 市场均衡 + 主观观点融合 |
| 有效前沿 | `efficient_frontier` | 风险-收益权衡曲线 |

## 工作流

1. 由历史收益估 `expected_returns` 与 `cov_matrix`（本 Skill 提供估计辅助）。
2. 选方法求权重(默认 long-only、权重和=1，可放开做空)。
3. 权重 → `backtest-runner` 回测，`perf-report` 出绩效。

## 护栏

- 均值方差对预期收益极敏感——**优先风险平价或 BL**，别把历史均值直接当预期收益。
- 协方差需足够样本，考虑收缩估计(Ledoit-Wolf)避免病态。
- 输出是模型权重，非投资建议；换手与成本交回测检验。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
