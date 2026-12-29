# Identity & Access Platform — executable candidate
2026-12-29 | Work package IAM-01 | Production release is blocked.

## Boundary and contracts

This package implements the resource-server access-token boundary and an authorization decision, not a login provider or a replacement for a vetted OAuth library. No external service, real user, password or production key is used.

```text
Trusted provider (candidate) -> OAuth2 access token (not ID token) -> verify signature/type/claims
 -> server resolves (issuer, subject, selected tenant, sid, iat) via PostgreSQL auth role
 -> active membership + principal + session -> immutable authenticated actor
 -> RBAC + own-record ABAC -> API transaction-scoped RLS
```

- Provider is explicitly allow-listed HTTPS issuer; data plane validates exact issuer and one audience, pinned RS256 with RSA 2,048–4,096-bit configured public keys, explicit JWT access-token type (`at+jwt`), known `kid`, expiry/issued-at/not-before, bounded lifetime (default 600 s), subject, session identifier (`sid`), token identifier (`jti`) and allowed client ID. We require an RFC 9068-style provider profile that supplies the additional signed session ID. No HS256, unsigned tokens, ID tokens, JWT-controlled URLs, arbitrary JWKS or algorithm negotiation. The key snapshot is configuration, not a network fetch.
- Claims are insufficient for authorization. A trusted DB function `investment.resolve_identity(issuer,subject,tenant_id,sid,iat)` verifies active principal, active membership, active/non-expired session and revocation boundary. Node receives one matching row, otherwise denies. SQL lookup errors fail closed (503); invalid auth is 401 and denied access is 403. The caller must not expose internal reason strings, raw tokens, subject, database diagnostics or credentials in customer errors/logs.
- `tenantId` is an untrusted request selection validated against server membership. Ignore claims such as `role`, tenant or principal ID. Own-only ABAC applies even if the actor is organization owner: no access to another person's private data. Explicit organization sharing or privileged operators require a separate approved data-sharing policy; no such routes exist in this slice.
- `owner` and `member` can read/write their own supported domain resources. `viewer` can read only; data-subject privacy/control workflows for viewer must be designed separately before launch. Export and revoke are authorization-contract placeholders with recent signed provider-defined step-up ACR and auth_time (maximum 5 minutes), **not** functional lifecycle endpoints. Unknown actions are denied.
- `authorize(actor, action, resource)` requires a resource with tenant ID and principal ID determined from a scoped DB record (own-collection/create operations can use authenticated actor's own IDs). Never take owner ID directly from a request. Every request obtains an actor from `authenticate`; do not cache an actor or positive membership decision in a session or shared cache.
- Session ID is server-provisioned/linked to verified identity. Revocation must invalidate per-request lookup and RLS; sessions are not created merely by receiving a bearer token. Token issue time at or before revocation boundary denies. Closing/suspending principal and membership must reject all subsequent requests. Production needs transactional session creation/revocation, IdP logout integration, recovery, administrator process and race testing.
- `jti` is verified structurally, **not replay prevention**; stolen bearer may be usable until revocation/expiry. Business writes separately require idempotency.

## API usage illustration

```js
import {createVerifier, authenticate, authorize, makeContextLookup} from './identity.mjs';
const verifyAccessToken = createVerifier({
  issuer: configuredIssuer, audience: configuredAudience,
  clientIds: configuredBrowserBffClientIds, jwks: configuredJwks,
  stepUpAcrValues: approvedProviderAcrValues
});
const actor = await authenticate({
  authorization: request.headers.authorization,
  tenantId: validatedRequestedTenantId,
  verifyAccessToken,
  lookupContext: makeContextLookup((sql, params) => authPool.query(sql, params))
});
authorize(actor, 'profile:read', {tenantId: actor.tenantId, principalId: actor.principalId});
// Use a non-owner application role and a single DB transaction:
// BEGIN; set_config('app.tenant_id', actor.tenantId, true); etc via bound parameters;
// RLS checks active session + membership, never use trusted-role privileges for business queries.
// COMMIT only on success; ROLLBACK and release on failure; no global session settings.
```

The above is a contract example; real integration must use the parent API implementation and data migration, not unimplemented variable names.

## Verification

Run from the repository root:

```sh
node --check platform/identity/identity.mjs
node --test platform/identity/identity.test.mjs
```

Local first run: Node 24.24.0, 18 tests passed, zero failed/skipped. RSA keys generated ephemerally in each run, synthetic fixture subjects only. Negative cases cover malformed/duplicate claims, key/algorithm/type substitution, unapproved external key headers, issuer/audience/client/time mismatch, spoofed client roles, principal/membership/session fail-closed, invalid repository results, revocation/store outage, wrong tenant or same-tenant other principal, cloned actor, viewer write, unrecognized action and missing/stale step-up. Tests exercise in-memory repository doubles, not live DB, real IdP, browser login or external attack surface.

## Mandatory remaining gates

1. Select/approve a maintained IdP and supported library for production; confirm exact access token profile, signed stable session claim, signing-key lifecycle, grant restrictions and issuer/audience. Use Authorization Code + PKCE, OIDC state/nonce validation, exact redirect allowlist, no client-credentials tokens for this end-user audience, BFF with server-side token storage and HttpOnly Secure SameSite cookies, CSRF protection. No custom password storage/auth provider.
2. Pin HTTPS trusted JWKS discovery and fetch source in config; no token-directed discovery, nonallowlisted redirects or secrets in logs; implement key-rollover, bounded refresh rate, cache expiry and no stale-key fail-open. Static JWKS verification here cannot prove provider rotation. External review of cryptographic boundary and use of vetted library mandatory.
3. IdP MFA/WebAuthn for privileged accounts and configured customer step-up proof; don't infer assurance from arbitrary amr strings. Establish admin role outside tenant roles and separate dual-controlled support/impersonation (default disabled).
4. Provision/vet real IdP in non-production, link stable subject to an internally generated principal with invitation/verification; verify account recovery/revocation/logout and expiry, rate limits and credential-stuffing protections, CSRF and browser/session fixation, audit of failed/successful logins and privileged events.
5. Exercise PostgreSQL lookup + transaction-local RLS, pooled connections, revocation during request, concurrency/invalidation, export/delete/retention, real browser + load/failure, independent security audit. Until accepted, no real data, real payment or public deployment.

## References

- IETF RFC 9068, JWT Profile for OAuth 2.0 Access Tokens: <https://www.rfc-editor.org/rfc/rfc9068.html> (access-token media type, issuer/audience, required claims).
- IETF RFC 8725, JWT Best Current Practices: <https://www.rfc-editor.org/rfc/rfc8725.html> (algorithm, issuer, audience and explicit token type verification).
- Project baseline: `docs/operational-readiness.md`, `docs/non-functional-requirements.md`, `prototype-v4/operational/production-design.md`.
