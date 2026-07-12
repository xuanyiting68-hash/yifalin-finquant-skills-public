# -*- coding: utf-8 -*-
"""引用校验：确保备忘每句可溯源，剔除无源声明(对标 AlphaSense 句子级引用)。仅标准库/re。"""
from __future__ import annotations
import re

CITE = re.compile(r"\[(S\d+)\]")


def verify(memo_text: str, sources: dict, require_every_sentence: bool = True) -> dict:
    """校验备忘中的引用。

    memo_text: 含 [S1] 形式引用的正文。sources: {source_id: 原文切片}。
    返回未定义引用、无引用的句子、以及是否通过。
    """
    used = set(CITE.findall(memo_text))
    undefined = sorted(used - set(sources))
    uncited = []
    if require_every_sentence:
        for sent in re.split(r"(?<=[。.!?！？])\s*", memo_text):
            s = sent.strip()
            if len(s) > 10 and not CITE.search(s):   # 实质性句子却无引用
                uncited.append(s[:40])
    return {"ok": not undefined and not uncited,
            "undefined_citations": undefined,
            "uncited_sentences": uncited,
            "sources_used": sorted(used)}


def number_check(claim: str, snippet: str) -> bool:
    """轻量数字核对：claim 中的数字是否出现在其引用的原文切片里(防臆造数字)。"""
    nums = re.findall(r"\d[\d,\.]*", claim.replace(",", ""))
    snip = snippet.replace(",", "")
    return all(n.rstrip(".") in snip for n in nums) if nums else True


if __name__ == "__main__":
    sources = {"S1": "revenue was 1000 in FY2025", "S2": "guidance raised"}
    memo = "营收达到 1000 [S1]。管理层上调指引 [S2]。这句没有来源却很长应被抓出。"
    print("校验:", verify(memo, sources))
    print("数字核对(1000在S1中):", number_check("营收 1000", sources["S1"]))
