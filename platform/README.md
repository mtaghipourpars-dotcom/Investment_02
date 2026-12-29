# Production Data & Identity Platform — Increment 1 (candidate)
2026-12-29. Baseline: `ba90bc45077561b82c26a2a9d9207b4f6e27a278`. This is a new bounded engineering slice, not a live service or an approved production stack. Existing V4 private demo and its D1 data remain unchanged. Preserve all 33 functional capabilities and prior evidence.

## Engineering ownership and collaboration
| Role | Deliverable | Acceptance responsibility |
|---|---|---|
| Product owner (human) | Product scope, privacy/legal boundary, environment/cost and release approval | Owner gates |
| Lead architect/integrator (ChatGPT) | Cross-domain contract, API, threat boundary, integration, repository and status register | Do not accept own work without QA evidence |
| Data Platform agent | PostgreSQL roles, migrations, data invariants, RLS, synthetic fixtures and rollback-only tests | SQL integration + review |
| Identity & Access agent | Trusted JWT access token validation, live membership/session lookup, resource authorisation and tests | IAM negative tests; IdP contract |
| QA/SRE agent | Independent adversarial checks, acceptance runner and capacity/recovery gate | Evidence of actual runtime, retain failures |
Agents are turn-scoped execution roles, not continuously running staff. Restart from repo evidence, never repeat completed checks without a reason. No team member deploys or provisions public/paid services independently.

## Scope of this increment
- PostgreSQL 16+ **candidate** migration with distinct NOLOGIN roles (owner, auth, API), 10 domain/identity tables, role grants, forced RLS scoped by tenant and individual principal, transaction-local context revalidation and immutable history. Exact schema and fixtures in [data](data/).
- Auth: RS256 access token profile (not ID token), explicitly configured HTTPS issuer, API audience, client IDs, public JWKS snapshot, bounded claims/times, active tenant membership and session checks every request; roles from DB, never token role. Own-person data only even within organization; viewer read-only. Step-up policy defined for export/revoke, not yet exposed as endpoints.
- API: four routes composed from independent identity and database adapters, no live provider or browser frontend migration. Account sessions must be provisioned by trusted server process, not by accepting unverified browser IDs. No trade/brokerage/custody or payment endpoints. Profile 13 fields unchanged from V4 reference; explicit consent events record initial values/change, no legal notice approval yet.
- Database-level append routines include decision snapshot, schema version, exact profile association; portfolio/ledger schema is constrained, not wired to API. Legacy billing/entitlement remains mock V4 only.
- Private data context is not logged. HTTP returns correlation ID, no-store, bounded payload and history. App adapter uses separate auth and API DB pools and a transaction-local config; parameterized SQL only. Never let a browser connect to DB or choose DB role. Staff governance/legal retention/export/erasure/backup WORM remain open.

## Dependency and trust flow
Browser -> verified IdP access token -> API permission check -> restricted auth DB (issuer/subject/tenant selector/session/iat lookup) -> restricted API DB transaction (tenant/principal/session/iat set locally) -> current-context revalidation + RLS -> append profile + consent + audit atomically -> response. Never use an ID token, tenant/user header alone, user-claimed role or token-supplied key URL as authority. An application DB credential is security-critical: custom GUCs are request context, **not an independent cryptographic proof against a compromised API role**. Deny direct DB network access; use separate minimal roles, fixed queries and independently test role boundaries, injection and pooled context reuse.

## API contract
| Route | Authorization | Output |
|---|---|---|
| GET /v1/me | active membership / own | principalId, tenantId, role |
| GET /v1/profile | own profile read | latest version and bounded values (version 0 if no profile) |
| POST /v1/profile | owner/member own write | versioned profile; JSON {expectedVersion,requestId,values}; 409 stale/idempotency conflict |
| GET /v1/profile/history?before=...&limit=... | own read | cursor history, max 50 |
All requests require Authorization Bearer access token + tenant selector X-Tenant-Id (untrusted until membership check). No cookie auth, no CORS cross-origin browser support. Request max 8KiB, output no-store, generic errors, bounded route handling, no raw token or profile logged. Direct server composition in [app/index.mjs](app/index.mjs); loopback HTTP transport in [app/http.mjs](app/http.mjs). Caller passes public origin and separately configured node-postgres-compatible pools; runtime driver and real DB not provisioned. Proxy/TLS, timeouts, admission limits and connection-pool settings require staging verification. Mock tests do not prove PostgreSQL behavior.

## Reproduce / acceptance
From repository root, no dependencies or real data needed for local test:
```bash
bash platform/qa/run-acceptance.sh local
```
For PG tests only: separate new disposable PostgreSQL >=16 cluster, secure connection config with admin migration role; database starts with investment_qa_ prefix, no existing schema or roles. Use command in [QA runbook](qa/acceptance.md); script refuses unsafe/non-fresh environment. This applies cluster-wide roles; never run it on a shared or production cluster. No production credentials should be stored in this repo or a chat log.
Next: provision approved isolated staging DB and provider test tenant, establish login/session provisioning and verified contact, integrate supported driver with restricted LOGIN roles mapped to NOLOGIN groups, implement live JWKS lifecycle, verify authorization and MFA with real provider, run SQL tests then real API/database tests. Add exact dependency lock/CI and supply chain audit before deployment. Add monitoring, encrypted backup+PITR+restore, privacy lifecycle, audit retention and production workload tests before general availability.
See [acceptance matrix and operational runbook](qa/acceptance.md), [status and team backlog](../docs/production-platform-delivery.md), [previous operational-readiness evidence](../docs/operational-readiness.md).

## Recovery increment (2026-12-29)
The [recovery platform register](recovery.md) records new candidate consent/audit/decision history adapters and the separate [synthetic payment and entitlement reference](payment/README.md). Historical Increment 1 evidence above is preserved. The new references are not live production components; open gates and actual scoped test results are recorded in [recovery-platform.json](evidence/recovery-platform.json).
