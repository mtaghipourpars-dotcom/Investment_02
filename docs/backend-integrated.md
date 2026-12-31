# Backend Integrated — Sarang / Investment_02
Owner directive 2026-12-31: supplied HTML is presentation, not an engine; implement the backend with actual persistence, APIs and repeatable acceptance. Base 2f3b4261330e0eb882b4ae14ea9bc5a5a8fff954. Isolated branch; main remains unchanged and real personal data/commercial gates remain closed. The new synthetic account workflow is explicit opt-in, separate from the existing local encrypted vault; it intentionally cannot silently sync private browser data. UI retains approved light/dark, RTL, three pillars, existing quick entry and M01–M07 workflows. No customer-facing portfolio recommendation.

## Run
Python 3.12+, Node.js 24+; install pinned test/runtime dependencies from task03/backend/requirements.txt. From repository root:
```sh
cd task03
python -m pip install -r backend/requirements.txt
python -m backend.api --port 8765
```
Go to http://127.0.0.1:8765; in شناخت من expand پرونده آزمایشی روی سرور محلی. Create a demo-* alias with a new fictional password, record synthetic profile and holdings, consent, save, reopen in another browser and review versions. The existing browser-only launcher remains unchanged. Windows: START_BACKEND_WINDOWS.cmd after installing dependencies. Data and key default to ~/.sarang-synthetic-backend. Do not copy or upload this directory. No real data. Localhost only, no HTTPS or external deployment. A different port is a different browser origin; 8765 remains fixed by default.

## Implemented architecture and reused engines
| Component | Owner / source | Evidence and scope |
|---|---|---|
| M01/M02 holdings and valuation | existing facade.py, wave1, wave2_market, canonical precision | real server invocation; all 21 types × six states exercised by prior 126 matrix and backend six 21-type cases; no recomputed market prices in browser |
| M03 performance / M04 market | four_questions and canonical facade | returns/gold/USD existing benchmarks; no real user history or external source rates; sample history only |
| M05 risk/fit | existing fit-model.mjs and assessment-model.mjs via bounded Node execution | server validates typed profile/ownership and values independently, liquidity deadline waterfall, scenario, goal, coverage; no recommendation |
| V07 future target | research_solver.py | fixed invented fixture grid, explicit constraints, turnover cost, no-change and infeasible/missing states, no personal inputs or live path; empirical covariance, liquidity settlement, nonlinear pricing and suitability calibration NOT done |
| Education | existing outlook() server port | fixed independent educational assumptions, not forecast |
| M06 profile/dossier | SQLite WAL, encrypted version aggregate and owner-scoped auth | exact input + canonical summary + fit + version, consent, history, atomic CAS and idempotency, reopening, no arbitrary PII, real account verification not supported |
| M07 monitoring | owner-scoped rule / notice, on-request evaluation | synthetic fixed market cut, crossing + dedup, stale no trigger; no live background polling or external notification |
| R02 provider seam | pinned -tsetmc_05 replay adapter | restricted GET over loopback to fixture service; malformed/partial/no-redirect tests, no live candidate deployment, rates never admitted |
| Monetization | sandbox service-fee invoice | fictional fee, idempotent transition, owner isolation; no actual PSP, bank connection, money, entitlement or reconciliation |
| UI | existing approved view + backend-ui.mjs | server account/dossier explicit; local encrypted vault still separate. Does not recreate user's HTML calculation or replace validated UI design. |
| Identity/security | scoped opaque hashed bearer sessions, salted PBKDF2, AES-GCM protected assessment snapshots, HMAC event chain | localhost only; no true identity or TLS/production controls. Key and database on same host, security depends on host permissions; metadata/rule thresholds/payment status not encrypted, backup & key recovery/rotation, externally anchored audit, physical deletion from backups, distributed rate limiting and real deployment review remain open. |
| Scalability | single ASGI process, SQLite WAL, bounded workers | 1000 distinct seeded authenticated synthetic users over HTTP; no production/SLO claim. |
 
## Call graph and API
UI -> /api/summary -> facade -> domain/risk market projections; UI -> /api/backend/assess or /dossier -> validate input -> facade -> Node engine -> canonical assessment / fit -> atomic SQLite transaction -> read model; no client-supplied valuation accepted. GET /api/backend/market/{state} shared synthetic projection; no owner data in common cache. /register,/login,/logout; /dossier, /dossier/{revision}, /history,/audit,/erase; /rules,/monitor; /checkout,/simulate-payment; /outlook; /research/{case} are restricted sandbox routes. Save requires consent, expected revision, idempotency key and valid portfolio/profile; stale competing revision rejected. Tokens held in browser memory only, expire after one hour. Account erase cascades versions, events and sessions, not independent browser vault/backups. Audit verifies chain consistency against secret, not an external immutable ledger; suffix deletion by DB administrator is not detectable.

## Acceptance and closures
Prior 339 Task03 cases, 85 Task02 and 65 Node preserved; new backend tests cover six states, unauthenticated/host/origin, consent, cross-user access, tamper, version race, idempotency, restart, rule and simulated fee, erase. Load gate deliberately uses 1000 distinct preseeded session tokens and 1000 in-flight client tasks, 950 reads, 20 writes, 30 monitors; validates all final revisions and owner event chains. Not 1000 simultaneous KDF logins or actual users. All observed latencies retained, never replace cold result by warm. SLO is explicit: p95 read ≤2s. G04/G06/G07/G08/G09 and G10/G11 remain OPEN; no legal opinion, human results, official source rights, actual payment, external security or public launch acceptance. New browser CI separate exact head; local Chromium launch blocked, prior Chrome evidence remains historical only. No deployment, no automatic merge.

## Local measured evidence
- 355 Task03 Python (339 previous + 16 backend: 11 backend tests including 6-state subcases, 4 solver, 1 transport), 85 Task02 and 65 Node. Browser locally 0 actual cases (3 skipped setup groups; real Chrome not available). Exact-branch workflow must produce separate real-browser acceptance.
- Four earlier test rounds plus prewarmed round retained under backend-evidence; final cold real HTTP run: 1000 distinct authenticated session tokens and 1000 in-flight requests, 1000/1000 HTTP 200, 1000/1000 expected revisions, 1000/1000 audit chains verified, 9.711 seconds wall time; p95 read 9233.8 ms, write 9446.1 ms, monitor 5536.2 ms. **Functional load PASS; latency SLO FAIL.** The cold/prewarmed results do not authorize commercial traffic or prove production capacity. Server-side observed concurrent processing not instrumented; client task peak is not simultaneous CPU execution.
- The known performance bottleneck is unresolved; future proof must use production-like persistent DB, realistic client pacing and multi-process deployment, not relaxation of the gate. Retain the current SLO rather than treating HTTP 200 as scale acceptance.

## First exact-commit CI
Runtime 93bd1e220ed45d290c1b03e8060e41a4361ea780, run 52996413369: 355 Python Task03, 85 Task02 and 65 Node passed. Existing actual Chrome suite **24/24** passed (37.843 seconds). New backend workflow browser case failed before account entry: Playwright strict locator matched both nested and outer summary. This is a test-selector issue, not a demonstrated end-to-end pass. Changed only selector to direct child and require fresh full CI. First run's load step skipped; local test evidence remains separate.

## Exact-commit real-browser and CI load
Run 52996713813, commit 49e003fcbac94647d99b3ba08625f4d826cb2c07 succeeded. 355/355 Task03, 85/85 Task02, 65/65 Node, 24/24 real browser regressions + 1/1 new real backend account/create/save/logout/clean-context reread/delete browser case. Artifact 18343265891 bytes verified SHA256 764762748b64f0809c2766e66989b9f40b5048c4096071b89c53ad83cc458450. CI cold HTTP: 1000/1000 success; 1000 expected revisions and 1000 owner audit chains; wall 2.43 seconds, p95 read 2296.0ms; write 2236.6ms; monitor 2079.7ms. Functional PASS, 2s read SLO FAIL. These are not commercial scale certification. Read-access event logging and portable server-key backup/rotation remain incomplete; browser-local backups remain independent.

## Latency remediation
Instead of duplicating market calculation across every private assessment, the existing facade now memoizes only the common fictional market projection keyed by state, cut and full calendar contents. Deep-copy on read avoids client mutation; no personal values cached. New isolation regression verifies mutation does not poison future reads. Local full 356/356 Task03 passed. Local mixed burst (concurrent regression execution, not a controlled comparison) 1000/1000 HTTP 200, p95 read 3800ms and 1000/1000 owner journals/revisions verified; still fails 2s SLO locally. Fresh CI required; earlier 25 real-browser cases apply to original unoptimized runtime only.
