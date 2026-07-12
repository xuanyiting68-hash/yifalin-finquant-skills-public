# -*- coding: utf-8 -*-
"""实体链接：把新闻文本里的公司/实体链接到规范名+代码，供挂接 knowledge-graph。仅标准库。"""
from __future__ import annotations
import re


def link(text: str, entity_map: dict) -> list[dict]:
    """把文本中出现的实体别名链接到规范实体。

    entity_map: {别名: {canonical, ticker, type}}。别名可多个指向同一规范实体。
    返回命中的实体列表(去重)。可升级为 NER/embedding 消歧。
    """
    hits = {}
    for alias, meta in entity_map.items():
        if alias.lower() in text.lower():
            key = meta.get("canonical", alias)
            hits[key] = {"canonical": key, "ticker": meta.get("ticker"),
                         "type": meta.get("type", "company"), "matched_alias": alias}
    return list(hits.values())


def to_graph_shocks(entities: list[dict], base_shock: float = -0.05) -> dict:
    """把命中的公司实体转成 knowledge-graph.propagate_impact 的起点或冲击。"""
    return {e["canonical"]: base_shock for e in entities if e["type"] == "company"}


if __name__ == "__main__":
    emap = {
        "英伟达": {"canonical": "英伟达", "ticker": "NVDA", "type": "company"},
        "NVIDIA": {"canonical": "英伟达", "ticker": "NVDA", "type": "company"},
        "台积电": {"canonical": "台积电", "ticker": "TSM", "type": "company"},
        "美联储": {"canonical": "美联储", "ticker": None, "type": "macro"},
    }
    print(link("英伟达向台积电追加订单，美联储政策成关注焦点", emap))
