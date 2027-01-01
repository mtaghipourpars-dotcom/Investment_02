# دستور اجرایی قطعی Google AI Studio — سارنگ Investment_02

> **AI Studio — repository-only sync (existing Node.js migration):** Start with [machine execution prompt](../studio/AI_STUDIO_SYNC_PROMPT.md) and [Node migration preservation contract](../NODE_IMPORT_FIRST.md). If the workspace already has `server.js` and `server/*.mjs`, these instructions take precedence over Python launch/re-port instructions and `studio-native/` path assumptions in this document. Reuse the existing server, verify ST02–ST08 against pinned contracts, and import only missing handoff files. Fresh reference workspaces retain the original runtime path. No production or gate change.

**مرجع مالک:** فایل دقیق `studio/ui-reference/index.html`، تحویل 2027-01-01؛ SHA-256: `08d2666a9d9a8c9aa70497048e6ed1b8c2ac9e843f6607efed45eb095025f54e`.
**خط مبنای مالی:** commit 7e0cfb3d1ff7fd669721e11a667680d432d155d6؛ 170 فایل قفل‌شده. 
**شاخه:** studio/ai-studio-handoff. main و sandbox/backend-integrated را تغییر نده.
 
## ۰ ـ دستور قطعی به ماشین
Read this document in full, then MASTER_PROMPT.md, AGENTS.md, ui-reference/IMPLEMENTATION.md and the locked contracts. Do not design an alternative product. Do not regenerate the UI from a prose description. The exact owner file is the only visual reference. The candidate already exists; preserve and improve it by comparing actual rendered screens with the reference. Reuse tested financial services, not the reference's inline prototype engines. No invented numbers, roles, sources, endpoints, risk thresholds, prices, forecasts or legal approvals. Unknown remains unknown. Preserve five pillars and four foundations. No new features. Stop an affected path with a specific BLOCKED reason when its contract or execution environment is unavailable; complete independent checks. Do not request real customer data.

## ۱ ـ راه‌اندازی بدون کلید Gemini
Runtime: Python 3.12 and Node.js 24.x, same exact packages in task03/backend/requirements.txt; SQLite is created locally by existing Store. No Gemini, Firebase, API key, external database, commercial price provider or payment secret is required for synthetic mode.
 
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r task03/backend/requirements.txt
export SARANG_PYTHON="$PWD/.venv/bin/python"
npm ci --ignore-scripts
npm run studio:check
npm run studio:smoke
npm run studio:oracle
npm test
npm run studio:candidate-http
npm start
```
Windows: use `.venv\Scripts\python.exe` and set SARANG_PYTHON accordingly. Open http://127.0.0.1:8765/ in a real local browser. Stop before rerunning a test on that port. The candidate uses `~/.sarang-studio-ui-synthetic`; examples in tests use temporary directories. Do not upload it, its database, key or backup. No environment variable is mandatory; SARANG_PYTHON is optional solely for executable selection. PORT must be absent or 8765. If AI Studio's environment-variable screen insists on a secret, do not invent one. Inspect which import/config requires it, remove that unsolicited dependency if not part of this repository, and report BLOCKED_PREVIEW_ENV if the environment cannot run the prescribed stack. A hosted iframe cannot be made to work by disabling Host/Origin checks or CSP. There is no production deployment authorization.
 
If Node-only: follow ST02–ST08 in studio/IMPLEMENTATION.md and NODE_IMPORT_FIRST.md; reuse the existing migrated server, if present. No approximate port; mandatory oracle parity before claiming equivalence. Do not replace backend with React state, Firebase mock data, or model output.
 
## ۲ ـ معماری و مالکیت داده (no changes to locked core)
- Instrument Master: task03/backend/instrument_master.py — exact instrument identifiers, type/unit, accounts, prices and corporate actions. Server search; never accept arbitrary ticker as known master.
- Investment Ledger: investment_ledger.py, ledger_store.py, financial_truth.py — append event (including OPEN/BUY/SELL/INCOME/TRANSFER/correction and permitted reservations/targets), revision/idempotency and owner checks. Holdings are projections, not separate mutable totals.
- Valuation & Performance: ledger_valuation.py, facade.py, wave1_snapshot.py, contracts/ — integer IRR, null unknown, provenance, manual/private rates, quality and market calendar, explicit estimates, exact cost/lot facts, trace tokens. No frontend financial recomputation.
- Investor Dossier: store.py, assessment-model.mjs, backend/engine.mjs — versioned user-owned assessment, profile metadata, obligations, risk and audit. Existing encrypted storage and actual backup functions, not demonstration crypto.
- Suitability and policy: separate descriptive evaluation and hypothetical reference education. No V07 live recommendation, no buy/sell suggestions, no new trading systems. Use server candidate read-only assessment to display the actual response; save through existing dossier operation, never silently save a preview.
 
## ۳ ـ ترتیب پیاده‌سازی اجرایی
1. Freeze and validate SHA of the owner file; keep prior reference as historical evidence. Extract its exact light/dark tokens, header brand/CRM link, navigation, grid, typography and approved visuals. The attached favicon asset was not supplied; candidate derives its fallback from the supplied inline mark. Use already local NotoSansArabic fonts; no font CDN. Never execute the owner's inline prototype engine.
2. Run `studio-ui/serve.py` via npm start. Inspect `page()`, `owner_style()`, `backend_controller()`, `fit_controller()`: deterministic adapter connects canonical static views and controllers to the owner shell. Each exact_replace is intentionally fail-closed on structural drift. APIs and middleware are inherited from task03/backend/api.py. No new proxy. Verify original API and security baseline.
3. Reconcile visual sections one at a time (see mapping below). Keep current DOM IDs and existing controller events or explicitly update both adapter and checks, do not create duplicate inputs. Preserve drawer/modal semantics incl Escape and restoration; no style/script inline, no financial arithmetic in new UI. Use Intl only for formatting; chart coordinates are presentation geometry. Use backend result fields for sums/percentages. Current candidate closely follows shell and tokens but not every dynamic detail of the owner prototype: match remaining cards, chart geometry, accordions and small-screen spacing via actual comparison, not a new layout. No obligation to reproduce unsupported or unsafe data.
4. Verify /api/backend/studio/fit (read-only, training entries or authenticated ledger revision). Reuse server compute and ledger snapshot. Stale revision -> 409; no auth -> 401 for ledger; no synthetic consent -> 400. UI shows unknown/busy on failure and discards out-of-order results. Save using existing dossier endpoints only.
5. Verify /api/backend/studio/role, /studio/users, /studio/roles (all prefixed /api/backend). ADMIN creates demo accounts/assigns roles; NORMAL cannot access reference/outlook; PROFESSIONAL may access educational outlook; server rejects normal direct API calls even if a menu is manipulated. Admin has no owner-scope bypass. First admin explicitly bootstrap offline (server stopped): `python studio-ui/serve.py --bootstrap-admin demo-admin`; interactive password, no committed credentials. Use the same candidate data directory. Existing public self-registration is retained only for synthetic testing; real admin-only provisioning remains blocked until production identity is approved. No hidden or hardcoded admin account. No deletion of a still-admin account: demote first; last admin cannot be demoted.
6. Verify real Chrome by setting CHROMIUM_PATH to an installed real Chrome/Edge/Chromium executable and installing `playwright==1.62.0` in the same venv. Run `npm run studio:candidate-test` (do NOT set SARANG_CANDIDATE_HTTP_ONLY). CI workflow studio-candidate.yml performs these steps and produces screenshots. Review all screens at 320/390/1280/1440, light/dark. Run original Actual Chrome tests and original load tests as listed in studio/test-plan.json before claiming full regression. If a browser does not exist, report NOT RUN rather than substituting a DOM mock.
7. For release evidence, store actual commit, exact test logs, screenshot links, discrepancies and decisions. Never claim READY or open gates merely because engineering tests passed. G04/G06/G07/G08/G09 require real external evidence. Preserve synthetic labeling; no real user portfolio or commercial usage.
 
## ۴ ـ صفحه به صفحه / contract map
|ظاهر مرجع|نمای متصل|منبع قطعی|محدوده لازم|
|---|---|---|---|
|نمای کلی، ۴ رکن و ثروت|#home, 4 pillar-strip, hero+fit, performance, market|/api/summary or authenticated ledger; studio/fit; /ledger/experience|Known vs unknown; investable vs total; separate dollar/gold comparators; no fabricated graph|
|دارایی‌ها و ثبت خرید/فروش|#assets, addAssetModal|instrument catalogue, ledger/events, ledger/versions; /experience preview|Exact symbol, distinct cards, quantity/date/cost as applicable; opening may omit acquisition cost; no double counting|
|بازارها|#market, #quality|/api/backend/market/{state}, /instrument-quotes|Six data states, separate NAV redemption vs market price; private estimate never leaks; calendar; current live use disabled|
|سرمایه‌گذار|profileDrawer + #investor|studio/fit, dossier, ledger/assessment|Profile bounds; practical capacity vs willingness; limited questionnaire|
|تناسب من|#fit, cabinet /experience|studio/fit; wave1_view_snapshot and trace tokens|Separate assessment vs policy; unknown not zero; envelopes and two risk scopes; no recommendation|
|الگوهای مرجع و چشم‌انداز|#outlook only authorized roles|/api/backend/outlook, synthetic research rules|Five educational patterns only; actual role service; live target blocked|
|امنیت و پشتیبان|#quality vault; #investor dossier|vault/browser-vault.mjs, crypto.mjs, dossier.mjs; server audit/history|Actual crypto parameters, backup and restore, explicit deletion; do not copy prototype 100,000 KDF|
|پاکت‌ها، پیش‌نمایش، آزمون انسانی|/experience|experience/catalogue and experience/preview|Isolated fictional preview, not committed ledger; study opt-in; no claim of human acceptance|
|CRM|external explicit link|https://crm.sarang3s.com/portal|Only navigation; no integration/SSO/financial data exchange|
 
## ۵ ـ وضعیت تحویل
- Original pinned functional suite reproduced: 415 Python Task03 + 85 Python Task02 + 66 Node = 566 PASS.
- Candidate HTTP integration and role direct-API checks passed in synthetic environment, including server fit read-only, revision and consent errors.
- Candidate DOM structure check: 271 unique IDs at recorded build, no inline event/style attributes; generated JS syntax checked.
- Local actual Chromium unavailable (wrapper present, executable missing), but verified real Chrome CI run 53158129680 on 0cd81b444e7f451af97883f694896dc100ea48ff passed; artifact 18408882283 SHA-256 e82cab7bafe5af51f83c2fe9c9dd2c54590417d0cd70964665c97ce3b2dc83df, 31 screenshots plus logs. Handoff regression run 53158129682 passed, including original browser and both synthetic 1000-session load suites. A visual review detected dark-token specificity, header contrast and known-zero ambiguity; fixes are tested locally and must pass fresh CI on the new head. Candidate is not complete pixel-for-pixel acceptance: original benchmark chart vs current two-observation comparison, portfolio accordion/presets controls, and full dark screenshot coverage remain visual acceptance items. Exact owner reference preserved as an immutable design source.
- Production role provisioning, external market/legal/security approvals, real-data vault and human usability remain blocked. No deployment.
