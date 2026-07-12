# -*- coding: utf-8 -*-
"""SEC EDGAR 免费取文件适配器 + 用户上传适配器。取数需用户环境有网络访问 sec.gov。"""
from __future__ import annotations
import json
try:
    import urllib.request
except ImportError:
    urllib = None

EDGAR_SUBMISSIONS = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
# EDGAR 要求 User-Agent 标明身份(免费但需合规)
HEADERS = {"User-Agent": "FinQuantSkills research contact@example.com"}


def fetch_filings(cik: int, form: str = "10-K", limit: int = 3) -> list[dict]:
    """🟢 免费：从 SEC EDGAR 拉某公司最近的 10-K/10-Q 列表(需网络)。

    返回 [{form, filing_date, accession, primary_doc_url}]。
    注意：遵守 SEC 访问频率限制(≤10 req/s)与 User-Agent 要求。
    """
    url = EDGAR_SUBMISSIONS.format(cik=cik)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.load(r)
    recent = data["filings"]["recent"]
    out = []
    for i, f in enumerate(recent["form"]):
        if f == form and len(out) < limit:
            acc = recent["accessionNumber"][i].replace("-", "")
            doc = recent["primaryDocument"][i]
            out.append({"form": f, "filing_date": recent["filingDate"][i],
                        "accession": recent["accessionNumber"][i],
                        "primary_doc_url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}"})
    return out


def from_user_files(paths: list[str]) -> list[dict]:
    """🟡 用户自带：读本地文件为来源切片(每文件一个 source)。"""
    docs = []
    for i, p in enumerate(paths, 1):
        with open(p, encoding="utf-8", errors="ignore") as fh:
            docs.append({"source_id": f"S{i}", "path": p, "text": fh.read()})
    return docs


if __name__ == "__main__":
    print("edgar.py: fetch_filings 需用户环境访问 sec.gov(免费,注意频率与UA)。")
    print("SCHEMA: form/filing_date/accession/primary_doc_url;或 from_user_files 走本地。")
