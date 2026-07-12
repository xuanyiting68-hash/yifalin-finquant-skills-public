# -*- coding: utf-8 -*-
"""新闻抓取：免费 RSS(需网络) + 用户自带表。轻量,零第三方解析依赖。"""
from __future__ import annotations
import re
try:
    import urllib.request
except ImportError:
    urllib = None


def from_rss(url: str, limit: int = 30) -> list[dict]:
    """🟢 免费：抓 RSS。用正则轻解析(避免额外依赖;需网络)。

    返回 [{title, link, pub_date}]。遵守各源频率与条款。
    """
    req = urllib.request.Request(url, headers={"User-Agent": "FinQuantSkills/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        xml = r.read().decode("utf-8", errors="ignore")
    items = re.findall(r"<item>(.*?)</item>", xml, re.S)[:limit]
    out = []
    for it in items:
        g = lambda tag: (re.search(rf"<{tag}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{tag}>", it, re.S) or [None, ""])[1]
        out.append({"title": g("title").strip(), "link": g("link").strip(), "pub_date": g("pubDate").strip()})
    return out


def from_user_table(rows: list[dict]) -> list[dict]:
    """🟡 用户自带：已有新闻表(需含 title[,link,pub_date])。"""
    return [{"title": r.get("title", ""), "link": r.get("link", ""),
             "pub_date": r.get("pub_date", "")} for r in rows if r.get("title")]


if __name__ == "__main__":
    print("ingest.py: from_rss 需用户环境访问 RSS 源(免费)。")
    print(from_user_table([{"title": "示例新闻A"}, {"title": "示例新闻B", "link": "http://x"}]))
