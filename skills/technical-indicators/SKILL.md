---
name: technical-indicators
description: 计算技术指标——均线(SMA/EMA)、RSI、MACD、布林带、ATR、随机指标KDJ、OBV、动量。当用户有 OHLCV 数据、想算任意技术指标、或要把指标当特征/因子喂给因子检验或策略时，务必使用本 Skill。自实现、无需 TA-Lib、宽松许可可商用；输出可直接作为 alpha-factor-lab 的因子输入。
---

# 技术指标 Skill

自实现常用技术指标，无 TA-Lib 编译依赖，纯 pandas/numpy，可商用打包。
输出的指标列可直接作为 `alpha-factor-lab` 的因子输入。

## 指标

| 类 | 指标 |
|---|---|
| 趋势 | SMA、EMA、MACD |
| 动量 | RSI、随机指标(K/D)、ROC、Momentum |
| 波动 | 布林带、ATR |
| 量 | OBV |

## 工作流

1. 传入 OHLCV(来自 `fin-data-connector`)。
2. 调对应函数得指标 Series/DataFrame。
3. 作为特征列拼入因子面板 → `alpha-factor-lab` 检验 IC。

## 护栏

- 指标是滞后的，别当预测；须经因子/回测验证有效性。
- 参数(周期)易过拟合，做样本外检验。
- 复权/停牌先处理，否则指标失真。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
