# Executable Functional Reference Model — Slice 1 v0.1
**Date:** 2026-12-28 · **Status:** first executable behavioral slice, scoped tests pass; no product acceptance or architecture freeze. Baseline [314e05e](https://github.com/mtaghipourpars-dotcom/Investment_02/commit/314e05ed2873eafd9f33bee26e82cf3faa79bdb7). Follows [WHAT/HOW/PROOF specifications](../docs/capability-specs/README.md), [acceptance case catalogue](../qa/acceptance/capability-cases-v1.json), [golden examples](../qa/acceptance/golden-v1.json), and [prior audit](../docs/product-audit-v3.md).

The purpose is to replace fixture-only screen logic with executable, deterministic domain behavior in a **technology-neutral functional experiment**. Node CommonJS was selected solely to reuse the existing dependency-free QA runtime, not as the product stack. All state is volatile and synthetic; no production API, database, network, UI, provider, credentials or trading path. Existing V3 prototype untouched. No proprietary or real market/investor data. No full coverage of 33 capabilities or 121 planned acceptance scenarios is claimed.

## Run
From repository root, Node 24 (no dependencies):
```sh
node reference-model/test.cjs
node reference-model/demo.cjs
```
The first command actually invokes [core behavior](core.cjs) and compares outcomes to independent concrete expected values rather than invoking the prior example-oracle checker. Nonzero exit on failure. The second runs a readable synthetic demonstration of account transfer/idempotency, external flow vs profit, guest denominator and two as-of holdings versions with preserved decision evidence. Its exposure is a separately labelled hypothetical scenario, not the cash-only portfolio in that demonstration. Actual scope-led exposure is additionally covered by REF-27. Recorded [test result](results/slice-v1.json), [demo result](results/demo-v1.json), [synthetic fixture](fixtures/slice-v1.json). Source/fixture/runner SHA-256 recorded in the test result.

## Implemented scope and traceability
27 scoped executable assertions passed on Node v24.24.0, 0 failed. 38 existing individual test IDs and three integrated journey IDs are referenced (41 valid links checked against manifest); 14 capabilities touched in whole or part. **Links are not a claim that the full acceptance requirement passed**. All 121 official product/journey tests remain NOT RUN pending implementation and explicit scope acceptance; previous 27 reference-oracle/metadata checks and older V3 19/20 remain separate evidence.

| Capability | Executable behavior in this slice | Remaining limitations |
|---|---|---|
| A1 | logical actor/account scope, unique account aggregation | no saved view/watchlist, UI or actual auth |
| A2 | isolate cashflow from value change | no daily attribution by sector/symbol or drilldown |
| A3 | guest whole/relative denominators, invalid input and no durable writes | no UI, consent/persistence path or real candidate fund selection |
| B1 | injected synthetic actor scope and account authorization | no real identity, profile versions/consent lifecycle, B1/F2 AUD-01 remains open |
| C1 | structured-row normalize/preview/reject/commit atomicity; event-level duplicates/conflicts | no CSV/XLSX parsing, persisted batch identity/reconciliation, reversal or file security |
| C3 | append events in RAM, chronological rebuild, paired cash transfer, dividend, fee, buy/sell, unsupported negative cash/oversell rejected | no corporate actions, reversal, fractional quantity/FX, durable transactions/concurrent writes |
| C4 | known instrument IDs, integer IRR/toman normalization | no instrument alias history, FX, manual valuation, quantity scale beyond whole units |
| D1 | known valuation, logical scope, exact amount and explicit known-only weight denominator, missing/stale unknown | no full quality policy/market/source coverage, concentration and attribution |
| D2 | value change less external flow, exact rational FIFO example, realized/basis, supplied TWR segments | no final approved cost basis policy, MWR/XIRR, automatic TWR segments, total unrealized P&L across asset classes |
| D3 | direct/indirect recursive exposure through versioned holdings; partial composition, cycles, scope-driven weights with cash separate | no leverage/multi-class cross source, data licensing or market-specific modeling |
| E1 | synthetic source metadata, timestamps, quality/conflict, explicit test maxAge/no fallback | source contract and rights actual, source priority/TTL/market sessions pending |
| E2 | strict aligned price/NAV/share class and quality, nonpositive NAV rejection | no AUM/metadata/complete fund class policy; strict time equality test candidate |
| E7 | immutable synthetic corrections, source conflict, as-of publication AND retrieval, idempotency | no market-public alternative mode/source revision infrastructure |
| H1 | no-action/review decision and private immutable copy, scope matches evidence; tenant check | no durable journal, real profile/consent, falsifier/review metadata, source authenticity, rich security |

### Integrated journeys exercised in part
- J01: guest weights → versioned fund holdings → exposure. F1 comparison, explicit durable consent and customer UX not yet implemented.
- J02: accounts → import/ledger → scope → valuation/performance, duplicate and external/internal flow controls. Full CSV, profile and UI not implemented.
- J03: scoped ledger with sample holdings/quotes → D3 direct/indirect weight → E7 correction with as-of timestamps → H1 maintains original snapshot. G2/G1 alert event/delivery not yet implemented.
- J04–J08: not implemented as full journeys.

## Behavioral choices and invariants
- Known fixture accounts and instruments; authorization is a logical check against injected actor context, not a credential verifier. Private class state; method returns copies or summary counts. Test harness/fixture author trusted; not a security boundary or multi-tenant service.
- Monetary values exact integer IRR strings using BigInt, whole quantities only, nonnegative cash and holdings; ratio calculations use rational BigInt, display percentages to up to 9 decimal places. FIFO is a **candidate test method solely for DATA-01**, no final Iranian tax/accounting policy assertion. Trade fees included in basis/net proceeds once; fee totals informational. No negative cash, margin, short, FX, fractional unit, corporate actions in slice. No fabricated zero for missing prices.
- Duplicate event identity account+tenant+externalRef; semantic equality ignores ingestion recordedAt and event ID, but compares business fields including effective time, sequence, and amounts. Conflicts rejected; batch preview non-mutating and commit all valid or none. Chronological replay effectiveAt/sequence/id with recordedAt cutoff; no true database transaction isolation.
- Source records only synthetic-fixture rights; versions keyed by source/instrument/share class/kind/effective time. Correction branches/conflicting sources rejected or unavailable; source timestamps must be explicit timezone. Query filters effective time and available-to-system published/retrieved time separately. Test freshness maxAge is provided explicitly, no default SLA. Missing/stale/invalid/conflict -> unknown. NAV comparison exact as-of time equality, candidate pending policy.
- Exposure uses unlevered whole weights, explicit unknown, recursion cycle stops, known cash in actual scoped valuation not unknown. If scope valuation incomplete/zero, absolute exposure unavailable. Corrections can recompute as-of with later knownAt while earlier stored decision remains immutable. No scenario or calculation writes ledger.
- Test fixture data not actual assets/customer. Real data/provider and customer validation, security threat model, role/auth isolation, browser, accessibility, load 1000 users, legal/data rights and technical deployment all remain open.

## Actual demonstrated outcomes
- 1000 toman = 10000 IRR; 30/20 whole guest coverage 50, selected 60/40, unknown 50.
- Opening A=100, B=30; transfer 20 A→B => 80 and 50; combined 130 unchanged. Duplicate zero, deposit20 gives 150 and profit0. Partial scope accounts for transfer as external flow.
- Chronological FIFO candidate sells 12 shares from lots 10×10 and 10×20 at 25 => realized160, remaining basis160. Fractional fee basis handled exactly as rational, not rounded.
- Missing price leaves known value 60, total unknown. P&L abstains. Example TWR independent inputs produces 21%.
- Quote105/NAV100 aligned => premium5%; zero/mismatch/stale unavailable.
- Scope holdings (10% direct, 30% and 10% funds, 50% cash) => 18% exposure; correction 15% first fund ->16.5% once eligible; stored 18% remains. Missing fund composition yields unknown, nested cycle stops. Evidence scope mismatch denied.

## Next bounded increments (proposed)
1. Close the P0 portfolio reference gaps: independently validate ledger reversal/corporate actions and amount/precision policy; structured imports and real file-parser safety; TWR automatic segmentation and MWR failure semantics; profile/consent scope, AUD-01 range consistency and representation; F1 comparison, I1 metric definitions, H1 durable-contract metadata (still model state, not production database).
2. Extend contract-level research/monitoring paths (F2, G1/G2, E3/E4/E5, H2), verify as-of source correction idempotent alert and full journeys. Extend P1/P2 only with explicit slice dependency and user evidence. Do not select technical deployment or build broad backend.
3. Execute acceptance cases on the actual behavioral model where all criteria exist, documenting exact scope, data hash, expected vs actual and defects. Representative authorized Iranian data (DATA-02) and customer validation follow; no architecture freeze simply from synthetic reference tests.

## Functional dependency map
[View the functional core and dependency map (PNG)](../docs/diagrams/functional-core-dependencies.png). Snapshot of the 33-capability catalogue, 125 dependency references and first executable behavioral slice at `7f07aee`. Green identifies partial or whole behavior exercised in scoped tests, not acceptance. DEP rows reproduce catalogue dependency identifiers; overview arrows summarize logical flow, not deployment architecture. Regenerate this snapshot with `python docs/diagrams/render-functional-core.py` (Pillow with RAQM; Noto Sans and Noto Sans Arabic system fonts). The generator intentionally checks snapshot counts and needs review if the catalogue or scope changes.
