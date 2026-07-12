# FinQuant Skills

> **Status:** `v0.1.0-alpha`（early / not production）
> **Release:** v0.1.0-alpha (prerelease) — see [CHANGELOG](CHANGELOG.md). Research/education only; not investment advice.
> **Research/education only. Not investment advice. · 仅供研究与教育，不构成投资建议。**

面向 AI Agent 的开源金融量化 Skills 工具集（alpha）。每个 Skill 是可被 Agent 动态加载的能力包，
结构遵循 [anthropics/skills](https://github.com/anthropics/skills)：`SKILL.md` + `scripts/` + `references/`。
覆盖「取数 → 因子 → 回测 → 组合 → 风险 → 估值 → 情报」的研究工作流；核心算法用 numpy/pandas/scipy
自实现，宽松许可，可商用与闭源集成。

## 共享品种内核 `finquant_common/`

14 个 Skill 共用一套品种模型与市场日历，品种逻辑只写一遍：
- `finquant_common/instruments.py` — `Instrument`：股票/期货/期权/加密/债券/外汇/基金；乘数、行权、到期、保证金、期权内在价值、价内程度。
- `finquant_common/calendars.py` — 年化日历：美 252 / A股 244 / 港 248 / 欧 255 / 日 245 / 加密 365。

> `common/` 现仅为向后兼容 deprecation shim，将在后续版本移除；新代码请 `import finquant_common`。

## Skill 全景（14 个 + common 内核）

按工作流分层，各 Skill 的能力：

**研究链（数据 → 因子 → 回测 → 绩效）**
- `fin-data-connector` — 多市场行情取数适配器（yfinance / akshare / ccxt 等接口；商用数据源需自备授权）。
- `technical-indicators` — SMA/EMA/RSI/MACD/布林/ATR/KDJ/OBV/动量，自实现，无 TA-Lib 依赖。
- `alpha-factor-lab` — 因子构建与 IC / 分层评估。
- `backtest-runner` — 向量化回测 + 多品种盯市回测（股票/期货/期权/加密永续），内置 GPL-free 引擎。
- `perf-report` — 绩效指标与证据报告（收益 / 回撤 / 夏普等）。

**估值链（基本面）**
- `equity-valuation` — DCF(FCFF/WACC/终值) · 可比公司(P/E, EV/EBITDA, P/B) · DDM · 安全边际因子。
- `bond-valuation` — 价格 ↔ YTM · Macaulay / 修正久期 · 凸性 · 信用利差。

**组合与风险**
- `portfolio-optimizer` — 均值方差 / 最大夏普 / 最小方差 / 风险平价 / Black-Litterman / 有效前沿 + LW 收缩。
- `options-risk` — BS 定价 + 希腊字母、隐含波动率、VaR / ES、压力测试。

**状态识别**
- `market-regime` — 趋势/震荡(ADX+均线)、情绪(波动率 régime + 恐贪分)、宏观(衰退概率 + 投资时钟)、资金流(强度 + 背离)。

**推演与图谱**
- `cross-asset-scenario` — 冲击相关性传导、组合情景、历史极端复盘、事件研究、历史类比。
- `knowledge-graph` — 公司 ↔ 代码 ↔ 上下游 ↔ 行业 ↔ 宏观 ↔ 新闻的关系图谱与冲击传导。

**情报层（数据 / LLM 型）**
- `company-research` — 取公开文件 → 结构化抽取 → 财务比率 → 带句子级引用的研究备忘。
- `news-intel` — 抓取 → 去重聚类 → 事件打标 + 实体链接 → 情绪 → 每日简报。

> **数据来源分三档**：公开可用（如 SEC EDGAR / FRED，须遵守各源条款）、用户自带、用户自行授权；
> 默认不内置任何商用数据源。代码与数据许可分开审，详见 `DEPENDENCY_LICENSES.md`。

## 品种 × 市场覆盖

| 品种 | 引擎机制 | 数据适配器 | 市场 |
|---|---|---|---|
| 股票/ETF/基金 | ✅ 权重 & 盯市 | 🟢 yfinance/akshare 适配 | 美/中、港/欧/日/印(接口就绪) |
| 期货 | ✅ 乘数/保证金/连续合约移仓 | 🟡 接口就绪 | 美/中 |
| 期权 | ✅ 乘数/到期行权/价内分桶 | 🟡 接口就绪 | 美/中 |
| 加密永续 | ✅ 资金费/7×24 日历 | 🟡 ccxt 接口就绪 | 全球 100+ 所 |
| 加密现货 | ✅ 365 年化 | 🟡 ccxt 接口就绪 | 全球 |
| 债券/FX | ⚠️ 走通用盯市 | 🟡 接口就绪 | roadmap 深化 |

**读法**：✅ = 引擎机制已实现为可运行代码（含 `__main__` 冒烟自测）；🟢 = 已提供数据源适配器；🟡 = 标准接口就绪，接你自行授权的数据源即可。
债券/衍生品的专业定价（希腊字母、久期、曲线）由后续 `fixed-income-quant`（接 QuantLib/ORE）深化。

## 端到端工作流

`fin-data-connector`(取数) → `alpha-factor-lab`(因子 IC) → `backtest-runner`(盯市回测) → `perf-report`(绩效证据)。
情报侧亦可串联：`news-intel` 抽实体 → `knowledge-graph` 找受影响公司与产业链传导 → `cross-asset-scenario` 估跨资产影响。

## 测试与验证

- 每个脚本含 `__main__` 冒烟自测，可直接 `python <script>.py` 运行观察输出。
- 回归测试建设中：`backtest-runner` 已有首个回归测试（`tests/test_vectorized_backtest.py`）；CI 与更广的测试覆盖为后续工作。
- 本仓不对任何策略的盈利性作背书；回测通过仅表示引擎按约定口径运行，不代表策略有效或可盈利。

## 许可与商用策略

- 自有代码 **Apache-2.0**；核心只依赖 numpy / pandas / scipy，可商用、可闭源集成。
- GPL/AGPL 引擎（backtrader / backtesting.py 等）**不打包**，仅作可选运行时适配器。见 `DEPENDENCY_LICENSES.md`。

## 安全

第三方 Skill 默认不可信，走 `CONTRIBUTING.md` 三道审核门（静态扫描 → 沙箱 → 人工复核）。

## 快速开始

```bash
pip install numpy pandas scipy      # 核心，全宽松许可
python skills/backtest-runner/scripts/positions_backtest.py   # 多品种盯市自测
```

## 可复现示例（Reproducible example）

`examples/public-data-yield-trend/` — 基于真实公开数据（美国财政部 10 年期国债收益率，
public domain）的最小可复现示例：读取本地 CSV，对利率**水平**算中性滚动描述统计，输出带完整
数据溯源与免责声明的报告。**离线运行、非策略、无回测、无收益/盈亏。** 数据条款见
[`docs/data-licensing.md`](docs/data-licensing.md)。

## Roadmap（尚未覆盖）

执行 / 实盘网关、AI 量化（ML/RL/NLP/Agent）、Skill 发布审核工具 / MCP server（planned，当前仓库**无** MCP server）、
专家访谈数据网络、驱动型三表联动建模。

## 免责声明

本项目仅供研究与教育用途，**不构成投资建议**（Research/education only. Not investment advice.）。
回测与因子结果均基于历史数据与假设，不代表未来收益；使用前请自行评估风险并遵守所在市场的法规与数据授权条款。
