# Investment_02 · Product experience & customer-value assurance (1.1 development)

## Product hypothesis, not a marketing claim

An Iranian individual investor should be able to move from *what changed?* to *what does it mean for my portfolio?* to *what evidence would justify acting or waiting?* in one workspace. The differentiation hypothesis is the closed evidence loop: market evidence → locally reconciled account ledger → direct/indirect exposure → user-set conditions → hypothetical stress → explicit decision or no-action → preserved initial evidence and later review. The investor—not the software—decides. Market inputs here are deterministic Iranian-market-shaped fixtures; the system does not execute or recommend trades.

The prior benchmark inventory in [global-benchmark-and-validation](global-benchmark-and-validation.md) and [master traceability](master-product-traceability.md) remains the research baseline; these sources support product inspiration, not proof of unique or superior features. Sharesight motivates consolidated records, Morningstar motivates fund look-through and comparison, TradingView motivates screening/monitoring, and Iranian tools motivate Persian UX, ETF NAV premium, IRR/toman, domestic asset classes and disclosure sensitivity. A comparative usability study against these tools has not taken place.

## Jobs to be done and evidence

| Journey | Customer task | Success criterion for local reference | Product value hypothesis |
|---|---|---|---|
| Start → understand | Sign in to fixture, set goal/risk/liquidity preferences, register or inspect account data; distinguish money contributed from gain | Saved profile and scoped ledger versions appear in same decision result; exact arithmetic (205,990 IRR portfolio, 5,990 IRR gain on 200,000 contributed in test fixture) | Less scattered information and fewer unit errors |
| Research → screen | Inspect market, compare fund price/NAV, set return/drawdown/premium constraints, retain unknowns | Transparent match/reason per criterion; F-B with missing return not marked match; no trade action | Time saved vs manually assembling comparable data |
| Portfolio → test | Trace holdings through funds, switch initial/corrected/stale source, select hypothetical weights and shock | Known 600 → 450 bps exposure for F-A at 30% weight; separately 2,000 bps unknown composition and 5,000 bps unallocated; stale NAV null and real ledger unchanged | Better understanding of hidden concentration and uncertainty |
| Monitor → review | Save watch, rule, thesis and explicit no-action; compare later evidence | Versioned durable records; alert states MATCH/NO_MATCH/UNKNOWN when evaluated against selected fixture; journal review does not overwrite initial evidence | Less repeated analysis and reduced hindsight bias |
| Pay → understand service | See plans and exact amount; simulate subscription before committing to actual funds | Existing synthetic checkout only; owner isolation and entitlement test retained; no bank instructions or real charges | Transparent willingness-to-pay testing without compromising portfolio advice |

## Capability bridge (33/33)

This matrix records local journey coverage separately from the prior 113-scenario matrix. `I` = connected local synthetic workflow, `P` = partial/fixture/legacy coverage (not full capability), `N` = not newly delivered. None is operationally accepted. Local implementation status is not a substitute for individual original scenario acceptance. The independent probe `v1/qa/product-experience-independent.test.mjs` measures the API journey, not human usability or live services.

| Capability | Journey / local outcome | Coverage | Remaining evidence or gap |
|---|---|---|---|
| A1 | ورود → scoped combined accounts and account selection | I | Real brokerage import/reconciliation and external comparison |
| A2 | market / decision diagnostics; change direction and breadth | P | True daily attribution, exchange calendar and actual feeds |
| A3 | hypothetical fund screening in signed-in workspace; legacy guest path | P | Truly guest-first decision journey and anonymous persistence policy |
| B1 | self-declared profile in live local decision context | I | Production identity, lifecycle/retention, profile-derived policy validation |
| C1 | local ledger events, legacy data-entry surfaces | P | Actual brokerage file reconciliation and duplicate controls across imports |
| C2 | image import prior specification only | N | Persian OCR/confidence and deletion testing |
| C3 | durable scoped portfolio event ledger drives analytics | I | Production datastore, migration, accountant validation |
| C4 | synthetic securities and integer IRR calculations | P | Canonical instrument master, real aliases and audited rial/toman conversion |
| D1 | portfolio allocation, concentrated position and missingness diagnostics | I | Validated asset/instrument risk classifications |
| D2 | net contributions, gain/loss, cost and reconciliation | P | Audited TWR/MWR, period comparison and corp actions |
| D3 | direct + disclosed weighted exposure; unknown/unallocated separately | I | Real recursive holdings with multi-level cycles and leverage rules |
| D4 | same-period synthetic market return vs inflation, FX, gold (not portfolio TWR) | P | Licensed actual inflation, FX, gold and exchange benchmarks; genuine portfolio return |
| D5 | illustrative exit days with assumed 10% participation in synthetic turnover | P | Bid/ask, suspensions, queues, exit costs and capacity validation |
| D6 | no integrated hedge/option calculation | N | Contract multipliers, maturity, premiums and settlement validation |
| D7 | local shock/scenario, non-mutating compared to real ledger | I | Empirical shocks, asset models and independently verified scenarios |
| E1 | provenance, known-at and source version; stale fail-closed | I | Live quality controls, vendor rights, retention and telemetry |
| E2 | fixture market price/NAV/premium and missing state | I | Real fund series and NAV timestamps/share classes |
| E3 | versioned synthetic issuer report and original/corrected line delta (not Codal) | P | Actual auditable Codal report ingestion, line citations and corrections |
| E4 | known-count breadth, unknown count and asset-class board | P | Actual market sessions, buyer/seller flows, queue and closing measures |
| E5 | synthetic price trend | P | Timestamped adjusted historical series and corporate actions |
| E6 | two synthetic leveraged fund disclosure versions with quantity/weight delta; neither proves trade | P | Change history of actual leveraged-fund disclosures and weights |
| E7 | explicit initial/corrected/stale and preserved original journal evidence | I | Historical data ingestion and general bitemporal queries |
| F1 | same-period/group fixture comparison only where metrics are present | P | True comparison cohort methodology, fees/liquidity/overlap |
| F2 | user-set thresholds with PASS/FAIL/UNKNOWN | I | Real asset universe, advanced filters and live performance |
| F3 | no integrated narrative-source monitoring | N | Multi-source deduplication, credibility, citations and Persian corpus |
| F4 | initial/corrected fixture comparison is not historical replay | N | Historical time-wise replay, no hindsight, transaction friction |
| G1 | durable user rule, on-demand fixture evaluation | I | Scheduled delivery, consent/quiet hours, retries and reliability |
| G2 | revision diagnostics only, no Codal impact chain | P | Actual event-to-holding linked impact and notifications |
| H1 | user thesis/action, trusted source fixture evidence, versioned persistent history | I | Full immutable context snapshot (profile, ledger, source/evidence digest), retention |
| H2 | one immutable later review, numerical delta and outcome/note | I | Horizon/calendar/outcome denominators and measured learning impact |
| I1 | rule reasons, known/unknown explanations, evidence for/against | P | Comprehension testing, complete glossary and accessibility |
| J1 | preserved subscription/payment simulator | P | Real PSP contract, eligibility policy, settlement reconciliation and pricing research |
| K1 | deterministic rule-grounded evidence, no trade, insufficient-data response | P | Research corpus, citation validation, independent AI factuality and abstention evaluation |

## Customer acceptance gates (not yet run with real customers)

Recruit 12–18 opt-in participants in three cohorts (beginner ETF saver, active equity/fund investor, multi-account investor); balanced phone and desktop usage. Use identical synthetic tasks across this workspace and existing alternatives or participants' own current manual process. Obtain consent; collect anonymized timings and task results, not holdings/identity/bank details. Randomize baseline/task order to reduce learning bias. Do not infer investment suitability from self-declared profile.

Pre-register target thresholds before testing: 90% complete portfolio synthesis in under 3 minutes with 0 critical IRR/toman errors; 85% complete known/unknown exposure task and distinguish all three denominators; 90% correctly label a stale value as unavailable (not zero); 80% successfully create and revisit a decision record within 2 minutes each; 90% understand that a shock is hypothetical and no order occurs. Target at least 20% lower median task time than baseline on two comparable tasks without increasing critical errors. Record distribution, failures and sample size; report real results only after study. Repeat with keyboard navigation, 320px mobile viewport, Persian input and screen-reader labels. Validate pricing separately with stated willingness and actual opt-in conversion; do not treat simulated orders as revenue. Fail any operational release if participants mistake a fixture for live data, mistake hypothetical results for forecasts, or can access another investor's record.

## Assurance boundary

The new product surface and deterministic API are useful for controlled local demonstration. They do not prove live Iranian market coverage, customer preference, comparability with commercial products, production security/concurrency, licensed data, real payments or investment outcomes. Preserve original artifacts and original scenario matrix; do not relabel all 33 functionality requirements as accepted. Browser/rendering checks, production load and field study remain separate evidence requirements.

### Independent verification of this slice

Run from the repository root: `node --test v1/qa/product-experience-independent.test.mjs` (Node 24.24.0, local loopback and temporary SQLite files). On the 2026-12-29 development run: **7/7 Node tests passed**, including six named journey subtests: authenticated Persian studio assets/legacy and CSRF guard; exact integrated profile/ledger and account/tenant isolation; screening/revised data/stress/relative returns/liquidity and preserved ledger; watch/alert-rule/journal plus authorized immutable review and three-state alert evaluation; ten Studio sections rendered by the served JavaScript against real authenticated HTTP payloads in a minimal DOM shim (33 matrix rows); and restart recovery. This is actual HTTP protocol testing with independent expected arithmetic plus a lightweight JavaScript renderer check, not graphical browser interaction testing. The runner does not launch a graphical browser. The installed Chromium launcher in the test environment pointed to a missing executable, so browser rendering, keyboard, mobile and assistive-technology checks are explicitly unverified.

Coverage classification: 13 integrated local synthetic, 16 partial/legacy/fixture, 4 not newly delivered (33 total). These categories describe the product experience bridge, not the original matrix's acceptance status or a percent of completed production scope.
