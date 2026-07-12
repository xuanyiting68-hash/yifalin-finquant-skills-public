# Data provenance — Treasury 10-Year par yield (2024 Q1 sample)

This directory contains a **small, reproducible educational sample** of real,
public-domain U.S. Treasury data. It is included only to demonstrate a
reproducible data → descriptive-statistics workflow with clean provenance.

| Field | Value |
|---|---|
| **Data source** | Daily Treasury Par Yield Curve Rates |
| **Original publisher** | U.S. Department of the Treasury (U.S. Government work — public domain) |
| **Retrieval date** | Manually downloaded and provided by the maintainer; supplied to this session on 2026-07-08. This sandboxed/CI environment cannot reach `treasury.gov`, so the file was fetched outside it. |
| **Retrieval URL** | https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/2024/all?_format=csv&field_tdr_date_value=2024&type=daily_treasury_yield_curve |
| **File name** | `daily_treasury_yield_curve_2024Q1_sample.csv` |
| **Original file SHA256** | `6775840b76cd7fd41121f61d6f6c60184eca6b2ba49954ec7372c463cbeef34d` (full-year 2024 file, not committed) |
| **Committed slice SHA256** | `1cf34c24cbf2a60824a5c29f36bf157b4bf1e22ec92d8ca64d2d33f910c498e8` |
| **Row count** | 61 daily rows (excluding header) |
| **Sample period** | 2024-01-02 to 2024-03-28 |
| **Slice rule** | 2024 Q1 (2024-01-01 to 2024-03-31), sorted ascending by date, all original columns and values kept verbatim |
| **License / terms note** | U.S. Government work → public domain; freely redistributable. Attribution to the U.S. Department of the Treasury / Treasury.gov as a courtesy. |

## How the slice was produced

The committed CSV is a **deterministic subset** of the maintainer-provided
original: rows whose date falls in 2024 Q1 were filtered and sorted ascending;
the header line and every data value are kept **verbatim** (no reformatting, no
synthetic or reconstructed numbers). The original full-year file's SHA256 is
recorded above so the slice can be re-derived and checked against the source.

## Notes

- Included only as a small reproducible educational example.
- Users must confirm data rights and each source's terms before any commercial
  use or redistribution of derived datasets.
- Research/education only. Not investment advice.
