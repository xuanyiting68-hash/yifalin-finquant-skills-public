---
name: options-risk
description: 期权定价与组合风险——Black-Scholes 定价、希腊字母(Delta/Gamma/Vega/Theta/Rho)、隐含波动率、VaR、期望损失(CVaR)、压力测试。当用户想给期权定价或求希腊字母、由市价反算隐含波动率、算组合的在险价值(VaR/ES)或做情景压力测试时，务必使用本 Skill。解析法(BS)实现，仅 numpy/scipy，宽松许可可商用；美式/障碍/随机波动等复杂结构由 QuantLib 适配器(P1)深化。
---

# 期权与风险 Skill（BS · 希腊字母 · VaR）

补齐衍生品定价与组合风险。BS 定价+希腊字母、隐含波动率、VaR/ES、压力测试，
纯 numpy/scipy 可商用。
美式/障碍/随机波动、蒙特卡洛等交给 QuantLib 适配器，本 Skill 不冒充。

## 能力

| 类 | 函数 |
|---|---|
| 定价 | `bs_price`(欧式 call/put，含股息 q) |
| 希腊字母 | `bs_greeks`(delta/gamma/vega/theta/rho) |
| 隐含波动率 | `implied_vol`(求根) |
| 组合风险 | `historical_var` / `parametric_var` / `expected_shortfall` |
| 压力测试 | `stress_test`(情景冲击) |

## 工作流

1. 期权：给 S/K/T/r/σ → `bs_price`+`bs_greeks`；有市价 → `implied_vol` 反算。
2. 组合风险：给收益序列 → VaR/ES；给情景 → 压力测试。
3. 与 `positions_backtest` 联动：期权持仓的希腊字母敞口监控。

## 护栏

- BS 假设(欧式、常波动、无摩擦)有局限；美式/含权/跳跃需更复杂模型。
- VaR 非最坏情况，尾部风险配合 ES 与压力测试看。
- 风险数字标注方法(历史/参数)、置信度、样本；不构成投资建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
