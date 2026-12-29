# Investment_02 1.2.0-data.1 — Public Evidence & Personal Investment Dossier

**Current entry:** new public-data center at /; enter the personal dossier to view recorded changes, create a versioned sample investment plan and page through each event family. The prior decision studio is reachable via its navigation; all portfolio data and trades are still synthetic. The data center contains retrieved annual World Bank values, not market prices. Operator refresh: from repository root run `node --use-env-proxy v1/data/market/refresh.mjs` with the same INVESTMENT_V1_DB value. This makes four allowlisted HTTPS reads, no user information sent, no live market feed. Offline runs use verified included data bytes. See [architecture, source evidence, limitations](../docs/data-and-investment-dossier.md).

---

# Investment_02 1.1.0-studio.1 — Investment Decision Studio

**Current entry:** the new Persian RTL studio at /, legacy workspace at /legacy. After login select "ثبت دارایی نمونه" from the decision center to populate the empty fixture ledger (only when empty). Use market, research, risk, watchlist, journal and profile in a unified session. All actions are local synthetic only. See [current release architecture and evidence](../docs/product-studio-release.md) and [33-capability/customer journey bridge](../docs/product-experience-acceptance.md). The following recovery notes describe the retained baseline; legacy navigation instructions apply to /legacy.
**Status: local synthetic functional development build, NOT V1.0 Operational Release.** Recovery baseline `2f560006bd98c6ceded9eac198c236b56f307c3a`. See [recovery audit and gates](../docs/recovery-program.md). Baseline `f18063e70bb9afe8d5bf443a9c4f4ae8653384e4` (Production Data & Identity increment 1) and preceding V4 source. No public deployment, real identity provider, actual market feed, regulated advice, custody, bank charge, broker execution, or paid infrastructure. The previous private V4 Site remains unchanged.

## Run now (Windows / Linux / macOS)
Clone the canonical Investment_02 repository or update your existing checkout. Use Node.js 24+ (built-in SQLite). From repository root:
```bash
node v1/server.mjs
```
Open **http://127.0.0.1:8787** in your own browser. Select one of the four synthetic fixtures. No credentials or npm install required. Database is created in `v1/.local/investment-v1.sqlite` (ignored by Git). Stop with Ctrl+C; start again using the same DB path and select the same fixture to see its saved profile/decision/billing history. Optional environment variables INVESTMENT_V1_PORT, INVESTMENT_V1_DB; server always binds literal loopback, not 0.0.0.0. Never point it at a real or shared database, expose via tunnel, reverse proxy, public host or real user environment. Local fixture selection deliberately impersonates synthetic users; it is not real login. Any local person on the machine can select a fixture, so only synthetic data. Use a throwaway VM for demos if others can access the host.

## New working vertical slices
- In Portfolio, use the local persistent ledger: record a synthetic cash contribution, buy, transfer, sell and reopen. Server recalculates cash, holdings, FIFO basis, realized/unrealized and value using versioned synthetic prices; no brokerage action. See [functional slice](../docs/recovery-functional-slice.md).
- In Research, use the authenticated server panel to select the original vs corrected observation cutoff, weights and screening threshold. The server returns NAV premium, known/unknown exposure, relative weights and three-state screening. No real market data; scenario does not mutate ledger.
- Existing mock checkout in V1 is unchanged; the [separate payment reference](../platform/payment/README.md) implements synthetic hosted-provider verification, replay detection, grants, expiry and reconciliation via tests, not V1 browser or real PSP.
- [Master traceability](../docs/master-product-traceability.json) keeps all 33 IDs and 113 specified cases; no full operational feature acceptance claim.

## How to verify
1. Login as investor 1. In Operations & Security, change a profile goal and optional consent, save. Verify version and history.
2. In History record a bounded synthetic decision. It is tied to current saved profile and fixed initial/corrected fixture evidence calculated server-side.
3. Create mock service order, try mismatch or cancellation, then create another order and simulate success. Server fixes integer IRR prices; no payment provider or service access grant. Replay does not create another record or receipt.
4. Sign out and select investor 2. Profile/decision/receipt from investor 1 must not appear. Repeat with organization owner/member fixtures; ownership of an organization never grants access to other members' personal information.
5. Sign out, stop and restart service from the same directory; login as investor 1 and retrieve past versions.
6. Explore the 33 capability routes in the catalogue. Legacy market/portfolio/risk/alerts/research and commercial calculator use synthetic fixture/session-only state, not a fully backed production domain. The durable operations sidebar explicitly distinguishes stored data from illustrative features. No real personal/financial input. 

## Architecture and boundaries
- **UI:** isolated copy of the canonical V4 workspace; 33 capabilities / 125 dependency references retained, new session gate, real local API, versioned profile display, consent/history/audit, cursor paging and simulated payment. Browser-only examples remain labeled.
- **Transport:** Node HTTP loopback only, fixed Host/origin, exact allowlisted assets, 8KiB body and bounded concurrent handlers; no cache, CSP, no framing; legacy inline event/style concessions block public rollout. A cross-tab expected actor header applies only to prevent accidental stale UI writes (never grants access). Session switching clears UI state.
- **Identity:** explicit synthetic fixture provisioning, ephemeral RS256 keypair, signed access tokens never exposed to browser, server-side opaque session handle HttpOnly/SameSite Strict, absolute 30 minutes, server-side membership/session verification and logout/rotation, actual database revocation. No secure cookie over local HTTP; production must use HTTPS and Secure cookie, vetted IdP and real MFA. A browser requesting a fixture is not proof of actual person identity.
- **Persistence:** SQLite file, WAL FULL, integrity/FKs and scoped parameterized queries plus transaction-level membership checks; profile versions, consent, decision, audit, mock orders and billing event. Essential audit/consent atomic, immutable triggers, no arbitrary SQL API. File encryption, operator/WORM archive, actual privacy/retention and restore not implemented. Application-level SQLite scope does not replace PostgreSQL RLS.
- **Production candidate separate:** `platform/` retains PostgreSQL migration, proper role boundaries and external JWT verifier. No runtime PostgreSQL test, approved external IdP, bank contract, deployment, actual market feeds, backup/restore drill or independent penetration test. Never deploy this local fixture backend as production.

## Test and evidence
Portable local regression command (Node 24, no package install):
```bash
node v1/qa/run-release.mjs
```
Optional local load (requires no network; synthetic fresh disposable database, accepts 1–1000):
```bash
node v1/qa/load.mjs 1000
```
A nonzero load exit is a failure of provisional p95/p99 or other acceptance gates, not an instruction to ignore it. Keep raw JSON in QA directory. Historical cold/warm V4 benchmark remains recorded and failed. Production capacity requires representative independent generator, real deployment and provider, steady/soak and failure recovery, measured 1,000 distinct authenticated active journeys, no lost writes and no leak, not simply local requests.
Optional browser integration command with supported local Playwright and working Chromium:
```bash
node v1/ui/browser-check.mjs
```
Set PLAYWRIGHT_MODULE and CHROMIUM_PATH if required in your test environment. Browser executable was unavailable in the current executor; DOM journey not independently accepted. UI VM checks and HTTP end-to-end checks are separate evidence.

## Source and responsibilities
[Data](data/README.md) · [Identity](identity/README.md) · [QA](qa/) · [previous Production Data & Identity candidate](../platform/README.md) · [release acceptance register](../docs/v1-release-register.md).

## New independent load evidence
Run `node v1/qa/recovery-load.mjs 1000 /tmp/recovery-cold.json cold` and `node v1/qa/recovery-load.mjs 1000 /tmp/recovery-paced.json paced`. A failure is an actual gate failure. See `v1/evidence/recovery-load-cold.json` and `v1/evidence/recovery-load-paced.json`; both 1,000-user runs reconciled 11,200 requests but failed latency. Production acceptance remains blocked. Never expose this runtime publicly.
