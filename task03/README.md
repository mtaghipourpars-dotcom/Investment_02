# Task03.00 — Canonical Data & Adapter Contract v1.0.0
Approved internal Sandbox only; not a market feed, MVP or client vault implementation. Task02 stays open; no real user data, beta, public or paid release. Full Task03 not accepted.

## Reproduce
From task03 (Python 3.12; jsonschema only for schema tests; Node 24 for reference presentation):
```sh
python3 -m pip install -r requirements-test.txt
python3 -m contracts.schema
python3 -m unittest -v test_contract
node test_presentation.mjs
(cd ../task02 && python3 -m unittest discover -v)
```
Schema file must be byte-equal to generated version; semantic validation mandatory (JSON Schema alone cannot enforce chronology, source rights, exact asset identity, integer Python type or cross-field constraints). No new runtime third-party dependency. See [evidence](../docs/task03-contract-evidence.md).

## Contract and ports
- canonical-v1.schema.json: MarketObservation, Holding, Asset, Liquidity, VaultEnvelope. Separate price observation for each price type (NAV, market close, fund redemption etc), not one overloaded value. Explicit market/instrument identity with registry, exact coin type, unit and type. Wave 1 and Wave 2 schema present now, not all instruments priced or operational.
- canonical.py: version/shape/semantic validation, exact integer IRR (safe browser JSON range 0–2^53−1); raw decimal source input explicit IRR/TOMAN normalized once, reject fractional IRR. Quantities exact decimal text, integer rational multiplication and round-half-even at line boundary, integer sum. Separate types/provenance of synthetic, research, market and personal estimate, no permission inferred from record. Production use hard-disabled.
- adapter.py: fetch → receipt → normalize → validate → map_quality → typed result. Missing/error has null observation. ReceiptLedger immutable per source edition, idempotent on identical retry; not durable database. Freshness effective at cut checked against source policy; stale visible in diagnostics but never used for fixture valuation. Market session and delivery mode separate, closed market not equivalent to fresh; timestamps UTC.
- nerkhara_replay.py: offline real Task02 receipt replay, exact raw SHA, source mapping, known-at cut, validated IRR, RESEARCH_ONLY behavior. Explicit allowlist for already authorized internal research passed by caller; no live provider call, no automatic commercial rights, no re-publication beyond previously registered limited sample.
- presentation.mjs: exact IRR→toman textual reference, Persian calendar with Tehran display using Intl. No UI/UX acceptance claim.
- VaultEnvelope: structure and bounds only. No encryption or decrypt/restore implemented; the envelope check is not security/authentication. No actual user input permitted. Unknown versions fail closed; v1 initial identity-copy migration only; future version needs explicit tested migration and actual encrypted backup/restore.

## T03.00-QA / internal parallel slices
Five approved QA refinements are additive; pinned v1 contract files unchanged. [Rules and evidence](../docs/task03-qa-closure.md). Six states / seven fixture cases live in `qa/six-state-fixtures.json`. Internal references: `wave1.py` (projection), `chaos.py` (data reliability), `vault/crypto.mjs` (encrypted memory fixture only).
```sh
python3 -m unittest discover -v
node test_presentation.mjs
node test_qa_presentation.mjs
node test_vault_crypto.mjs
(cd ../task02 && python3 -m unittest discover -v)
```
Do not collect real personal data or claim browser persistence, source qualification, user comprehension, production security or release readiness.

## Browser customer slice
Run from task03 with Python 3.12:
```sh
python3 web_server.py --port 8765
```
Open http://127.0.0.1:8765/ in a local browser. Only synthetic example data; entered values are transient. Do not use any actual personal financial data or passphrase. Browser vault persists an encrypted synthetic fixture identifier only. It is not a customer dossier release.
```sh
python3 -m unittest discover -v
node test_presentation.mjs
node test_qa_presentation.mjs
node test_vault_crypto.mjs
(cd ../task02 && python3 -m unittest discover -v)
```
See [scope, controls and gates](../docs/task03-browser-slice.md).

Windows: open `START_WINDOWS.cmd` with Python 3.12 installed, then visit the printed loopback address in your own browser. If `ZoneInfoNotFoundError: Asia/Tehran` occurs, install the standard Python `tzdata` package first (`py -3 -m pip install tzdata`). No npm build or private account is required. Stop the local server with Ctrl+C. Browser acceptance tests additionally require Playwright and a working Chromium executable; see `vault/browser-verification.md`.

Current evidence: 156 Python individual checks and 85 Task02 regression checks passed; 5 Node transaction-model cases passed; three older Node scripts report 12 passing groups separately. Actual 13 browser cases were not executed (missing Chromium); customer testing not executed. [Machine-readable evidence](browser-slice-evidence.json). No G04–G09 or Wave 2 gate waiver.

Acceptance-only update: read [critical path](../docs/task03-gate-closure.md). The launcher passes 3 additional actual loopback/HTTP tests. Actual browser 15 defined, zero executed. Research harness is separate from runtime; use new unique output paths:
```sh
python acceptance/research_gate.py capture acceptance/new-capture.json
python acceptance/research_gate.py replay acceptance/new-replay.json
```
Actual archive results are non-production retrospective evidence. No Wave 2/new feature coding.

## Conditional wave 2 sandbox branch
See [release and evidence](../docs/task03-wave2-conditional.md). 21 fictional entry types; original sample remains. No real data, production, or acceptance claim. Main unchanged.

## Conditional dossier release (synthetic only)
Open the Persian dossier disclosure, unlock with a new test-only password, create a sample, save profile choices and fixed portfolio snapshots, then simulate an opt-in rate crossing. Inspect the journal and export encrypted backup. Restore into an empty dossier. Never use actual customer information. Separate old fixture vault remains available. Domain and transaction model: `node --test test_dossier.mjs test_browser_vault_model.mjs`; actual browser: `python -m unittest test_dossier_browser -v` (two cases; a skip is not a pass). The new journal is not production identity, immutable external audit, or a live alert system.

## Sibling repository evidence audit
See [six-repository comparison](../docs/sibling-repository-audit-2026-12-31.md). Reproduce the isolated audit with `python acceptance/repository_fund_audit.py /path/to/pinned-tsetmc05-checkout acceptance/new-audit.json`; original raw inputs remain in their source repository. Result never emits a live/canonical price, and does not change four-question UI or customer eligibility. Test: `python -m unittest test_repository_fund_audit -v`.
