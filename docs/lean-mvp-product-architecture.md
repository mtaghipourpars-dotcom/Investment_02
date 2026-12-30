# Investment_02 — خط مبنای فعال محصول و معماری سبک‌وزن (Lean MVP Reset)
**تاریخ:** ۳۰ دسامبر ۲۰۲۶ | **وضعیت:** جهت و دامنه مصوب مالک در گفتگو؛ مشخصات طراحی پیشنهادی، بدون تأیید اجرایی/حقوقی/کاربری.
مرجع الزام: Final Proposal پیوست مالک «Lightweight Personal Investment System» (Pasted text(20261230-093332).txt؛ ۳۰ دسامبر ۲۰۲۶) و تأیید صریح بازتنظیم. مبنای تاریخی: commit 9ff8374f7a0222ee798d607c28a68a1466c27b6c. این سند مرجع فعال دامنه و اولویت معماری MVP است؛ Product Charter قبلی، ۳۳ قابلیت، Phase A/A.5/B1، ADR01–31 و نسخه‌های اجرایی موجود حذف نمی‌شوند و بدون مجوز جداگانه مهاجرت/بازنویسی نمی‌شوند. در تعارض دامنه MVP، این سند مقدم است. Phase B2/B3 در مسیر معماری پیشرفته متوقف می‌شوند؛ هیچ الزام امنیتی/ظرفیتی حذف نمی‌شود. 
## ۱. هویت و معیار موفقیت
سیستم سرمایه‌گذاری شخصی سبک‌وزن برای افراد حقیقی ایرانی با سواد مالی کم تا متوسط و افق میان‌مدت/بلندمدت؛ فهم دارایی‌ها، تغییر قدرت خرید نسبت به معیارهای ارزی/طلایی، وضعیت بازار، ریسک تمرکز/نقدشوندگی. نه نرم‌افزار حسابداری حرفه‌ای، نه ترمینال معامله‌گری، نه مشاور سرمایه‌گذاری یا سبدگردان. خروجی توصیفی، آموزشی، بدون دستور خرید/فروش، پیش‌بینی قطعی، رتبه‌بندی شخصی سرمایه‌گذاری یا ارسال سفارش؛ UI ابزار مشاهده و ثبت اطلاعات است، نه منبع حقیقت محاسبات. کاربر نباید برای استفاده از سیستم تصمیم‌نامه، تأیید ریسک یا تک‌تک تراکنش‌ها را ثبت کند. هوشمندی = تبدیل داده معتبر به توضیح ساده/هشدار قابل فهم و بدون پیچیدگی اضافی؛ LLM برای MVP لازم نیست. 
پنج سؤال: چه دارم؟ ارزش آن چگونه تغییر کرده؟ در بازار چه خبر است؟ سرمایه کجا متمرکز/کم‌نقدشونده است؟ کدام تغییر نیازمند توجه است؟
## ۲. دامنه مصوب و تعریف WHAT/HOW/PROOF
چهار ستون محصول و هفت قابلیت قابل مشاهده. معیارهای پیشنهادی آزمون در §۷، نه ادعای گذر.
| شناسه | WHAT | HOW | PROOF |
|---|---|---|---|
| M01 پرتفوی یکپارچه و ثبت سریع | وجه نقد، سپرده کوتاه/بلند، ETF درآمد ثابت/طلا/سهامی/اهرمی، سهام تک‌نماد ارزش‌گذاری/فیلتر ساده، صندوق صدور/ابطال درآمد ثابت/مختلط، طلای ۱۸ عیار، سکه امامی/بهار/نیم/ربع، دلار/یورو/تتر، ملک/خودرو دستی تقریبی | موجودی کل گروه یا تعداد×قیمت، بدون فرم معامله اجباری؛ ثبت دستی و تاریخچه snapshot؛ واحد صریح، پوشش قیمت و منبع | کاربر هدف بتواند ثبت نمونه تمام گروه‌های مرتبط را زیر ۲ دقیقه انجام دهد؛ جمع بدون دوباره‌شماری، اصلاح حفظ تاریخچه |
| M02 سنجش عملکرد | ارزش تومان و معادل دلار/گرم ۱۸ عیار و تغییر هم‌دوره | نرخ بازار آزاد مشخص و نسخه‌دار؛ جداسازی تغییر ارزش از بازده قابل‌محاسبه با جریان نقد؛ §۴ | fixture دقیق، نرخ/زمان یکسان، جریان نامعلوم برچسب، عدم نمایش سود ساختگی |
| M03 اسکن روزانه بازار | شاخص کلان بورس/فرابورس، صندوق‌ها، طلا/سکه، دلار/یورو/تتر؛ تغییر و داده غیرعادی توصیفی | سرویس داده معتبر چندمنبعی و خلاصه روزانه، تاریخ و کیفیت | قیمت واقعی با receipt، stale/missing/suspended آشکار، بدون محتوای هیجانی |
| M04 دماسنج بازار | فاصله قیمت از NAV قابل مقایسه یا حباب سکه و جایگاه تاریخی | فرمول/صدک تاریخچه ۹۰روزه، tooltip ساده؛ §۴ | تست عددی و داده تاریخی واقعی، آزمون فهم عدم سیگنال، قیمت نامعتبر → نامعلوم |
| M05 تمرکز و نقدشوندگی | سهم گروه‌ها، نقدشوندگی، دارایی نامعلوم | محاسبه قطعی بر اساس snapshot و طبقه نقدشوندگی؛ قفل سپرده/توقف معامله/نقدشوندگی متغیر را لحاظ یا مجهول | جمع نسبت با مخرج پوشش‌دار، هشدار ساده، ملک/خودرو تقریبی، غیرنقدشونده |
| M06 پروفایل سبک و پرونده شخصی | ۳–۵ سؤال غیرتخصصی افق/نیاز نقدی/تحمل نوسان، تنظیمات، تاریخچه | حداقل داده هویتی برای حساب امن، نسخه/رضایت، امکان اصلاح، نمایش تاریخچه خود | کاربر مستقل، عدم دسترسی میان کاربران، ثبت تغییرات و لغو رضایت، بدون پروفایل‌سازی پیچیده |
| M07 هشدارهای هوشمند | عبور قیمت یا حباب از آستانه کاربر و تمرکز | قواعد توضیح‌پذیر و نسخه‌دار، dedup/cooldown، opt-in، مرز کیفیت | آستانه صحیح، عدم ارسال تکراری یا هشدار قیمت کهنه، لغو/تاریخچه |
**خروج از MVP:** معامله خودکار/اتصال نوشتنی کارگزاری/صرافی، سیگنال خریدوفروش، مشتقات پیچیده (ETF اهرمی به‌عنوان دارایی قابل ثبت، نه معامله مشتقه)، رمزارزهای وسیع جز تتر، مالیات تحلیلی و اقساط/وام، قیمت‌گذاری دقیق ملک/خودرو، auto-sync سجام/کارگزاری، what-if/rebalance، MCDA، review/approval workflow تصمیم مالی، تحلیل بنیادی/تکنیکال حرفه‌ای، حسابداری FIFO/دوطرفه تفصیلی و تطبیق اجباری، یادگیری/LLM و backtest حرفه‌ای. 
**الزامات غیرقابل حذف:** ۱۰۰۰ هم‌زمان (اثبات مستقل عملیاتی قبل از پذیرش)، امنیت و محرمانگی، پروفایل/سوابق نسخه‌دار، داده معتبر و منشأ، طرح درآمدزایی. درآمدزایی قبلی به‌عنوان فرض حفظ می‌شود: اشتراک سرویس با قیمت و امکانات شفاف؛ پرداخت فقط هزینه سرویس از طریق مسیر مجاز پس از اعتبارسنجی حقوقی/فنی، نه دریافت سرمایه مشتری یا اتصال حساب بانکی برای مدیریت پول. پرداخت واقعی پیش از عرضه پولی gate جداگانه؛ اطلاعات بانکی حساس از درگاه به سیستم منتقل نشود. مبلغ، tier و vendor تصویب نشده‌اند. 

## ۳. معماری حداقلی منطقی (modular monolith پیشنهادی)
دلایل انتخاب: هفت قابلیت ساده با مالکیت واضح، snapshot سازگار و هزینه نگهداری پایین؛ microservices از ابتدا شبکه، consistency و عملیات اضافی ایجاد می‌کند؛ monolith بدون مرز به درهم‌تنیدگی منجر می‌شود. modular monolith با worker غیرهمزمان برای دریافت داده، قیمت‌گذاری batch و اعلان؛ جداسازی فقط با شواهد ظرفیت/امنیت. API-first commands/queries، ports/adapters برای provider/DB/notification/payment؛ event فقط برای تغییر داده و اعلان/audit لازم، نه process manager گسترده. انتخاب DB/vendor/hosting و جزئیات پیاده‌سازی بعد از gate داده. 
```mermaid
flowchart TD
 U[سه نمای ساده فارسی] --> API[API + identity and scope]
 API --> P[Personal assets and dossier]
 API --> Q[Read models / explanatory views]
 P --> M[Valuation and benchmark engine]
 D[Market data and reference service] --> M
 D --> T[Market snapshot and temperature]
 M --> R[Concentration and liquidity]
 R --> A[Alerts]
 T --> A
 M --> Q
 T --> Q
 R --> Q
 A --> Q
 P --> AUD[Scoped audit / version history]
 D --> AUD
 A --> AUD
 EXT[Authorized data providers] --> D
```
| ماژول منطقی | مالک حقیقت / قرارداد |
|---|---|
| L1 Identity & personal dossier | Principal, consent, ProfileVersion, scope. Authenticated owner-only, preferences and history |
| L2 Holdings & snapshots | AssetHolding, PersonalSnapshot, optional external cash-flow record. Manual input separate from market truth; edit appends version, not transaction illusion |
| L3 Market evidence | Instrument, RateType, SourceContract, ObservationVersion, quality/freshness, cache & fallback, 90-day history. Public data shared across users |
| L4 Deterministic calculations | Valuation, benchmark, market temperature, concentration, liquidity; input version refs, no personal investment advice |
| L5 Monitoring & alerts | AlertRule, trigger/dedupe/receipt, consent, delivery history; descriptive rules |
| L6 Read models & presentation | three main views and progressive details, no write authority; command via API |
| Cross-cutting | auth/purpose/scope, audit intent + version history, secrets & encryption, observability, usage quota/tier and separately authorized payment port |
مالکیت ذخیره‌سازی در هر ماژول، بدون نوشتن مستقیم در دیگری. محاسبات مستقل از UI؛ UI یک نمای ساده مشتری‌محور است (اصل system-first در هسته، visual-first در تعامل). No AI/agent required at runtime. 
### Data model minimal
ProfileVersion {principalId,version,horizon,liquidityNeed,volatilityTolerance,unitPreference,alertConsent,updatedAt}; PersonalSnapshot {ownerId,asOf,version,entries[],knownCoverage,sourceType USER_ESTIMATE/manual/import_future}; entry {assetId/class,quantity?+unit?,manualValueIRR?,account/groupRef?,valuationMode QUANTITY_MARKET|MANUAL_TOTAL,estimatedAt,quality,version}. Exactly one valuation mode; grouped total and detailed entries mutually exclusive in same scope, explicit overlap prevention. Real estate/car manual only. CashFlow {owner,snapshotRef,time,amountIRR,kind CONTRIBUTION|WITHDRAWAL,knownFlag} optional; unknown != zero. 
MarketObservation {instrumentId/metric,sourceRef,rateType,currency/unit,value,effectiveAt,receivedAt,knownAt,version,quality,correctionRef}; quotation read model {source,rateType,time,freshness,quality,coverage}; ValuationSnapshot {personalSnapshotVersion,marketEvidenceRefs,cut,knownValueIRR,missingAssets,manualEstimateCoverage,benchmarkRefs}; AuditEvent {owner,actor,action,objectRef,old/newVersion,reason,timestamp,correlation}; no raw PII in aggregate logs. User can see history and corrections; data lifecycle/retention rights approved before real data. 
## ۴. قرارداد محاسبات اولیه — نیازمند اعتبارسنجی
- IRR canonical integer/decimal exact as applicable; تومان در نمایش با تبدیل صریح ۱۰ ریال، عدم تفسیر واحد نامعلوم. Asset price quantity×unit price only compatible unit, nonnegative; price manual and market distinct. Total known value = sum distinct known valuation; missing missing, not zero; manual estimate label/time; full total only if complete. Without debts captured, label «مجموع ارزش دارایی‌ها» not mathematically net worth; optional simple debt field only if user research resolves need. 
- USD equivalent = known total IRR / comparable USD IRR quote; gold grams = known total IRR / 18k per gram IRR; show source/rate type/timestamp, no mixing official and free-market rates or USDT as identical to USD. Annual inflation-adjusted real return excluded. Benchmark-relative change = (V_end / benchmark_end)/(V_start / benchmark_start) − 1 only when no external contributions/withdrawals confirmed or valid flow-adjusted method with known flows; otherwise report change of asset value and benchmark-equivalent not investment return. Method and flow handling to validate in Logic Spec. 
- Temperature: gap% = 100×(market price−comparable intrinsic/NAV)/intrinsic; NAV positive, matching fund unit/time and source. Coin intrinsic estimate requires verified weight/purity and compatible gold benchmark, explicit assumptions; valuation formula and premium components pending historical/data validation. For each eligible same instrument, last 90 calendar days preceding evaluation, valid comparable observations only, no future information; minimum coverage/sample policy approved after data audit, missing threshold→unknown. Compute rolling mean as context; category by P25/P75, <P25 low relative, P25–P75 inclusive balanced, >P75 high relative. High percentile not necessarily positive premium; don't state above intrinsic/average unless actual signs support it. Low percentile ≠ buy; no forecast. 
- Concentration share = known class value/known total (explicit denominator; overall unknown if important missing), liquidity buckets fast/conditional/slow/unknown with source/assumptions; bank lock, halted fund, settlement and restrictions considered. No risk score if unsupported. Profile customizes warning context not recommended allocations. 
- Alerts edge-trigger crossing qualified threshold, state/last event/dedupe, missing→suppress and optional source update message, no implied action.
## ۵. طراحی تجربه کاربر (not mockup)
Three primary routes: (1) «دارایی‌های من» with quick entry, total, class chart, benchmark view 3-month or 1-year default, record/last update; (2) «بازار امروز» daily summary and market temperature neutral palette and micro-tooltip; (3) «ریسک و نقدشوندگی» focus concentration, liquidity, alerts. Profile/settings and history accessible as auxiliary functions. No forced decision journal, review inbox, trading terminal, professional terms or red/green emotional signal. No separate screens simply because 33 feature IDs exist. Progressive disclosure (summary then calculation/source details), Persian RTL, IRR/toman labels, Jalali dates in presentation without fabricated intraday precision. Accessibility readable contrast, text+color, mobile-first. User test before code. 
## ۶. disposition of all 33 legacy capabilities
Retain reference traceability and all previous tests as historical; no status upgrades. Core source IDs adapted to seven workflows. A feature retained only to extent listed; beyond it deferred. 
| old ID | disposition | lean target |
|---|---|---|
| A1 | simplify | M01 unified scope, no separate workspace complexity |
| A2 | simplify | M01/M03 summary, no professional attribution |
| A3 | defer | guest advanced fund look-through |
| B1 | retain/simplify | M06 3–5 questions, profile history |
| C1 | simplify | M01 direct quick manual, file/broker import later |
| C2 | defer | image extraction |
| C3 | simplify | M01 versioned snapshots, optional cash flows; transaction accounting later |
| C4 | retain | M01 asset class/unit identity |
| D1 | simplify | M05 concentration/coverage |
| D2 | simplify | M02 value change/qualified return; detailed cost/tax later |
| D3 | defer | indirect holdings look-through |
| D4 | retain/simplify | M02 USD/18k comparators |
| D5 | simplify | M05 liquidity buckets/restrictions |
| D6 | outside MVP | derivatives hedging |
| D7 | defer | what-if simulator |
| E1 | retain | M03 data quality and provenance |
| E2 | simplify | M04 fund NAV/type only when validated |
| E3 | defer | professional Codal analysis |
| E4 | simplify | M03 macro/index/simple market changes |
| E5 | simplify | M02/M03 neutral charts |
| E6 | defer | leveraged fund detailed journal |
| E7 | retain internally | M03/M04 source versions/corrections |
| F1 | defer advanced | M03 simple fund class/value factual comparison only |
| F2 | simplify | M03 simple descriptive filter, no recommendation |
| F3 | defer | narrative clustering |
| F4 | defer product | historical validation remains internal |
| G1 | simplify | M07 price/bubble/user threshold |
| G2 | defer | disclosure impact |
| H1 | defer | decision journal, optional later |
| H2 | defer | decision outcome |
| I1 | retain | M04 + all views micro-tooltip |
| J1 | preserve commercial gate | subscription, active only after payment/legal validation |
| K1 | defer | LLM analysis, optional later only if customer need proved |
## ۷. acceptance by customer and data (proposed thresholds, not verified)
8–10 interviews with actual target segment per original proposal; observe quick entry (not explain first), interpretation of change vs return/benchmark, temperature not signal, debt omission, alert usefulness. Quantitative usability acceptance proposed before tests: >=80% complete basic fixture entry <2 min unaided, >=90% identify unavailable/stale not zero and distinguish estimated/manual, >=90% interpret temperature descriptively not buy/sell, 0 critical unit/cross-account mistakes in test group. Record raw anonymous protocol/denominators; small sample directional, not representative proof. 
Data source qualification: at least two candidates per exchange/funds, gold/coins and FX, document lawful commercial use, rate type, identity and unit, source timestamp, quote historical availability (90 days minimum candidate; one-year test), response success/latency/coverage during defined observation window, correction/fallback/cache. Candidate access not proof. Verify matched benchmark source and quality; no production readiness if unavailable. Source failures return stale/missing; never fixtures disguised as real. Shared ingestion once, read cached observations for users, worker bounded rate/timeout and fallback only comparable approved sources. 
NFR: 1000 simultaneous authenticated users target (not paced 1000 total), representative mix quick entry/edit, dashboard reads, market update, alerts and history, cross-user isolation, no lost/duplicated changes, explicit provisional latency/error budget after baseline workload; load test evidence and independent security/restore before release. Product scope small, reliability not optional. Privacy minimization, encryption transit/rest, scoped queries and credentials, audit for consequential changes, consent; legal and data rights review before real use, no claim of Iranian licensing compliance.
## ۸. Next gate: evidence-first Lean MVP Logic & Data Qualification
Do NOT restart B2/B3 or build new UI/code yet. Two parallel evidence tracks (not a product roadmap):
1) data/logic qualification: inventory existing adapter/test evidence and licensed candidate source contracts, verify actual retrieval of sample including timestamps/unit, rights unresolved labelled, test fallback/staleness and 90-day coverage; validate dollar/gold comparators and temperature on real historical observations; write source matrix + explicit blockers (no guessed data).
2) customer validation: 8–10 target users, three simple journeys with manual paper or minimal visual prototype after questions/test script, evaluate quick entry, non-signal comprehension, total assets vs debts; no claim interviews occurred. Independent review data and usability evidence, finalize 7-feature lean PRD/Logic Spec with approved formulas/coverage and data model; proceed to vertical MVP slice only after gate. 
Next deliverables: Lean source qualification register, actual retrieval evidence, formula/fixture and historical test report, anonymized usability findings or access blocker, prioritized seven-feature requirements/acceptance, reuse assessment of existing code and exact scope. Keep prior 33-capability matrix as historical with mapping above. 
Decision log: reset active direction from professional decision architecture to lightweight personal investments; retain prior work as reference, no migration or runtime release in this commit. Product owner approval of this direction received; detailed formula choices and acceptance thresholds proposed pending empirical validation. No real data tests, interviews, code, UI, CI, security/load test, commercial or legal approval performed here.
