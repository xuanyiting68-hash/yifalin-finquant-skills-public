# -*- coding: utf-8 -*-
"""每日投研简报组装。汇总事件簇、摘要、情绪、受影响实体。仅标准库。"""
from __future__ import annotations


def build(date: str, clusters: list[dict]) -> str:
    """clusters: [{topic, summary, sentiment, entities:[..], impact:{..}}]。"""
    lines = [f"# 每日投研简报 · {date}", ""]
    for i, c in enumerate(clusters, 1):
        ents = "、".join(e.get("canonical", "") for e in c.get("entities", [])) or "—"
        imp = c.get("impact", {})
        imp_s = "；".join(f"{k}:{v}" for k, v in list(imp.items())[:3]) if imp else "—"
        lines += [f"## {i}. {c.get('topic','(事件)')}  [{c.get('sentiment','中性')}]",
                  f"{c.get('summary','')}",
                  f"- 相关实体：{ents}",
                  f"- 产业链传导(估)：{imp_s}", ""]
    lines.append("_来源见各条链接；情绪/传导为启发式估计，不构成投资建议。_")
    return "\n".join(lines)


if __name__ == "__main__":
    print(build("2026-07-02", [
        {"topic": "美联储加息25bp", "summary": "符合预期，点阵图偏鹰 [S1]。",
         "sentiment": "负面", "entities": [{"canonical": "美联储"}],
         "impact": {"纳指": -0.01, "美债10Y": 0.008}}]))
