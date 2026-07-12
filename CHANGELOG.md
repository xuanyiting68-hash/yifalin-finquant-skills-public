# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/), and this project aims to follow
[Semantic Versioning](https://semver.org/) once it leaves alpha.

> Status: `v0.1.0-alpha` — first public prerelease. Early / not production.

## Unreleased

- Future documentation consistency, broader test coverage, and possible P1 Strategy Lab design work.

## v0.1.0-alpha — 2026-07-09

### Added
- Shared `finquant_common` package and common deprecation shim.
- Full Apache-2.0 license and dependency/data-source boundary documentation.
- Pytest baseline and GitHub Actions CI.
- Open-source governance files and issue/PR templates.
- Reproducible public-data example using U.S. Treasury yield curve data.

### Fixed
- Initial construction cost is charged in vectorized backtest.
- Proprietary-data wording clarified so vendor data is user-provided/user-authorized only.

### Changed
- README de-noised and aligned with alpha/research-only status.
- Vectorized backtest timing convention documented and tested.
- SKILL.md files aligned with alpha/research-only wording.

### Safety / Scope
- Research/education only. Not investment advice. No live trading. No broker/OrderSend.
- No MCP server in this repository yet. No Strategy Lab implementation yet. No LLM/crawler pipeline.

[Unreleased]: https://github.com/xuanyiting68-hash/finquant-skills/commits/main
