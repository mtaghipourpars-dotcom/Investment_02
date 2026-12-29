# V1 local-only browser session integration
2026-12-29 | Executable synthetic reference, not production authentication.

This is an **intentionally synthetic fixture selector** for an offline local investment-workspace demonstration. Any user able to reach it can select its fictitious accounts. Never deploy publicly, connect to real identities, expose through a proxy/tunnel, load genuine customer data or reuse this service as an IAM provider. The module refuses `NODE_ENV=production` and origins other than exact literal `http://127.0.0.1:PORT`; the V1 server must independently bind that address and reject nonmatching Host/remote address. It uses no real credentials, email, password, OTP, external IdP or MFA.

## Account fixtures and routes

- `alice`, `bob` — separate synthetic individual tenants.
- `org-alice`, `org-bob` — two principals of one synthetic organization; org-owner access to other member's private records is denied by the platform and data policies.
- `load-0000` to `load-0999` — synthetic distinct principals/tenants, available only when the server is started with explicit `enableLoadFixtures:true`. Not exposed by the UI.

Select via `POST /v1/session/login`, application/json `{"fixtureId":"alice"}`; `POST /v1/session/logout`; `POST /v1/session/refresh`. All POST requests require exact `Origin` and deny cross-site requests; other browser requests check origin when present and deny cross-site/same-site-but-cross-origin Fetch Metadata. Host and listener checks are required. No alternate bearer authentication from browser and no client-defined role/tenant/principal. Authenticated API route uses own scoped actor and every call resolves live principal, membership and session through the local DB. Login and refresh responses carry only public fixture/actor IDs, role, synthetic label and absolute expiry, plus cookie.

## Session controls

- Generates ephemeral RSA-2048 keypair in memory on startup; server signs short-lived internal access token (120 seconds maximum), using the existing `platform/identity/identity.mjs` verification and authorization contract. The issuer is synthetic `.invalid`. Keys and JWT never returned or written to disk. No asserted MFA/step-up privilege.
- Browser receives random 256-bit opaque handle in host-only `investment_v1_dev_session` cookie; server stores SHA-256 digest of handle and internal signed JWT. `HttpOnly; SameSite=Strict; Path=/; Max-Age=1800`. Because V1 uses **HTTP loopback only**, cookie is intentionally not `Secure`; production HTTPS requires Secure and a vetted BFF/IdP implementation. Cookies are not port-scoped, so loopback origin/Host checks are critical. Not a real security certification.
- Absolute session expiry 30 minutes. Internal token renews only after previous issued-at passes DB revocation checks; explicit refresh rotates opaque cookie and does not extend expiry. Old handle immediately invalid. If refresh response is lost, re-login. Every session has random SID persisted in local SQLite; lookup and domain uses check active status, tenant, principal, role and issue-time boundary.
- Logout/account switch invalidates local handle and revokes existing DB session. If DB revocation fails, return 503 and clear already invalidated local cookie; no claim persistent revocation succeeded. Graceful close revokes known active local sessions before DB closure; abrupt restart invalidates all browser handles/keys because ephemeral, while DB sessions naturally expire. No persistent token/cookie, refresh credential, key or secret.
- Maximum 2,048 local active/in-flight sessions and 1,024 concurrently provisioning logins per server, not a measured capacity guarantee. Synthetic fixture selector and SQLite are single-host local reference; no distributed sessions or supported public concurrency claim.
- Production OIDC authorization-code + PKCE, state/nonce and issuer/audience checks, managed JWKS rollover and secret management, validated MFA/staff authorization, secure session storage, rate-limit, detection/recovery, independent security audit, backup/restore and real PostgreSQL integration remain mandatory release gates. This module is excluded from that future stack.

## Automated tests

From repository root:

```sh
node --check v1/identity/dev-identity.mjs
node --test v1/identity/dev-identity.test.mjs
```

Local first run: Node 24.24.0, 13/13 passed, zero fails/skips. Tests generate local ephemeral keys and SQLite files under a temporary directory, removed after each test. Negative tests include wrong origin, wrong Host, unauthorized fixture, alternate bearer, tenant header spoof, fabricated/duplicate cookie, missing auth, expiry, revoked DB session and provider/store failure. Positive tests cover fixture scope, own actor, explicit and automatic refresh, absolute session timeout, logout/switch persistent revocation and synthetic opt-in load fixture boundaries. These are service-level direct Request/Response tests against local real SQLite, not browser, deployed IdP, PostgreSQL, or actual 1,000-user load tests.
