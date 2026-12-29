# V1 local persistent data layer

**Executable local/synthetic release only.** Use Node 24 built-in `node:sqlite`. No dependencies, no network/real gateway, no real user data. The Production PostgreSQL candidate in `platform/data` remains unchanged and is not validated by these results.

```bash
node --test v1/data/local-data.test.mjs
```

Actual tests run on a temporary filesystem database, not memory. Fifteen test results (14 named subtests + parent) passed, including SQLite integrity/foreign-key checks, immutable triggers, atomic rollback after injecting a consent insert failure, second independent connection, and close/reopen persistence. This is a scoped data test, not a production load or security acceptance.

## Durable implementation

`createLocalData(path,{clock?})` in `local-data.mjs` requires a durable file path; constructor rejects in-memory and arbitrary SQLite URI paths. New databases are marked by application ID and schema version. Unknown or nonempty unversioned schemas fail closed. SQLite STRICT tables, foreign keys, recursive triggers, WAL, FULL synchronous and a 3s busy timeout. Use a private, owner-accessible directory; main database mode forced to 0600. Keep database and WAL/SHM sidecars outside a served/static directory, never share or commit them. Do not copy a live SQLite main file without consistent checkpoint/backup. Full disk encryption, restore/PITR, host access control and secret management are deployment gates.

Profile, consent, decision, successful business audit, mock billing-event histories are immutable under ordinary DML. Orders permit one pending -> verified/review/failed transition; frozen identity/offer/price fields are checked in order trigger. Price matrix also constrained at DB level. Composite foreign keys and scope predicates bind each record to tenant + principal. Local sequence cursors per scope avoid cross-tenant sequence disclosure. All reads and writes revalidate the session and role inside a transaction. SQLite does not provide production RLS, separate DB roles or protection against a privileged process editing the file; the trusted local API is the security boundary and must never expose arbitrary database operations. A revoked session cannot be reprovisioned. Transactions that were already authorized/in-flight before revocation may complete.

## Interface

- `resolveIdentity({issuer,subject,tenantId,sessionId,issuedAt})` returns the exact existing platform identity fields or null, rejecting missing/inactive/expired/revoked/invalid contexts. Session reference is tenant-bound, bound to verified issuer/subject via a trusted local fixture service.
- `provisionSession({issuer,subject,tenantId,sessionId,issuedAt,expiresAt,role='member',tenantKind='individual'})` (alias `provisionSyntheticSession`) only for synthetic trusted session setup, never a public endpoint. Returns principalId,tenantId,role,sessionId. Repeat exact fixture setup is idempotent and existing role/kind must match; it cannot change roles, provision a second person into individual tenant, or reactivate a revoked session. `revokeSession({issuer,subject,tenantId?,sessionId,revokedAt?})` alias `revokeSyntheticSession` idempotently returns true for a known session; unknown false.
- `getProfile(ctx)`, `listProfiles(ctx,{before=null,limit=20})`, `appendProfile(ctx,{expectedVersion,requestId,values},correlationId)` match the platform handler. Twelve-plus-one exact V4 fields, no free-form, UUID request ID, generated version prior+1, immutable consent history on first profile and each consent change. UUID case normalized.
- `listConsent`, `listAudit`, `listDecisions`, `listMockOrders` accept same paging (1..50), return `{items,nextBefore}`. Non-profile cursor is a monotonic owner-scoped sequence; no row identity leakage.
- `appendDecision(ctx,{requestId,choice,sourceVersion},cid)`: only review/no-action, initial/corrected. Snapshot current version and fixture exposure 1800/1650 basis points; rejects client exposure or profile version. No recommendation or trade execution. Retries reuse original decision.
- `recordActivity(ctx,{requestId,page},cid)`: requires explicit profile activity consent, records one successful view for a fixed page enum; repeat same request is idempotent, changed page rejects, consent false returns recorded false. Security denials need a separate telemetry channel; this is successful business audit only.
- `createMockOrder(ctx,{requestId,sku,cycle},cid)`: server-side V4 offer matrix only. `verifyMockOrder(ctx,{orderId,scenario},cid)`: scenario success/mismatch/cancel; server synthesizes proof and checks stored amount/authority. Verified has mock reference; mismatch -> review; cancel -> failed. Verification terminal replay returns original state (no duplicate payment/billing/audit event). No production payment processor or actual entitlement.
- `close()` closes database and cached statements; reopen same path for persisted state.

Every store operation requires server-owned verified context (tenantId, principalId, role, sessionId, issuedAt); do not build it from browser headers or client payload. Adapter queries are prepared; only fixed allowlisted table/key identifiers are composed.

## Limits

Local synthetic issuer fixtures and offer notice candidate are not production authentication, consent or terms. No real bank authorization, KYC, customer capital, deposit, settlement, trading, migration of V4/D1 data, high availability or multi-host usage. No production tenant RLS. PostgreSQL execution, managed infrastructure, live IdP/MFA, provider provisioning, legal privacy/retention workflows, performance and independent security still require their own gates. 
