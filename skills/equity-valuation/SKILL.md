---
name: equity-valuation
description: 股票基本面估值——DCF(现金流折现)、可比公司(Comps)、股利折现(DDM)。当用户想给一只股票估算内在价值/合理股价、做 WACC 与终值、用 P/E 或 EV/EBITDA 做相对估值、或想把"安全边际"抽象成选股因子批量算全池时，务必使用本 Skill。既支持投行/研究所式的单票精细建模，也支持量化式的批量内在价值与安全边际因子。
---

# 股票估值 Skill（DCF · Comps · DDM · 因子化）

从财务数据到"这股票值多少钱"。两种用法：**单票精细建模**(出研报) 与 **批量因子**(安全边际当选股信号)。
财务数据可由 `fin-data-connector` 提供；产出的安全边际因子可喂给 `alpha-factor-lab` 做 IC 检验。
只用 numpy/pandas，宽松许可可商用。

## 三种方法

| 方法 | 脚本 | 适用 |
|---|---|---|
| DCF (FCFF) | `dcf.py` | 有稳定现金流的成熟公司；核心方法 |
| 可比公司 Comps | `comps.py` | 有可比同业；P/E、EV/EBITDA、P/B 相对估值 |
| 股利折现 DDM | `ddm.py` | 高股息/银行/公用事业；Gordon 与多阶段 |
| 批量因子 | `valuation_factor.py` | 全池算内在价值+安全边际，交因子层 |

## 工作流（单票）

1. 取财务数据(营收/利润/自由现金流/负债/股数)。
2. 预测 FCFF → `dcf.wacc()` 定折现率 → `dcf.dcf_value()` 得企业价值、股权价值、每股内在价值。
3. 用 `comps` / `ddm` 交叉验证，形成估值区间。
4. 按 `references/dcf_assumptions.md` 披露假设。

## 工作流（因子）

1. 备好横截面财务表(每行一只股票)。
2. `valuation_factor.intrinsic_value_batch()` 批量算每股内在价值。
3. `margin_of_safety(price, intrinsic)` 得安全边际因子 → 交 `alpha-factor-lab` 检验 IC。

## 护栏

- 估值极度依赖假设(增长率、WACC、终值)——**必须做敏感性分析并披露关键假设**。
- 终值常占 DCF 六成以上，单列出来别藏。
- 输出是"模型估算区间"，不是目标价、不是买卖建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
