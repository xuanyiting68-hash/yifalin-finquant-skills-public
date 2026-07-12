# Security Policy

FinQuant Skills is an **early-stage (`v0.1.0-alpha`) research/education project**.
Security is handled on a best-effort basis. This document describes what we
support, how to report an issue, and what is in and out of scope.

## Supported versions

| Version | Supported |
|---|---|
| `main` / latest | ✅ best-effort |
| older tags / snapshots | ❌ |

During the alpha period only the latest `main` receives fixes. There is **no
long-term security-maintenance commitment** and **no enterprise SLA**.

## Reporting a vulnerability

- **Preferred:** open a private report via GitHub's
  *Security → Report a vulnerability* (private advisory) on this repository.
- **If private advisories are not enabled:** open a regular issue with a
  **minimal, non-exploit description** and note that you have security details
  to share privately.
- **Do not** include working exploits, secrets, tokens, API keys, credentials,
  or any private/licensed market data in a public issue or PR.

Please give maintainers reasonable time to respond before any public
disclosure.

## Scope

In scope for security reports:

- The Python package code (`finquant_common/`) and the skill scripts under `skills/`.
- The test suite and the GitHub Actions workflow.
- Dependency and data-source boundary documentation (`DEPENDENCY_LICENSES.md`).

## Out of scope

- Outages or changes at third-party data vendors.
- Quality/accuracy of user-supplied data.
- Trading losses or investment outcomes — this project is research/education
  only and provides **no investment advice**.
- Broker / live-trading / order-execution integration — **this repository does
  not provide live trading**, so there is no live-trading attack surface here.

## Security boundaries for contributors

- Never commit secrets, live-trading credentials, broker passwords, or API keys.
- Example code and tests must not contain real API keys or private data.
- Third-party data must respect its licensing; do not commit unlicensed data.

## Response expectations

This is an alpha project maintained on a best-effort basis: triage is
best-effort, and there is **no guaranteed patch timeline**. We will acknowledge
valid reports and address them as capacity allows.
