# Investment_02 V1.0.0-rc.1 release register
2026-12-29 · Local synthetic reference for integrated first version, not approved for sale or public launch. Starting point `f18063e70bb9afe8d5bf443a9c4f4ae8653384e4`. Owner requests team re-formation, sequential execution, strict oversight and first release without intermediate decisions. No production service/expense created; no change to the existing private V4 Site.

## Team and actual work
| Role | Goal | Actual output and responsibility |
|---|---|---|
| Product owner | Direction, acceptance gates, cost and legal authority | Existing non-negotiable 1,000 active users, useful profile, security; self-directed no trading/custody |
| AI lead/integrator | Coordinate, sequence, API/UI integration, ensure evidence and repo coherence | Loopback server, 33-route UI, fixture login, cross-tab guard, release runner, candidate release and evidence register |
| Data Platform agent | Durable local data, scoped transactions and audit/payment integrity | SQLite migration, scoped store, synthetic session contract, 15 local DB tests |
| Identity & Access agent | Secure local fixture identity, token/session lifecycle | RSA access token verification, opaque cookie, refresh/revoke, 13 local tests |
| Independent QA/SRE agent | Negative cases and capacity evidence | Real HTTP integration, four 1,000-user load tests, defects and residual gate report |
All three specialist agents actually worked in this increment; not continuously-running autonomous staff. Independent QA performed tests and challenged session-switch behavior; lead implemented expected-actor guard, cross-tab reset, retest. Product owner decides real infrastructure/provisioning and paid release; no agent may move funds or autonomously deploy to the public.

## Sequential work packages — actual status
| Gate | Deliverable | Status |
|---|---|---|
| V1-01 | Verify previous repo baseline; preserve prior docs, V4 and failure evidence | PASS |
| V1-02 | Local real SQLite schema, persistent profile/consent/decision/audit/mock billing, integrity | PASS scoped |
| V1-03 | Local RSA verifier, fixture identity, session expiry/revocation, own-only tenant principal | PASS scoped |
| V1-04 | Integrated HTTP, UI 33 routes/125 dependency refs, profile/history/orders and account switching | PASS scoped HTTP+VM; real DOM browser BLOCKED |
| V1-05 | Independent negative tests and actual on-disk reopen | PASS scoped |
| V1-06 | 1,000 distinct authenticated active journeys, mixed API, data reconciliation | PASS scoped accelerated paced; **FAIL three synchronized burst latency tests** |
| V1-07 | PostgreSQL real migration, actual IdP/MFA, real provider sandbox, production-grade TLS/KMS/monitoring | BLOCKED/not run; psql/server unavailable, no external infrastructure provisioned |
| V1-08 | Independent pentest, privacy/legal/retention, backup/PITR recovery, 60min/8h load and failover | NOT RUN / release blocked |
| V1-09 | Ship first executable local release candidate, version lock and test instructions | PASS scoped; not production |

## Evidence — do not conflate distinct scopes
- 50 previous platform local contract tests (synthetic JWT, mocked driver) still pass.
- 15 V1 actual file-backed SQLite data tests; 13 V1 identity tests (including actual SQLite session checks); independent V1 real HTTP suite 15 test results including parent suite. Total Node regression 93 pass, 0 fail, 0 skip. UI VM 13 and commercial simulation 17 distinct assertions pass. None constitutes 121 product-functional acceptance criteria.
- Source/fixture [QA runner](../v1/qa/run-release.mjs), [data test](../v1/data/local-data.test.mjs), [identity](../v1/identity/dev-identity.test.mjs), [HTTP](../v1/qa/http-integration.test.mjs). Browser smoke script authored; executor Chromium wrapper pointed to missing executable, launch failed before DOM; no visual acceptance claim.
- Four runs each completed 1000 unique users, 6200 measured HTTP requests, zero HTTP/journey errors and exact DB reconciliation (1000 profiles, 2000 consents, 1000 decisions, 4200 audit events, 100 orders, 200 billing events, 100 verified, zero FK errors, integrity_check ok). Prior baseline latency failures preserved.
| V1 load | p95 ms | p99 ms | rps | Peak outstanding requests | Result |
|---|---:|---:|---:|---:|---|
| [Initial burst](../v1/qa/load-1000-result.json) | 4054.63 | 5440.41 | 1048.02 | 1000 | FAIL |
| [Cold retest backlog 2048](../v1/qa/load-1000-retest-cold.json) | 4085.22 | 5143.27 | 1108.18 | 1000 | FAIL |
| [Warm retest](../v1/qa/load-1000-retest-warm.json) | 3180.22 | 4142.78 | 1150.54 | 1000 | FAIL |
| [Accelerated paced](../v1/qa/load-1000-paced.json) | 4.59 | 12.20 | 255.90 | 27 | PASS scoped local only |
Provisional p95 <=500ms/p99 <=1500ms unchanged. Paced run was 24.23s with all journeys active, random initial delays 0–10s, think time 1–3s. This is not a sustained production workload. No new claim on 1,000 simultaneous production users. Profile/decision/finance test uses synthetic context and iteration, not live financial data or actual payment.
- Earlier burst first GET dominated latency; backlog adjustment failed to cure. Warm shifts bottleneck. Investigation hypothesis: connection scheduling, concurrency and shared process rather than proven DB bottleneck. Need separate generator, real infrastructure and traces, not just larger backlog or weakened auditing.

## Version and controls
Version `1.0.0-rc.1` in [package](../v1/package.json), [runbook](../v1/README.md), no dependency install needed for local path. SQLite file ignored and owner-only on supported filesystem. App-side SQLite scoping is not PostgreSQL RLS. No live credentials, real customer records, copyrighted feeds, payouts, trade or financial advice in this release. User profile is self-described and does not determine suitability. User may choose any synthetic fixture locally. Production authentication/MFA is not the local chooser. Browser UI sample scenarios use synthetic/session-only data; durable profile, consent, decision, audit and mock order are backed by actual file. Service ID for real subscription and entitlement rules are not granted by fake receipt. Prior demo remains unchanged. Do not copy the V1 local server into public hosting even with proxy.

## Next release requirements (retain strict gates)
1. Isolated PostgreSQL >=16 disposable cluster (actual migration, data and independent SQL tests, roles, pooled context, real-driver concurrency); no shared/production cluster.
2. Actual approved OIDC IdP sandbox incl PKCE/BFF, verified registration/recovery, MFA, restricted DB login roles, JWKS rotation and secure session lifecycle. Real customer data forbidden until privacy/legal policy and threat gates. 
3. Coverage from 33/125 static routes to operational capability-by-capability acceptance tests, live licensed market data, portfolio accounting, decision/audit and alerts. No false claim that 33 routes = 33 fully operational features.
4. Production security: TLS, WAF, secrets/KMS, monitoring, restore drill, retention/closure/export, independent security review and remediation.
5. 1,000 user acceptance with actual deployment, independent generator, cold/warm, realistic action mix and 60min/8h sustained, failover and integrity. Address burst p95/p99, do not relax security.
6. Payment provider in approved sandbox and legal/contract review; real provider/reconciliation tests, never custody. Public sale only after owner gate.
