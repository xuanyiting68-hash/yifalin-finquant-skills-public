# 依赖许可策略

**目标**：本仓作为可商用的开源产品发布，自有代码为 Apache-2.0，绝不因某个依赖被 copyleft 传染。

## 分级

| 级别 | 许可 | 处理方式 |
|---|---|---|
| 🟢 核心依赖 | MIT / BSD / Apache-2.0 | 可直接 `import`、随包分发。numpy、pandas、scipy、QuantLib(BSD)、ccxt(MIT)、PyPortfolioOpt(MIT) 等 |
| 🟡 弱 copyleft | LGPL | 仅以动态链接方式使用，不静态内联。NautilusTrader、Kungfu 等 |
| 🔴 强 copyleft | GPL-3.0 / AGPL-3.0 | **不打包**。做成可选适配器，运行时由用户自行 `pip install`；本仓只提供接口约定，不分发其代码 |

## 🔴 需隔离的常见基座

- **backtesting.py** — AGPL-3.0（最强，网络服务也传染）
- **backtrader / Freqtrade / Hikyuu / quantmod / TTR** — GPL
- 使用方式：`backtest-runner` 内置一个 MIT 干净的向量化引擎作默认；若用户想用 backtrader，
  由 `references/engines.md` 指导其自行安装并通过约定接口接入——其 GPL 代码不进入本仓发布物。

## 数据授权（与代码许可分开审）

Tushare Pro、聚宽、天勤、富途 OpenAPI 等：SDK 可能开源，但**数据本身需账户授权**，
商用前须核对各家服务条款。非授权数据不得商用或再分发。

---

## GPL / AGPL / SSPL 硬边界（闭源工作台约束）

以下为对闭源工作台（`ysf-finagent`）的**强制约束**，比上文分级更严格，优先级最高：

1. **禁止作为强依赖**：GPL / AGPL / SSPL 类库不得出现在闭源工作台的 `dependencies` 中，不得在闭源代码路径里 `import`。
2. **仅限 optional adapter**：若研究需要（如 backtrader / backtesting.py / Freqtrade / Hikyuu），只能以
   **独立进程、独立服务、用户自行安装**的可选适配器形式接入；工作台只提供接口约定，运行时由用户自己 `pip install`。
3. **禁止复制源码**：不得将任何 GPL / AGPL / SSPL 代码复制、内联、vendored 进闭源仓。
4. **AGPL 与 SaaS 的特别禁令**：AGPL 的网络条款会传染对外提供服务的后端。
   **backtesting.py（AGPL-3.0）等 AGPL 回测库不得作为 SaaS 后端的默认引擎或任何服务端组件。**
   SaaS 默认引擎只能是本仓自实现的宽松许可（Apache-2.0）向量化/盯市引擎。
5. **CI 约束（后续 PR 落地）**：闭源工作台的依赖检查应将 GPL/AGPL/SSPL 列入黑名单，检出即失败。

## 数据源边界（第一阶段商用约束）

代码许可与数据授权分开审；本节约束**数据**，与上文代码分级独立。

1. **默认不内置任何商用数据源**：`yfinance`、`AkShare`、`Tushare`（含 Pro）、`Wind`、`Choice`、
   `Bloomberg`、`Reuters/Refinitiv`、`Mysteel`、`卓创资讯`、`涌益咨询` 等，**一律不得作为默认商用内置数据源**。
   其 SDK 是否开源不改变数据本身的授权属性。
2. **第一阶段数据来源仅限三类**：
   - 用户自带数据（user-supplied CSV/Excel）；
   - 公开可用数据（如 SEC EDGAR、交易所公开公告、FRED 等，须遵守各源 robots 与条款）；
   - 用户自行授权数据（用户已持有合法授权并自行提供）。
3. **适配器必须 optional**：任何数据源适配器都是可选组件，不进入默认安装，不作为默认取数路径。
4. **报告溯源字段（强制）**：任何对外/收费报告的元数据必须记录：
   - `data_source`（数据来源标识）；
   - `license_note`（授权说明）；
   - `user_provided`（是否用户自带，布尔）。
   缺失溯源字段的数据不得进入收费报告。
5. **未授权数据禁令**：未取得授权的数据不得进入收费报告，不得再分发。
