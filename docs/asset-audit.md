# Asset Audit — Investment_02 Portfolio Intelligence Pilot

**Version:** 0.1 — Static repository review  
**Review date:** 2026-12-25  
**Status:** Preliminary; runtime/build, live-provider and legal checks remain open  
**Work item:** [PILOT-01](https://github.com/mtaghipourpars-dotcom/Investment_02/issues/1)  
**Pilot record:** [agent-operating-pilot.md](agent-operating-pilot.md)

## 1. Executive result

Do not copy the previous Investment application into Investment_02 as a single migration. Its portfolio UI is a useful prototype reference, but important persistence, valuation, calculation and demo-data assumptions are not safe to inherit.

The TSETMC data service in -tsetmc_05 is a stronger technical foundation for market-data ingestion and provenance, but its live external connectivity and current data rights/coverage have not been revalidated. It should remain a separately operated candidate data service until those checks pass.

The smallest credible first implementation is a new, deterministic Portfolio Intelligence domain in Investment_02, beginning with manual/CSV portfolio input, auditable transaction accounting and transparent user-entered or verified valuation snapshots. It should not depend on an unverified live market feed for its first working demo.

## 2. Scope and evidence standard

This is a static inspection of accessible GitHub files and repository metadata. It is not:
- a local build or runtime test;
- a complete security or penetration test;
- a verification of current upstream market-data availability;
- a legal opinion on Iranian securities regulation;
- approval to migrate code or publish a product.

Findings are marked:
- **Observed:** directly present in the inspected source or repository metadata.
- **Inferred:** a technical consequence of observed code that requires a targeted test.
- **Unverified:** requires execution, external access, user evidence or professional review.

## 3. Active product repository: Investment_02

Repository: https://github.com/mtaghipourpars-dotcom/Investment_02  
Default branch: main  
Reviewed commit: [70a5a71](https://github.com/mtaghipourpars-dotcom/Investment_02/commit/70a5a71e6cc68b7a39f97ef2b609cc5de8c5383b)

**Observed:** root contains README.md and docs/ only. No application source tree, package.json, Python dependency manifest or Actions workflow was found in the root tree.

**Consequence:** there is no executable product code or build/test command in the active repository yet. Do not claim a build or tests pass for Investment_02.

The product charter and roadmap identify Portfolio Intelligence as the recommended first demo, while the opportunity research workbench remains a subsequent product track.

## 4. Previous Investment application

Repository: https://github.com/mtaghipourpars-dotcom/Investment  
Latest reviewed commit: [cd5c0b9](https://github.com/mtaghipourpars-dotcom/Investment/commit/cd5c0b9cf1e9e88f2180a59dcd58f19585d62a6d)  
Existing assessment: [initial-source-review.md](https://github.com/mtaghipourpars-dotcom/Investment/blob/main/docs/assessment/initial-source-review.md)

### 4.1 Stack and candidate UI

**Observed**
- package.json: Next.js 14.2.5, React 18.3.1, Firebase 13.5.1, firebase-admin 14.7.0, TypeScript 5.4.5.
- app/portfolio/page.tsx: manual transaction entry, real/paper portfolio and watchlist UI.
- components/: shared dashboard, authentication and visual components.
- lib/assets.ts: fixed asset catalog and descriptive metadata.
- app/api/portfolio/route.ts: portfolio read/write API.

**Disposition:** adapt selected UI patterns only after a screen-by-screen scope review. Do not port the application wholesale.

### 4.2 Persistence and identity

**Observed — critical reuse blocker**
- lib/db.ts describes and implements a process-memory mock database; portfolio transactions, watchlists and other records live in memory and reset on process restart.
- lib/db.ts seeds a legacy test administrator using a fixed password.
- lib/server-auth.ts maps Firebase UIDs to numeric user IDs using an in-memory map.

**Inferred**
- Restarting or scaling across instances can lose in-memory business records and can destabilize UID-to-numeric-ID mapping.
- The seeded credential is unnecessary attack surface and must not be carried forward. The legacy password login route currently returns HTTP 410, but that does not justify retaining the credential in a new system.

**Disposition:** rewrite persistence and identity mapping for the active product. Reassess Firebase/Firestore authorization as a separate security workstream; do not infer production security from the presence of rules or Firebase authentication.

### 4.3 Portfolio ledger and valuation

**Observed**
- app/api/portfolio/route.ts sorts transactions newest-first, then updates quantity and average cost while iterating.
- If transaction IDs follow insertion chronology, this order processes sells and buys backwards for a running average-cost ledger.
- When a live quote is absent, the route substitutes average cost as current price.
- The same route substitutes a fixed USD/IRR fallback value when the USD quote is absent.

**Inferred — high calculation risk**
- Backward processing can misstate position quantity/cost basis for mixed buy/sell histories.
- Cost basis and a hard-coded FX value can be mistaken for observed current valuation and distort P&L, allocation and risk.

**Required tests before any ledger reuse**
- chronological buy/sell sequences, including partial sells;
- fees, dividends, deposits/withdrawals and corporate actions where supported;
- zero/negative/invalid quantities and precision/rounding;
- missing/stale quotes and FX;
- reconciliation of transaction ledger, position quantity, cost basis, valuation and P&L.

**Disposition:** rewrite the ledger/calculation core as deterministic, independently tested domain logic. Never silently replace missing valuation with cost basis or a hard-coded FX rate.

### 4.4 Market and model data

**Observed**
- lib/market-data.ts can return demo/delayed fallback data when upstream requests fail.
- lib/assets.ts includes fixed return figures and descriptions explicitly marked demo for several asset classes.
- lib/quant-models.ts uses fixed return/volatility assumptions and seeded random paths for simulated outputs.
- lib/fundamental-data.ts contains static fundamental data, as documented in the existing source assessment.
- app/api/portfolio/route.ts consumes dashboard quotes and applies fallback values.

**Disposition:** reject static/demo/modelled values as factual portfolio or market data. They may be used only as segregated, visibly labelled prototype fixtures. Build data provenance and freshness into the data contract before adding analytics.

### 4.5 Authentication and access control

**Observed**
- Firebase Authentication/Admin and Firestore-backed access policy code exist.
- firestore.rules has a default-deny catch-all and validation helpers.
- server-auth.ts performs server-side token verification and access checks.

**Unverified**
- end-to-end authorization for every route and role;
- Firestore rule behavior in deployed project;
- stable identity mapping and data ownership across restarts/instances;
- token expiry/revocation, provisioning, recovery and administrative workflows;
- deployed configuration and secret handling.

**Disposition:** reuse as reference only pending a focused threat model and automated authorization tests. No security approval is implied.

### 4.6 Build and test baseline

**Observed:** package.json contains dev, build and start scripts; no test or lint script was found in the inspected package metadata.

**Unverified:** current dependency installation, production build, deployed/runtime parity and actual user flows. These require execution in an authorized environment. This review did not run the application.

## 5. Iran market data service in -tsetmc_05

Repository: https://github.com/mtaghipourpars-dotcom/-tsetmc_05  
Latest reviewed commit: [ae331a8](https://github.com/mtaghipourpars-dotcom/-tsetmc_05/commit/ae331a83b0d9d3c3eeea048e4d3f1045208bda97)

### 5.1 Observed technical foundations

- FastAPI application and API routes.
- SQLAlchemy schema with PostgreSQL JSONB support and isolated SQLite tests.
- TSETMC and BrsApi provider clients.
- Raw response archives, provider request records, market observations, source hashes and quality flags.
- Structured tables for price history, transactions, candlesticks, ETF NAV and other datasets.
- Scheduler/collector and rate-limit/circuit-breaker controls.
- Tests for provider transport, mapping, sync, web routes and database behavior.

Relevant source:
- market_data_service/src/web/app.py
- market_data_service/src/api/tsetmc.py
- market_data_service/src/services/tsetmc_sync.py
- market_data_service/src/services/mapper.py
- market_data_service/src/repositories/models.py
- market_data_service/tests/

### 5.2 Runtime evidence and limits

The latest documented validation located is dated 2026-11-12:
- 199 tests reported passing, including PostgreSQL tests;
- 10,227 historical rows imported from eight repository files;
- local PostgreSQL/FastAPI/HTTP paths reported successful;
- external TSETMC upstream requests failed in that environment;
- the tested BrsApi key was reported blocked by the provider.

The README distinguishes successful local API/database execution from upstream live-data success. The endpoint catalog lists 136 routes, but a catalog entry is not proof that every route is live, licensed or normalized for product use.

**Unverified now:** fresh provider connectivity, current account status, current coverage, latency, terms/rights, and the availability/integrity of all historical binary files. The upload manifest explicitly lists some binaries as not transferred to GitHub.

**Disposition:** potential separate data-service dependency after fresh validation. Do not copy the service into the Next.js app or couple product calculations directly to provider-specific payloads. Define a stable, versioned product data contract and adapter boundary.

## 6. Reuse matrix

| Candidate | Decision | Conditions |
|---|---|---|
| Legacy portfolio UI and visual components | Adapt selectively | Rebuild against the new domain/API; remove demo-only assumptions. |
| Legacy portfolio API and in-memory ledger | Rewrite | Deterministic accounting, persistent storage, chronology tests and reconciliation. |
| Legacy Firebase authentication/access policy | Reassess | Security review, stable identity and automated authorization tests. |
| Legacy static market/fundamental data and simulated quant output | Reject as factual data | Prototype fixtures only, clearly labelled and isolated. |
| TSETMC data service | Adapt behind a service boundary | Fresh live tests, data rights, source/quality validation and stable API contract. |
| Historical research/backtest outputs | Research reference only | Verify raw files, point-in-time integrity, methodology and reproducibility. |

## 7. Recommended first implementation slice

Subject to the Owner's approval of the detailed scope, create a small Portfolio Intelligence foundation in Investment_02:

1. A typed asset and position model for a deliberately narrow set of supported asset classes.
2. Manual transaction entry and a documented CSV import format.
3. A deterministic chronological ledger with unit/property tests.
4. User-entered valuation snapshots initially; verified market prices can be added through a separate provider adapter after validation.
5. A provenance-aware valuation object that carries source, timestamp, currency, quality and observed/user-entered/demo classification.
6. Reconciled allocation, concentration and P&L calculations.
7. A read-only portfolio review report that explains gaps and risks without personalized security recommendations.

Do not begin with AI-generated financial calculations. The agent workflow should plan, select analyses, inspect results, challenge assumptions and explain; deterministic code owns accounting and arithmetic.

## 8. Required gates before implementation or release

### Before implementation
- Owner approves the bounded demo scope and resource envelope.
- Data model and calculation rules are reviewed.
- Source code migration/reuse decision is explicit.

### Before customer demo
- Build and tests pass in a reproducible environment.
- Demo/user data is segregated.
- All values have clear source and timestamp.
- Missing/stale prices do not become fabricated valuations.
- Security and privacy baseline is reviewed.
- Demo claims and limitations are explicit.

### Before paid public release
- Customer task completion and willingness-to-pay are tested.
- Data rights and operational reliability are confirmed.
- Legal review clears the exact product feature set and customer-facing language.
- Support, backup, recovery and incident handling are defined.

## 9. Outstanding evidence

| Item | Status | Evidence needed |
|---|---|---|
| Legacy app production build | Unverified | Fresh install/build log in authorized environment |
| Legacy app end-to-end flows | Unverified | Runtime walkthrough and test evidence |
| Portfolio ledger correctness | At risk | Chronological ledger test suite and reconciliation |
| Firebase authorization | Unverified | Automated route/rule tests and security review |
| Current TSETMC live connectivity | Unverified | Fresh authorized probe and stored source receipt |
| BrsApi account status | Unverified | Provider-confirmed account/key status; do not retry a known blocked key |
| Historical raw data availability | Partially documented | File inventory, checksums and access to actual files |
| Data licensing/terms | Unverified | Source terms and legal review |
| Initial customer segment and willingness to pay | Unvalidated | Interviews, observed demo tasks and concrete paid-offer test |

## 10. Review conclusion

The codebase contains useful prototypes and a meaningful market-data foundation, but neither is ready to be copied into the active product as-is. The safest, lowest-regret route is to create a clean, testable Portfolio Intelligence core in Investment_02, adapt only the useful presentation patterns, and integrate the TSETMC service later through a verified data contract.

This audit remains **preliminary** until fresh build/runtime, provider and legal evidence is added. No production-readiness claim is made.
