# 可选回测引擎接入（许可隔离）

本仓**不分发** GPL/AGPL 引擎代码。若你需要它们，自行安装并通过标准接口接入。

## 接口约定

任何外部引擎适配器都应产出与内置引擎一致的输出：`net_returns`(pd.Series) 与 `equity_curve`(pd.Series)，
供下游 `perf-report` 消费。

## backtrader（GPL-3.0）

```bash
pip install backtrader   # 用户自行安装；其 GPL 代码不进入本仓发布物
```
适合复杂事件驱动、多周期、自定义撮合。写一个薄适配器把其 analyzer 结果转成标准输出。

## backtesting.py（AGPL-3.0）

AGPL 传染性最强（含网络服务）。仅在纯本地研究、且你的使用不构成分发时考虑。**不要**内联进商用发布物。

## vectorbt（Apache-2.0，可商用）

```bash
pip install vectorbt
```
大规模参数扫描首选，许可宽松，可作为内置引擎之外的可选增强。
