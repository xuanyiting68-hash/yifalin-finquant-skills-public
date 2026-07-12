# -*- coding: utf-8 -*-
"""新闻去重与聚类：TF-IDF 余弦近重复 + 阈值聚类。零第三方依赖(纯 numpy/标准库)。"""
from __future__ import annotations
import re, math
from collections import Counter
import numpy as np


def _tokenize(text: str) -> list[str]:
    # 中英混合：英文按词，中文用 单字+bigram(短标题靠单字提升重叠;可升级分词/embedding)
    text = text.lower()
    en = re.findall(r"[a-z]+|\d+", text)
    zh = re.findall(r"[\u4e00-\u9fff]", text)
    zh_bi = ["".join(p) for p in zip(zh, zh[1:])]
    return en + zh + zh_bi


def _tfidf(docs: list[str]) -> np.ndarray:
    toks = [_tokenize(d) for d in docs]
    vocab = sorted({t for d in toks for t in d})
    idx = {t: i for i, t in enumerate(vocab)}
    n = len(docs)
    df = Counter(t for d in toks for t in set(d))
    mat = np.zeros((n, len(vocab)))
    for i, d in enumerate(toks):
        c = Counter(d)
        for t, f in c.items():
            mat[i, idx[t]] = (f / len(d)) * math.log((1 + n) / (1 + df[t])) + 1
    norm = np.linalg.norm(mat, axis=1, keepdims=True)
    return mat / np.where(norm == 0, 1, norm)


def cluster(headlines: list[str], threshold: float = 0.5) -> list[list[int]]:
    """按余弦相似度聚类(并查集)。返回每簇的新闻索引列表。"""
    if not headlines:
        return []
    V = _tfidf(headlines)
    sim = V @ V.T
    n = len(headlines)
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for i in range(n):
        for j in range(i + 1, n):
            if sim[i, j] >= threshold:
                parent[find(i)] = find(j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return sorted(groups.values(), key=len, reverse=True)


if __name__ == "__main__":
    news = [
        "美联储宣布加息25个基点",
        "美联储加息25bp 符合市场预期",          # 与上条近重复
        "英伟达发布新一代AI芯片",
        "NVIDIA unveils next-gen AI chip",       # 与上条近重复(跨语言,靠英文token)
        "原油价格因供应担忧上涨",
    ]
    cl = cluster(news, threshold=0.3)
    print("聚类结果(索引):", cl)
    for c in cl:
        print("  簇:", [news[i] for i in c])
