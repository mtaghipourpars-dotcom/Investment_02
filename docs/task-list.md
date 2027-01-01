# Master Task List — dependency and evidence driven
No calendar plan or time estimates. Coordinator maintains status and evidence, independent reviewer cannot approve own unverified work. Roles define accountability rather than pretend staff.
| ID | Owner | Input/dependency | Output | acceptance/evidence | state at Task01 |
|---|---|---|---|---|---|
| T01.1 | archive specialist + coordinator | verified main snapshot | archive exact commit | G01 branch/tree comparison | complete archival snapshot |
| T01.2 | coordinator, archive specialist | T01.1 | clean active tree and AGENTS | G01 exact set and no legacy runtime | final commit readback |
| T01.3 | scope specialist | approved Final Proposal, prior matrix | active scope M01–07, all old IDs | G02 equality/count and mapping | design complete |
| T01.4 | coordinator/architecture | T01.3 | module/data/flow/UX constraints | G02, simple and visual, no forced transaction/review | design complete |
| T01.5 | gate specialist, coordinator | T01.3–4 | acceptance, staged capacity, legal draft | G03–G11 assigned criteria and blockers | design complete; external gates open |
| T01.6 | independent assurance + coordinator | all T01 | verified active links, exact archive/commit, no schedule | G01–03 | final evidence readback |
| T02.1 | data specialist | T01; scope | source register and actual samples for gold/coin/USD (two candidates each); bank manual | G04, source permission status | partial — candidates + authorized historical files; live source permission/independence and 7-day observation blocked |
| T02.2 | domain/logic specialist | T01; parallel T02.1 | holdings, manual values, aliases, rates, optional flows, profile/audit contracts | G05 typed model and fixtures | implemented local reference; synthetic scope |
| T02.3 | data specialist | T02.1 | source ingestion/cache/fallback/freshness/history prototype | G04 observed valid response evidence | local cache/fallback fixture tested; no actual live API |
| T02.4 | logic specialist | T02.2 + data samples | deterministic valuation, comparator, temperature, concentration/liquidity and alerts | G05; synthetic excluded from real results | implemented; deterministic fixture tested; retrospective actual history separate; point-in-time and flow-aware returns open |
| T02.5 | security specialist | T02.2 and T02.3 | scope isolation, privacy, version/audit controls | G09 before using real private data | local fixture store and negative tests; security gate OPEN |
| T02.6 | customer experience specialist | T02.2–4 | minimal prototype of 3 routes, test script, research recruitment | G06 actual participants/no fabricated evidence | protocol and minimal loopback quick-entry ready; real 10 interviews and editable profile/alert usability OPEN |
| T02.7 | independent acceptance | T02.3–6 | integrated thin slice for manual bank, gold/coins, USD; reports | all M01–07 in slice; G04–06 + G09 relevant | local 57 checks passed; 184-day retrospective; external/real-user gates OPEN |
| T02.L | owner/qualified legal representative | draft, scope & example copy; parallel | written inquiry and determination; data rights | G07/G08 pending external; no actual request made | BLOCKED external; inquiry draft not sent, live source rights unavailable |
| T02.8 | owner/coordinator + independent assurance | T02.7, T02.L | gate review & scope freeze | empirical evidence, written scope/rights or explicit compliant exclusion | BLOCKED — G04/G06/G07 live/G08/G09 and G05 residuals; Task03 not authorized |
| T03.1 | domain/data specialists | T02.8 | expansion to all approved assets, source qualification per class | M01–07, no unsupported data | pending |
| T03.2 | frontend specialist | T02.8/ T03.1 | three visual routes, RTL, progressive details, profile/history | customer comprehension re-test | pending |
| T03.3 | security/platform | T03.1–2 | operational identity/DB, scoped logs, backups, alerts | G09 | pending |
| T03.4 | independent QA | T03.1–3 | integrated acceptance, pilot 50/MVP 100 concurrent | G10, evidence, no production claim before | pending |
| T03.5 | owner/payment/QA | legal/rights and monetization acceptance | paid-service subscription only where authorized, release package/runbook and acceptance | public/commercial gate G07–11 as applicable | pending |
| FUT.1 | capacity owner | accepted MVP + measured demand | test/scale to 1000 simultaneous | G11 | deferred |
## Reuse protocol
Before any legacy import: read pinned source and associated test, map to one M-ID, assess dependency and licensing/security, copy only required logic, test scope and compare outputs, record origin SHA/path and review. Prior tests do not transfer acceptance. No broad restore or architecture-first expansions.
## Repeatable task closure protocol
Read active baseline; identify scope and dependency; record on entry; execute authorized changes; retain verifiable artifacts; independent reviewer compares criteria vs evidence (blocked if no proof); verify repository tree/ref/content; update status and exact blockers; deliver concise report. No claim independent operational approval merely from design check.

## Task02 follow-up
T02.3: executable offline polling evidence calculator and point-in-time edition replay; no live collection. T02.5: local session, atomic revocation and backup integrity exercised; G09 remains partial. T02.6: interactive fixture, concrete script and anonymous evidence validator; no real user observations. T02.7: follow-up regression results in [closure evidence](task02-closure-followup.md), not independent operational acceptance. T02.8 remains blocked by actual external evidence; no scope waiver or calendar plan.

## Task02 further actual research
T02.1/T02.3: keyless NerkhAra publisher commercial-use terms and actual live research capture (3/3) with upstream verification still open; second source EZRate key required. T02.4: 184-day paired archival research exposed 81 disagreement days; fail-closed consensus prototype, no approved formula changes. T02.7: live research validator and independent-path historical replay evidence; remaining G04–G09 gates unchanged. [Evidence, exact sources and current disposition](task02-research-closure.md).

## Approved limited parallel mode (supersedes prior T02.8 dependency only for Sandbox coding)
Owner conditional approval with four product/security controls and five schema standards recorded in [approved parallel plan](task03-feature-level-gates-proposal.md#7-ضوابط-الزامی-مالک-پیش-از-t0300-تصویبشده). T03.00 first: canonical contract, adapters and test evidence. T03.01–07 internal only according to new table; earlier T03 identifiers retained as history. G04–G09 stay open; no real user, beta/public/deployment or payment until scoped gate. T04.01 payment/paid subscription; 50/100 capacity unchanged, G11 1000 later. No calendar plan.

## T03.00 local technical delivery
Canonical v1 contract + adapter port, both-wave fixture validation, exact IRR and Tehran Persian date reference, replay of pinned Task02 public research samples; 26 Python + 4 Node new, 85 Task02 regression all pass. [T03.00 evidence](task03-contract-evidence.md). Frozen for internal Sandbox subsequent coding; independent review pending, no real data or release. T03.01/02 next; Task02 remains open.

## T03.00-QA — internal acceptance / start in parallel
| Task | Role gate | Evidence | Status |
|---|---|---|---|
| T03.00-QA | Independent QA | five rules and shared fixture pack, migration rehearsal, precision/calendar, typed Vault port | INTERNAL CLOSED; no operational gate waived |
| T03.01 | Financial Domain | 9 asset types, six-state fixture projections and exact shares | STARTED / internal slice tested; real comprehension and quick-entry tests OPEN |
| T03.02 | Data Reliability | synthetic chaos, diagnostics, circuit breaker and verified-quote fallback | STARTED / internal slice tested; actual independent feeds, calendar and monitoring OPEN |
| T03.05-A | Privacy & Security | encrypted memory sandbox, backup and restore, lock/revision | STARTED / internal slice tested; real persistent browser and security acceptance OPEN |

[Decision and evidence](task03-qa-closure.md). No calendar plan; only task/gate closure. G04–G09 remain open; public/beta and real sensitive data excluded. T04/G11 unchanged.

## Task03 — owner-approved browser/customer vertical slice
| Task | Role gate | Evidence | Acceptance scope |
|---|---|---|---|
| T03.01/02/03 | Financial Domain / Data Reliability | four-question facade, matrix, fixture calendar | internally executable; historical formula/source/live qualification remains |
| T03.05-A | Privacy & Security | IndexedDB adapter, CAS, encrypted backup | synthetic fixture only; actual browser/clean-session tests and G09 open unless evidenced |
| T03.04 | Customer Experience | Persian browser page, quick entry, status labels, formative test protocol | technical checks distinct from actual human participants, G06 open |
| T02.3 | Data Reliability | new real NerkhAra research capture | two retained sessions same day; G04 remains open; no production use |

Read [browser slice](task03-browser-slice.md). Broad Wave 2 remains gated; no public/real private data and no calendar plan. T04 target unchanged.

Internal verification on rebuilt tree: 156 Task03 Python + 85 Task02 Python + 5 Node transaction-model cases PASS, 12 older Node groups PASS separately; 13 actual browser cases NOT EXECUTED and 0 real users. Independent targeted 87 Python and 5 Node model pass (included, not duplicated). See [evidence](../task03/browser-slice-evidence.json). Wave 2 NO-GO.

## Task03 — freeze feature work; acceptance-only
See [critical-path evidence](task03-gate-closure.md). Four gates remain OPEN: browser 0/15 (three new launcher tests PASS, five HTTP and five UI source checks re-run PASS), human 0, G04/G05/G07 data research (6/7 current quotes and 37/552 retrospective category disagreements), G08/G09 legal/security (draft not sent, fixture-only). Wave 2 HOLD; no new feature packages.

## Task03 acceptance-only — round 2
- Actual Chrome CI workflow active, push run 52819371884 observed queued; strict 15-case result pending. No skip treated as pass.
- 37/37 historical disagreements reproduced byte-matched, four small-boundary candidates, 33 causally unresolved; ±3pp midrank hysteresis study and 75-of-90 candidate only research. See [evidence](task03-critical-path-round2.md).
- Scheduled research 0 runs as of 30 Dec; first 31 Dec noon Tehran. Actual human round form prepared, 0 participants, no G06 relaxation. No runtime feature changes, legal/security still open.

## Task03 — customer-first acceptance decision (owner approved)
P0 A01/A02/A04–A08, P1 A03 (Midrank research only); hysteresis P2 excluded. [Customer-first baseline](task03-customer-first-acceptance.md): 75 fixed rejected; current 30 + 80% sessions fixture preserved, calendar validation pending. Explicit historical coverage and non-advice copy, screenshot capture inventory + oral/interactive formative protocol; no scope expansion. All actual browser/human/data/legal gates remain open.

## Conditional Wave2 sandbox — separate branch
T03.01/03/04: fictional 21 entry types across both waves; 126 independent expected-value scenarios, 9 supplementary domain tests and 3 loopback integration tests, same four-question facade and progressive disclosure. T03.05/06 real-data storage, G04 official/independent data, G06 participants, G07/08, G09/10, and T04 payment remain OPEN/BLOCKED. No claim that all M01–07 operational scope is closed. [Evidence](task03-wave2-conditional.md).

## M06/M07 conditional sandbox continuation — 2026-12-31
| Work | Internal evidence | Open boundary |
|---|---|---|
| M06 / T03.05–06 | Separate encrypted dossier, versioned profile choices, 12 fixed portfolio snapshots, journal replay, export/restore, CAS | Browser and actual human tests, multi-user identity and consent, real holdings, independently anchored audit, security gate |
| M07 / T03.07 | Explicit opt-in synthetic crossing rule; direction, freshness gap, cooldown, deletion and journal | Real feed and scheduling, custom thresholds, concentration alerts, external delivery, legal and customer acceptance |
No main merge or operational release. Assumed acceptance is a development premise only. See [continuation evidence](task03-wave2-conditional.md#conditional-dossier-and-alerts).

## Pre-Task04 cross-repository reuse audit — 2026-12-31
Six pinned trees reviewed; 33 existing scope decisions unchanged. See [full findings and reuse packages R01–R06](sibling-repository-audit-2026-12-31.md) and [traceability](sibling-reuse-traceability.json). R01 actual offline archive audit complete (18 Git-verified files; 10,227 daily records + 22,869 market snapshot rows; anomalies retained). R02–R06 remain conditional on rights, data, security, human, legal and scale acceptance. No customer-facing source integration, no auth bypass import, no public release. Main remains unchanged.

## Reuse-first / investor understanding — تصمیم مالک
[قاعده و بسته‌های RP01–RP05](reuse-first-investor-understanding.md) زیرمجموعه R03/R04/R05 و M06/B1 هستند. RP01 تحلیل کد پین‌شده و ثبت طراحی؛ RP02–RP04 باز؛ RP05 پیشنهاد شخصی در HOLD تا اعتبارسنجی و پذیرش حقوقی مستقل. R02 اتصال نامزد -tsetmc_05 صرفاً بعد از تأیید داده/حقوق و قرارداد canonical. ساخت جدید فقط بعد از تصمیم ثبت‌شده reuse/adapt/reference/reject. هیچ توسعه runtime یا تغییر معیار قبولی در این commit.

## IMP01–IMP08 implementation — owner-approved sequential sandbox (2026-12-31)
Current internal implementation reference: `sandbox/imp02-08-integrated`. [IMP01 contract](imp01-data-core.md), [IMP02–08 implementation/caveats](imp02-08-integrated.md), [exact-commit evidence](imp02-08-acceptance-evidence.json). This extends, not replaces, approved M01–07 / 33-capability disposition, R02 and RP/FIT gates. Each internal package completed only within the synthetic scope; no external gate or main merge implied.

| Task | Internal evidence | External/open condition |
|---|---|---|
| IMP01 | pinned stored source API replay, 25 tests; no duplicate acquisition | actual authorized service connection and independent sources, G04/G07 |
| IMP02 | market instrument coverage across six states, canonical ruler reused | actual data/calendar and methods |
| IMP03 | versioned profile dimensions, optional self-report | RP04 actual people/psychometric validation |
| IMP04 | partial ownership and share, debt and net proceeds, exact IRR | genuine instrument/settlement evidence |
| IMP05 | descriptive fit, input gaps and scenario/goal | FIT00–04, G08/G09 and separately authorized validated optimizer; no target weights |
| IMP06 | assessment save/clear, versioned encrypted history, old dossier compatible | actual user identity and operational security, G09 |
| IMP07 | RTL light/dark, market + profile + dossier progressive disclosure | G06 actual target-users (0 in this cycle) |
| IMP08 | 339/339 Task03, 85/85 Task02, 65/65 Node reported, 24/24 Chrome, artifact SHA checked; executable fixtures | G10 integrated operational acceptance, authenticated load G10/G11 (including 1000 concurrent), payment and release not performed |

Runtime commit `613b3c989e3245093ef56f35cb79d765b4524899`, CI run 52972646869 SUCCESS. Documentation-only receipt commit does not alter runtime. No production, real customer inputs, external payment, personal recommendation or main merge permitted.

## Backend integrated
[Implementation and evidence](backend-integrated.md): server-side engines, identity, encrypted assessment history, read-only provider seam, simulated service fee, research-only V07 and 1000-session load. External gates remain OPEN.

## Instrument-aware portfolio and ledger — structural gap (PROPOSED)
[Audited current behavior, target model, relationships, API, precision, migration, access boundaries and IL01–IL07 acceptance](instrument-portfolio-ledger-architecture.md). Owner highlighted absence of actual security identity and purchase price. Reproduced shared fictional quote and blocked personal returns; 249/249 targeted existing regression cases passed. The findings do not establish that actual investment management already works. This proposal refines M01/M02/M05/M06 and related M03/M04/M07 without forcing complex transaction entry on every novice or creating a duplicate market provider. Design only; no runtime, main, user data or external gate changes. Separate access-management work must be accepted on its own tested commit.

## IL01–IL07 — owner-approved synthetic implementation
Owner approved implementation of the four cores on sandbox/backend-integrated. See [runtime implementation and actual evidence](instrument-ledger-implementation.md). Instrument Master + per-instrument canonical quotes, FIFO ledger and encrypted immutable version marks, private performance and dossier API, integrated signed-in UI and explicit training separation completed within a bounded fictional edition. Real provider catalogue/rights, real corporate-action and funding data, validated period-return history, actual human tests, deployment/key lifecycle, 1000-user latency target, UAM role changes and external G04–G11 acceptance remain independent; do not mark as operational completion.

Exact-runtime CI run [53004352647](https://github.com/mtaghipourpars-dotcom/Investment_02/actions/runs/53004352647) succeeded; artifact SHA verified. 378+85+65 non-browser tests and 26 real Chrome tests passed. New ledger 1000/1000 requests and audits passed; read p95 2067.9ms exceeds 2s SLO. See implementation §7; no external gate promoted.


## Five-pillar architecture — owner directive
[SP01–SP05 architecture constitution and WHAT/HOW/PROOF](five-pillar-architecture.md) is now the governing product purpose; preserve all existing evidence and gates. SP-A reuse/gap review, SP-B profile-policy contract, SP-C synthetic integration, SP-D independent acceptance, SP-E progressive UI projection are design tasks pending actual implementation and evidence; no schedule. SP05 target profile mapping is separate from SP04 descriptive assessment and no live allocation authorization is implied.


## SA-CR-01 — independent six-role customer review (2027-01-01)
[Customer-first amendment and CA00–CA07](customer-architecture-review/architecture-amendment.md); [case matrix](customer-architecture-review/scenario-matrix.csv). 414/414 selected regressions, 62 strict empirical synthetic scenarios (38 PASS/24 GAP), 10206 finite model combinations, 25 unexecuted customer/operational scenarios. Proposed corrective tasks pending CA00 decision; no gate waiver, runtime or main change. G04–G11 remain evidence-driven; zero human acceptance new in this cycle.

## SA-SCOPE-02 — مرز تکمیل CA00–CA07
[حدود حاکم و معیارهای پذیرش](five-pillar-architecture.md#sa-scope-02). جهت محدودکننده CA00 طبق دستور مالک پذیرفته شد؛ قرارداد کمینه و اوراکل قبل از کدنویسی تثبیت شوند. CA01–CA05 فقط برای پنج خروجی ضروری، CA06 فقط اتصال/سهولت و امنیت، CA07 بازآزمایی و پذیرش. تمام ۲۴ مشاهده SA-CR-01 باز؛ توقف امکانات و داشبورد جدید، روان‌شناسی جامع و بهینه‌سازی بدون شواهد. هیچ تغییر وضعیت اجرایی یا گیت.

## SA-HUMAN-03 — پیشنهاد سه موج اصلاحی در CA00–CA07
[قراردادها و معیارهای HU01–HU07](five-pillar-architecture.md#sa-human-03): موج ۱ حقیقت مالی (CA02/03/04، هویت، ریسک کل/آزاد، رزرو، نرخ خصوصی)، موج ۲ شناخت کافی و ترجمه انسانی (CA01/05/06 و اصلاح ثبت)، موج ۳ آزمون تکوینی پنج کاربر و سپس پذیرش مستقل CA07/G06. هیچ موجی اجرا یا پذیرفته نشده، ۲۴ GAP باز و باقی‌مانده هر موج صریح. بدون داشبورد/منوی جدید، مقایسه‌گر آموزشی جدید deferred تا شاهد نیاز و گیت. ۵ کاربر تکوینی جایگزین G06 ده نفر نیست.

## SA-HUMAN-03 Wave 1 — implemented internal slice (not gate closure)
Owner supplied wave1-financial-truth-kit.zip SHA256 c4b12e9cc78298dab3bf46861013e7672c47a3b3f28772fc2599ac7ec9c806c7; supplied standalone kit 30/30 PASS (unchanged, not duplicated into runtime). Reused encrypted server ledger + transaction/revision/idempotency; branch already has backend, so browser-only CAS/Web Locks is not the authoritative writer. New private events/fields: optional instance_id, card details, reason_chip on BUY, DETAILS, RESERVE/RELEASE (FIXED_IRR/SHARE_OF_ASSET), RATE_OVERLAY, CLEAR_ESTIMATE; existing ESTIMATE scoped to card. Explicit card IDs required for distinguishing distinct same-type contracts/physical objects; legacy identity preserved, no silent migration. Canonical v1 unmodified. Reserve uses exact IRR, ownership, encumbrance, known exit cost, settlement/maturity, eligible coverage; unknown backing/shortfall remains unknown; subsequent quantity decline exposes shortage without cancelling allocation. Risk all owned vs free excludes fiduciary and keeps locked exposure visible; no probability prediction. Assessment snapshots retain minimal authoritative card constraints and free balance, no private note leakage. Scope is synthetic server API; new interaction UI deferred. Unverified entitlement and incompatible custody writes rejected; old historical inputs retained. Fresh source provenance, EUR missing status, near-tenfold quarantine, expired quote only history, private overlay isolation. No live sources or fixture clock rewrite. 
Local evidence on base 05bf082303d2933187b05934232270d647b384af plus working changes: selected Task03 Python 368/368 (11 new domain/API tests + 357 selected existing), Task02 available subset 65/65, Node runner 65/65, independent 10206/10206 finite model combinations, kit 30/30 separately. Browser attempts 0/2 executed (Chromium executable absent), no G09; CI rerun required. Original six-role challenges 55/62 PASS (investor 10/12, asset 15/17, fit 14/14, market 11/13, policy 5/6). Remaining old oracle gaps: I09 separate goal date, I10 independent emergency reserve, A23-01/02 legacy opening commands do not distinguish instances (new explicit ID tests PASS, existing oracle not declared pass), M08 original fixture now within fallback bound (separate expired-rate test PASS), M13 actual source clock/live gap, P05 solver grid proof; no silent closure. Human 0, not G06; all external gates remain OPEN/NO-GO. No new dashboards or wave-2 features. See five-pillar architecture HU section and backend/test_financial_truth.py for exact executable cases.

### Wave 1 closure patch (2027-01-01)
Internal-only candidate: 58/62 original strict tests pass, three explicitly superseded (A23-01/A23-02/M08), one OPEN_EXTERNAL M13; 61/62 disposition, not 61 original passes. Full branch domain selection 398/398, Task02 85/85, Node 66/66 = 549 cases (not browser/load). Earlier 414 was selected cross-scope historical regression; 368 was Task03-only selection (357+11). Different test scopes; do not subtract 46 as regressions. Previous CI 53102076209 failed four stale/anomaly fixture subtests, not Chrome; corrected generated fixture against current facade. CI Chrome/load pending on new commit. No main merge, canonical change, feature or dashboard expansion. View snapshot schema and API are the Wave 2 contract; no UI wiring or human validation yet. See customer-architecture-review/wave1-closure-evidence.json and scenario-matrix.csv.

CI run 53105954989: domain/backend stage passed; real Chrome 12 executed successfully (vault/dossier); ExperienceTests skipped due to the inherited five-second browser --version probe, so the step correctly failed and backend browser/load steps skipped. Removed non-authoritative version probe; Playwright actual executable launch now determines availability. Fresh CI required; no acceptance waiver.

CI run 53106131129: 24 actual Chrome cases executed, 23 passed; sole failure old gross-goal oracle 45.6% vs 0%. Fixture 228m Toman minus declared 150m and 120m obligations leaves zero for separate 500m goal. Corrected obsolete browser assertion and made net-of-obligations basis explicit in existing UI; not a new feature or calculation. Backend browser/load not executed in that run.

### Wave 2 — synthetic thin experience (2027-01-01)
- Route `/experience` on the integrated loopback backend. Isolated fictional rehearsal, in-memory commands only; existing authenticated ledger remains authoritative. Read-only authenticated `/api/backend/ledger/experience` exposes the same view projection. No live data or customer data allowed.
- Source of amounts: existing Wave 1 ledger/project facade, server-side trace tokens, template narrative, priority pools and draft preview. No separate browser valuation/optimizer. Profile answers are self-report, not validated risk capacity; adaptive engine remains blocked.
- Study mode `/experience?study=1`: explicit opt-in, synthetic task and local export; no participant data transmitted. Automated browser is not a human participant. G04/G06/G08/G09 remain OPEN.
- Copy approval manifest is DRAFT. Local licensed Noto Arabic fonts reused, not an unverified new font. Vault progress message does not measure real-device performance or prove G09.
- Acceptance: backend.test_customer_experience and backend.test_customer_experience_browser; regression and evidence in backend-acceptance workflow. No merge to main or canonical-v1.


### Wave 2 — deployment guardrails (2027-01-01; internal only)
Reuse decision: adapt the pinned `f5043c6156e85562ea67ce6806c4f6b871734ebb` experience facade, existing loopback transport/CSP, central copy and existing crypto port; do not create a new valuation engine, storage engine or product screen. SP02/SP03/SP04 and M01–M07 underlying contracts unchanged; SP01/SP05 remain descriptive/self-report, no personal allocation.

| Item | Owner / dependency | Exit evidence |
|---|---|---|
| Stage gates | Security/architecture, G08 per-scope, G09/G06, G04/G07 only for relevant market use | `task03/gates.json` defaults all release flags false; runtime refuses any real release; internal mirror-only study hides compass and rejects nonblank profile server-side; direct paths negative-tested. No scope automatically made legal by a flag. |
| Copy drift | Legal/QA, actual review reference | CI compares current and prior reviewed SHA-256 + review ID and refuses approved copy changes without a new ID. Current DRAFT. Hash protects centralized copy, not every rendered phrase or authenticity of the legal response; require code review and legal evidence before external release. |
| Offline lab | Facilitator, Python 3.11+ and Chrome/Edge preinstalled | Minimal runtime-only ZIP, local font and timezone, no pip/Node/network, same facade, local anonymous JSON export, test extracted package under isolated Python and real Chrome with external requests blocked. No accounts/real storage/network and no persistence of task data on refresh. |
| Refresh Survivor | After actual 5-person formative study; before G09 real-data pilot | BLOCKED_PENDING_HUMAN. Reuse VaultStoragePort and current IndexedDB crypto; never promote trial commands or namespace into real dossier. See contract below. |

**Refresh Survivor acceptance contract (not implemented or claimed passed):** separate synthetic and real vault IDs, derive snapshot through authoritative replay only. Load authenticated encrypted event journal + version + profile; after successful explicit apply, compute deterministic canonical JSON SHA-256 of `wave1_view_snapshot` (same data cut, schema, calendar/policy versions, stable key/list order; do not hash volatile session timestamps). Refresh/lock, wrong passphrase must not reveal or mutate prior record; unlock correct phrase then replay; same hash and allocations, zero plaintext in storage/logs. Test duplicate apply idempotency, multi-tab CAS conflict, tampered/unsupported backup, interrupted write retains previous snapshot, no real data from synthetic sample, clear browser storage and backup recovery. Nonce unique per write, existing production KDF parameters unmodified; no client-side duplicate financial math. First implementation/test on fictional data only after G06 formative step; G09 independent browser/device/deployment security and actual legal acceptance remain blocking. No existing G04/G06/G07/G08/G09 threshold waived.

**Release boundary:** a future partial pilot of manual descriptive mirror/pools may be separately approved only with written G08 scope/copy, G09 actual security, applicable G06/owner release acceptance and explicit exclusions of compass/live data. Market data separately requires G04/G07 rights. The current gate file is an intent/deny contract, not production release infrastructure; setting a release flag to true fails closed even with a claimed review ID. G10/G11 remain applicable. No publish, merge to main, or real personal data.
