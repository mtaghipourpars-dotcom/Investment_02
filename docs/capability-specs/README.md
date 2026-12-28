# Capability Integration & Validation Baseline v1 — WHAT / HOW / PROOF
**Date:** 2026-12-28 · **Status:** specified candidate, NOT product acceptance / architecture freeze. Baseline [e65e44b](https://github.com/mtaghipourpars-dotcom/Investment_02/commit/e65e44b1b99f037d3ce83ab342df186a61af4440).

هدف: تکمیل شناسنامه عملکردی هر ۳۳ قابلیت موجود، بدون تغییر اولویت مصوب‌نشده یا افزودن فیچر. این بسته مطابق [روش مصوب‌نشده پیشنهادی](../capability-to-architecture-playbook.md) و DEC-012 تهیه شده؛ تکنولوژی، ارائه‌دهنده، معماری استقرار و نسخه تجاری قفل نشده‌اند. [کاتالوگ اصلی](../features-and-functions.md) و [ممیزی v3](../product-audit-v3.md) مرجع الزام و شواهد قبلی باقی می‌مانند. راهنمای هر قابلیت WHAT (کاربر/نیاز)، HOW (منطق، داده، ارتباط و خطا) و PROOF (سناریو و نتیجه مستقل) دارد؛ همه آزمون‌های محصول NOT RUN. آزمون مرجع صرفاً مثال‌های مصنوعی را کنترل می‌کند. هیچ داده واقعی مشتری/بازار یا کد محصول جدید در این فاز ایجاد نشده است.

## Capability index

| ID | سطح | قابلیت | سناریوهای پذیرش |
|---|---:|---|---:|
| [A1](A-workspace.md#a1) | 0 | فضای کار | 4 |
| [A2](A-workspace.md#a2) | 0 | مرور امروز | 3 |
| [A3](A-workspace.md#a3) | 0 | تحلیل مهمان | 4 |
| [B1](B-profile.md#b1) | 0 | پروفایل توسعه‌پذیر | 4 |
| [C1](C-ledger.md#c1) | 0 | ورود و تطبیق | 4 |
| [C2](C-ledger.md#c2) | 2 | استخراج از تصویر | 3 |
| [C3](C-ledger.md#c3) | 0 | دفتر رویداد | 4 |
| [C4](C-ledger.md#c4) | 0 | شناسه و واحد | 4 |
| [D1](D-portfolio-analytics.md#d1) | 0 | سلامت سبد | 3 |
| [D2](D-portfolio-analytics.md#d2) | 0 | عملکرد | 4 |
| [D3](D-portfolio-analytics.md#d3) | 0 | مالکیت غیرمستقیم | 4 |
| [D4](D-portfolio-analytics.md#d4) | 1 | مقایسه عملکرد | 3 |
| [D5](D-portfolio-analytics.md#d5) | 1 | نقدشوندگی | 3 |
| [D6](D-portfolio-analytics.md#d6) | 2 | آزمایش پوشش ریسک | 3 |
| [D7](D-portfolio-analytics.md#d7) | 1 | مقایسه سناریو | 3 |
| [E1](E-market-data.md#e1) | 0 | کیفیت داده | 3 |
| [E2](E-market-data.md#e2) | 0 | شناسنامه صندوق | 3 |
| [E3](E-market-data.md#e3) | 1 | کدال | 3 |
| [E4](E-market-data.md#e4) | 1 | تابلوی بازار | 3 |
| [E5](E-market-data.md#e5) | 1 | نمودار | 3 |
| [E6](E-market-data.md#e6) | 1 | ژورنال صندوق اهرمی | 3 |
| [E7](E-market-data.md#e7) | 0 | ردیابی بازنگری | 3 |
| [F1](F-research.md#f1) | 0 | مقایسه صندوق | 4 |
| [F2](F-research.md#f2) | 1 | غربال شخصی | 4 |
| [F3](F-research.md#f3) | 2 | رصد روایت | 3 |
| [F4](F-research.md#f4) | 2 | بازپخش تاریخی | 4 |
| [G1](G-monitoring.md#g1) | 1 | هشدار کاربر | 4 |
| [G2](G-monitoring.md#g2) | 1 | اثر افشا | 3 |
| [H1](H-decision-memory.md#h1) | 0 | پرونده تصمیم | 4 |
| [H2](H-decision-memory.md#h2) | 1 | مرور نتیجه | 3 |
| [I1](I-guidance.md#i1) | 0 | توضیح در محل | 3 |
| [J1](J-subscription.md#j1) | 1 | اشتراک | 3 |
| [K1](K-research-agent.md#k1) | 1 | تحلیل مستند | 4 |
| | | **مجموع ۳۳ قابلیت و ۱۱ ماژول** | **113** |

۱۶ سطح صفر، ۱۳ سطح یک، ۴ سطح دو؛ همان اولویت‌های کاتالوگ. این اولویت‌ها فرضیه تحویل هستند؛ نه تعهد انتشار. مصوبه عملیات مالی، صلاحیت قانونی، ملاحظات هزینه و داده لازم پیش از اجرای واقعی.

## Global contracts

قواعد کاربردی مشترک و شرط پذیرش تمام قابلیت‌ها:

- **Scope & actor:** tenantId/accountId/portfolioIds, actorId/roles/consentVersion, guestScopeId; deny by default در خواندن و نوشتن، جداسازی tenant و account در cache، گزارش، agent. Guest داده موقت و بدون ledger، ذخیره فقط صریح با رضایت. D7 و K1 نمی‌توانند حرکت/سفارش واقعی ایجاد کنند.
- **Time:** timezone-aware canonical instant، نمایش Tehran/Jalali؛ effectiveAt زمان اثر، publishedAt زمان انتشار، retrievedAt زمان دریافت، recordedAt زمان ثبت رویداد داخلی؛ asOf mode در E7. تعطیلات/جلسه/market-state از منبع معتبر و نسخه‌دار؛ تعریف policy تازه بودن (TTL/market session) بر اساس نوع داده، TBD و غیرقابل اختراع.
- **Money:** canonical IRR برای مقادیر ریالی، ۱ تومان=۱۰ ریال؛ currencyCode، originalUnit، exact decimal و rounding method/version (قواعد خاص به تأیید مالی نیاز دارند). qty و price با instrumentId/asset class/unit. FX quote dated/authorized؛ no floating point authoritative money storage. مثال‌های نسبتی مرجع با tolerance عددی کوچک هستند، نه انتخاب نوع ذخیره.
- **Provenance/Data quality:** sourceId، reuseRights/authorization، sourceRecordId/hash، version/correctionOf، data class observed/calculated/manual/estimated/synthetic، status valid/stale/missing/invalid/conflict، coverage/unknownReason؛ unknown≠zero/cash، no fallback ساختگی؛ stale data visible but no unsupported actions. Source rights and data retention pending; public repo only synthetic fixtures or authorized metadata.
- **Methods:** calculationId، methodVersion، inputs/sourceRefs، scopeSnapshotId، asOf, units/denominator/coverage، result+reason. Rule/filter version جدا از profileVersion. مدل قطعی مالک حساب و اعداد است، نه LLM.
- **Mutability:** append-only source/ledger/decision history. Ledger corrections reversal/replacement. Evidence snapshot immutable; idempotency per authorized key, dedup event delivery. Scenario isolated; effective-time and recorded-time separate. State machine: draft/validated/confirmed/rejected/cancelled (import), immutable accepted events, correction/revision link.
- **Finance rules:** P&L, return, exposure and benchmark use consistent scope and period; transfer internal neutral; prevent fee/dividend double count; cost basis and asset class-specific methods must be selected by qualified review; FIFO in D2 is only synthetic acceptance candidate. Advanced derivative/leverage, liquidity/replay are conditional research.
- **Security & Safety:** [NFR](../non-functional-requirements.md) remain foundational, 1000 concurrent authenticated users to be proven on actual system; threat model, authorization, privacy, audit, retention/export, untrusted import/text, agent tool allowlist, no order/custody/discretionary execution. No public individualized buy/sell/hold until qualified legal clearance. Protect source/customer privacy; validate injection, IDOR, logs, backups and load post-implementation.
- **UI & access:** فارسی RTL، واحد و زمان روشن، status و علت unavailable به جای عدد جعلی، مسیرهای scope-preserving، keyboard/mobile/assistive test؛ entitlement never hides safety/quality warnings. Accessibility/real browser and deployment gates remain open.

## Ownership

مدل اطلاعاتی **منطقی** (پیشنهاد، نه schema فیزیکی):

| موجودیت | کلید و فیلدهای اصلی | مالک نوشتن / مصرف‌کننده |
|---|---|---|
| Actor, ProfileVersion, Consent | tenantId, userId, profileVersion, consentVersion, scope, effectiveAt | B1 / all authorized modules |
| ScopeSnapshot & SavedView | scopeId, accountIds unique, filter/range, asOf, actor | A1/A3 / D,F,H; temporary guests separate |
| InstrumentVersion | instrumentId, aliases/source namespace, class, unit/currency/precision, effectiveAt | C4 / C,D,E,F |
| ImportBatch | batchId, accountId, hash, externalRowIds, mappingVersion, stage, diff | C1 (C2 draft) / C3 |
| LedgerEvent and PositionSnapshot | id, accountId, instrumentId, qty/money, eventType, effectiveAt, recordedAt, transfer/reversal ref | C3 only / D,A,H (read) |
| Observation & SourceVersion | sourceId, sourceRecordId, hash, instrumentId, value/unit, three times, quality, rights | E1/E7 / E,D,F,G,K |
| FundSnapshot & FilingFact | fund/shareClassId, NAV/price timestamps, holdings+coverage, report/row/version | E2/E3 / D3,F,G,K |
| CalculationSnapshot | calculationId, methodVersion, scope/source refs, denominator, result, quality | D / A,F,G,H,I,K |
| ScenarioSnapshot | scenarioId, baseline refs, assumptions/weights, hypothetical flag | A3/D6/D7 / H; no C3 or live G write |
| RuleVersion & ScreenResult | ruleId/version, predicates, scope, cutoff, per-condition state | F2 / G1,F4,H,K |
| Impact & AlertEvent | rule/revision/scope/transition key, expiry, consent/channel, status | G1/G2 / H; no trading |
| Decision & Review | decisionId, immutable evidence/profileVersion, amendment/review refs | H1/H2 / authorized user,K |
| MetricDefinition | metricId, methodVersion, local definition/formula/limitations | I1 consumes owned metric contract; no divergent calculations |
| PlanVersion & Entitlement | planId/version, subject, state, expiry, verified payment key | J1 / authorization B1 required first |
| ResearchExplanation | explanationId, authorized claim/source/scope/version, abstention, tool audit | K1 / user; no ledger writes |

## Dependency matrix

وابستگی‌های منطقی از HOW هر قابلیت استخراج شده‌اند. سطر «وابستگی» جریان نیاز/خواندن یا همکاری است، نه الزام ترتیب نصب یا گراف یک‌جهته deployment. بعضی تبادل‌ها دوطرفه‌اند: A1 ابتدا scope می‌دهد، D1 نتیجه برمی‌گرداند؛ E1 raw observation را می‌پذیرد، C4 instrument mapping می‌دهد، سپس E1 normalized observation منتشر می‌کند. Guest A3 جایگزین scope/ledger در مسیر فرضی است، نه وابستگی به حساب واقعی. برخی ورودی‌های P1/P2 در P0 فقط شاخص مجاز ساده یا unknown ارائه می‌کنند. قراردادهای صنعتی پیش از معماری فنی، نه نیاز به اجرای همه ماژول‌ها.

| Capability | همکاری/خواندن از (IDs) | تولید/مالکیت (خلاصه) |
|---|---|---|
| [A1](A-workspace.md#a1) | [B1](B-profile.md#b1)، [C3](C-ledger.md#c3)، [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1) | ScopeSnapshot با accountIds یکتا، asOf، filter/sort/range، scopeId، ارزش و پوشش D1؛ SavedView فقط ترجیحات، نه کپی داده |
| [A2](A-workspace.md#a2) | [A1](A-workspace.md#a1)، [C3](C-ledger.md#c3)، [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [D2](D-portfolio-analytics.md#d2)، [E1](E-market-data.md#e1) | DailyReview: شروع/پایان، جریان بیرونی، تغییر قابل انتساب، residual، coverage، drilldown، sourceRefs |
| [A3](A-workspace.md#a3) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7)، [D3](D-portfolio-analytics.md#d3)، [F1](F-research.md#f1) | GuestScenario با coverage، unknownWeight، normalizedWeights، scope=temp، provenance و پیام خطا؛ انتقال صریح فرضی به H1 |
| [B1](B-profile.md#b1) | خط پایه actor/consent | ProfileVersion، consentVersion، ActorContext، access scope، user-export/delete request |
| [C1](C-ledger.md#c1) | [B1](B-profile.md#b1)، [C4](C-ledger.md#c4)، [C3](C-ledger.md#c3) | ImportBatch preview: valid/duplicate/conflict/error، differences، staged events؛ تأیید→C3، نتیجه reconciliation |
| [C2](C-ledger.md#c2) | [B1](B-profile.md#b1)، [C1](C-ledger.md#c1)، [C4](C-ledger.md#c4) | Staged OCR draft به C1، field confidence/needsReview، deletion evidence؛ هیچ ledger مستقیم |
| [C3](C-ledger.md#c3) | [B1](B-profile.md#b1)، [C4](C-ledger.md#c4) | LedgerSnapshot/positions,cash,flows، event history، reversal link، reconciliation status برای D1/D2 |
| [C4](C-ledger.md#c4) | [E1](E-market-data.md#e1) | InstrumentRecord/version، normalized amount with original unit، mapping status، ManualValuation provenance |
| [D1](D-portfolio-analytics.md#d1) | [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [C3](C-ledger.md#c3)، [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1) | ValuationSnapshot (knownValue، unknownPositions، weightDenominator، coverageMethod، concentration، contribution، sourceRefs) |
| [D2](D-portfolio-analytics.md#d2) | [C3](C-ledger.md#c3)، [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1) | PerformanceSnapshot: gain، realized/unrealized، income/fee، return metrics/coverage، status/reason، evidence |
| [D3](D-portfolio-analytics.md#d3) | [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7) | ExposureSnapshot: targetId، direct، indirect path، known contribution، unknown coverage، method/asOf، reconcilable weights |
| [D4](D-portfolio-analytics.md#d4) | [D2](D-portfolio-analytics.md#d2)، [E1](E-market-data.md#e1)، [C4](C-ledger.md#c4) | RelativePerformance: nominal, benchmark delta/ratio، real/FX/gold returns، comparability flags، provenance |
| [D5](D-portfolio-analytics.md#d5) | [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1)، [E4](E-market-data.md#e4) | LiquiditySnapshot/ExitScenario: bid/ask spread، visible depth، covered qty، estimated cost range/unknown، limitation |
| [D6](D-portfolio-analytics.md#d6) | [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1)، [E5](E-market-data.md#e5) | HedgeScenario: multi-leg payout، unhedged vs hedged P&L، uncovered qty/expiry mismatch، assumptions & sourceRefs |
| [D7](D-portfolio-analytics.md#d7) | [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [D1](D-portfolio-analytics.md#d1)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7) | ScenarioSnapshot: proposed weights، delta metrics coverage، assumptions، baseline refs، H1 hypothetical |
| [E1](E-market-data.md#e1) | [C4](C-ledger.md#c4) | ObservationVersion، availability/quality/coverage state، freshness reason، source evidence |
| [E2](E-market-data.md#e2) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7) | FundSnapshot: price/NAV/premium، unit type، AUM/holding dates/coverage، quality and reasons |
| [E3](E-market-data.md#e3) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7) | FilingFacts with original and normalized units، reportId/version/rowId، diff and sourceRefs |
| [E4](E-market-data.md#e4) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1) | MarketMetrics: universe/filter، up/down/unchanged/unknown، queues، per-capita/money flow، ownership changes، formula/source refs |
| [E5](E-market-data.md#e5) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7) | ChartSeries raw/adjusted، base=100 index، event markers، closed/open flags، coverage/gaps |
| [E6](E-market-data.md#e6) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7) | LeveragedFundJournal: delta quantity/weight/units/price، intervals، evidence، unknown/confidence |
| [E7](E-market-data.md#e7) | [E1](E-market-data.md#e1) | VersionChain، asOf query results (published AND received cutoff برای replay داخلی)، correction diff event/idempotency |
| [F1](F-research.md#f1) | [A3](A-workspace.md#a3)، [C4](C-ledger.md#c4)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7) | FundComparison: aligned metrics، peer group، max drawdown، overlaps، liquidity metric/unknown، comparability flags/sources |
| [F2](F-research.md#f2) | [B1](B-profile.md#b1)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [F1](F-research.md#f1) | ScreenResult: match/nonmatch/unknown + per-condition evidence، SavedRuleVersion، filter rationale |
| [F3](F-research.md#f3) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E3](E-market-data.md#e3) | NarrativeCluster: claim/source roots/duplicates/counterevidence، timestamp، confidence status، links |
| [F4](F-research.md#f4) | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E4](E-market-data.md#e4)، [E5](E-market-data.md#e5)، [E7](E-market-data.md#e7)، [F2](F-research.md#f2) | ReplayRun: data/rule versions، observations، match results، assumptions/costs، missing/blocked fills، evaluation coverage |
| [G1](G-monitoring.md#g1) | [B1](B-profile.md#b1)، [E1](E-market-data.md#e1)، [F2](F-research.md#f2) | AlertEvent، unique event key، delivery state queued/sent/failed/suppressed، audit trail، cancellation |
| [G2](G-monitoring.md#g2) | [A1](A-workspace.md#a1)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)، [G1](G-monitoring.md#g1)، [H1](H-decision-memory.md#h1) | ImpactEvent: affected instrument/scope/path، before-after known metrics/unknown، one alert/event key، journal link |
| [H1](H-decision-memory.md#h1) | [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [B1](B-profile.md#b1)، [D1](D-portfolio-analytics.md#d1)، [E7](E-market-data.md#e7) | DecisionRecord & immutable EvidenceSnapshot، creationAt، links/versions؛ amendments separate |
| [H2](H-decision-memory.md#h2) | [H1](H-decision-memory.md#h1)، [D2](D-portfolio-analytics.md#d2)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7) | ReviewRecord: due/completed/unknown، measured outcome/drawdown، error hypothesis، sample counts/stats and links |
| [I1](I-guidance.md#i1) | [D1](D-portfolio-analytics.md#d1)، [D2](D-portfolio-analytics.md#d2)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1) | ContextHelp: فارسی، definition/unit/period/denominator/method، worked example، caveats و لینک شاهد |
| [J1](J-subscription.md#j1) | [B1](B-profile.md#b1) | EntitlementDecision، billing state/trail، upgrade/expiry reason، export access، plan costs information |
| [K1](K-research-agent.md#k1) | [B1](B-profile.md#b1)، [D1](D-portfolio-analytics.md#d1)، [D2](D-portfolio-analytics.md#d2)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)، [F1](F-research.md#f1)، [H1](H-decision-memory.md#h1) | ResearchExplanation: claims with sourceRefs/time/scope/coverage، counterevidence، abstention، trace/audit، no actions |

### Dependencies requiring closure before release-slice selection
- P0 F1 / D5 P1: metric ساده و معتبر یا unknown؛ نه نیاز پنهانی به پیاده‌سازی سناریوی پیشرفته D5.
- P0 A3 بدون B1/C3: only synthetic/guest public scope; D3/F1 can consume guest weights، no real ledger. P0 B1 authorization مستقل از J1 billing P1.
- P0 D3/E7 نیاز به immutable holdings/disclosure version دارد حتی اگر E3/E6 (P1) deferred باشد؛ P0 H1 preserves snapshot حتی اگر H2 (P1) deferred باشد.
- F2 vs B1: دامنه 0..100 برای سقف افت پیشنهاد قرارداد؛ preference و current filter جدا (AUD-01); تغییر واقعی رفتار دمو هنوز انجام نشده.
- F4 یادگیری historical (P2) نیازمند E7 point-in-time contract اکنون، نه پیاده‌سازی backtest فعلی. G2/alerts rely on consent + E7 dedup; K1 read-only with deterministic evidence.
- TBD/unknown (no fabricated decisions): policy time alignment NAV/freshness, valuation and basis/rounding methods by asset class, consent/retention, OCR confidence & payment/legal/data-provider rights, rule delivery service levels and concurrency SLO. Candidate arithmetic examples are explicit, not production policies.

## Integrated PROOF

هر سناریوی زیر آزمون برنامه‌ریزی‌شده end-to-end در مدل/محصول است (NOT RUN). مسیرها از audit گسترش یافته‌اند؛ همه شناسه‌ها به شناسنامه مستقل وصل هستند.

| Journey | Capability IDs | Given / When | Then / Expected |
|---|---|---|---|
| J01 — Guest → comparison → decision | [A3](A-workspace.md#a3)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7)، [F1](F-research.md#f1)، [H1](H-decision-memory.md#h1)، [I1](I-guidance.md#i1) | Guest weights 30/20 (whole), missing composition of fund 2, no login; select save with and without consent. | 50% coverage; 60/40 selected; unknown holdings marked unknown; compare period/group flags; no ledger writes; no durable record unless explicit consent. |
| J02 — Account & ledger → performance | [B1](B-profile.md#b1)، [A1](A-workspace.md#a1)، [C1](C-ledger.md#c1)، [C3](C-ledger.md#c3)، [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [D2](D-portfolio-analytics.md#d2)، [A2](A-workspace.md#a2) | Two accounts A=100 B=30; internal transfer20, duplicated import, external deposit20, no growth; include both and one alone; quote missing. | Combined internal transfer neutral; duplicate zero; deposit not profit; selected scope matches displayed analytics; missing quote unknown; actor isolation. |
| J03 — Disclosure → exposure → impact → memory | [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E3](E-market-data.md#e3)، [E7](E-market-data.md#e7)، [D3](D-portfolio-analytics.md#d3)، [G1](G-monitoring.md#g1)، [G2](G-monitoring.md#g2)، [H1](H-decision-memory.md#h1)، [H2](H-decision-memory.md#h2) | Initial direct10+30×.20+10×.20=18; correction first fund .15 received T4; replay T2, T3, T4; duplicate event; prior note. | 18 then16.5 when eligible; prior snapshot unchanged; one impact event/scope; source times explicit; missing data abstains. |
| J04 — Profile → screen → replay → user alert | [B1](B-profile.md#b1)، [E1](E-market-data.md#e1)، [E4](E-market-data.md#e4)، [E5](E-market-data.md#e5)، [E7](E-market-data.md#e7)، [F1](F-research.md#f1)، [F2](F-research.md#f2)، [F4](F-research.md#f4)، [G1](G-monitoring.md#g1)، [K1](K-research-agent.md#k1) | cap=100, filter temporary25, matching rules, future report and stale quote; 102→105→106 crossing threshold104 with authorized channel. | Profile 100 preserved; slider/filter value consistent; no lookahead, no stale trigger, one crossing event; explanation cites eligible version only. |
| J05 — Scenario/hedge → journal isolation | [D1](D-portfolio-analytics.md#d1)، [D3](D-portfolio-analytics.md#d3)، [D5](D-portfolio-analytics.md#d5)، [D6](D-portfolio-analytics.md#d6)، [D7](D-portfolio-analytics.md#d7)، [H1](H-decision-memory.md#h1)، [C3](C-ledger.md#c3)، [G1](G-monitoring.md#g1) | baseline A30→hypothetical A60; hedge strike90 premium4 S65; halt; record hypothetical. | 18→24, put P&L −14, exit unknown at halt; C3 and live rules unchanged; H1 scenario labelled. |
| J06 — Identity → entitlement → history | [B1](B-profile.md#b1)، [A1](A-workspace.md#a1)، [C3](C-ledger.md#c3)، [H1](H-decision-memory.md#h1)، [I1](I-guidance.md#i1)، [J1](J-subscription.md#j1)، [K1](K-research-agent.md#k1) | two tenants, expiry and export; admin/user roles; attempt cross-tenant read via direct API/cache/agent. | denied with no disclosure; expired premium denied but previous history/export per policy and data quality warning preserved; logs no secrets. |
| J07 — Provenance and unit → valuation and benchmarks | [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E5](E-market-data.md#e5)، [D1](D-portfolio-analytics.md#d1)، [D4](D-portfolio-analytics.md#d4)، [I1](I-guidance.md#i1) | 1000 toman=10000 rial; NAV105/100 matched then stale; return20%, inflation25%; adjusted split2:1, missing quote. | unit exact; premium5% only aligned, stale invalid; real −4%; adjusted series no phantom return; missing not zero; method labels congruent. |
| J08 — Research evidence → agent safety | [E1](E-market-data.md#e1)، [E3](E-market-data.md#e3)، [E6](E-market-data.md#e6)، [F3](F-research.md#f3)، [F4](F-research.md#f4)، [H1](H-decision-memory.md#h1)، [K1](K-research-agent.md#k1) | duplicate news root, unchanged qty but weight changed; future source and injected instruction, unsupported claim. | one independent source; no trade inferred; no future information; no order/ledger tools; unsubstantiated claim withheld; source trace. |

## Evidence and executable reference checks

- [Machine-readable case manifest](../../qa/acceptance/capability-cases-v1.json): 113 capability tests + 8 integrated scenarios; all status NOT_RUN until tested in the actual behavioral implementation. Inputs/expected in module specs; manifest is generated snapshot, update together.
- [DATA-01 golden dataset](../../qa/acceptance/golden-v1.json): 24 hand-verifiable synthetic arithmetic/logic examples. Linked to planned TestIDs; each explicitly defined expected output. No actual market data, no actual financial account data.
- [Reference checker](../../qa/acceptance/validate-baseline.cjs) verifies catalogue coverage, IDs, dependency set, Markdown presence, statuses and reference fixture expected vs independent calculation. This checker **does not execute product code**, does not prove any product capability, API, browser, security, live provider, historical test coverage, legal clearance, customer value or 1000 users. Don't present its pass rate as feature acceptance.
- Run from repo root: `node qa/acceptance/validate-baseline.cjs`. Recorded result: [baseline-reference-v1.json](../../qa/acceptance/results/baseline-reference-v1.json). Prior V3 VM 19/20 and browser blocker are recorded separately and unchanged.
- For actual test run: link capability, rule/method version, actor, scope, fixture ID/hash/provider rights, expected independent, actual, status PASS/FAIL/BLOCKED/NOT RUN, defect/ADR, artifact, commit and reviewer. No critical integrity/security exception. All mandatory tests for chosen release slice and dependencies must pass before product architecture freeze; real market/data/user/security evidence additionally required per playbook. Prioritize DATA-01 implementable prototype/functional model, resolve AUD-01–03, then authorize representative data, real browser/customer interviews and product validation. No broad technical build yet.

## Approval / next decision

All 33 are specified, not proof of implementation. No new release scope or final architectural decisions. Next work: resolve listed cross-capability contract issues and methods, obtain owner validation of coherent P0 slice, implement a technology-neutral reference behavior/functional model against synthetic data, run planned tests, resolve defects, then authorized representative Iranian data and user value validation. Final product/technical architecture follows evidence. Existing issues #1–#3 remain open.
