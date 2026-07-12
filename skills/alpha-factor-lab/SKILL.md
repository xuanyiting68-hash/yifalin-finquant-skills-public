---
name: alpha-factor-lab
description: 构建与检验量化因子(alpha)，支持股票/期货/期权/加密等多品种。当用户有了价格/财务数据、想计算因子值、检验因子有效性(IC、分组收益、换手)、或需要产出"因子证据报告"时，务必使用本 Skill。它计算 IC/RankIC、分层收益、多空组合并生成含样本/成本/过拟合披露的报告。
---

# 因子构建与检验 Skill（多品种）

因子检验(IC/分层)本质与品种无关——只要给出横截面因子值与 T+1 收益。
品种差异体现在**输入口径**：期货用连续合约收益、期权按价内分桶，本 Skill 提供辅助。

## 何时用

- 已有标准化数据（可由 `fin-data-connector` 提供，含期货连续/期权链）
- 想计算因子并判断预测能力，产出可交付证据报告

## 依赖与许可

- 核心：`pandas`、`numpy`、`scipy`（宽松许可，可商用）。
- 可选：`alphalens-reloaded`（Apache-2.0）做丰富可视化。

## 工作流

1. 对齐因子(T)与未来收益(T+1)，防前视。
2. `scripts/factor_ic.py`：IC/RankIC 时序、IR、t 值、分层收益。
3. 品种口径：期货用 `instrument_helpers.continuous_returns`；期权用 `moneyness_bucket` 分层。
4. 按 `references/evidence_report_template.md` 出报告。

## 护栏

- 必须披露样本区间、标的池、成本滑点、换手、过拟合与 OOS。
- 期货因子须用连续复权价，否则移仓跳空造假信号。
- IC 高≠可交易；不输出买卖建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
