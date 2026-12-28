# Comprehensive Product Audit & Validation — Prototype v3
Date: 2026-12-28 · owner-approved audit phase · Status: **prototype acceptance PARTIAL; product architecture gate OPEN; NOT production-ready**.

## Scope and evidence
Baseline main commit [00b62a2](https://github.com/mtaghipourpars-dotcom/Investment_02/commit/00b62a2da5bb148af791643148ae26cfb15e3e6c), prototype Git blob `3b6c389cbac252818b85d1cdea9d373240cb6079` verified by git hash-object. Three independent parallel AI review workstreams: product architecture/requirements, QA, risk/commercial/financial review. Orchestrator reconciled findings. These reviewers are task-specific AI agents, not an external certification team. The audit makes no new product scope, tech-stack, legal, licensing, or release approval. No application behavior changed.

Evidence: [functional catalogue](features-and-functions.md), [demo attribution/coverage](demo-coverage.md), [UX](ux-architecture.md), [architecture rc.1](integrated-product-architecture.md), [NFR](non-functional-requirements.md), [roadmap](roadmap.md), [competitor evidence](competitive-research/iran-landscape.md), [four local workflow studies](competitive-research/iran-four-teardown.md), [legacy audit](asset-audit.md), [prototype](../prototype/index.html), [decision log](decision-log.md), and issues [#1](https://github.com/mtaghipourpars-dotcom/Investment_02/issues/1), [#2](https://github.com/mtaghipourpars-dotcom/Investment_02/issues/2), [#3](https://github.com/mtaghipourpars-dotcom/Investment_02/issues/3).

- Exact 33 distinct IDs in catalogue, attribution and UI registry; 11 modules, eight main destinations. 16 priority 0, 13 priority 1, 4 priority 2. Priority is release hypothesis, not implementation status.
- Prototype is one standalone HTML/JS file, synthetic data and RAM state. No backend, DB, live market, OCR, LLM runtime, actual subscriptions, auth or CI. At baseline, main is unprotected and latest commit unsigned; Actions runs zero. Public repo: never store real portfolio, credentials or private customer data.
- Browser attempt failed because installed Chromium wrapper lacked executable target, Playwright cache absent. No current real-browser/E2E/accessibility/mobile acceptance. Node v24.24.0 executed exact HTML script using minimal DOM stub, not a real browser; test run 20 cases, 19 PASS/1 FAIL. PASS only for named assertion and fixture, not complete feature acceptance. Static checks do not prove execution. No external provider tests, load test, penetration test or regulatory/customer test performed.
- Prior docs describe first-version browser checks; do not treat as new v3 verification. Signed-in competitor workflows remain unverified; 43 rows reviewed public-source, only Fundbase guest flow explicitly exercised.

## 1. Capability-by-capability traceability and acceptance gaps
Every existing ID reviewed individually against functional catalogue, UX and prototype. "Interactive sample" means restricted synthetic workflow, not product completion. "Fixture" is static or explanatory example. "Defect" means a demonstrated contract inconsistency. All 33 full product acceptance gates remain NOT ACCEPTED (missing implementation and/or evidence). Full positive/negative acceptance tests below are requirements for a future implemented slice, not results.

| ID | Priority | Prototype state | Observed implementation | Required acceptance test / gap | Product gate |
|---|---:|---|---|---|---|
| A1 | 0 | interactive | Account select / sample totals; no shared scope or saved workspace. | Multiple accounts, no double count, same scope across D/F/H; retain selection. | Not accepted operationally |
| A2 | 0 | interactive | Home graph ranges and asset detail; no class/industry causal chain. | Drilldown and return preserve filters; unknown price explicitly shown. | Not accepted operationally |
| A3 | 0 | interactive | Two fixed funds, total/relative mode and invalid-input guard. | 30+20 → 50% coverage, 60/40; relative, zero, negative, >100; explicit save; no ledger writes. | Not accepted operationally |
| B1 | 0 | interactive / defect | Horizon and cap; cap accepts 100 while screen input max=25. | Same validated range across profile & filters; version profile; separate tenant data. | Not accepted operationally |
| C1 | 0 | interactive sample | Single hardcoded deposit reconciliation; imported flag. | Real CSV/XLSX mapping, errors, duplicate batch, preview, confirm, rollback. | Not accepted operationally |
| C2 | 2 | simulation | Editable amount from predefined image example; no OCR. | Consent, confidence, confirm before event, deletion retention and malicious inputs. | Not accepted operationally |
| C3 | 0 | fixture | Fixed movement table; no transaction engine. | Internal transfer neutral; chronological buys/sells, splits, fees and dividends once. | Not accepted operationally |
| C4 | 0 | interactive sample | One rial-to-toman conversion; no instrument master. | 1,000 toman=10,000 rial; exact decimal rules; dated manual prices and asset classes. | Not accepted operationally |
| D1 | 0 | fixture | Fixed weights and concentration; no missing-price processing. | Missing price never zero; explicit denominator, coverage and scope. | Not accepted operationally |
| D2 | 0 | fixture | Fixed 90m growth, 20m deposit and 70m gain; arithmetic coherent. | Ledger-based TWR/MWR, realized/unrealized, distributions and no gain from deposit. | Not accepted operationally |
| D3 | 0 | interactive sample | 18% initial and 16.5% revised exposures are fixed cases. | Test direct/indirect with missing, nested/cyclic holdings and dated constituent coverage. | Not accepted operationally |
| D4 | 1 | fixture | Fixed benchmark and inflation arithmetic. | Aligned periods; real return (1.20/1.25)-1=-4%; distribution, gold and FX methodology. | Not accepted operationally |
| D5 | 1 | interactive sample | Stale/halt/limited-depth sample; no execution model. | Unknown exit at halt, missing quote; liquidity/queue scenario with market constraints. | Not accepted operationally |
| D6 | 2 | interactive sample | Single expiry protective put payoff and price slider. | Fees, multiplier, qty, chain and expiry; no orders; scenarios do not mutate ledger. | Not accepted operationally |
| D7 | 1 | interactive sample | Isolated weight slider with concentration only. | No real ledger or alert mutation; weight sum, coverage, liquidity and risk comparison. | Not accepted operationally |
| E1 | 0 | interactive sample | Demo and stale labels; no versioned data contract. | Provider cut, no silent fallback; source/effective/publication/retrieval times per item. | Not accepted operationally |
| E2 | 0 | interactive sample | 102/100 NAV example, stale-time suppression. | 105/100=5%; zero/mismatched time invalid; unit class/AUM/disclosure date. | Not accepted operationally |
| E3 | 1 | fixture | Financial report and revised holding sample; no filing link. | Retrieve original and correction, source row, audit flag, period and scale. | Not accepted operationally |
| E4 | 1 | fixture | Fixed breadth/flow/queues; no calculation. | Show coverage/formula, zero denominator and close vs last quote. | Not accepted operationally |
| E5 | 1 | interactive sample | Toggle two sample chart paths. | Adjusted and raw data with event/closed candle and consistent legend. | Not accepted operationally |
| E6 | 1 | fixture | Two disclosures with fixed quantity and changed weight. | Weight not trade; compare quantities, price, publication interval and units. | Not accepted operationally |
| E7 | 0 | interactive sample | Boolean revision updates several screens, not immutable source store. | As-of cutoff, immutable original, correction/source IDs, dedup & effective time. | Not accepted operationally |
| F1 | 0 | interactive sample | Common period fixed equity funds; no group/time validation. | Compare same period/group, costs/liquidity and warnings for partial/noncomparable. | Not accepted operationally |
| F2 | 1 | interactive / defect | Two filters; profile cap slider mismatch; no unknown or saved rules. | Multi-condition, unknown excluded, persisted/consistent rule and reasons. | Not accepted operationally |
| F3 | 2 | fixture | One repeated-news example, no clustering engine. | Three reprints same source = one independent evidence; link counterevidence. | Not accepted operationally |
| F4 | 2 | interactive sample | Filters fixed historical snapshot; no backtesting. | Point-in-time only, no look-ahead, survivorship, fees, liquidity and no assumed fills. | Not accepted operationally |
| G1 | 1 | interactive sample | Rule threshold crossing and simple dedup; stale/halt guard. | No duplicate while condition persists; stale not trigger; time/channel/quiet hours/log. | Not accepted operationally |
| G2 | 1 | interactive sample | One correction impact sample; no generalized dedup/event graph. | One event per rule/revision/scope with all paths. | Not accepted operationally |
| H1 | 0 | interactive sample | No-action choice and text notes in RAM; no timestamps/versioned evidence. | Immutable decision snapshot, explicit thesis/counterevidence/falsifier and review date. | Not accepted operationally |
| H2 | 1 | interactive sample | Review checkbox and static correction outcome. | Outcome definition, time horizon and sample sizes, no overwriting original. | Not accepted operationally |
| I1 | 0 | fixture | Worked exposure formula; not all metrics explained. | Recompute each metric with denominator, method, data and uncertainty shown. | Not accepted operationally |
| J1 | 1 | interactive sample | Plan toggle without real entitlement, billing or export. | Expiry preserves history/export and safety warnings; tenant checks. | Not accepted operationally |
| K1 | 1 | interactive sample | Rule-based synthesis only, no LLM. | Authorized evidence, calculation source, abstention, prompt injection and no order tools. | Not accepted operationally |

## 2. Reproducible executed regression baseline
Run from repository root with Node 24 (no npm install):
```sh
node qa/prototype-v3-smoke.cjs prototype/index.html
```
Exit 1 is expected for this baseline due to T07. Keep known failure visible (do not skip it). See [runner](../qa/prototype-v3-smoke.cjs) and [recorded result](../qa/results/prototype-v3-00b62a2.json). VM stub does not model actual rendering, browser range clamping, security or persistence; some tests call JS functions directly. Browser launch failed; repeat E2E when a real browser is available, using input/click navigation, not VM-only callbacks.

| Case | ID / scope | Executed assertion | Result |
|---|---|---|---|
| T01 | A1–K1 | Script parses and startup executes in DOM stub | PASS |
| T02 | A1–K1 | Catalogue 33 unique IDs and valid routes; 8 destinations | PASS |
| T03 | A1 | Account values 625/625m and rows per account | PASS |
| T04 | A2 | Chart periods change labels and synthetic series | PASS |
| T05 | A3 | Whole portfolio weights 30/20: relative 60/40 and unknown 50 | PASS |
| T06 | A3 | Relative mode and zero/negative/over-100/empty rejection | PASS |
| T07 | B1/F2 | Profile accepts limit beyond range of screener (contract consistency) | FAIL |
| T08 | C1/C2/C4 | Duplicate sample reconciliation and unit conversion | PASS |
| T09 | D2/D4 | Displayed numerical examples reconcile independently | PASS |
| T10 | D3/E7 | Original/revised exposure examples | PASS |
| T11 | D7 | Scenario endpoints and original 18% fixture unaltered | PASS |
| T12 | D6 | Payoff at 20,90,160 simulated | PASS |
| T13 | D5/E1/E2 | Stale market/halted NAV and alert fail-closed message | PASS |
| T14 | E3/E4/E6/F3 | Static fixture sections present, not real data sources | PASS |
| T15 | E5 | Adjusted chart differs visually at markup level | PASS |
| T16 | G2/H2/E7 | Revision propagates to market alert and review | PASS |
| T17 | F2/F4/K1 | Current/historical filter and synthetic text linked | PASS |
| T18 | G1 | Rule threshold, duplicate, simulated trigger and delete | PASS |
| T19 | H1/H2 | Notes use textContent, saved note, mark-reviewed callback | PASS |
| T20 | J1 | Plan toggle leaves session notes unchanged | PASS |

Independent financial fixture checks: holdings 100% and 1,250m toman, 625m each account; 1,160+20+10+62−2=1,250m; gain 70m / 1,180m=5.9322%; real return (1+.059322)/(1+.02)−1 =3.855%; 10+30×.2+10×.2=18%, revised 10+30×.15+10×.2=16.5%; scenario exposure 12+n/5 for fixed unlevered fixture; single protective put payoff max(spot,90)−104 at expiration without fees. These are sample arithmetic checks, not verification of accounting or real-world data.

## 3. Integrated journey regression / contracts (proposed full-slice acceptance)
| Journey | Flow / IDs | Verified sample | Remaining pass criterion |
|---|---|---|---|
| J01 guest | A3→E1/E7→D3→F1→I1/H1 | T05/06 denominator and invalid input; notes sample T19 | Partial holdings & unknown coverage; explicit save only; no real ledger write; cross-page scope/denominator stable |
| J02 account portfolio | B1/A1→C1/C3/C4→D1/D2/D3→E2/F1→H1 | T03/T08 account totals, conversion and one deposit; T09/10 fixtures | Scoped multi-account totals; import twice/rollback; internal transfer neutral; chronological P&L/TWR/MWR; no missing price as zero; retain scope and original snapshots |
| J03 disclosure revision | E3/E7→D3/G2→H1/H2 | T10/T16 18→16.5% and current correction propagates to alert/review | Immutable source versions, effective/published/retrieved time; replay original as-of; dedup by revision/scope; earlier notes unchanged; explicit snapshot labels on all pages |
| J04 research monitor | B1→F2→F4→G1→K1→H1/H2 | T07 FAILED range contract; T13/T17/T18 synthetic gates/filter/alerts | Single bounded profile rule; unknown excluded; no future data; source IDs; quiet hours/dedup/no stale trigger; no order path |
| J05 risk sandbox | D5/D6/D7→H1 | T11/T12/T13 sample scenario and no baseline change | Compare same scope/method/coverage; liquidity and option lots/fees; no updates to real ledger, live alert or order |
| J06 account/plan | B1/J1→all | T20 notes stay in same session after plan toggle | Two-tenant negative tests; expiry/export/history; safety warnings outside paid entitlements; revocation/consent |

## 4. Prioritized remediation register
Severity is distinct from feature priority. Do not silently promote P1/P2 based on demo visibility.
| ID | Severity / kind | Finding and evidence | Required corrective action and acceptance |
|---|---|---|---|
| AUD-01 | High / confirmed defect | B1/F2: profile()/pref() accepts 0–100; discover() range max 25; T07 emits max="25" value="100". Actual browser clamping not measured. | Single agreed numeric domain in profile/filter UI and validation; regression for 0,25,26,100 and invalid inputs; rerun T07 and real-browser E2E. No unapproved product behavior change. |
| AUD-02 | High / integration gap | A1 selects account, downstream portfolio analytics are fixed whole-portfolio figures (clearly labelled); not a shared scoped pipeline. | Define scope context and distinguish whole vs subset consistently; verify no double count, filter/nav persistence, identical scope between D/E/F/H; retain intended whole-portfolio views with explicit scope. |
| AUD-03 | High / data contract | E7/G2/H2 boolean revision and fixed 7 Dey Home/Risk vs correction 8 Dey elsewhere; intentional fixture in UX, not itself a proven bug. | Explicit snapshot label and immutable correction/source/version/time IDs across views; as-of/unknown coverage; prove no overwrite of H1 and one alert per change/scope. |
| AUD-04 | Release blocker / financial | C1–D4 mock data, no authoritative ledger/calculation engine; D5/D6/F4 simulation assumptions. | Deterministic reference oracle, chronological events, unit/decimal and corporate actions; missing values, overflow, zero denominators and transfer/fee tests; independent reconciliation. |
| AUD-05 | Release blocker / data rights | No live provider validation, licenses, timestamps or historic coverage. Legacy evidence 199 tests/10,227 rows dated 2026-11-12, no live TSETMC/BrsApi certification. | Verify provider contract, rights, real coverage & outages, rate limits, point-in-time integrity and provenance; no fallback to invented prices. |
| AUD-06 | Release blocker / security/scale | No auth/persistence/CI, main unprotected, no production safety evidence; innerHTML/inline handlers are not acceptable for uncontrolled provider/imported text. Notes use textContent in sample. | ARCH-01: tenant/actor authorization matrix, threat model, trusted input handling/encoding, logs/redaction, secret scanning/branch protection proposal, secure release gates, backup/restore. Build realistic mixed workload for 1,000 concurrent authenticated users; agree SLOs before test. |
| AUD-07 | Release blocker / agent safety | K1 rule-generated output, no LLM tool authorization or evidence retrieval; no order executor present. | Model tools read-only, scoped data evidence and abstention, deterministic financial arithmetic, injection/cross-tenant adversarial tests, forbid trade writes. Legal review before personalized action recommendations, no custody/execution. |
| AUD-08 | High / portfolio memory & entitlement | H1/J1 in RAM, no durable decision version, subscription/expiry/export or consent. | Versioned profile, immutable decision artifact and entitlement preserves safety warnings and history under expiry; test tenant boundaries. |
| AUD-09 | Architecture gate / commercial | Desk research 43 products; no recorded interviews, paid offer outcome or validated unit economics. | Market test in section 5; update evidence register, validate rights and customer value before freezing rc.1. |
| AUD-10 | High / QA evidence | Current browser run blocked; 20 VM tests not E2E or completeness. | Real-browser desktop/mobile/accessibility; per-ID fixtures & positive/negative cases; repeat integrated journeys; keep failed case visible; record versioned results. |

## 5. Commercial validation, security and owner gates
- Do not claim competitor parity. Validate remaining signed-in workflows using identical synthetic test data; use authorized access only. Test guest-first vs manual/CSV import for time-constrained multi-asset investors. Target segment is a hypothesis.
- Follow existing roadmap: 12–20 interviews, observe ≥8 task completions. Proposed criterion from local workflow document: ≥7/8 distinguish total from selected denominator; zero unauthorized ledger writes. Measure time, errors, repeat-use behaviour, actual paid-offer acceptance rather than stated interest. No conversion/price fabricated. Measure revenue in toman and per-paying-user cost of data rights, hosting, AI, support and acquisition; record results before deciding scope.
- Security test packs: anonymous/guest cannot write real ledger; cross-user GET/POST/IDOR negative tests; MFA/revocation for admin; import file type/size/formula and untrusted text; retention/export/deletion; source prompt injection/tool denial; cache/report isolation; logs/redaction and restore; independently reviewed threat model and realistic 1,000-user load test. These are future tests, not evidence.
- Legal gate: obtain qualified review of intended features and right to use data; no order, custody or uncontrolled personalized advice. Scope of public product not approved by this audit.
- Preserve rc.1 until evidence meets architecture section 9 (customer value, data rights, module contracts, user journeys, release slices and owner approval). No technical stack selected or major implementation authorized. Issues #1–#3 remain open.

## 6. Repeatable audit playbook and next bounded work
1. Pin HEAD, source blob and functional catalogue; compare IDs/priority/routes. Keep repo unchanged during independent analysis.
2. Run local deterministic fixture regression, negative inputs and cross-module cases; record environment, command, status, artifact and exact commit. For browser failure mark BLOCKED, never claim E2E.
3. Reconcile all 33 acceptance rows, mark static/interactive/confirmed defect/release gap; trace evidence and required next tests. Do not infer completion from coverage.
4. Execute AUD-01 correction in a bounded change with no unrelated UX/features; add scope/snapshot clarification for AUD-02/03 only after review; rerun VM and browser regression. Keep baseline report immutable.
5. Formalize domain contracts (tenant/account/instrument/source/revision IDs, as-of, coverage, metric method/version, actor, entitlement, ledger vs scenario and event dedup) and test 16 priority-0 candidates with customers; legal/data gates first.
6. Owner decides product architecture release slice after evidence; only then ARCH-01 detailed technical proposal including security and capacity. No production go-live until independently verified.
