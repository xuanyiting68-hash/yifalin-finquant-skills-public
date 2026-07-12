# 新闻情报流水线(低成本→可提升)

## 数据档位
- 🟢 免费：各财媒 RSS、央行/交易所公告 RSS、Google News RSS。
- 🟡 自带：已抓取的新闻表(CSV)。
- 🟡 授权：路透/彭博/财联社等付费新闻流(后期)。

## 分工
- 脚本(零依赖)：抓取、去重聚类(TF-IDF)、情绪(词典)、实体链接(别名表)、简报组装。
- LLM(判断)：每个事件簇的摘要、事件类型判断、复杂实体消歧。

## 与其他 Skill 联动(闭环)
新闻 → `entity_link` 抽实体 → `knowledge-graph.propagate_impact` 找受影响公司/产业链 →
`cross-asset-scenario.propagate_shock` 估跨资产影响 → 写入每日简报。

## 提升路径
1. MVP：RSS + 去重 + 词典情绪 + 简报。
2. LLM 摘要 + 事件分类。
3. TF-IDF→embedding 聚类;词典→微调情绪模型;别名表→NER 消歧。
4. 接授权新闻流,加实时推送与告警。
