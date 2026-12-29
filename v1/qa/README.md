# V1 local release candidate — independent QA / SRE

**Scope:** Synthetic local-only runnable V1 using actual loopback HTTP, actual on-disk SQLite and server-signed RSA access tokens kept behind opaque HttpOnly fixture cookies. It is not production authentication, PostgreSQL, commercial release or capacity sign-off.

## Reproduce

From repository root, Node.js 24+:
```bash
node v1/qa/run-release.mjs
node --test v1/qa/http-integration.test.mjs
node v1/qa/load.mjs 1000 /tmp/investment-v1-cold.json cold
node v1/qa/load.mjs 1000 /tmp/investment-v1-warm.json warm
node v1/qa/load.mjs 1000 /tmp/investment-v1-paced.json paced
```

All load tests create their own temporary private database and loopback server, provision only synthetic fixture identities, and dispose the temporary DB after inspection. No network target argument or actual customer credentials. The 1000-load fixture is explicitly enabled only in the harness. Cold and warm synchronized bursts return exit 1 if local provisional latency or integrity gates fail; this is intentional, not an aborted run. Use a separate result filename; **do not overwrite historical failures**. Production acceptance is always independent. Reports include login counts outside measured workload, peak active journeys, outstanding HTTP, p50/p95/p99/max, per-route percentiles, HTTP status counts, throughput, reconciliation and combined-process RSS. 
- Cold: staggered login, then all user journeys begin together; this is only an HTTP connection/request burst (login sockets may be reused), not a cold database benchmark.
- Warm: all-user measured-separately GET /v1/me prewarm after staggered login, then synchronized journey burst.
- Paced: all 1000 journeys start together, deterministic pseudorandom initial delay 0–10s, then 1–3s accelerated fixture think time between HTTP steps. This is not a 60-minute sustained run or a real-user 10–20s think-time model.
- Each user reads identity, reads then writes profile, writes decision, reads synthetic portfolio, checks own history; every tenth user creates and verifies one mock software-service order. The server verifies 1000 distinct principals and tenant bindings through live local session/identity lookups. Each measured HTTP call is real; reconciliation verified after server close directly against durable database counts and per-journey readbacks. No real payment.

## Observed results (2026-12-29)

| Run / report | Complete journeys | HTTP calls | Errors | P95 ms | P99 ms | RPS | Local provisional gate |
|---|---:|---:|---:|---:|---:|---:|---|
| Initial [burst](load-1000-result.json) | 1000/1000 | 6200 | 0 | 4054.63 | 5440.41 | 1048.02 | FAIL |
| Backlog 2048 [cold retest](load-1000-retest-cold.json) | 1000/1000 | 6200 | 0 | 4085.22 | 5143.27 | 1108.18 | FAIL |
| Backlog 2048 [warm retest](load-1000-retest-warm.json) | 1000/1000 | 6200 + 1000 prewarm separately | 0 | 3180.22 | 4142.78 | 1150.54 | FAIL |
| Backlog 2048 [accelerated paced](load-1000-paced.json) | 1000/1000 | 6200 | 0 | 4.59 | 12.20 | 255.90 | PASS (24.228s scoped paced ONLY) |

All four runs: 1000 distinct authenticated principals and tenants, 1000 peak virtual active journeys, exact durable counts: 1000 profile versions, 2000 consents, 1000 decisions, 4200 audit rows, 100 mock orders, 200 billing events, 100 verified orders. 0 foreign key violations; SQLite integrity check `ok`; no journey errors. Bursts had 1000 simultaneously outstanding HTTP calls, paced peak was **27**, not 1000 simultaneous HTTP calls. These workloads are different; do not compare paced and burst p95 as identical workloads. Provisional p95 <=500ms / p99 <=1500ms met only in accelerated paced model. Warm prewarm had p95 795.90ms; excluded from measured journey but separately reported. First/second route backlog dominates burst tails; the actual bottleneck is not conclusively diagnosed. Potential contributor is synchronized socket/connection creation and single-process event loop; collect driver/server traces, kernel socket stats, CPU and DB waits in independent staging before remediation. The backlog tuning did not clear burst gate. No security or audit controls were relaxed. Combined server+generator RSS is not separate resource headroom. 
Node regression: 93 tests passed (including 15 independent real HTTP integration test entries, 14 subtests plus parent; prior platform 50, V1 data 15, V1 identity 13). UI model assertions 13 + commercial 17 also passed, verifying 33 capability mappings and synthetic rendering model, not actual browser runtime.

## Evidence boundaries and readiness

[Machine-readable release evidence](release-evidence.json). HTTP suite checks unauthenticated access, opted-in-only load IDs, intentional synthetic login, cookie integrity, origin/CSRF/rebinding rejection, profile schema/version/idempotency and concurrent compare-and-set, same-organization/private cross-tenant scope, stale expected-actor guard, consent-gated activity/decision history/keyset, server-priced mock billing replay/mismatch, no live trading or payments, session refresh/logout revocation, actual restart persistence, SQLite immutable triggers and FK integrity. The expected-actor headers are only a client stale-session safety check, not an authorization credential; verified cookie and current data ownership remain authoritative. Browser UX automated real DOM/interaction coverage is not yet executed.
Actual production PostgreSQL runtime unavailable in this executor (no psql/postgres). Previous PostgreSQL tests remain BLOCKED. No external IdP or real MFA, public TLS, real PSP, live market feeds, production load with 60min/8h soak, independent distributed load generators, failover/provider/queue stress, backup restore/PITR, production security/pentest review or legal retention/consent approval. No customer data or public access authorized. These are tracked in production platform QA acceptance.
