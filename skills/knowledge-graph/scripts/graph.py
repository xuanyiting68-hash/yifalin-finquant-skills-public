# -*- coding: utf-8 -*-
"""金融知识图谱：实体+关系,支持上下游/敞口/路径/冲击传导。基于 networkx(BSD)。"""
from __future__ import annotations
import pandas as pd
import networkx as nx


class KnowledgeGraph:
    """有向多重图。节点=实体(公司/行业/国家/宏观/新闻)，边=关系(供应/客户/属于/敞口)。"""

    def __init__(self):
        self.g = nx.MultiDiGraph()

    def add_entity(self, eid: str, etype: str = "company", **attrs):
        self.g.add_node(eid, etype=etype, **attrs)

    def add_relation(self, src: str, dst: str, rel: str = "supplies", weight: float = 1.0, **attrs):
        self.g.add_edge(src, dst, rel=rel, weight=float(weight), **attrs)

    @classmethod
    def from_edges(cls, edges: pd.DataFrame) -> "KnowledgeGraph":
        """从边表构图。edges 需含列 source,target,rel[,weight]。"""
        kg = cls()
        for _, r in edges.iterrows():
            kg.add_relation(str(r["source"]), str(r["target"]),
                            rel=str(r.get("rel", "supplies")), weight=float(r.get("weight", 1.0)))
        return kg

    def neighbors(self, entity: str, rel: str | None = None, direction: str = "out", depth: int = 1) -> list:
        """上下游查询。direction: out=下游(客户方向)/in=上游(供应方向)。depth 多跳。"""
        seen, frontier = set(), {entity}
        for _ in range(depth):
            nxt = set()
            for node in frontier:
                edges = (self.g.out_edges(node, data=True) if direction == "out"
                         else self.g.in_edges(node, data=True))
                for u, v, d in edges:
                    if rel is None or d.get("rel") == rel:
                        other = v if direction == "out" else u
                        nxt.add(other)
            nxt -= seen | {entity}
            seen |= nxt
            frontier = nxt
        return sorted(seen)

    def exposure(self, entity: str, target_type: str, direction: str = "in") -> dict:
        """对某类型实体的加权敞口(如公司对各国家/行业)。归一化到占比。"""
        edges = (self.g.in_edges(entity, data=True) if direction == "in"
                 else self.g.out_edges(entity, data=True))
        agg = {}
        for u, v, d in edges:
            other = u if direction == "in" else v
            if self.g.nodes[other].get("etype") == target_type:
                agg[other] = agg.get(other, 0.0) + d.get("weight", 1.0)
        tot = sum(agg.values())
        return {k: round(v / tot, 4) for k, v in sorted(agg.items(), key=lambda x: -x[1])} if tot else {}

    def connect(self, a: str, b: str) -> list:
        """两实体的最短关系路径(无向意义上如何关联)。"""
        try:
            return nx.shortest_path(self.g.to_undirected(as_view=True), a, b)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []

    def propagate_impact(self, source: str, shock: float = 1.0,
                         decay: float = 0.5, max_hops: int = 3, direction: str = "out") -> dict:
        """冲击沿关系链传导：每跳按 边权重×衰减 扩散。返回各实体受影响强度。

        典型用法：某供应商出事(source)，沿"供应→客户"方向看哪些公司受冲击。
        """
        impact = {source: shock}
        frontier = {source: shock}
        for hop in range(max_hops):
            nxt = {}
            for node, val in frontier.items():
                edges = (self.g.out_edges(node, data=True) if direction == "out"
                         else self.g.in_edges(node, data=True))
                for u, v, d in edges:
                    other = v if direction == "out" else u
                    contrib = val * d.get("weight", 1.0) * decay
                    nxt[other] = nxt.get(other, 0.0) + contrib
            for k, v in nxt.items():
                impact[k] = impact.get(k, 0.0) + v
            frontier = nxt
            if not frontier:
                break
        impact.pop(source, None)
        return {k: round(v, 4) for k, v in sorted(impact.items(), key=lambda x: -x[1])}


if __name__ == "__main__":
    # 小型产业链：芯片厂→模组厂→整机厂；整机厂敞口到国家
    edges = pd.DataFrame([
        {"source": "芯片厂A", "target": "模组厂B", "rel": "supplies", "weight": 0.6},
        {"source": "芯片厂A", "target": "模组厂C", "rel": "supplies", "weight": 0.4},
        {"source": "模组厂B", "target": "整机厂X", "rel": "supplies", "weight": 0.7},
        {"source": "模组厂C", "target": "整机厂X", "rel": "supplies", "weight": 0.5},
    ])
    kg = KnowledgeGraph.from_edges(edges)
    for e in ["整机厂X", "美国", "中国"]:
        kg.add_entity(e, etype="company" if "厂" in e else "country")
    kg.add_relation("美国", "整机厂X", rel="market", weight=0.6)
    kg.add_relation("中国", "整机厂X", rel="market", weight=0.4)
    print("芯片厂A 下游2跳:", kg.neighbors("芯片厂A", direction="out", depth=2))
    print("整机厂X 国家敞口:", kg.exposure("整机厂X", "country", direction="in"))
    print("芯片厂A→整机厂X 路径:", kg.connect("芯片厂A", "整机厂X"))
    print("芯片厂A出事→下游受影响:", kg.propagate_impact("芯片厂A", shock=1.0, direction="out"))
