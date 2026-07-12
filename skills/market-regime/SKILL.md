---
name: market-regime
description: 市场状态识别——趋势/震荡、市场情绪(波动率régime+恐贪打分)、宏观régime(衰退概率/经济周期)、资金流向。当用户想判断当前是趋势还是震荡市、牛熊、risk-on/off、恐慌还是贪婪、经济处于扩张还是衰退、或资金在流入还是流出时，务必使用本 Skill。每类都同时输出「0-100 连续打分」和「状态标签」。趋势与情绪纯价格驱动可直接跑；宏观与资金流是分析框架，需接入宏观数据或用户自行授权的数据源。
---

# 市场状态识别 Skill（regime detection）

把数值变成状态。上层的 `technical-indicators` 给 RSI=35，本 Skill 回答"现在是趋势还是震荡、
risk-on 还是 risk-off、扩张还是衰退"。**每类都同时给 0-100 分 + 状态标签**。
纯统计方法(斜率/ADX/波动率régime/投资时钟/流向背离)，numpy/scipy 可商用。

## 四个模块

| 模块 | 脚本 | 数据 | 输出 |
|---|---|---|---|
| 趋势/震荡 | `trend.py` | 纯价格(OHLC) | 趋势强度分 + 强趋势/弱趋势/震荡 + 上/下 |
| 市场情绪 | `sentiment.py` | 价格/波动 | 恐贪分(0=极恐,100=极贪) + 波动率régime + risk-on/off |
| 宏观régime | `macro.py` | **需接宏观数据** | 衰退概率 + 周期象限(扩张/滞胀/衰退/复苏) |
| 资金流 | `flows.py` | **需接授权流向数据** | 流向强度分 + 流入/流出/背离 |

## 工作流

1. 趋势/情绪：传 `fin-data-connector` 的价格即可跑。
2. 宏观：喂 10Y-2Y 利差、失业率、PMI 等（FRED 等公开源，或用户自备/自行授权的数据）→ 衰退概率 + 周期定位。
3. 资金流：喂北向/主力/大单净额（如 Tushare/东财等，需用户自行授权）→ 流向 + 价量背离。
4. régime 标签可作为策略择时开关、或作因子/权重的调节输入。

## 护栏

- régime 是**滞后的概率判断**，非预测；标签会滞后拐点，别当买卖信号。
- 宏观/资金流依赖外部数据质量与授权，来源与口径必须标注。
- 阈值可调且易过拟合，做样本外检验；不构成投资建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
