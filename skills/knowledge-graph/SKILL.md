---
name: knowledge-graph
description: 金融实体与关系图谱——把公司、股票代码、上下游供应商/客户、行业、宏观因子、新闻事件连成一张图，做产业链查询、敞口映射、冲击沿关系链传导。当用户想构建/查询供应链关系、找一家公司的上下游、算它对某国家/行业的敞口、把一条新闻或事件映射到受影响的公司及其产业链、或为其他引擎提供"实体连接组织"时，务必使用本 Skill。基于开源 networkx，数据走三档适配器(公开可爬/用户自带/用户自行授权)，极低成本可商用。
---

# 知识图谱 Skill（实体·关系·传导）

把公司↔代码↔上下游↔行业↔宏观↔新闻连成一张图——这是让产业链、公司深研、新闻情报从孤岛变平台的**连接组织**。
基于开源 `networkx`，**数据你自带或爬公开源**，算法零成本。

## 能力

| 功能 | 方法 | 说明 |
|---|---|---|
| 建图 | `KnowledgeGraph` / `from_edges` | 从边表(用户CSV/爬取/授权导出)构图 |
| 上下游查询 | `neighbors` | 某公司的供应商/客户/竞品，可多跳 |
| 敞口映射 | `exposure` | 公司对某国家/行业/实体的加权敞口 |
| 关系路径 | `connect` | 两实体如何关联(几跳、经由谁) |
| 冲击传导 | `propagate_impact` | 一个实体受冲击→沿关系链按权重+衰减扩散到受影响公司 |

## 数据(三档，极低成本)

- 🟢 公开可爬：SEC EDGAR(美股披露)、Wikidata(公司/行业关系)、公司年报"主要客户/供应商"。
- 🟡 用户自带：上传关系边表 CSV(source,target,type,weight)。
- 🟡 用户自行授权：由用户自行合法授权的专有数据（如 Bloomberg SPLC / Wind 产业链导出）转边表。本仓库不内置、不分发、也不声称已获得 Bloomberg、Wind、Reuters、SPLC 等专有数据授权。

## 工作流

1. 用 `builders` 从上述任一档数据构边表 → `from_edges` 建图。
2. `neighbors`/`exposure`/`connect` 做产业链与敞口分析。
3. `propagate_impact` 把事件/新闻冲击沿产业链扩散 → 受影响公司清单 → 交 `cross-asset-scenario` 算盈亏。

## 护栏

- 关系数据质量决定一切;标注来源、时效(关系会过期)、是否估算。
- 传导是**结构启发式**(权重×衰减)，非因果证明;跳数越多越不可靠。
- 爬取须遵守各源 robots/条款;授权数据不得再分发。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
