# Investment_02 — master product recovery, increment 1

**Date:** 2026-12-29 (Tehran). **Target:** V1.0 Operational Release. **Actual maturity:** Level 4 engineering prototype / functional development build; no public production or commercial acceptance. Authority: owner-approved Master Product Recovery, Architecture & Execution Directive v1.0 (31 sections, uploaded 2026-12-29; SHA-256 `c138ce0f696b6464e33ff5b76f19b4416253ececeeb9875aa3a798db4eaac710`). This register supersedes demo-first promotion criteria, not previously approved product functionality. All 33 existing IDs stay in scope pending evidence-driven feature review; no scope is removed.

## Phase 00 — current state and gap audit

GitHub connector verified source of truth `mtaghipourpars-dotcom/Investment_02`, default `main`, starting SHA `2f560006bd98c6ceded9eac198c236b56f307c3a`, tree `cada2eb9d806048b8bc3b5bb5485372f1534fc46`. 131 blobs, 30 directory entries, one branch, zero releases, zero PRs, three open issues (PILOT-01 #1, ARCH-01 #2, PROD-ARCH-01 #3). All text materialized/compared against Git blob hashes; one pre-existing local differing delivery document excluded, one binary diagram unavailable locally but retained remotely. Scratch not a Git checkout; remote base tree is authoritative; new commit must preserve unrelated paths, no force push. Existing V4 private Site is historical and untouched. No real deployment access confirmed. No discovered licensed market feed or PSP credential.

| Asset | Decision | Evidence / gap | Recovery |
|---|---|---|---|
| `docs/competitive-research/` four global teardowns, 43 Iranian entries | KEEP/EXTEND | Historical sources, not customer validation | bounded fresh desk research and evidence classification |
| `docs/features-and-functions.md`, capability specs A–K, QA manifest | KEEP/EXTEND | 33 distinct IDs, 113 individual cases and 8 integrated scenarios; all fully operational acceptance open | machine-readable traceability and independently runnable tests |
| `docs/integrated-product-architecture.md`, Iran model, NFR | KEEP/EXTEND | Logical architecture; no production capacity proof | actual local interfaces and ownership, explicit migration gates |
| `prototype/`, `prototype-v4/` | KEEP historical | synthetic UI, 33/125 routes/references, not all implemented | no UI copy; use working own components in `v1/` |
| `reference-model/`, `qa/acceptance/golden-v1.json` | KEEP | executable reference, 27 metadata/oracle checks; not app acceptance | map to actual HTTP/DB tests; preserve independent fixtures |
| `v1/server.mjs`, `v1/ui` | EXTEND | Node 24 loopback, real signed fixture sessions, 33 route map; many synthetic browser-only examples | ledger + research actual HTTP, no assumption all routes operational |
| `v1/data/` | EXTEND | durable SQLite profile/consent/decision/audit/mock billing; file persistence | append-only account ledger, exact IRR, authorization, valuation |
| `platform/` | EXTEND | PostgreSQL DDL and JWT adapter tests; no actual PG/IdP | profile history/consent interfaces + separate payment reference; runtime PG blocked |
| History/activity | EXTEND | self-declared versioned fields and consent, scoped audit; not complete profile lifecycle | data minimization, account lifecycle, verified MFA and deletion/export controls open |
| `platform/payment/` | EXTEND | server-based synthetic adapter test; no real charge/settlement | provider approval, sandbox, PG integration and entitlement enforcement across routes open |
| AI agent/backend | BLOCKED | rule/fixture commentary only; no evaluated live model | permitted sources, tool allowlist, abstention, quality/cost gate |
| Test evidence | KEEP/EXTEND | historical 93 Node + 30 checks; four historical load waves, three failures | run actual local regressions and two expanded load scenarios, retain failures |
| Production infrastructure | BLOCKED | SQLite loopback is not production; no PG server/IdP/PSP, no representative staging | approved isolation, TLS/KMS/monitoring, restore/PITR, independent penetration and load |
| Commercial docs | KEEP/EXTEND | Free/Plus/Pro/one-off/B2B hypotheses; no customer demand or revenue proof | validated interviews/tasks, cost and legal signoff, entitlement and reconciliation |

## Phase 01–04 — decision register and architecture

- REC-ADR-001: Preserve existing modular Node runtime and original Persian UI. Alternatives: full rewrite and microservices rejected now because neither fixes evidence gap; existing stable contracts are reusable. SQLite remains **local only**. PostgreSQL 16 isolated transactional store is a target candidate, not an accepted production choice; driver/cluster, RLS, pooled context and capacity must be independently measured.
- REC-ADR-002: Data provenance and time: immutable source version, observation/effective/published/received date, explicit units and quality. Separate synthetic namespace. Never backfill unavailable live data with fixtures. Actual rights/feed adapters remain blocked.
- REC-ADR-003: Self-directed only, no execution or custody. Tracking previously performed transactions is a record, not order execution. Payments exclusively software subscriptions; no real money moved. Scope separation at service boundary.
- REC-ADR-004: Product UI labels operational local functions vs static examples; existing catalogue and all acceptance cases retained. A route or menu cannot pass acceptance.

```mermaid
flowchart TD
  U[Investor browser RTL] --> I[Loopback fixture identity and server authorization]
  I --> P[Versioned profile / consent / audit]
  I --> L[Owner-scoped ledger / positions / valuation]
  I --> R[Versioned synthetic fund research / scenario]
  I --> J[Decision memory / mock orders]
  P --> DB[(SQLite local)]
  L --> DB
  J --> DB
  R --> S[Fixed synthetic observations]
  B[Payment reference service] --> Q[(Separate SQLite payment ledger)]
  B --> PSP[Controlled synthetic PSP adapter]
```

Production target boundary (not deployed): authenticated BFF/IdP, tenant-scoped PostgreSQL, separate ingestion with versioned licensed observations, transactional write ledger, deterministic calculation services, queue/monitoring only where justified by measured bottlenecks, entitlement authorization before paid operations, PSP hosted checkout & independent verify/reconciliation, read-only AI grounded in permitted evidence. Profile/consent owned by identity, investment events by ledger, instrument/source versions by ingestion, calculations by deterministic domain, rules and decisions by monitoring/journal, order and entitlement by payment. UI never owns authoritative calculations or authorization. Use explicit JSON API contracts, end-to-end correlation and traceable IDs. See prior [architecture](integrated-product-architecture.md), [market localization](recovery-market-localization.md), [NFR](non-functional-requirements.md), [master matrix](master-product-traceability.json). No architecture freeze or scalability claim.

## Logical organization and actual execution

25 roles per directive: COA; A01 CPO, A02 global, A03 Iran, A04 financial domain, A05 localization; B01 architecture, B02 UX, B03 data, B04 AI; C01 backend, C02 frontend, C03 financial data, C04 AI engineering, C05 identity/security, C06 SRE; D01 revenue, D02 payment, D03 marketing, D04 sales/success; E01 functional QA, E02 integration QA, E03 financial QA, E04 security/performance, E05 release auditor. These are responsibilities, not 25 running agents.

| WP | Actual assigned workstream | Inputs/outputs | Reviewer | Boundaries |
|---|---|---|---|---|
| REC-00/02/04 | COA (root) | canonical baseline; traceability, architecture, program register, release runner | independent QA evidence | no scope reduction; no deployment |
| REC-01/03 | market_recovery (prior execution) | existing studies and public provider evidence; recovery-market-localization.md | COA | no authenticated competitor access or real customer claims |
| REC-05 | functional_recovery + functional_final | existing V1; durable ledger/portfolio, research APIs and UI | independent QA | only synthetic test data; no trades |
| REC-06 | platform_recovery + platform_final | PG candidate and payment reference, hardening & adverse tests | independent QA and COA | no merchant/IdP creds; no real money |
| REC-07 | qa_recovery_final | separate real HTTP negative journeys, cold/paced expanded test | COA reviews evidence; production auditor still required | synthetic local only, no waiver |
| REC-08 | COA | reproducible runnable development build, diff/hash verification and release register | QA results, no production sign-off | preserve prior base and failure evidence |

Agent execution here is not ongoing or permanent. Other logical responsibilities remain assigned as controlled tasks; no fictional logs/customer work. Routine engineering authorized; any paid service, legal contract, sensitive data, irreversible action or production launch remains a formal decision blocker.

## Ordered backlog, defects, dependencies and risk register

| ID | Severity | Work / acceptance | Owner | Dependency/status |
|---|---|---|---|---|
| REC-B01 | critical | licensed market provider, sample contract, effective-date source rules, ingestion reconciliation, no stale fallback | C03/A05 | external rights/access BLOCKED |
| REC-B02 | critical | 33 capabilities, 113 cases, 8 integrated journeys proved; accounting formulas verified on real applicable instruments, corporate actions, TWR/MWR, all missing scope | A04/C01/C02/E01/E03 | partial local; continue actual slices, no accepted product features yet |
| REC-B03 | critical | real auth/registration/recovery/MFA, profile lifecycle and PG RLS/reused pool tests | C05/B03 | actual provider/cluster BLOCKED |
| REC-B04 | critical | hosted Iranian PSP and verified callback, refunds, settlement, exact entitlement and expiry across services | D02/C01 | merchant/license contract and sandbox BLOCKED; synthetic reference only |
| REC-B05 | critical | 1000 concurrent authenticated active journeys, realistic think-time in staging, 60 min steady and 8h endurance, spike, failover, recovery, cost, data integrity | C06/E04 | local tests do not establish production; historical burst failure preserved |
| REC-B06 | critical | TLS/KMS/WAF, audit, retention/export/deletion, restore/PITR, secure logging, abuse/pentest | C05/E04 | target environment BLOCKED; no acceptance |
| REC-B07 | high | real browser RTL/accessibility journey and mobile validation | B02/C02/E02 | Chromium executable missing in current environment; VM/HTTP not equivalent |
| REC-B08 | critical | AI source/claim grounding, safe tool boundary, injection/tenant isolation, abstention, evaluation, cost | B04/C04/E02 | not operational; no unverified forecasts |
| REC-B09 | critical | customer validation 12–20 interviews, observed repeated jobs, legal review, paid offer/contract, unit economics/operating support | D01/D03/D04 | no customer/contract evidence, pricing not approved |
| REC-B10 | high | catalog expansion coverage and deep product workflows, unverified competitors and current Iran rules | A01/A02/A03/A05 | desk research partial; no exhaustive claim |

Dependency order: data rights and market rule registry + domain acceptance; profile/identity and database; real ledger + fund/valuation; research/alerts/journal; subscriptions/PSP; representative staging; independent acceptance; commercial launch. Independent synthetic development can proceed while external gates are blocked. No mock-to-production shortcuts.

## Quality gate register (increment scope)

| Gate | Actual evidence, reviewer | Outcome | Authorized next |
|---|---|---|---|
| G00 | GitHub inventory, current gap/reuse register, original hashes, historical evidence; COA | PASS scoped audit | bounded dependent research/engineering |
| G01 | market localization register, fresh official desk review, prior studies retained; COA | PARTIAL — workflow/pricing/authenticated coverage and customer observations incomplete | preserve findings, targeted research |
| G02 | 33 IDs, unique 113 cases, 125 dependency references; master matrix; COA | PARTIAL — full candidate scope selection/customer validation open | do not reduce scope; implement verified slices |
| G03 | per-ID adaptations and 14 localization contracts; COA | PARTIAL — effective-dated authoritative exchange/tax/settlement rules blocked or not verified | synthetic rules only; no live assumptions |
| G04 | existing domain architecture plus current boundaries, data ownership; COA | PARTIAL — production DB/identity/market/payments and 1000 active capacity not proved | reversible scoped local development |
| G05 | ledger and fund research implementation, scoped regression and HTTP evidence; QA | PARTIAL — mandatory 113 full operational cases not accepted | further independent vertical slices |
| G06 | local data/security, separate payment reference, business model; QA | BLOCKED — real PG/IdP/PSP, security and commercial evidence absent | verify local code, prepare authorized staging |
| G07 | independent local QA and load evidence; QA | FAIL local cold and paced latency; full operational acceptance BLOCKED | retain raw evidence, remediate |
| G08 | reproducible local executable, code and gate register; COA | BLOCKED for operational release | development build only, no public deployment |

**Final Definition of Done:** all 22 directive conditions remain binding. Product mission, traceability, localization, calculations, licensed data, profile and security, payments and entitlement, performance, deploy/monitor/restore, commercial value and independent auditor are separate acceptance checks. No aggregate percentage or local pass overrides a blocker. See [final increment evidence](../v1/evidence/recovery-summary.json). 

## Observed acceptance results

- Integrated local regression: **131 Node tests passed**, 0 failed/0 skipped; 13 UI VM model assertions and 17 commercial assertions also passed. Includes 9 independent recovery results (7 subtests + parent + payment). Separate reference baseline 27/27 metadata/oracle checks; not counted as operational acceptance.
- 17 capabilities have partial local synthetic implementation, 10 reference-only, 6 specification/UI only. None of the 33 is accepted as fully operational V1.0; 113 specified tests remain full-product acceptance open.
- Cold run: 1,000 distinct authenticated principals and tenants, 11,200 HTTP calls, zero errors, exact DB reconciliation (2,000 ledger events), 473.47 RPS, p95 10,817.03ms, p99 20,771.27ms, 1,000 peak in-flight. FAIL.
- Paced run: same 1,000/11,200, zero errors, exact reconciliation, 277.54 RPS, p95 838.90ms, p99 2,101.23ms, peak 432 in-flight. FAIL. Gates unchanged (p95 500ms, p99 1500ms). Shared executor, short local runs; no sustained capacity conclusion.
- Payment and PG adapters: 68 scoped local tests pass (included in 131); actual PostgreSQL invocation exit 2, `psql` absent. Real browser execution blocked by missing Chromium. Real data feed, external identity, payment, load/recovery, operational monitoring and commercial approvals remain open.
