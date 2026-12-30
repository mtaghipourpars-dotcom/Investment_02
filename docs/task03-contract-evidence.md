# T03.00 — contract freeze and verification
**Status: TECHNICAL CONTRACT IMPLEMENTED / LOCAL VERIFIED; independent acceptance pending.** Scope: approved Sandbox, not live/public/real-data deployment. Parent governance approval: 3750d465f374e4ba33aad49f6648ac96c7a1debe. User conditions recorded before coding in [parallel plan §§7–9](task03-feature-level-gates-proposal.md). Task02 unchanged and open. Exact source data/research capture retained and replayed; no new live source or rights assertion.

## WHAT / HOW / PROOF
| Requirement | Implementation | Evidence |
|---|---|---|
| C01 one canonical IRR integer | normalize_irr, qty/value_irr/total_irr; integer safe range, reject fractional quote, half-even rational valuation once | exact conversion, rounding/overflow/no-float negative tests; Node max-safe round trip |
| C02 UTC + market session + local calendar | four UTC instants, chronological validation and policy age; session separate from freshness/delivery; reference Intl Tehran Persian date | no look-ahead, invalid date, holiday-not-fresh, Nowruz Tehran boundary |
| C03 exact price/identity/provenance | source/revision, canonical asset registry, typed basis, receipt hash, mode and rights scope, quality status and anomaly | same revision conflict/idempotent retry, anomaly and missing suppression, type/price/unit mismatch |
| C04 both waves | assets cash/deposit, coins/gold, USD/EUR, USDT, property/vehicle, equities, ETF/open-end fund; separate NAV vs market price vs redemption; liquidity basis points 0–10000 with horizon/method/source or null | wave 1 and 2 fixture valuation; different rate types incompatible, no NAV on equity, no redemption price on ETF, no false FX/USDT equivalence |
| C05 version and backup contract | schema_version 1.0.0, strict shape/dispatch, bounded JSON no duplicate keys, envelope metadata salt/nonce/ciphertext/KDF bounds; migration identity copy, reject unknown | version, duplicate, size, malformed, altered algorithm/nonce tests; no crypto or recovery claim |
| C06 adapter boundary | DataAdapter read/fetch/normalize/validate/map/record; typed result no receipt, invalid, fetch failure; ledger and fixture | missing/invalid request/receipt, replay, consistency and negative tests |
| C07 data mode gate | authorized-market shape not permission; sandbox only fixture/explicit allowed research; no actual user valuation or production serving | blocked real data, fake rights, synthetic/research isolation, manual owner-scoping |
| C08 prior actual work preserved | NerkhAraResearchReplay consumes exact dated Task02 raw JSON and SHA, checks original known-at and normalized amount, no new network fetch | 3 stored actual observations replayed and compared, raw hash tamper rejected and before-known cut rejected; research not live |
| C09 machine contract | generated JSON Schema Draft 2020-12 + strict semantic checks | schema generation equality, both wave schema, version wrong/value string rejected |

## Tests and verification
- [26 Python contract test methods](../task03/contract-test-report.txt) PASS, including subcases; [4 actual Node presentation tests](../task03/presentation-test-report.txt) PASS.
- [85 pre-existing Task02 regression test methods](../task03/task02-regression-report.txt) PASS, no change to Task02 code or datasets.
- Total 115 test methods/checks across three runs. Ran locally by coordinator; no independent examiner signoff or new real client observation. No test result fabricated.
- [Manifest](../task03/contracts/contract-manifest.json) hashes frozen contract files exactly. Runtime is Python stdlib; external jsonschema is test-only. Version 1 accepts no unknown prior-version migration; future explicit migration fixtures required. Envelope is unauthenticated structure validation only, not encrypted storage. AES-GCM authentication/nonce generation/backup restoration and client XSS/analytics tests deferred to T03.05–06 before real data.
- T03.00 local technical completion, contract version frozen for subsequent **internal** coding; reviewer re-executes tests and verifies names/types/fixtures before any claim of independent acceptance. Scope change or breaking data change requires new version and compatibility/migration evidence. Actual market licensing, G04 two-source reliability, G05 historical model, G06 users, G07/G08 rights/legal, G09 operational security remain open.

## Next dependency
T03.01/02 may implement internal Wave 1 and synthetic chaos/fallback using this schema. T03.03–04 consume canonical records; real customer experiments require applicable G09. Wave 2 contract available but broad Wave 2 implementation after Wave 1 customer comprehension review. Task04 payment only after required gates. No elapsed-time roadmap or new external obligations created.
