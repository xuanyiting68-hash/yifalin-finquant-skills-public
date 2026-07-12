# -*- coding: utf-8 -*-
"""Reproducible public-data example: descriptive statistics on a public
interest-rate level series (U.S. Treasury 10-Year par yield, 2024 Q1).

This is NOT a trading strategy. It reads a committed local CSV of real,
public-domain U.S. Treasury data and computes neutral rolling descriptive
statistics on the *rate level* (latest value, rolling average of the level,
change, min/max). It does not compute returns, P&L, or trading signals, does
not use any backtest engine, and never accesses the network.

Data: U.S. Department of the Treasury — Daily Treasury Par Yield Curve Rates
(U.S. Government work, public domain). See data/README.md for full provenance.

Research/education only. Not investment advice.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone

import numpy as np
import pandas as pd

# Provenance constant: SHA256 of the Owner-provided ORIGINAL full-year 2024
# Treasury CSV from which the committed Q1 slice was deterministically derived.
# (The original full-year file is not committed; only the small Q1 slice is.)
ORIGINAL_DATA_SHA256 = "6775840b76cd7fd41121f61d6f6c60184eca6b2ba49954ec7372c463cbeef34d"

SOURCE_NAME = "U.S. Treasury Daily Treasury Par Yield Curve Rates"
SOURCE_URL = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/2024/all?_format=csv&field_tdr_date_value=2024&"
    "type=daily_treasury_yield_curve"
)
ORIGINAL_PUBLISHER = "U.S. Department of the Treasury"
VALUE_COLUMN = "10 Yr"

_DEFAULT_DATA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "data",
    "daily_treasury_yield_curve_2024Q1_sample.csv",
)


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute(data_path: str, window: int, long_window: int | None = None) -> dict:
    """Read the local CSV and compute neutral descriptive statistics on the
    10-Year rate *level*. No returns, no P&L, no signals."""
    df = pd.read_csv(data_path)
    df["date"] = pd.to_datetime(df["Date"], format="%m/%d/%Y")
    df = df.sort_values("date").reset_index(drop=True)

    level = pd.to_numeric(df[VALUE_COLUMN], errors="coerce")
    valid = int(level.notna().sum())
    missing = int(level.isna().sum())

    rolling_avg = level.rolling(window=window, min_periods=1).mean()
    latest_value = float(level.iloc[-1])
    latest_rolling_average = float(rolling_avg.iloc[-1])

    metrics = {
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "original_publisher": ORIGINAL_PUBLISHER,
        "data_file": os.path.basename(data_path),
        "data_sha256": _sha256(data_path),
        "original_data_sha256": ORIGINAL_DATA_SHA256,
        "sample_start": df["date"].min().date().isoformat(),
        "sample_end": df["date"].max().date().isoformat(),
        "row_count": int(len(df)),
        "value_column": VALUE_COLUMN,
        "window": int(window),
        "latest_value": round(latest_value, 4),
        "latest_rolling_average": round(latest_rolling_average, 4),
        "value_min": round(float(level.min()), 4),
        "value_max": round(float(level.max()), 4),
        "valid_observations": valid,
        "missing_observations": missing,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    }

    # Optional second descriptive window — reported neutrally as another rolling
    # average of the level. It is NOT a fast/slow crossover signal and no
    # comparison between windows is emitted.
    if long_window is not None:
        long_avg = level.rolling(window=long_window, min_periods=1).mean()
        metrics["long_window"] = int(long_window)
        metrics["latest_rolling_average_long"] = round(float(long_avg.iloc[-1]), 4)

    return metrics


def _command_used(data_path: str, out_dir: str, window: int,
                  long_window: int | None) -> str:
    cmd = f"python run.py --data {data_path} --out {out_dir} --window {window}"
    if long_window is not None:
        cmd += f" --long-window {long_window}"
    return cmd


def render_report(metrics: dict, command_used: str) -> str:
    lines = []
    lines.append("# Public Treasury Yield Trend — Descriptive Example")
    lines.append("")
    lines.append(
        "A descriptive statistic on public U.S. Treasury interest-rate data. "
        "This is **not a trading strategy** and does not imply profitability."
    )
    lines.append("")
    lines.append("## Source & provenance")
    lines.append("")
    lines.append(f"- Source: {metrics['source_name']}")
    lines.append(f"- Original publisher: {metrics['original_publisher']} "
                 "(U.S. Government work, public domain)")
    lines.append(f"- Source URL: {metrics['source_url']}")
    lines.append(f"- Value column: `{metrics['value_column']}` (rate level, percent)")
    lines.append(f"- Original file SHA256: `{metrics['original_data_sha256']}`")
    lines.append(f"- Committed slice SHA256: `{metrics['data_sha256']}`")
    lines.append(f"- Sample period: {metrics['sample_start']} to {metrics['sample_end']}")
    lines.append(f"- Row count: {metrics['row_count']}")
    lines.append("")
    lines.append("## Parameters")
    lines.append("")
    lines.append(f"- Rolling window: {metrics['window']} observations")
    if "long_window" in metrics:
        lines.append(f"- Long rolling window: {metrics['long_window']} observations")
    lines.append("")
    lines.append("## Latest descriptive values (rate level)")
    lines.append("")
    lines.append(f"- Latest value: {metrics['latest_value']}")
    lines.append(f"- Latest rolling average of the level "
                 f"({metrics['window']}-obs): {metrics['latest_rolling_average']}")
    if "latest_rolling_average_long" in metrics:
        lines.append(f"- Latest rolling average of the level "
                     f"({metrics['long_window']}-obs): "
                     f"{metrics['latest_rolling_average_long']}")
    lines.append(f"- Sample min / max: {metrics['value_min']} / {metrics['value_max']}")
    lines.append(f"- Valid / missing observations: "
                 f"{metrics['valid_observations']} / {metrics['missing_observations']}")
    lines.append("")
    lines.append("## Limitations")
    lines.append("")
    lines.append("- These are purely descriptive statistics on a rate-level series; "
                 "they are not forecasts and carry no predictive claim.")
    lines.append("- No return, no P&L, and no percentage change is computed: a move "
                 "in the 10-Year yield from e.g. 4.0% to 4.1% is a level change, not a "
                 "financial return.")
    lines.append("- The committed slice is a small educational subset (2024 Q1). "
                 "Users must verify data rights and terms before any commercial use.")
    lines.append("")
    lines.append("## Exact command used")
    lines.append("")
    lines.append("```")
    lines.append(command_used)
    lines.append("```")
    lines.append("")
    lines.append("## Disclaimer")
    lines.append("")
    lines.append("Research/education only. Not investment advice.")
    lines.append("This example is a descriptive statistic on public interest-rate "
                 "data, not a trading strategy, and does not imply profitability.")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(
        description="Descriptive statistics on public Treasury 10Y yield levels "
                    "(not a trading strategy; no returns/backtest).")
    parser.add_argument("--data", default=_DEFAULT_DATA,
                        help="Path to the local Treasury sample CSV.")
    parser.add_argument("--out",
                        default=os.path.join(tempfile.gettempdir(),
                                             "finquant_public_data_example"),
                        help="Output directory for metrics.json and report.md.")
    parser.add_argument("--window", type=int, default=20,
                        help="Rolling window (observations) for the descriptive "
                             "average of the rate level.")
    parser.add_argument("--long-window", type=int, default=None,
                        help="Optional second (descriptive) rolling window. Not a "
                             "crossover signal.")
    args = parser.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    metrics = compute(args.data, args.window, args.long_window)
    command_used = _command_used(args.data, args.out, args.window, args.long_window)
    report = render_report(metrics, command_used)

    with open(os.path.join(args.out, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    with open(os.path.join(args.out, "report.md"), "w") as f:
        f.write(report)

    print(f"Wrote metrics.json and report.md to {args.out}")
    print(f"Latest 10Y level: {metrics['latest_value']} | "
          f"{metrics['window']}-obs rolling average: "
          f"{metrics['latest_rolling_average']}")
    return metrics


if __name__ == "__main__":
    main()
