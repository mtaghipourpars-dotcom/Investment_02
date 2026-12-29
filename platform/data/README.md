# Production Data & Identity Platform — PostgreSQL increment 1

Status: executable candidate migration and synthetic rollback-only assertion suite. No PostgreSQL server/client or container runtime was available in the agent environment; PostgreSQL execution and production acceptance are **BLOCKED**, not passed. The previous D1/SQLite operational prototype and its load results are unchanged.

## Fresh disposable integration environment

Target PostgreSQL 16+, a new empty isolated cluster/database. Run the scripts using a trusted migration administrator (the migration creates cluster-wide no-login roles and a schema; simplest in an isolated disposable cluster as superuser). Do NOT run against live data or an existing Investment schema; the migration stops if those role names already exist and is intentionally not an automatic upgrade. Supply a safe connection via environment or service config, never commit passwords, tokens, or real profiles.

```bash
psql -X -v ON_ERROR_STOP=1 "$DISPOSABLE_DATABASE_URL" -f platform/data/001_identity_data.sql
psql -X -v ON_ERROR_STOP=1 "$DISPOSABLE_DATABASE_URL" -f platform/data/002_seed_synthetic.sql
psql -X -v ON_ERROR_STOP=1 "$DISPOSABLE_DATABASE_URL" -f platform/data/003_data_tests.sql
```

The test script runs inside one transaction and rolls back; its seed inserts identity only. Repeat tests against the same seed before any other test writes persistent data. To reset use a newly provisioned disposable cluster (roles are cluster-wide); do not run DROP/cleanup against an existing system. A DBA must explicitly approve/plan production migration, role membership, encrypted credentials/connections, automated backup, PITR and restore tests. The migration is not a provider provisioning script.

## Data and privilege boundaries

- `tenant` is a customer account; organization and individual are explicit.
- `principal` maps issuer/subject from a verified external identity to an internal UUID. `membership` binds principal and tenant, role and state. `identity_session` is a server-provisioned IdP-session reference (not a credential/token). Session creation must be bound to a verified upstream login, expiration, and issued-at; no arbitrary client-driven session creation.
- `investment_owner` owns the schema, no login; not a runtime role. `investment_auth` may only execute the five-parameter resolver against known asserted identity; no direct access to private identity tables. `investment_api` may read personal RLS-scoped data and call validated append functions only. Separate DB runtime service credentials must inherit only the appropriate no-login group; no API owner role, role admin option, auth membership or BYPASSRLS. No service-facing schema DDL grants.
- `resolve_identity(issuer,subject,tenant,session,iat)` returns one authorized active membership row or zero. It rejects revoked/expired/nonmember/suspended/unknown contexts. Resolve only **after** validated JWT signature/issuer/audience/time/session; a user-supplied actor or role is never accepted. DB returns active status fields and effective revocation floor in seconds.
- API opens a READ COMMITTED transaction from its authenticated request, calls parameterized `SELECT set_config('app.tenant_id',$1,true),set_config('app.principal_id',$2,true),set_config('app.session_id',$3,true),set_config('app.token_iat',$4,true)`, then checks `investment.request_context()`. Request context is transaction-local, reset on commit/rollback. Always release connections with finally; rollback all errors. No session-level `SET`, client-controlled SQL, arbitrary queries, or unparameterized values. Role grants and RLS enforce personal row isolation, including organization owners.
- Important trust boundary: custom PostgreSQL GUCs can be set by a holder of the runtime role. They are **not cryptographic proof** and are safe only when that connection is inaccessible to browsers/untrusted callers and the API's verified identity-to-context binding is correct. RLS rechecks membership/session availability, but does not independently verify JWT signatures. SQL injection and stolen service credentials remain threats requiring strict parameterization, network separation, credential rotation and penetration testing.
- `profile_version`, `consent_event`, `decision_snapshot`, `ledger_event`, `audit_event` are append-only (triggers reject update/delete/truncate). Ordinary API cannot directly INSERT/UPDATE/DELETE/TRUNCATE. Table owner and superuser retain DDL capability; WORM audit and external lifecycle process remain separate acceptance gates. No indefinite personal data retention; approved legal notice, retention, export and erasure workflow are required prior to live use.

## API SQL contract

`SELECT * FROM investment.append_profile($1::bigint,$2::uuid,$3::int,$4::jsonb,$5::uuid)`

- expected version 0 for initial, 1 for next version; UUID request id stable across retries; schema version 1; exactly the 13 typed categorical fields matching V4 baseline; request correlation UUID; no free form PII fields.
- same request+payload+expected version returns original row without duplicate consent/audit; same request with changed content rejects; concurrent stale writes reject with SQLSTATE 40001. Advisory transaction lock serializes each tenant/principal pair; hash collision may serialize independent users but not merge data.
- Every successful new profile appends mandatory audit. Initial profile records both consent choices, later changes append only affected choice with profile version and candidate notice version. Notice ID `profile-v1-candidate` is a non-production placeholder: use approved Persian disclosure and explicit unbundled choices before public activation.
- `SELECT * FROM investment.append_decision(id,profile_version,source_version,evidence,correlation_id)` records own profile version, bounded source version, evidence `{"choice":"watch","exposureBp":1800}` and audit in same transaction. No recommendation engine, trade path or order execution.
- Read `profile_version`, `consent_event`, `decision_snapshot`, `audit_event`, portfolio account and ledger within the same scoped transaction. Use keyset pagination with indexed ordering. Portfolio tables are read-only foundation; import authorization, corporate entitlements, payment reconciliation/outbox, and all prior 33 capability integrations remain future slices.
- Profile invalid request is SQLSTATE 22023; caller maps explicit idempotency conflict 409 only after pre-validating input. SQLSTATE 42501 authorization failure, 40001 stale/concurrent version, 23503 bad reference. Do not expose SQL details or identity internals to client. Failed security activity belongs in a separate trusted security telemetry stream, not immutable successful business event table.

## Verification and release

- `003_data_tests.sql` exercises valid auth, cross-tenant membership, session substitution, future iat, private table grant, missing/invalid context, version and consent integrity, idempotency, stale writes, unknown JSON fields, immutable grants, organization owner isolation, viewer write deny, and revocation.
- Verify RLS catalog/grants under actual service-login identities (not merely DBA), concurrent version writers, pool reuse, stale session handling at transaction boundaries, backup/restore and 1000 concurrent authenticated journeys with production-like latency/failure tests. Repeat after any schema, IdP or pooling change.
- A revoke concurrent with an already-running transaction does not undo an in-flight authorized operation. Use short transactions, fresh statement snapshots, timeouts, sensitive operation rechecks; define session-revocation propagation SLO and test.
- Stage DB and API on isolated infrastructure and perform independent penetration/security review. Do not ingest real users or accept real payments until all acceptance gates pass.

Official references for design review: [RLS](https://www.postgresql.org/docs/16/ddl-rowsecurity.html), [CREATE FUNCTION security definer](https://www.postgresql.org/docs/16/sql-createfunction.html), [configuration functions](https://www.postgresql.org/docs/16/functions-admin.html), [explicit advisory locks](https://www.postgresql.org/docs/16/explicit-locking.html). The implementation still needs execution on PostgreSQL, not just documentation review.
