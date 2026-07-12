# -*- coding: utf-8 -*-
"""研究备忘模板与组装。LLM 填内容(带[Sx]引用)，本脚本组装并交 citations 校验。仅标准库。"""
from __future__ import annotations

TEMPLATE = """# {company} 深度研究备忘

## 一句话结论
{thesis}

## 经营要点
{highlights}

## 财务分析
{financials}

## 管理层指引
{guidance}

## 估值
{valuation}

## 风险
{risks}

---
_数据来源：{source_note}。本备忘不构成投资建议。_
"""


def build(company: str, sections: dict, source_note: str = "SEC EDGAR / 公司公告") -> str:
    """组装备忘。sections 各值应为含 [Sx] 引用的文本。"""
    return TEMPLATE.format(
        company=company,
        thesis=sections.get("thesis", ""),
        highlights=sections.get("highlights", ""),
        financials=sections.get("financials", ""),
        guidance=sections.get("guidance", ""),
        valuation=sections.get("valuation", ""),
        risks=sections.get("risks", ""),
        source_note=source_note)


if __name__ == "__main__":
    m = build("示例公司", {"thesis": "增长稳健但估值偏高 [S1]。",
                        "financials": "营收 YoY +12% [S1]，净利率 18% [S1]。",
                        "risks": "客户集中度高 [S2]。"})
    print(m[:200])
