# Agent Operating Pilot — Investment_02

**Version:** 0.1  
**Date:** 2026-12-25  
**Status:** Pilot opened; static source audit in progress; runtime validation pending  
**Company standard:** [Company Operating System](https://github.com/mtaghipourpars-dotcom/Company/blob/main/03-operations/company-operating-system.md)  
**Work item:** [PILOT-01 — Audit reusable assets for the Portfolio Intelligence demo](https://github.com/mtaghipourpars-dotcom/Investment_02/issues/1)

## 1. Pilot objective

Prove a repeatable collaboration workflow in which the Owner sets direction and approves material decisions, while ChatGPT coordinates bounded specialist work, checks evidence, records outputs and reports exceptions.

The first product workflow is the **Portfolio Intelligence demo**, consistent with the approved roadmap. This pilot does not change the product's self-directed investing model and does not authorize personalized buy/sell/hold advice, order execution, custody or discretionary management.

The pilot begins with a source and asset audit because the active product repository currently contains product documentation only. Reuse must be evidence-led; no legacy code is copied merely because it exists.

## 2. Current repository baseline

### Active product repository

mtaghipourpars-dotcom/Investment_02 (default branch: main).

The current root tree contains:
- README.md
- docs/

No application source tree, package manifest, Python dependency manifest or GitHub Actions workflow was found in the current root tree. Therefore there is no build or test suite in this active repository to claim as passing.

Latest commit observed during this review: [70a5a71](https://github.com/mtaghipourpars-dotcom/Investment_02/commit/70a5a71e6cc68b7a39f97ef2b609cc5de8c5383b).

### Reference repository A — previous Investment application

mtaghipourpars-dotcom/Investment is a historical/technical reference, not the active product source of truth.

Latest commit observed: [cd5c0b9](https://github.com/mtaghipourpars-dotcom/Investment/commit/cd5c0b9cf1e9e88f2180a59dcd58f19585d62a6d).

Observed stack and assets:
- Next.js 14.2.5, React 18.3.1, TypeScript 5.4.5 and Firebase.
- Portfolio UI at app/portfolio/page.tsx and API at app/api/portfolio/route.ts.
- Asset catalog, market-data adapters, risk engine and authentication/access-control modules under lib/.
- Existing UI and workflows provide useful reference material, but they are not approved for direct migration.

Static findings requiring remediation or exclusion before reuse:
1. lib/db.ts explicitly implements an in-memory mock store; operational records reset when the runtime restarts.
2. The same file initializes a legacy test administrator with a fixed password. Remove the credential path and verify no production path can use it; do not carry it into the active product.
3. lib/market-data.ts can return demo/delayed fallback data. Status labels exist in parts of the flow, but end-to-end propagation to every metric, chart, alert and portfolio valuation must be tested.
4. app/api/portfolio/route.ts uses a fallback USD/IRR rate when a quote is missing and falls back to cost basis when no current quote is available. Those values must not be presented as observed market valuations.
5. The portfolio aggregation iterates transactions sorted newest-first while updating average cost/quantity state. This ordering is a correctness risk and must be reconciled against a chronological ledger with unit tests before any reuse.
6. The earlier source assessment records static fundamental data and simulated/seeded model outputs. They are demo/research only, not validated market evidence.
7. Firebase authentication and access-control foundations exist, but they have not been treated as a completed security audit.

Reference assessment: [initial-source-review.md](https://github.com/mtaghipourpars-dotcom/Investment/blob/main/docs/assessment/initial-source-review.md).

### Reference repository B — Iran market data service

mtaghipourpars-dotcom/-tsetmc_05, specifically market_data_service/, is a separate research/data infrastructure reference.

Latest commit observed: [ae331a8](https://github.com/mtaghipourpars-dotcom/-tsetmc_05/commit/ae331a83b0d9d3c3eeea048e4d3f1045208bda97).

Observed capabilities:
- FastAPI, SQLAlchemy, PostgreSQL and scheduler-based collection.
- TSETMC and BrsApi clients, raw response archive, normalized observations, source/timestamp/quality metadata and a 136-route endpoint catalog.
- A test suite covering transport, normalization, persistence, sync and web behavior.
- The latest documented runtime validation available in this review is dated 2026-11-12: 199 tests passed and 10,227 historical rows were imported. That report did **not** verify a successful live upstream TSETMC connection in that environment; the tested BrsApi key was blocked. This is dated evidence and must be rechecked before relying on live data.
- The repository upload manifest distinguishes text files from data binaries not actually transferred to GitHub. A manifest entry is not proof that the underlying data file is available.

Reference documents:
- [Market data service README](https://github.com/mtaghipourpars-dotcom/-tsetmc_05/blob/main/market_data_service/README.md)
- [Runtime validation report](https://github.com/mtaghipourpars-dotcom/-tsetmc_05/blob/main/market_data_service/docs/LIVE_VALIDATION_FA.md)
- [Upload manifest](https://github.com/mtaghipourpars-dotcom/-tsetmc_05/blob/main/docs/UPLOAD_MANIFEST.md)

## 3. Initial reuse decision

The detailed file-level preliminary findings and evidence register are maintained in [asset-audit.md](asset-audit.md). This pilot document remains the workflow and status record; it does not duplicate the full audit.

These are preliminary decisions based on static inspection, not final migration approvals.

| Asset | Preliminary disposition | Reason / next check |
|---|---|---|
| Previous Investment portfolio UI | **Adapt selectively** | Useful UX reference; inspect components and remove demo assumptions before porting. |
| Previous Investment portfolio API and ledger logic | **Do not reuse as-is** | In-memory persistence, missing-price fallbacks and transaction-ordering risk; rebuild/test domain logic. |
| Previous Investment authentication/access control | **Reassess; do not migrate blindly** | Firebase foundations exist, but complete authorization/security and user-data ownership review is outstanding. |
| Previous Investment static assets, seeded metrics and simulated model outputs | **Reject as factual product data** | Demo-only; may be used only in clearly labelled prototype fixtures. |
| TSETMC data service | **Potentially adapt as a separate data service** | Good provenance/archive and API foundations; verify current live access, data coverage, rights, freshness and runtime before product dependency. |
| Existing historical market research and backtests | **Research reference only** | Must re-audit raw-file availability, point-in-time validity, costs, execution assumptions and reproducibility. |

## 4. First bounded product workflow

The first customer-facing demo remains Portfolio Intelligence, not an intraday signal product.

### Workflow

1. **Product Manager:** define one primary customer task and demo acceptance criteria from the approved product charter.
2. **Data Steward:** define the supported asset/valuation inputs, provenance fields, freshness rules and unavailable-data behavior.
3. **Engineering:** implement a deterministic portfolio ledger and calculation contract; do not let an LLM calculate authoritative financial values.
4. **QA / Risk Challenger:** test transaction chronology, fees, dividends, cost basis, missing/stale prices, FX conversion, concentration and reconciliation.
5. **Research Editor:** produce a clear portfolio review with source timestamps, limitations and explanatory evidence.
6. **Marketing / Sales:** prepare a demo script and a concrete paid-offer experiment; customer interest alone is not willingness-to-pay evidence.
7. **Owner Gate:** approve target segment, demo scope, budget and any material data/security/legal commitment before build/release decisions.

### Minimum data contract

Every portfolio valuation or market datum must retain:
- instrument/asset identifier and asset class;
- quantity, unit and currency;
- valuation amount and valuation method;
- source/provider and source timestamp;
- retrieval timestamp;
- freshness/quality status;
- classification: USER_ENTERED, OBSERVED, CALCULATED, ESTIMATED, SIMULATED or DEMO;
- calculation/method version where derived.

If a market price is missing or stale, the product must show unavailable/stale status or an explicitly user-entered valuation. It must not silently substitute cost basis, a hard-coded FX rate or demo data as a live value.

### First demo acceptance criteria

- User can enter a small multi-asset portfolio or import a controlled CSV template.
- The system reconciles quantities, cash flows, fees and dividends using tested deterministic calculations.
- Each displayed value has a visible provenance and valuation timestamp.
- Missing/stale values remain visibly missing/stale; no silent demo fallback.
- Allocation and concentration calculations reconcile to the underlying positions.
- Demo data is visibly labelled and segregated from user data.
- A reviewer can reproduce the displayed totals from the underlying ledger.
- The demo is usable in a customer task; interviews and paid-offer results are recorded separately from technical acceptance.

## 5. Work item and role assignments

The active execution record is GitHub Issue [#1](https://github.com/mtaghipourpars-dotcom/Investment_02/issues/1).

| Work package | Logical role | Current state | Evidence required |
|---|---|---|---|
| Repository and source inventory | Orchestrator / Product Manager | In progress | Exact paths, commits and dependency map |
| Portfolio ledger and calculation audit | Engineering Reviewer | Started, incomplete | Chronological test cases and reconciliation |
| Data provider and provenance audit | Data Steward | Static review started | Current provider test, coverage and rights record |
| Security and failure-mode review | QA / Risk Challenger | Incomplete | Auth, persistence, fallback and threat review |
| Reuse/migration recommendation | Orchestrator | Pending above evidence | docs/asset-audit.md |
| Demo scope and commercial test | Product / Marketing / Sales | Pending Owner gate | One target segment, demo task and paid offer |

**Agent reality:** these are assigned logical responsibilities in the coordinated workflow, not a claim that separate persistent agents are already deployed or running asynchronously. ChatGPT coordinates work using the connected tools available in each session. Runtime tests, local files, private credentials and external systems require actual authorized access and execution evidence.

## 6. Owner decisions reserved for later gates

Do not interrupt the Owner for routine source inspection. Bring a decision only when evidence is ready on:
- selection of the first paying customer segment and primary use case;
- approval of the initial demo scope and resource envelope;
- any data-provider contract, paid access or sensitive account permission;
- persistence/authentication architecture if it creates material cost or security commitments;
- public release language or features that may constitute regulated investment advice.

## 7. Immediate next actions

1. Complete file-level audit of the legacy portfolio UI/API, calculations, authentication, persistence and build configuration.
2. Complete file-level audit of the TSETMC service schema, provider contracts, tests and latest data status.
3. Obtain a fresh reproducible build/test/runtime result in an authorized execution environment. Do not infer it from repository files or an older report.
4. Publish docs/asset-audit.md with reuse/adapt/rewrite/reject decisions.
5. Present one bounded implementation proposal for Owner approval, then build the smallest Portfolio Intelligence demo in this active repository.

## 8. Operating rule

A task moves to Done only when the artifact exists, acceptance criteria pass and evidence is linked. A plan, code listing or historical test report is not proof of current runtime success. Every material blocker and Owner decision is recorded in the issue and this product repository.
