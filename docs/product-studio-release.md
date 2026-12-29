# Investment_02 1.1.0-studio.1 — decision-first product increment
Baseline: GitHub main 4161d1a9268b9ce1bb76408803989e5167c5a83b. Existing product recovery/reference, test artifacts, legacy surfaces and architectural gates are preserved. This increment is a local executable development release, not production release.

## Product direction
Replace the default dashboard/catalogue with a Persian decision workspace: understand the registered asset ledger, screen evidence, compare risks, record a decision or wait, then review changed evidence. The 33 original specifications and 113 specified acceptance criteria remain authoritative; [the experience bridge](product-experience-acceptance.md) maps each capability and distinguishes 13 integrated local synthetic, 16 partial and four not newly delivered. No numerical claim that 33 features passed original acceptance.

## Architecture and team
- Product lead / integration (root): original RTL frontend, route/permission wiring, release assembly and source-of-truth update.
- Decision engine specialist: versioned fixture market, shared portfolio aggregation, transparent filtering and known/unknown exposure, hypothetical stress, relative inflation/FX/gold, illustrative liquidity, issuer revision and leveraged fund disclosure comparison; unit tests.
- Workflow specialist: append-only SQLite sidecar keyed by tenant and principal, optimistic version and replay-safe commands, durable watch/rule/journal review and captured evidence; unit tests.
- Independent customer assurance specialist: independent real HTTP arithmetic and isolation tests, persistence, alert state, 10-section script render in minimal DOM shim, per-capability and customer acceptance matrix.

Browser → existing session/authentication + origin and expected-actor checks → /api/ops/product/decision → scoped persisted ledger/profile + versioned synthetic market → decision engine → results and on-demand personal alert evaluation. Commands → /api/ops/product/workflows → authenticated, scoped append-only SQLite sidecar → trusted current fixture snapshot for journal → later immutable review. Existing /v1/profile and ledger and mock-order routes remain. Default / now renders studio; /legacy and /index.html retain prior UI. No external API or paid dependency.

## Reproduce the customer journey
1. Run Node 24+ on loopback only, select fixture Alice, enter studio and register sample asset ledger. No money or trade moves.
2. Select market, compare prices/NAV and 90-day relative returns; choose a different evidence version.
3. Research: set screening thresholds to compare pass/fail/unknown; select a security and save it into watchlist.
4. Risk: choose target, shock and actual or hypothetical weights; separately inspect unallocated and unknown proportions; no ledger writes.
5. Monitor: create a rule on F-A with return ≥ 7.5%; initial 8% matches, corrected 7% does not, stale remains unknown. No delivery.
6. Journal: record initial evidence with personal no-action thesis; review corrected version and retain original evidence. Restart, see history, switch fixtures and observe isolation.
7. Profile: save bounded preferences/consent. Commerce: create and verify mock service order, never charge. Capability matrix shows remaining gaps; verify original features in legacy separately.

## Release evidence and limitations
Run `node v1/qa/run-release.mjs`; see [test log](../v1/evidence/studio-regression.txt). Automated tests include an independent customer journey against actual local HTTP APIs and ten rendered views in a minimal DOM shim. This is not a real browser acceptance test. Missing browser binary prevents desktop/mobile graphical validation. Market data is entirely synthetic, no current Tehran market claim, no actual PSP, IdP/MFA, real licensed sources or broker integration. No new production-scale 1000-user acceptance; previous burst failures remain explicit. No claim of competitor superiority or validated willingness to pay. Customer recruitment/experiment criteria documented in the bridge but not executed. Product differentiation remains a measurable hypothesis; no external customer evidence. Local sidecar not a distributed production transaction, no live alert delivery, new UI does not cover every full specification, no public deployment. Prior governance and production blockers remain.
