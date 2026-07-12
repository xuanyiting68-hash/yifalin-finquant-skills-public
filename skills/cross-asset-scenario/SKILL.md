---
name: cross-asset-scenario
description: 跨资产情景推演与事件研究。当用户想推演"如果某资产/因子发生冲击(如加息100bp、原油-20%、某指数暴跌),我的组合和其他资产会怎样"、想用历史相关性把一个冲击传导到全部资产、复用历史极端情景(2008/2020/2022)压测、或做事件研究(某类事件历史上对资产价格的影响)与历史类比时，务必使用本 Skill。纯算法(相关性传导+事件研究)，只用 numpy/scipy/pandas，数据用你已有的免费行情即可，可商用。
---

# 跨资产推演 Skill（情景传导 · 事件研究）

回答"如果 X 发生，其他资产会怎样"。给一个因子/资产冲击，用历史相关性结构把它传导到所有资产并重算组合；
或做事件研究看某类事件历史上的影响。**纯算法，数据用你已有的免费行情**(fin-data-connector)。

## 能力

| 功能 | 函数 | 说明 |
|---|---|---|
| 冲击传导 | `propagate_shock` | 给部分资产冲击，用条件期望(协方差)推其余资产的预期变动 |
| 组合情景 | `portfolio_scenario` | 情景下组合的预期收益/盈亏 |
| 历史情景 | `historical_scenario` | 取历史极端区间(2008/2020/2022)的真实变动作冲击模板 |
| 事件研究 | `event_study` | 事件前后的异常收益 AR/CAR(市场模型) |
| 历史类比 | `find_analogs` | 当前走势最像历史哪几段，之后发生了什么 |

## 工作流

1. 备好多资产历史收益(fin-data-connector 免费行情即可)。
2. 定义冲击 `{'原油': -0.2, '美债10Y': +0.01}` → `propagate_shock` 得各资产预期变动 → `portfolio_scenario` 得组合影响。
3. 或用 `historical_scenario` 套历史极端;用 `event_study`/`find_analogs` 做事件与类比。
4. 与 `market-regime`(状态)、`options-risk`(VaR)、`knowledge-graph`(受影响实体)联动。

## 护栏

- 相关性传导假设**线性、相关性稳定**——极端期相关性会突变(分散化失效)，结论是概率估计非预测。
- 事件研究样本小则不稳;历史类比不代表未来。
- 明确样本区间与协方差估计口径;不构成投资建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
