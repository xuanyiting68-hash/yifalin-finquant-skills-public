---
name: news-intel
description: 宏观与市场新闻情报——抓取新闻、去重聚类、LLM 总结、事件打标、实体链接、情绪打分、生成每日简报。当用户想抓取并总结财经/宏观新闻、把海量新闻去重归类、给新闻打事件标签并链接到相关公司/产业链、判断新闻情绪、或生成每日投研简报时，务必使用本 Skill。新闻源用免费 RSS 或用户自带，去重/情绪用零依赖算法起步(可升级 embedding/模型)，总结交 LLM。抽出的实体直接挂 knowledge-graph，再接 cross-asset-scenario 推演市场影响。
---

# 新闻情报 Skill（抓取·总结·打标·链接）

把海量新闻变成"发生了什么事、影响谁、什么情绪"的结构化情报（实体链接到公司/供应商/宏观）。
**新闻源免费(RSS)或自带**，算法零依赖起步，总结交 LLM。
最关键：抽出的实体挂 `knowledge-graph` → 接 `cross-asset-scenario`，形成"新闻→事件→实体→产业链→跨资产"闭环。

## 能力

| 环节 | 脚本/流程 | 说明 |
|---|---|---|
| 抓取 | `ingest.py` | 免费 RSS/feed;或用户自带新闻表 |
| 去重聚类 | `dedup.py` | TF-IDF 余弦近重复检测 + 阈值聚类(零依赖) |
| 总结 | LLM | 每个新闻簇生成带来源的摘要 |
| 事件+实体 | `entity_link.py` | 打事件标签、链接实体到 knowledge-graph |
| 情绪 | `sentiment.py` | 词典法基线打分(可升级模型) |
| 简报 | `brief.py` | 组装每日投研简报 |

## 工作流

1. `ingest` 拉 RSS 或读自带表 → 新闻列表。
2. `dedup.cluster()` 近重复归并 → 事件簇。
3. LLM 对每簇总结(带来源);`sentiment.score()` 打情绪。
4. `entity_link.link()` 抽实体 → 挂 `knowledge-graph` → `propagate_impact` 找受影响公司 → `cross-asset-scenario` 估市场影响。
5. `brief.build()` 出每日简报。

## 低成本与可提升

- 源免费(RSS)或自带;去重/情绪零依赖;LLM 仅用于总结，成本可控。
- 提升：TF-IDF→embedding 聚类;词典情绪→微调模型;模糊实体匹配→NER;接授权新闻源(路透/彭博)。

## 护栏

- 抓取遵守各源条款与频率;来源与时间戳必带。
- 情绪/事件标签是启发式，需人工复核后再用于决策。
- 摘要须附原文来源;不构成投资建议。
- Research/education only. Not investment advice. This Skill does not provide live trading execution or broker integration.
