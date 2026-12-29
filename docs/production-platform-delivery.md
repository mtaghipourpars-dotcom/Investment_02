# Production Data & Identity Platform — delivery charter & evidence register
Date 2026-12-29. Status **Increment 1 implemented, local validation PASS, production BLOCKED**. Prior operational reference was confirmed committed on main at `ba90bc45077561b82c26a2a9d9207b4f6e27a278`. Source of truth is Investment_02. This work does not replace the V4 private demo or approve the proposed detailed architecture under DEC-012.

## Mandate and team (execution for this increment)
Owner: product vision, non-negotiable 1000-user and security gates, pricing/legal/funding/launch authority. AI lead: coordinate dependencies, integrate and record evidence, propose decisions for owner, prevent unauthorized changes. Data agent: design and implement schema, transactions, RLS/grants, fixtures. Identity agent: authentication, identity provider contract, authorization and session controls. QA/SRE agent: independent tests, gate report, reliability and release blockers. All three specialized agents participated in this increment; not autonomous persistent staff. For subsequent work, derive tasks from this register and restart agents as needed. Separate review of data/identity/QA outputs, no acceptance by code author alone. No external paid services, public access, customer data, real funds or production deployments without owner decision. Agents cannot place trades.

## Evidence map
| ID | Owner | Deliverable | Evidence at increment 1 |
|---|---|---|---|
| PDI-01 | Data | Ten-table schema and migration, roles and six forced-RLS tables | [SQL](../platform/data/001_identity_data.sql); authored, PG runtime BLOCKED |
| PDI-02 | Data & IAM | Principal, tenant & membership resolution; live session/revocation revalidation; own-only profile | DB contract + JWT tests; true DB runtime BLOCKED |
| PDI-03 | Identity | Signed access token verifier with trusted issuer/audience/client/JWKS, own-only RBAC/ABAC, step-up policy | [IAM tests](../platform/identity/identity.test.mjs): 18 pass, synthetic RSA; actual provider BLOCKED |
| PDI-04 | Lead | Integrated profile/user/history HTTP API, idempotency, validation, transaction-local context, error sanitisation | [App tests](../platform/app/): 25 pass including loopback, simulated DB driver |
| PDI-05 | QA | Independent synthetic signed-token HTTP negative scenarios | [QA](../platform/qa/identity-http.test.mjs): 7 pass |
| PDI-06 | QA & data | Run migration/seed, role isolation, RLS, atomic writes, context reset, immutable audit | [runner and independent SQL](../platform/qa/): BLOCKED, psql unavailable, exit 2 |
| PDI-07 | Lead & QA | Evidence ledger and repeatable run commands | [evidence](../platform/evidence/increment-1.json): 50 distinct local pass / 0 fail / 0 skipped; no production DB pass |
| PDI-08 | IAM & QA | Real IdP account registration/recovery, MFA, JWKS rotation and session provisioning/revocation, browser security | NOT RUN; provider and isolated test tenancy not selected |
| PDI-09 | QA/SRE | 1,000 active authenticated users with real mix; no leak, loss or duplicate writes; p95 <=500ms/p99 <=1500ms provisional; steady 60min/8h soak; failure/recovery | BLOCKED; prior SQLite latency failure remains open |
| PDI-10 | QA/SRE & Data | TLS/KMS/secrets, backup/PITR restore, telemetry and incident response | NOT RUN; infrastructure and independent test required |
| PDI-11 | Product & security | Privacy/retention, profile notice, access/export/correction/erasure, legal hold, terms, provider and data rights | NOT RUN; owner/legal gate |
| PDI-12 | Lead | Bridge validated production API to V4 UI without altering functional scope | NOT STARTED; no V4 deploy this increment |
| PDI-13 | Independent security | Threat model, dependency audit, penetration test, remediation/retest | NOT RUN; release blocker |

## Ordered next increments / Definition of Done
1. PDI-06: provision a separate disposable PostgreSQL >=16 cluster under approved cost/network policy. Run SQL harness on clean database and capture version, exact commit, complete non-sensitive logs. Fix and rerun any failures; no live data. CI candidate is intentionally inactive until CI image/action pins and runner are reviewed. If DB test fails, stay here.
2. PDI-08: approve an IdP candidate reachable in intended market and jurisdiction; evaluate operational cost, authentication UX, contact verification, MFA/recovery, OIDC/OAuth access-token format, PKCE, refresh rotation, verified JWKS trust/rotation, session revoke propagation and claim agreement. Real test tenant, no account passwords collected by application. Assess provider access/availability in Iran, no commitment yet.
3. Integrated staging: approved driver and lockfile, separate restricted service-login roles, protected TLS, secrets, environment isolation, HTTP transport, bounded auth DB timeout, actual token-to-PostgreSQL HTTP test, concurrent update/idempotency and isolation across recycled connections. Add actual provision/revoke workflow and operational security events; test fail closed during outage. No support/admin interface without privilege model.
4. Production operations: approved privacy/retention, export/delete/closure, encrypted backup + restore evidence, telemetry/WAF/limits, incident response, separate audit archive, independent security review.
5. Capacity: 1000 concurrent authenticated journeys, workload mix/steady and stress/failover, p95/p99 gate and data reconciliation; optimize, do not relax security. Old demo load result is not replacement.
6. Connect only accepted services to V4 and later commercial pilot; payment provider remains separate sandbox phase, no custody or actual transactions. Owner signoff at architecture/infra cost decision and release.

## Standards references
- PostgreSQL 16 row policies / FORCE RLS: https://www.postgresql.org/docs/16/ddl-rowsecurity.html and https://www.postgresql.org/docs/16/sql-altertable.html
- Transaction-local context: https://www.postgresql.org/docs/16/sql-set.html
- JWT access-token profile: https://www.rfc-editor.org/rfc/rfc9068.html
- OIDC Core and login contract: https://openid.net/specs/openid-connect-core-1_0.html
- Prior NFR and previous security design remain authoritative product constraints; new code is a candidate and evidence-limited.

## V1 first runnable candidate — 2026-12-29
[V1.0.0-rc.1 local runbook](../v1/README.md) and [release register](v1-release-register.md) extend the prior platform slice using real file-backed SQLite, local-only synthetic identity, integrated 33-route workspace, durable profile/consent/decision/audit/mock billing. 93 Node tests + 30 scoped UI/commercial assertions pass; four 1000-user local loads yield full integrity and zero errors, paced provisional latency pass, burst latency FAIL. Actual PostgreSQL/IdP/provider/browser runtime/full production acceptance remain open. V4 hosted demo unchanged.
