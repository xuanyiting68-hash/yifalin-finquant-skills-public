<!-- Thanks for contributing! Please fill in the sections that apply. -->

## Summary

<!-- What changed and why. -->

## Scope

- [ ] Only the files this PR is meant to change are changed.
- [ ] Forbidden / unrelated files are untouched.
- [ ] No unrelated refactor or drive-by formatting.

## Tests

- [ ] `python -m pytest -q` passes locally.
- [ ] CI is green on this PR.

<!-- Note the results / CI status here. -->

## Safety checklist

- [ ] No investment advice; research/education framing preserved.
- [ ] No live-trading / broker / order-execution code.
- [ ] No secrets, tokens, API keys, or credentials committed.
- [ ] No web crawler added (unless explicitly approved).
- [ ] No LLM / external API calls added (unless explicitly approved).
- [ ] No new dependency (unless documented and justified).
- [ ] No GPL / AGPL code copied or vendored into this repo.
- [ ] Data-source licensing considered (see `DEPENDENCY_LICENSES.md`).
- [ ] P1 / Strategy Lab not opened unless authorized.

## For strategy / backtest changes

- [ ] Cost and slippage assumptions are stated.
- [ ] Timing convention respected; no look-ahead introduced.
- [ ] Regression tests added or updated with hand-derived expectations.

## For docs changes

- [ ] No unsupported "verified / tested" claims.
- [ ] Skill count and paths fact-checked against the repo.
- [ ] Alpha / research-only framing preserved.
