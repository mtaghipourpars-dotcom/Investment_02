# Production Data & Identity — independent QA / SRE acceptance

**Status: release BLOCKED.** Scope: synthetic non-production reference only; every execution result must identify commit, UTC timestamp, exact platform/DB/IdP versions and test environment. All acceptance targets below are provisional engineering gates aligned with owner NFR; owner approval and verified environments are still required. Previous local SQLite benchmark (commit `ba90bc45077561b82c26a2a9d9207b4f6e27a278`) is baseline, not a PostgreSQL/production pass.

## Execution layers and evidence

See [independent execution evidence](evidence.md) for the actual scoped run and blocker. [CI candidate](ci-candidate.yml) is intentionally dormant pending approval.

| Layer / owner | Reproducible command or artifact | Pass criteria | Initial status |
|---|---|---|---|
| Identity engineering | `node --test identity/*.test.mjs` | trust issuer/audience/client, algorithm and key allowlist, expiry/nbf/session age; all invalid input denied | Local tests PASS — scoped source tests |
| QA | `bash qa/run-acceptance.sh local` | identity and independent QA tests pass; no live claim | Local tests PASS — scoped source tests |
| Data engineering + QA | `bash qa/run-acceptance.sh postgres` with dedicated disposable PostgreSQL >=16 cluster, role provisioner, `QA_DISPOSABLE_CLUSTER=YES`, `PGDATABASE=investment_qa_<suffix>` | apply migrations+seed+test+independent SQL; membership status/session revocation/RLS/no update+delete and no connection-context leakage | BLOCKED until runtime |
| App + QA | HTTP API live on same PostgreSQL and verified test IdP; authenticated A/B journeys | actor mapping, ownership, idempotency, invalid payload limits, denied status, no unintended cross-tenant exposure, writes atomic with audit | BLOCKED |
| Security engineering | scoped threat model; SAST/SCA/SBOM/secret scan; independent pentest and retest | no known unresolved critical/high findings; least privilege; MFA step-up and revoked sessions enforced | BLOCKED |
| SRE | workload manifest below; independent load driver (no localhost demo conflation) | 1000 distinct simultaneously active authenticated users; no data leak, duplicate write, missing audit or financial inconsistency; SLOs below | BLOCKED |
| SRE + data | recovery drill and evidence ledger | fresh isolated restore with verified checksum, PITR window, RPO <=15min/RTO <=4h; validate all tables and negative isolation after restore | BLOCKED |
| Privacy + product | data inventory + field purpose/consent + export/closure/delete/retention | legally reviewed policy, tests for tenant-restricted export, correction versions, revocation, legal hold and deletion scope | BLOCKED |
| Commercial + security | provider sandbox negotiation + idempotency, settlement/reconciliation tests | no card credentials, no live payments, mismatch never grants entitlement; verified contract/legal acceptance | BLOCKED |

**Configuration/credentials:** run local without network or secrets. No production DB, actual customer data or credentials in these tests. PostgreSQL command assumes a **new disposable cluster**, not simply an empty database inside a shared cluster: roles are cluster-scoped. The harness will refuse unless the name and opt-in gates match, check server version/schema/roles, and then apply new SQL. Supply credentials securely (PGPASSFILE outside repo with restrictive permission, or peer authentication); do not store them in any evidence file. The harness deliberately does not install runtimes, create DB instances, provision external identities, or silently reuse a nonfresh cluster.

## Independent negative coverage

| Test ID | Action / boundary | Observable expected outcome |
|---|---|---|
| I-01 | forged JWT, empty/unknown kid, issuer/audience/client mismatch, disallowed algorithm, signature tamper | 401 and no DB context created |
| I-02 | invalid exp/nbf/iat, wrong typ, revoked/missing session, closed principal or membership | deny; no user data/action |
| I-03 | authentic A selects B's tenant, role/subject headers or resource ownership substituted | deny; identity mapped from verified claims + live DB, not header |
| I-04 | same-org peer/owner tries reading another's private profile/consent | no rows or explicit denial; no expansion from org role alone |
| I-05 | privileged action without fresh approved MFA evidence | deny; no action/side effect |
| D-01 | app role reads with no context or after COMMIT/ROLLBACK | no tenant rows |
| D-02 | invalid composite relation/membership/tenant reference | rejected; no orphan rows |
| D-03 | repeated profile request ID same payload then tampered payload and stale version | same original result, then conflict; history invariants intact |
| D-04 | update/delete immutable history/audit/consent by API or auth role | privilege denied; history unchanged |
| D-05 | context values change between pooled users, missing/invalid identity/session or revoked session | fail closed; cannot leak previous user |
| A-01 | pagination bounds, unknown field, too-large request, content-type and cross-origin policy | controlled 4xx; no raw errors, no log token |
| A-02 | duplicate/concurrent update and audit failure injected | exact one committed profile version per request; no partial business write |
| A-03 | attempt request as other user, invalid JWT, viewer tries write | denied; no cross-tenant or privilege escalation |
| A-04 | query/body injection and unexpected SQL-like values | validated/parameterized; no DDL/error disclosure |
| O-01 | disable DB/cache/provider/replica in test | bounded timeouts, backpressure, no unsafe cached authorization; reconnect/retry invariants |
| O-02 | separate long-running report/market worker queue saturation | interactive latency within gate; oldest-job/queue alert; no unbounded growth |

Coverage labels are requirements until the precise test command and execution evidence exist. The local identity tests and disposable DB unit tests cannot substitute for end-to-end IdP, HTTP and PostgreSQL integrations.

## Capacity verification: 1000 authenticated active users

Use a dedicated non-production deployment and synthetic data sets (at least 1000 unique principals, meaningful historical market/portfolio/profile sizes, 1000 unique sessions, individual and organization/role mix). Tokens issued or refreshed via the configured test IdP; not one shared JWT. Generate load from independent hosts near target region, use TLS, report CPU/memory/NIC of driver and server, build SHA and topology. Verify each identity and tenant scope in a preflight sample, never trust token decode as authentication. Test:
1. Cold cache / synchronized login/reconnect, gradual ramp 100→250→500→1000, then hold active 1000.
2. Steady state >=60 minutes; soak >=8 hours (fresh token refresh); realistically randomized 10–20s action think time, varied payload/history sizes. Interactive requests plus independently scheduled market ingestion, research/agent and report jobs. Target 150–300 RPS hypothesis, measure actual action rate and fan-out. Do not equate 1000 idle tabs to 1000 active users. Measure per-endpoint and total.
3. Stress until failure, recover then repeat; failure drills for one API replica, DB failover, cache/queue outage, slowdown, IdP unavailability, provider sandbox fault; use bounded retry with jitter and preserved idempotency. No weakening auth or audit to raise performance.
4. Adversarial cohort continually probes unauthorized requests; count expected 4xx separately from unexpected errors; distinguish HTTP success from returned identity/tenant/financial invariants. Reconcile all writes and audit/entitlement IDs against requests after each run.

Provisional gates (all required): synchronous API p95 <=500ms, p99 <=1500ms, unexpected error <0.1%, headroom >=30% (CPU, memory, DB connection pool and worker queue), no growing queue under steady load, all identities active, **zero** data leak/lost writes/duplicate writes/financial inconsistencies/audit gaps. Separate asynchronous job completion SLO to agree and document before full acceptance. Keep failures and report per-route bottlenecks, rate/latency histogram, request count, machine/db/pool saturation, retries, queue, failover and recovery timings. Source-level or in-memory performance only gives scoped evidence and cannot pass this gate.

## Backup and recovery (proposal requiring approved retention)

- Encrypt backups and WAL/PITR, separate keys and roles, monitor last successful backup and integrity checks; store immutable copy separate from primary; no credentials or synthetic/real data mixture in logs.
- Before customer data, restore a synthetic backup to a separate network/isolation boundary; timestamp a committed sentinel before and after intended recovery point and validate point-in-time selection. Compare row counts, FK and uniqueness constraints, audit and profile version history, membership/session policies, entitlements and reconciliation.
- Record disaster declared UTC, restored service UTC, most recent restored committed event UTC; derive measured RTO and RPO. Provisional targets RTO <=4h/RPO <=15 minutes, not met by assumption. Revoke stale sessions after restoration, run tenant-negative and idempotency tests before reopening. Quarterly and before major migration repeat drill and rotate keys securely.
- Migration dry run/forward compatibility, lock/time budget, tested rollback/recovery path, operator approval. A backup with no successful restore drill is not production acceptance evidence.

## Operational metrics and escalation

Structured telemetry with opaque correlation ID, endpoint template, status class, duration, workload class and environment only. Never log JWTs, secret, card data, free-text personal information or identifiers as metrics labels. Audit events separate from operational metrics, append-only, access separately restricted; authorization denials and privileged changes independently alerted. Monitor RPS, per-route percentiles, unexpected errors, CPU/memory, DB lock waits/pool usage, queue depth/oldest age, token/revocation errors, backup/PITR freshness, provider circuit, discrepancy queue. Initial thresholds: p95/p99 breach sustained 5 minutes, >=0.1% unexpected errors, saturation >70% or queue increasing sustained 5 minutes, any cross-tenant read/write or missing financial/audit event page immediately; tune for false positives after baselining. Status alerts protect privacy and contain no tokens. On suspected data leak: block affected endpoints/sessions, preserve immutable evidence, isolate system, assess scope and legal notification obligations, recover from verified state, document remediation and independent retest. Assign named on-call staff and verify notification before any launch; not currently staffed.

## Data lifecycle

Classify identity/credential references, consent, profile, personal finance, billing, audit, operational telemetry and public market data. Minimize data; only internal stable ID plus verified issuer/subject from provider, no credentials. Identity/profile/billing/portfolio separately owned and access constrained. Version profile corrections; check consent state at collection time and represent revocation in append-only history; never regenerate old decisions from current profile. Proposed logs 90d, security audit 12 months; billing/legal/consent/finance retention requires legal decision. Erasure not automatic while legal hold applies; design verified deletion/export request auth (step-up when appropriate), narrow export links, audit, retention purge with separate privileged procedure, backups age out per approved policy, avoid leaking other principals or organization peers. Test account closure, export, policy-based erasure, revocation, restoration and legal hold conflict; no real user data before approval.

## Evidence template

Record a machine-readable result with test ID, timestamp, commit, test command, scope (synthetic/local/isolated staging/live), environment, input fixture version/hash, status (PASS / FAIL / BLOCKED / NOT_RUN), result counters/timings, raw non-sensitive log path, defect link, retest status and accountable reviewer. An unavailable dependency is BLOCKED, never PASS. A code artifact or acceptance checklist alone proves no runtime gate.
