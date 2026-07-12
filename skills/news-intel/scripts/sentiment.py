# -*- coding: utf-8 -*-
"""新闻情绪：词典法基线(零依赖,可升级模型)。中英双语小词典。仅标准库。"""
from __future__ import annotations
import re

POS = {"beat", "surge", "growth", "record", "upgrade", "strong", "rally", "profit",
       "增长", "大涨", "超预期", "利好", "创新高", "盈利", "上调", "突破"}
NEG = {"miss", "plunge", "loss", "downgrade", "weak", "cut", "decline", "lawsuit",
       "下跌", "暴跌", "不及预期", "利空", "亏损", "下调", "裁员", "违约", "制裁"}


def score(text: str) -> dict:
    """情绪分[-1,1] + 标签。词典命中净值归一。"""
    t = text.lower()
    p = sum(1 for w in POS if w.lower() in t)
    n = sum(1 for w in NEG if w.lower() in t)
    tot = p + n
    s = (p - n) / tot if tot else 0.0
    label = "正面" if s > 0.2 else "负面" if s < -0.2 else "中性"
    return {"sentiment": round(s, 3), "label": label, "pos_hits": p, "neg_hits": n}


if __name__ == "__main__":
    for txt in ["公司营收超预期，股价大涨创新高", "遭遇制裁，营收不及预期暴跌", "公司发布常规公告"]:
        print(txt, "→", score(txt))
