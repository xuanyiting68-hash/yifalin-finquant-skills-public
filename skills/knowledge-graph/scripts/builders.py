# -*- coding: utf-8 -*-
"""边表构造适配器：用户自带 / 公开可爬 / 用户自行授权导出。仅 pandas。"""
from __future__ import annotations
import pandas as pd

EDGE_COLS = ["source", "target", "rel", "weight"]


def edges_from_csv(path: str) -> pd.DataFrame:
    """🟡 用户自带：读关系边表 CSV(需含 source,target[,rel,weight])。最低成本首选。"""
    df = pd.read_csv(path)
    for c in EDGE_COLS:
        if c not in df.columns:
            df[c] = "supplies" if c == "rel" else (1.0 if c == "weight" else None)
    return df[EDGE_COLS].dropna(subset=["source", "target"])


def edges_from_supply_chain(df: pd.DataFrame, company_col="company",
                            counterparty_col="counterparty", role_col="role",
                            exposure_col="exposure_pct") -> pd.DataFrame:
    """🟡 用户自行授权：由用户自行合法授权的专有数据（如 Bloomberg SPLC / Wind 产业链导出）转边表；本仓库不声称拥有该数据授权。role: supplier/customer。"""
    rows = []
    for _, r in df.iterrows():
        if str(r[role_col]).lower().startswith("supp"):
            rows.append({"source": r[counterparty_col], "target": r[company_col],
                         "rel": "supplies", "weight": float(r.get(exposure_col, 1.0))})
        else:  # customer
            rows.append({"source": r[company_col], "target": r[counterparty_col],
                         "rel": "supplies", "weight": float(r.get(exposure_col, 1.0))})
    return pd.DataFrame(rows, columns=EDGE_COLS)


def edges_from_public_disclosure(records: list[dict]) -> pd.DataFrame:
    """🟢 公开可爬：从年报/SEC"主要客户/供应商"抽取的记录 → 边表。

    records: [{'company':..,'counterparty':..,'role':'customer','pct':0.2}, ...]
    (爬取须遵守各源条款;此处只做结构转换，不含爬虫本身。)
    """
    return edges_from_supply_chain(pd.DataFrame(records), "company", "counterparty", "role", "pct")


if __name__ == "__main__":
    splc = pd.DataFrame([
        {"company": "整机厂X", "counterparty": "模组厂B", "role": "supplier", "exposure_pct": 0.7},
        {"company": "整机厂X", "counterparty": "运营商Y", "role": "customer", "exposure_pct": 0.5},
    ])
    print(edges_from_supply_chain(splc).to_dict("records"))
