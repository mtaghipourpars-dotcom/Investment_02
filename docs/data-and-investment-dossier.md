# Investment_02 1.2.0-data.1 — data-centric increment & personal investment dossier

Baseline GitHub main 88b8d5fbbba0297e49a6972a7781ebfcdce6b953. Prior work retained. Classification: local synthetic identity/portfolio development reference with a **separate genuine public annual macroeconomic dataset**. This is not a production release or actual market feed.

## 1. Evidence from direct acquisition
Source: World Bank, World Development Indicators (WDI), country IRN, sourceid 2, 2015–2025 inclusive. Four HTTPS API calls succeeded 2026-12-29; the subsequent actual Node operator refresh succeeded for all four and deduplicated against the included SHA-256 snapshots. Provider dataset lastupdated 2026-12-16. Raw bytes, URLs, manifest and attribution in `v1/data/market/raw/`. Reported as annual historical data, not today's numbers. Individual upstream publication timestamp unavailable: capture date is the knowledge cutoff, not historical point-in-time availability. The web catalogue was also consulted; GDP 2025 displayed differently there; the direct API payload was archived unchanged, not rounded/averaged with the catalogue.

| Indicator | Authoritative source | Range | Included latest requested-year value | Missing |
|---|---|---|---:|---:|
| FP.CPI.TOTL.ZG | WDI / IMF IFS | 2015–2025 | 42.1712244965444% (2025) | 0 |
| FP.CPI.TOTL | WDI / IMF IFS | 2015–2025 | 4030.3356899712 (2025) | 0 |
| NY.GDP.MKTP.KD.ZG | WDI national accounts/estimates | 2015–2025 | -0.982472688133171% (2025 API) | 0 |
| PA.NUS.FCRF | WDI / IMF IFS | 2015–2025 | missing (2025); latest non-null 42000 IRR/USD in 2023 | 2 |

44 observations, 42 numeric. CC BY-4.0 as indicated by WDI series pages; attribute provider and license. No free-market FX proxy. No inference of market prices from official annual FX. No invented values.

### Required Iranian sources and gates
| Domain | Source candidate | Current state | Before activating |
|---|---|---|---|
| Intraday/closing prices, turnover, trading status, order book, instrument master | TSETMC (https://www.tsetmc.com; exchange technology operator) | Direct test of CDN MarketWatch endpoint returned HTTP 503; no quote obtained | Provider access and rights, instrument ID, timestamps/session, rate limits, reference reconciliation, stale/circuit breaker policy |
| Issuer statements, disclosures, capital actions | Codal (https://www.codal.ir) | No validated machine feed or commercial terms | Document identity, source revision, effective/received times, corrections, disclosure validity |
| NAV, fund composition, type and AUM | Fipiran (https://www.fipiran.ir), fund manager disclosures | No validated feed or rights | Daily NAV dates/type uniqueness, fund ID and official reference comparison |
| Official monetary statistics and rates | CBI (https://www.cbi.ir) | No validated direct feed; WDI annual official FX separate | Distinguish rate regimes, right to commercial use, update cadence |
| Domestic CPI, inflation, employment | Statistical Center of Iran (https://www.amar.org.ir) | No validated feed | Period calendar, base year, release/known time and rights |
| Commodity / gold | IME, TSETMC eligible funds, licensed vendor | Not connected | Instrument specification, local price, denomination and access rights |
| Holdings/transactions | CSDI/brokers or user-authorized export | No approved credentials or agreement | Consent, data processing agreement, reconciliation, documented API; never scrape account credentials |

Research: source catalogue and IMF metadata for CBI official FX (https://dsbb.imf.org/e-gdds/dqaf-base/country/IRN/category/EXR00); Iranian capital-market structure, SEO presentation hosted by SESRIC (https://www.sesric.org/imgs/news/1774_PRESENTATION_SID_CM_IBFSTAT_MC_IRAN_SEO.pdf); vendor endpoint descriptions are not official contracts. No claim that public endpoint access equals redistribution permission. No use of private financial data.

## 2. Executable data flow and integrity
`operator CLI → fixed HTTPS allowlist → response type/size/timeout → strict schema/country/series/year validation → SHA-256 raw immutable batch + normalized observations in same SQLite transaction → as-of/quality projection → data center + annual real-return engine`.

- Filename manifest checked each startup, API payload hashed from raw string; duplicates by (series, SHA) no new batch. All normalized rows inserted transactionally; read reconciles against raw. Append-only DB triggers block SQL update/delete (not protection from an OS/database owner). Null values stay null. Annual and synthetic classifications never mix.
- Each batch carries source, publisher, units, provider update date, reception date, immutable ID and checksum; date-only as-of not finer historical market reconstruction. Late versions retained in raw and normalized tables. Exact history of retrieval attempts (including duplicate/rejected attempts) is not persisted in market DB yet; actual refresh transcript retained for this release. CLI refresh is manual, no scheduler; approved date window is 2015–2025 and requires controlled extension for future years.
- Annual purchasing-power formula: (1 + user-entered annual nominal return)/(1 + published inflation for the same year) - 1. Uses immutable source batch SHA, no cross-period substitution, no extrapolation. Not simulated portfolio performance. Its read-only calculation is not an investment recommendation or durable customer event.
- Main real-data navigation lands on public source data; synthetic decision/ledger still explicitly synthetic; decision API points to public evidence but does NOT feed annual values into short-period returns, opportunities, risk, or trades. Existing source fixtures remain isolated and available as development test cases.

## 3. Individual investment dossier
Authenticated owner scope = (tenant_id, principal_id) derived from verified local session, never request-selected. Each profile version and choice retained with field-level diff; separate investment plan captures target capital, planned monthly contribution, cash reserve, drawdown threshold, horizon (nullable, integer IRR / bps / months). Plan version and profile version bound atomically in main DB; optimistic concurrency and request replay checks. No change overwrites previous version. This is a plan record only; doesn't silently change risk engine thresholds. Do not enter real private financial records in local fixture identity.

| Data family | Local storage and history |
|---|---|
| identity/membership/session | main SQLite, current session state + immutable creation/revocation lifecycle; migration backfills recorded events as reconstructed |
| profile & consent | main SQLite profile_version & consent_event, previous state and deltas |
| investment plan | main SQLite investment_plan_version, immutable version + correlation and linked profile version |
| assets | main SQLite portfolio_event, append-only deposit/withdraw/buy/sell/transfer payloads; synthetic account A/B |
| decision and rule | workflow sidecar workflow_event, original payload + trusted evidence, later review, removed watch/alert items preserved |
| legacy decision | decision_snapshot, separately labelled synthetic |
| subscription | mock_order + billing_event append-only transitions; no money |
| activity | existing audit_event; activity consent for navigation logging, essential mutations remain in authoritative history |
| public data | market SQLite, market_batch + market_observation, no user identities |

Dossier read APIs: GET /api/ops/dossier (summary/current plan/profile/record counts), GET /api/ops/dossier/history?kind=profiles|plans|ledger|consents|decisions|audit|billing|orders|sessions|sessionEvents|workflows&before=N&limit=1..50 (owner-scoped keyset; session sequence scoped). POST /api/ops/dossier/plan accepts exact fields and expectedVersion, requestId. GET /api/ops/market/evidence?asOf=YYYY-MM-DD and POST /api/ops/market/real-return are authenticated. All POSTs existing origin/expected-actor checks. All UI output escaped. No password, token, raw bank/card or session handle in dossier. Legacy user views inherited activity consent logic; modern navigation logs only after consent. No claim all browsing, failed/denied attempts or external activity are captured. History groups are independent paged ledgers, not a single globally ordered transaction log; same-timestamp cross-group ordering not proven. Profile, plan, statuses and events can be inspected with pagination. No download of personal financial data outside local runtime.

## 4. Production target architecture (design gate, not implemented/deployed)
Separate public ingestion and private domain. Licensed/public connectors on scheduled queue with retries, per-source circuit breaker, dedup and quarantined payload; raw in encrypted immutable object store, observation catalog and normalized time-series/financial statements in PostgreSQL (partition by effective time, instrument and source). Instrument ID registry aliases ISIN/TSETMC ID/fund type and corporate actions; arbitrary symbol names never used as primary key. Enforce bitemporal observation/effective date, release date, received time, validated_at, version, currency, unit, source contract and quality. Read models index latest approved observations and event-sourced point-in-time histories; stale state propagates UNKNOWN, not 0. Require reconciliation independent source/venue plus documented tolerance and sign-off on pricing/NAV/accounting. Research engine takes only accepted source version IDs of matching period plus immutable portfolio and mandate versions. Durable decision evidence = input IDs and rule/formula versions, never overwritten; real execution remains outside application.

Private PostgreSQL: tenant, principal, membership, session, profile_version, investment_plan_version, consent, account, ledger_event, holdings projection, watch_rule_event, decision_case/review, billing event, security_audit/outbox. Each scoped PK/FK includes tenant+principal; RLS FORCE plus verified session and minimum privileges; no direct tenant parameters trusted. Transactionally record mutations with audit/outbox; separate public data references. Sensitive log minimization, encryption at rest and in transit, KMS/secret rotation, purpose-based access, consent revocation, retention and deletion/pseudonymization policies with auditor-approved legal basis, no raw credentials/card. Audit chain signed/immutable external archive and operator segregation. Restore drill, retry/idempotency and cross-tenant property/security tests. Production architecture remains design, prior SQL and IdP work preserved.

Performance target >=1000 concurrently active authenticated users: cache public immutable snapshots (shared), materialize scoped holdings, bounded keyset pagination + indexed owner queries, bounded workers for ingestion and analytics independent from HTTP, PostgreSQL connection pool and measured load. No new 1000-user production acceptance, no real IdP/MFA, real licensed market feed, security review, retention workflow or recovery drill. Local SQLite sidecars not atomic across DB files. Production migration and field validation need separate independent acceptance.

## 5. Acceptance
Run `node v1/qa/run-release.mjs`. Real HTTP independent tests cover authentication, unknown values, provenance and as-of; no synthetic/real mixing; investor plan history, diffs, stale writes and replay; tenant isolation; removed watch items and journal evidence; ledger, mock billing and identity lifecycle; restart; raw/normalization migration and anti-update/delete triggers. Original release and 33-capability matrix retained. UI twelve-view minimal DOM renderer, no actual graphical browser acceptance. See `v1/evidence/data-regression.txt` and `v1/evidence/market-refresh.txt`. Public data acquisition is verified, not the complete Iranian investing data platform.
