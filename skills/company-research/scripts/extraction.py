# -*- coding: utf-8 -*-
"""结构化抽取 schema 与校验。LLM 按 SCHEMA 抽取，本脚本校验每字段带来源。仅标准库。"""
from __future__ import annotations

# LLM 抽取契约：每个数值字段要求 {value, source_id, unit?}
SCHEMA = {
    "financials": {  # 数值 + 来源
        "revenue": "number+source", "net_income": "number+source",
        "operating_income": "number+source", "cfo": "number+source", "capex": "number+source",
    },
    "kpis": "list of {name, value, source_id}",       # 业务 KPI(如出货量/ARPU)
    "guidance": "list of {metric, range, period, source_id}",  # 管理层指引
    "risks": "list of {risk, source_id}",             # 风险因素
    "highlights": "list of {point, source_id}",       # 经营要点
}


def validate(extracted: dict, sources: dict) -> dict:
    """校验抽取结果：每个带 source_id 的项，其 source_id 必须存在于 sources。

    返回 {ok: bool, missing_sources: [...], coverage: 各节命中率}
    """
    missing, total, cited = [], 0, 0
    def check(sid):
        nonlocal total, cited
        total += 1
        if sid in sources:
            cited += 1
        else:
            missing.append(sid)
    for fld, v in extracted.get("financials", {}).items():
        if isinstance(v, dict):
            check(v.get("source_id"))
    for sect in ("kpis", "guidance", "risks", "highlights"):
        for item in extracted.get(sect, []):
            check(item.get("source_id"))
    return {"ok": len(missing) == 0, "missing_sources": sorted(set(missing) - {None}),
            "coverage": round(cited / total, 3) if total else 0.0, "n_items": total}


if __name__ == "__main__":
    sources = {"S1": "10-K p45 revenue note", "S2": "earnings call Q&A"}
    ext = {"financials": {"revenue": {"value": 1000, "source_id": "S1"}},
           "guidance": [{"metric": "revenue", "range": "1050-1100", "period": "FY+1", "source_id": "S2"}],
           "risks": [{"risk": "供应链集中", "source_id": "S9"}]}  # S9 不存在
    print("校验:", validate(ext, sources))
