# Task02 — runnable thin-slice reference model
Not a product release, no actual customer data or live quote feed. Only manual bank deposit, gold 18k / Imami coin, USD free-market. Python 3.12 stdlib, no dependencies. Run from this directory:
```sh
python3 -m unittest -v test_core test_store test_market_cache test_integration test_prototype
python3 demo.py --out demo-output
python3 prototype_server.py
python3 historical_analysis.py > historical-report-rerun.json
```
Open demo-output/index.html or loopback http://127.0.0.1:8765 for quick-entry fixture. Stop server with Ctrl+C. ONLY fabricated inputs, no actual account details. No network quote fetching, deployment, payments or authentication for real users. Form adjusts synthetic holdings; profile history and alert lifecycle are scripted examples, not full interactive user workflows. Data and reports use separate modes: SYNTHETIC sample/reference; RETROSPECTIVE_ARCHIVE_NOT_LIVE historical source; no enabled live feed. CLI demo optional `--bank-toman --gold-grams --coins --usd`. Read [evidence](../docs/task02-evidence.md) and [customer protocol](../docs/customer-security.md). 
- core.py deterministic seven-feature model, explicit unknown/freshness/source scope, no-flow-only relative change; flow-aware return not calculated.
- market_cache.py small compatible provider fallback cache model; external source selection/rights flags require proof, not an actual live API.
- store.py local fixture SQLite scoped token, immutable versions and audit; NOT production identity, encryption, or user privacy guarantee. No private data.
- historical_analysis.py separately runs retrospective on licensed downloaded daily history; no original known-at evidence, no forecast, no live use.
- tests and test-report.txt actual local output. historical-report.json is derived from actual archive. No markets outside slice.

## Task02 follow-up
Run `python3 workbench.py` and open http://127.0.0.1:8766 on the same machine. Only synthetic values; local, temporary browser-scoped fixture, editable preferences, profile and holdings history, opt-in/threshold/cancel preview, separate quality exercise. The previous quick-entry prototype remains intact. `python3 -m unittest discover -v` runs all suites. [Gate collection procedures and current disposition](../docs/task02-closure-followup.md); evidence templates are empty, not actual observed data. Do not expose this server on a network or use real private data.

## Actual source research
`python3 research_capture.py capture /tmp/new-capture.json` obtains three NerkhAra research-only observations from the explicitly documented keyless API; no production feed. `python3 research_capture.py compare /tmp/new-comparison.json --private-archive-dir /tmp/private-data` performs historical comparison and sensitivity. Do not put bulk archives in the public repo. See [research closure evidence](../docs/task02-research-closure.md).
