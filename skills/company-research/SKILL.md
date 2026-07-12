---
name: company-research
description: 上市公司深度研究——从公开财报/年报/电话会自动抽取结构化数据、算财务比率、分析经营与指引、生成带句子级引用的研究备忘。当用户想深度研究某上市公司、从 10-K/年报/财报电话会里抽取财务与 KPI、分析盈利质量与风险、或生成可交付的公司研究报告时，务必使用本 Skill。数据用免费公开源(SEC EDGAR/公司年报)或用户自带即可，LLM 负责抽取与综述、脚本负责取数/算比率/验引用。
---

# 公司深度研究 Skill（带引用 · 低成本）

从公开文件到一份**可交付、句子级可溯源**的公司研究备忘
(结构化财务 + 券商研报 + 电话会，句子级引用不编造)。**分工明确**：确定性活(取数/算比率/验引用/组装报告)由脚本，
判断活(抽取/综述)由 agent 或便宜 LLM——这样低成本、可审计、后面好提升。

## 能力

| 环节 | 脚本/流程 | 说明 |
|---|---|---|
| 取文件 | `edgar.py` | SEC EDGAR 免费 API 拉 10-K/10-Q;或用户上传 |
| 结构化抽取 | LLM + `extraction.py` 校验 | 按 schema 抽财务/KPI/指引/风险，每条带来源 |
| 财务分析 | `financials.py` | 增长/毛利率/ROE/现金流/负债率等比率(确定性) |
| 估值联动 | 调 `equity-valuation` | DCF/Comps/DDM + 安全边际 |
| 生成备忘 | LLM + `memo.py` | 按模板综述，`citations.py` 校验每句有源 |

## 工作流

1. `edgar.fetch_filings(ticker)` 或用户上传文件 → 原文 + 来源切片。
2. LLM 按 `extraction.SCHEMA` 抽结构化数据(每字段附 source_id)→ `extraction.validate` 校验。
3. `financials.ratios()` 算比率;需要估值时调 `equity-valuation`。
4. LLM 按 `memo.TEMPLATE` 写备忘 → `citations.verify()` 确保每句可溯源，剔除无源声明。

## 低成本与可提升

- 数据免费(EDGAR/年报)或自带;LLM 抽取用便宜模型(如 Haiku)即可，仅此一项变动成本。
- 起步：单文件抽取。提升：多期趋势、同业对比、驱动型三表模型、接授权电话会。

## 护栏

- **无源不写**：`citations.verify` 剔除无法溯源的句子，杜绝编造。
- 财务比率标注口径与期间;抽取数字须回指原文切片。
- 输出是研究备忘，非投资建议;估值区间标假设。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
