# Recovery increment — production data, identity, security and commercial platform

**Classification: PARTIAL/BLOCKED.** The previous Increment 1 PostgreSQL and IdP contracts remain valid candidates; this increment extends their executable adapter surfaces without changing the historical production acceptance status. No actual user or market data, bank merchant credentials or deployment. Scope not equivalent to Phase 06 PASS.

## Profile, consent, audit, decision and authorization

The existing profile schema remains deliberately bounded (`goal`, `horizon`, `liquidity`, `experience`, `risk`, `market`, `unit`, `language`, `timezone`, `notification`, `quietHours`, `researchConsent`, `activityConsent`). It contains user-declared preferences and explicit consent; it is not a suitability score. Goal/horizon/liquidity/experience/risk/market choices allow unspecified; preferences use enumerations; consent booleans are explicit. Private account IDs are separately held in trusted identity/membership tables, not client-chosen profile fields. Required versus optional dimensions, retention and subject rights are unresolved for production legal/privacy review. Do not collect identity documents, national ID, bank credentials or sensitive inferred information without approved purpose, policy, lawful basis and implementation. Current profile coverage is partial against broader V1.0 requirements (asset restrictions, research interests, account lifecycle, profile data correction/export/erasure and expanded fields require approved versioned migration and explicit validation).

New candidate PG adapter routes (in addition to previous `/v1/me`, `/v1/profile`, profile history):

| Route | Authorization | Output |
|---|---|---|
| GET /v1/consent/history | own consent:read | own versioned consent records |
| GET /v1/audit/history | own audit:read | own scoped success audit records |
| GET /v1/decision/history | own decision:read | own versioned research-decision records |
| POST /v1/decision | own decision:write | bounded declared decision reference; exact idempotency and profile-version association |

New history query requires optional opaque tuple `before=<UTC date with exactly six fractional digits>Z|<UUID>` and limit 1–50. The PG query binds tenant and principal, timestamp and UUID, uses fixed table/projection definitions, preserves microseconds and returns next cursor. Own records only; tenant headers not trusted. `POST /v1/decision` restricts body to `{id,profileVersion,sourceVersion,evidence:{choice,exposureBp}}` with integer exposure in 0–10,000 basis points and choice `record/watch/skip`; **these are user-supplied declared reference values, not certified financial facts or recommendations**. Source version is a format-validated string, not an authoritative market-data lookup. Before operational evidence-linked decisions, connect the actual authoritative source snapshot IDs and verified calculations, under the same authorization boundary. Profile-version linkage, DB transaction, append immutability and idempotency are specified in existing PG schema; SQL runtime has not been executed. New adapter/mock tests verify call permissions, invalid pagination/body denial, SQL parameters, exact cursor, rollback and error redaction. V1 standalone localhost SQLite remains the runnable application; candidate `platform/app` PG routes require external driver/pools and IdP, not wired to V1 UI.

## Security and operations

| Boundary/control | Actual evidence / unresolved requirement |
|---|---|
| AuthN | RSA signed synthetic access token tests including issuer/audience/client/time and tampering; live IdP login/JWKS rotation/MFA unavailable |
| AuthZ | Identity/membership/session lookup tests, own-user RBAC/ABAC, viewer no writes, two separate DB pools, SQL RLS/force-RLS design; actual PostgreSQL runtime unavailable |
| Domain integrity | Exact immutable profile/consent/audit/decision linkage SQL candidate; local payment SQLite STRICT schema and transactions tested; no production DB validation |
| Payment | Synthetic verification and entitlement reference tested; [provider/contract blockers](payment/README.md) |
| Data classification | No credentials, raw tokens, financial payloads or card fields in logs; scoped history and no-store API; real privacy/retention/access-export-delete policy not finalized |
| HTTPS/secrets | Candidate transport expects secured edge, local payment refuses external callback; no production TLS, WAF, KMS, secret rotation, SSO or pentest |
| Availability | Separate identity and API DB role candidate, bounded requests and in-flight limits, query statement/lock timeouts; no live provider outage, PostgreSQL failover, backup restore, sustained representative load or capacity signoff |
| Audit | Append-only application and SQL data history with correlation references; not full external tamper-resistant retention, privileged operator/SIEM or incident response |

No new runtime dependencies. Required production architecture: licensed data adapters and versioned snapshots, separate secured IdP and tenant membership, restricted API roles in disposable PostgreSQL first, one server entitlement contract shared by gated services, no client-priced or client-confirmed payment, controlled operational monitoring and legally scoped backup/recovery. Payment synthetic DB and V1 SQLite must not be used as evidence for production PostgreSQL.

## Acceptance and gates

See [machine evidence](evidence/recovery-platform.json) for actual run counts and return codes; local command `bash platform/qa/run-acceptance.sh local`; real isolated PG command as documented in [acceptance.md](qa/acceptance.md). A local contract pass authorizes continued independent engineering; it does not authorize commercial access, real data/customer processing, or a full product release. Live IdP, licensed feeds, merchant contract, real PSP, SQL runtime, production hardening, restore, sustained 1,000-user benchmark, and independent release acceptance remain open. No purchase/transaction or external system change was performed.
