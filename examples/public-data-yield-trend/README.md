# Public data example — Treasury yield trend (descriptive)

A minimal, fully reproducible example that reads **real, public-domain U.S.
Treasury interest-rate data** from a committed local CSV and computes **neutral
rolling descriptive statistics** on the 10-Year par yield **level**.

> This is a **descriptive statistic**, not a trading strategy. It computes no
> returns, no P&L, and no buy/sell signals, and it uses no backtest engine.
> **Research/education only. Not investment advice.**

## What it does

1. Reads `data/daily_treasury_yield_curve_2024Q1_sample.csv` (local file, no network).
2. Cleans the `Date` and `10 Yr` columns.
3. Computes descriptive statistics on the rate **level**: latest value, a rolling
   average of the level, sample min/max, and valid/missing observation counts.
4. Writes `metrics.json` and `report.md` (with full data provenance and
   disclaimers) to the `--out` directory.

## Run it

```bash
python examples/public-data-yield-trend/run.py --out /tmp/finquant_public_data_example
```

Options:

- `--data` — path to the CSV (defaults to the committed 2024 Q1 sample).
- `--out` — output directory (defaults to a temp directory; never the repo root).
- `--window` — rolling window in observations for the descriptive average (default 20).
- `--long-window` — optional second descriptive rolling window (not a crossover signal).

Requires only `numpy` and `pandas` (already in the project's `test` extra). No
network access, no external API, no LLM.

## Data & licensing

The sample is real U.S. Treasury data (U.S. Government work, public domain). See
[`data/README.md`](data/README.md) for full provenance (source, publisher, URLs,
SHA256 of the original and the committed slice, sample period) and
[`../../docs/data-licensing.md`](../../docs/data-licensing.md) for the repository's
data-licensing policy.

## Scope note

This example deliberately does **not** demonstrate a strategy: yield *levels*
are not returns, so no percentage change / return / P&L is computed, and the
example is not routed through any backtest engine.
