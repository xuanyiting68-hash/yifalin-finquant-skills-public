---
name: bond-valuation
description: 债券估值与风险——价格↔到期收益率(YTM)互算、久期、凸性、信用利差。当用户想给债券定价、由市价反算 YTM、算 Macaulay/修正久期与凸性、或算某债券相对基准的信用利差时，务必使用本 Skill。解析法实现，仅 numpy/scipy，宽松许可可商用；曲线自举、OAS、含权债等重活由 QuantLib 适配器(P1)深化。
---

# 债券估值 Skill（YTM · 久期 · 信用利差）

固收核心的解析工具：价格与收益率互算、利率敏感度、信用利差。
只用 numpy/scipy(BSD/宽松,可商用)。复杂曲线/含权/OAS 交给后续 QuantLib 适配器,本 Skill 不硬塞。

## 能力

| 功能 | 脚本函数 | 说明 |
|---|---|---|
| 定价 | `price_from_yield` | 给 YTM 算全价(息票+本金现值) |
| 反算 YTM | `ytm_from_price` | 由市价数值求解到期收益率(scipy 求根) |
| Macaulay/修正久期 | `macaulay_duration` / `modified_duration` | 利率敏感度 |
| 凸性 | `convexity` | 久期的二阶修正 |
| 信用利差 | `credit_spread` | 债券 YTM − 同期限基准 YTM(bps) |

## 工作流

1. 已知票面、票息率、期数、付息频率。
2. 有市价 → `ytm_from_price` 反算 YTM；有 YTM → `price_from_yield` 定价。
3. `modified_duration` + `convexity` 估利率变动下的价格变化。
4. `credit_spread(债券YTM, 基准YTM)` 得信用利差。

## 护栏

- 明确日算/付息频率/收益率口径(年化方式),混口径会算错。
- 解析法假设平坦收益率;期限结构、含权、违约概率需 QuantLib 曲线模型,勿用本 Skill 冒充。
- 信用利差只是相对基准的差,非违约概率;不构成投资建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
