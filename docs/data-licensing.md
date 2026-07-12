# Data licensing policy

This document is about **data**, which is licensed separately from this
repository's **code**. It complements (and does not replace)
`DEPENDENCY_LICENSES.md`, which covers software dependency licenses.

## Code vs. data

- The repository's own code is licensed under **Apache-2.0** (see `LICENSE`).
- **Data is not covered by the code license.** Any dataset — even one included
  in this repository — carries its own terms, which you must review separately.

## Before any commercial use

- **Verify data rights yourself.** Confirm the license/terms of every dataset
  you use, and whether commercial use and redistribution are permitted.
- **Public / government data may still have conditions.** For example, U.S.
  Government works are generally public domain, but other public sources may
  require attribution, impose rate limits, or restrict redistribution. Check
  each source's terms.

## What must not be committed

- **Paid, broker, terminal, or proprietary data** (e.g. Bloomberg, Refinitiv,
  exchange-licensed feeds, vendor terminals) must not be committed or
  redistributed through this repository.
- **Private or user-owned data** must not be committed without the owner's
  rights and permission.
- Unlicensed market data must not be redistributed.

## User-supplied data

Data that a user brings (their own CSV/Excel, or data they are licensed to use)
is the **user's responsibility**. This project provides code, not data rights.

## Examples in this repository

- The example under `examples/public-data-yield-trend/` uses real,
  **public-domain U.S. Treasury** data, included only as a small reproducible
  educational sample. See that example's `data/README.md` for full provenance.
- Examples are for **research/education only** and do **not** constitute
  investment advice.

## Scope statement

This repository does **not** provide commercial market-data licensing. It does
not grant rights to any third-party dataset. Confirm data rights with the
original publisher before commercial use or redistribution.
