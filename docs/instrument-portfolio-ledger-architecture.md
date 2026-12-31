# SARANG — Instrument identity & investment ledger architecture
**وضعیت: طراحی توسط مالک تأیید شده؛ پیاده‌سازی داخلی محدود در شاخه sandbox/backend-integrated.** این سند طرح هدف است؛ برای تفاوت‌های واقعی نسخه اجرایی و شواهد به [سند پیاده‌سازی](instrument-ledger-implementation.md) مراجعه کنید.
مرجع بررسی: Investment_02، شاخه sandbox/backend-integrated، commit 1cc7e6ec8fc0c59dcff0a9ff596008a1acfb3636، 2026-12-31 (Asia/Tehran). این طرح ادامه IFRM و سه رکن شناخت بازار، سرمایه‌گذار و دارایی است؛ نه تغییر هدف مشتری و نه ایجاد موتور خریدوفروش. قرارداد canonical v1.0.0، شاخه main، مرزهای حقوقی و مجوز منبع، و گیت ورود داده واقعی دست‌نخورده هستند.

## 1. یافته قطعی از کد، نه فرض درباره تصویر
| جزء / مسیر | رفتار نسخه فعلی | شکاف |
|---|---|---|
| task03/web/index.html: quick-form | نوع دارایی و مقدار؛ بورس پشت نمایش تدریجی | فاقد جست‌وجوی ابزار مشخص، قیمت/تاریخ خرید یا عملیات فروش |
| task03/web/app.mjs: quick-form و amountInput | ارسال فقط id, asset_type, amount؛ سهام تعداد صحیح | شناسه ردیف دارایی، شناسه واقعی نماد نیست؛ هزینه/تاریخ/حساب منتقل نمی‌شود |
| task03/wave2_market.py: TYPES | equity_sample → DEMO-EQUITY با قیمت فرضی ثابت 27500 ریال؛ هر کلاس صندوق یک DEMO خاص | دو سهم متفاوت قیمت یکسان فرضی دارند؛ نماد ابزار واقعی نیست |
| task03/facade.py: _entry, _asset, evaluate | مجموعه فیلدهای ورودی دقیقاً سه مورد؛ کلید IR:code از _TYPES؛ نمونه نرخ و تاریخ؛ تاریخچه قبلی فقط نمونه پیش‌فرض | ظرفیت اتصال پرتفوی واقعی به داده نماد/رویداد ندارد؛ بدون تاریخچه واقعی بازده محاسبه نمی‌شود |
| task03/contracts/canonical.py: ASSET_FIELDS, HOLD_FIELDS, OBS_FIELDS | مدل شناسه ابزار در سطح قرارداد و کیفیت/مبنای نرخ وجود دارد؛ holding شامل quantity یا manual_value | مالکیت/هویت واقعی و هزینه تملک و lots و معاملات هنوز باید گسترش یابد؛ حفظ observation policy |
| task03/four_questions.py: performance_summary | برای EQUITY/ETF/OPEN_END_FUND عمداً UNAVAILABLE با SECURITY_EVENT_AND_CASHFLOW_HISTORY_UNVERIFIED؛ سایر نمونه‌ها تغییر ارزش بین دو ثبت، نه بازده | بازده شخصی، قیمت ورود، سود فروش، تقسیم سود و cash flow tracking نداریم |
| task03/backend/store.py | SQLite WAL با users, sessions, versions, events, requests, alerts, notices, invoices؛ snapshot رمزدار و تاریخچه revision | دفتر مالی، حساب سرمایه، شناسنامه ابزار، lot و قیمت واقعی هنوز جداول مستقل ندارند؛ snapshot لاگ عملیات مالی نیست |
| docs/imp01-data-core.md و قرارداد tsetmc_replay | seam خواندن از سرویس نامزد -tsetmc_05، فقط replay دو شناسه ساختگی | هویت واقعی، زمان، حقوق داده، تاریخچه، رویداد شرکتی و اتصال عملیاتی باز |
| docs/sibling-repository-audit-2026-12-31.md | 10227 رکورد تاریخی 8 صندوق بررسی شده؛ فقدان اثبات ISIN/insCode و basis و تعدیل، زمان انتشار و حقوق؛ FUNDBASE صرفاً evidence scaffold | استفاده مستقیم از CSV به‌عنوان منبع صحیح، یا نسبت دادن امکانات عملی به FUNDBASE ممنوع |

بازاجرای محلی روی baseline: evaluate دو ردیف equity_sample با تعداد 1000 و 3 به‌ترتیب 27,500,000 و 82,500 ریال (همان نرخ فرضی 27,500)، جمع 27,582,500 ریال و performance.status=UNAVAILABLE و return_percent=null. افزودن instrument_code و purchase_price_irr در همان payload به ValueError «ورودی نمونه نامعتبر» رسید. 249/249 آزمون test_contract,test_wave2,test_four_questions پاس شدند. این اثبات کارکرد محدود نمونه و قفل بازده است، نه تأیید عملکرد پرتفوی بورسی واقعی. UI نمونه در این بررسی تازه مرورگری نشده و تصویر مبنا کد است.

## 2. حکم طراحی: asset class ≠ instrument ≠ position ≠ transaction
- AssetClass طبقه دارایی است (سهام، ETF طلا، ارز، مسکن)، به‌تنهایی قابل قیمت‌گذاری نیست.
- Instrument یک ابزار دقیق است (شناسه داخلی ثابت + نماد نمایشی + هویت بازار؛ یا دلار آزاد نقدی، تتر، گرم طلای 750، نوع دقیق سکه). هر نماد/کلاس واحد متفاوت دارد. تغییر نام، توقف یا خروج از فهرست نباید تاریخچه هویت را پاک کند.
- Portfolio/Account ظرف مالکیت و نگهداری است (کارگزاری، بانک، گاوصندوق، …)، هویت حساب با نام کاربر یا نماد یکی نیست. تعداد خریدهای متفاوت می‌تواند به یک موقعیت تجمیع شود، ولی تاریخچه و cost basis هر خرید جدا می‌ماند.
- Position مقدار در یک ابزار در یک حساب است، حاصل projection دفتر رویداد، نه منبع حقیقت تراکنش‌ها.
- AcquisitionLot هزینه و تعداد یک تملک مشخص است. OpeningPosition برای دارایی موجود بدون تاریخچه کامل ممکن است؛ مقدار معلوم و بهای خرید نامعلوم هرگز صفر فرض نمی‌شود.
- Transaction رویداد خرید، فروش، ورود/خروج وجه، انتقال، سود نقدی، هزینه یا اقدام شرکتی؛ از ارزش‌گذاری جدا و ثبت اصلاحی append-only. سامانه سرمایه کاربر را ثبت می‌کند؛ معامله واقعی ارسال نمی‌کند.
- Quote قیمت زمان‌دار همان ابزار و همان basis است، نه قیمت خرید مشتری. نرخ بازار با یک بار دریافت برای تمام کاربران قابل مصرفِ مجاز است، معامله خرید خصوصی هیچ‌گاه وارد بازار مشترک نمی‌شود.

## 3. تجربه مشتری — جزئیات به‌تدریج
سه سطح در همان جریان ثبت سریع، نه فرم عمومی 21 گزینه‌ای:
1. «دارایی دارم»: انتخاب دسته، جست‌وجوی نام/نماد واقعی با نتیجه متمایز نام شرکت، نوع صندوق، بازار و وضعیت؛ انتخاب قطعی از catalog (نه free text برای equity)، تعداد و حساب اختیاری (پیش‌فرض یک حساب داخلی). ارزش روز فقط در صورت نرخ مجاز. گزینه «قیمت خرید را نمی‌دانم» روشن؛ بازده شخصی نامعلوم می‌ماند.
2. «خرید جدید ثبت می‌کنم»: ابزار، تعداد، بهای واقعی واحد (تومان/ریال مشخص)، تاریخ معامله، کارمزد و مبلغ نهایی (کارمزد نامعلوم≠صفر). پیش‌نمایش مبلغ/واحد قبل تأیید. نرخ تاریخی اگر مجاز فقط برای تخمین جدا/راهنمای ورود؛ هرگز قیمت اجرای واقعی فرض نمی‌شود. خریدهای متفاوت جدا یا opening cost صریحاً اعلام‌شده با کیفیت تخمینی.
3. «فروش/تغییر/سود دریافت کردم»: انتخاب موقعیت و حساب، نوع رویداد، تعداد/مبلغ و زمان؛ پیش‌نمایش باقی‌مانده و تحقق سود؛ ثبت اصلاحی با دلیل و نمایش تاریخچه. دارایی بدون تاریخچه کافی فقط مقدار/سود جزئی قابل محاسبه؛ امکان تکمیل سوابق بعداً.
نمای اصلی ساده: ارزش امروز، بهای خریدِ معلوم، تغییر ارزش/سود، تاریخ آخرین نرخ، برچسب کیفیت؛ نمودار روند قابل اعتماد. تفکیک سود/زیانِ تحقق‌نیافته و تحقق‌یافته در جزئیات. هشدارها توصیفی، نه رنگ/عبارت توصیه معامله. نمایش تومان و تاریخ شمسی، ارقام فارسی قابل ورود، واحد پول و تعداد قبل ثبت روشن. دارایی بدون نرخ از فهرست ناپدید نمی‌شود؛ «قیمت فعلاً نامعلوم» و مجموع ارزش معلوم/تخمینی. UI theme روشن و انتخاب تیره حفظ؛ استفاده از الگوی Investment_04 فقط در ارائه.

| طبقه | فیلد ویژه ضروری | مبنای ارزش روز / جزئیات |
|---|---|---|
| سهام | انتخاب نماد دقیق و هویت بازار، تعداد صحیح | قیمت خام آخرین معامله یا پایانی با برچسب مستقل؛ تاریخچه بازده تعدیل‌شده جدا |
| ETF | نام/نماد همان صندوق و نوع واحد | قیمت بورس؛ NAV و فاصله آن شاخص دیگری است و نمایش آن مشروط به گیت؛ اهرم غیرخطی |
| صندوق صدور/ابطال | صندوق و کلاس واحد، تعداد طبق دقت قرارداد | NAV ابطال، زمان نرخ و هزینه احتمالی؛ نرخ صدور فقط برای خرید واقعی، نه جایگزین نرخ ابطال |
| دلار/یورو/تتر | ارز، بازار و مبنای نرخ، مقدار اعشاری | نرخ همان ابزار؛ دلار نقدی آزاد با رسمی یا تتر یکی نیست؛ یورو فعلاً غیرفعال |
| طلا/سکه | گرم و عیار یا نوع دقیق و تعداد صحیح مسکوک | نرخ هم‌عیار/هم‌نوع، اجرت/هزینه خرید و فروش جدا؛ بدون حدس عیار |
| سپرده/وجه نقد | حساب/بانک اختیاری، مانده و تاریخ، نوع قرارداد | ارزش اسمی؛ اصل/واریز/برداشت/سود/جریمه جدا؛ مبلغ اسمی تغییر می‌کند، نه لزوماً بازده |
| ملک/خودرو | شناسه خصوصی، سهم مالکیت، تاریخ و مبلغ برآورد | برآورد دستی مالک، قیمت خرید و بدهی جدا؛ هیچ بازار مشترک مصنوعی |

## 4. Context map / وابستگی‌ها
Market Data (-tsetmc_05؛ نامزد) → read-only adapter → Instrument Master / Qualified Quote Index (بازار مشترک)
→ Valuation & Performance ← Holdings Projection ← Investment Ledger ← Account/Portfolio ← Identity & Permissions
Investor Profile + Goals → Suitability ← Valuation, Performance, Liquidity, Data Coverage
Alert/Monitoring ← permitted quote change + user rules; Dossier/Audit ← event + snapshot + decision evidence; Customer UI ← read models only.
- ماژولار یکپارچه با ports/adapters ابتدا؛ سرویس acquisition موجود مستقل می‌ماند؛ تصمیم و valuation واحد؛ microservices اضافی برای هر دارایی توجیه ندارد. تفکیک سرویس قیمت در پروژه موجود (نه clone DB). هسته backend تنها محل حسابداری؛ UI یا vault مجاز به قیمت‌سازی نیست. API search عمومی فقط داده مجاز، حساب و تحلیل شخصی owner scoped.
- Market and personal boundaries: موتور تطابق فقط projection نسخه‌دار/qualified را می‌گیرد؛ سرویس بازار هیچ uid، دارایی یا معامله شخصی دریافت نمی‌کند. داده خصوصی فقط local vault یا backend synthetic/در آینده طبق تأیید صریح صاحب داده، نه همگام‌سازی خودکار. تعریف مسیر authoritative برای هر پرونده؛ دو منبع قابل ویرایش همزمان ممنوع.

## 5. مدل منطقی داده / رابطه و مالکیت (پیشنهادی، DDL نیست)
کلید اصلی شناسه immutable؛ همه FK خصوصی ترکیبی owner_id + id (علاوه بر حق دسترسی). کلید identity در catalog تغییرپذیر نیست؛ UUID داخلی و alias زمان‌دار برای حل تغییر نماد؛ قاعده instrument_code نسخه 1 با adapter mapping حفظ می‌شود. هیچ FK توزیع‌شده اجباری به DB تامین‌کننده نیست؛ Investment_02 شناسنامه مصرفی نسخه‌دار/qualified و receipt نگه می‌دارد.
| جدول/aggregate | فیلدهای کلیدی | رابطه / مالک |
|---|---|---|
| instrument | instrument_id PK, class, market, issuer_id?, unit, precision, status, active_since, metadata_version | shared; ابزار دقیق نه دسته |
| instrument_alias | instrument_id, namespace(symbol/ISIN/insCode), value, valid_from/to, source, confidence | instrument 1:N; عدم هم‌پوشانی alias معتبر در namespace/market؛ symbol display not key |
| provider_instrument_map | provider_id, provider_code, instrument_id, valid_from/to, verification_state | shared؛ mapping verified، عدم overwrite کور |
| quote_observation | observation_id, instrument_id, basis, raw_value, raw_unit, value_irr, effective_at, received_at, known_at, source_revision, receipt, rights, quality, market_session | shared؛ immutable revisions، index latest by instrument/basis/cut، داده دستی جدا |
| corporate_action | action_id, instrument_id, type, status, effective/record/pay dates, ratio/amount, source/receipt, revision | shared; event الگویی برای حق تقدم، سود، افزایش سرمایه؛ pending/confirmed/corrected |
| portfolio / investment_account | portfolio_id, owner_id, label, base_currency; account_id, portfolio_id, custody_type, external_ref? | private; owner 1:N portfolio 1:N account; حداقل metadata |
| ledger_event | event_id, owner_id, account_id, instrument_id?, kind, effective_at, recorded_at, seq, source, external_event_id?, idempotency, correction_of, payload_version | private; source of truth؛ unique owner/account/key; revision CAS؛ رویداد دارای delta مثبت/منفی با sign policy |
| trade_detail | event_id, buy/sell, quantity, unit_price_irr?, fee_irr?, execution_date?, settlement_at?, evidence_ref?, certainty | private 1:1 trade; تاریخچه کامل شرط بازده قطعی |
| opening_position | event_id, instrument_id, quantity, known_cost_irr?, cost_quality, as_of | private; مقدار موجودی افتتاحیه، نه خرید ساختگی |
| lot / lot_consumption | lot_id, acquisition_event_id, acquired_qty, remaining_qty, cost_irr?, quality; sale_event_id, lot_id, used_qty, allocated_cost_irr? | private؛ projection مشتق از ledger؛ فروش N:M lots؛ FIFO deterministic default پیشنهادی برای گزارش مدیریتی، نه ادعای مالیات |
| cash_leg / obligation | event_id, account_id, currency, direction, amount, settlement, link_to_event; external_flow flag | private؛ ثبت وجه/تعهد با تفکیک unsettled از cash، سود و کارمزد فقط یک بار؛ انتقال داخلی جریان خارجی نیست |
| position_projection | owner, portfolio, account, instrument, qty, cost_known, cost_unknown_qty, revision | private؛ حاصل replay، read model بازسازی‌پذیر |
| valuation_snapshot | owner, portfolio, cut, ledger_revision, method_version, value_irr?, coverage, quality | private; snapshot 1:N line با position qty, observation_id, basis, value, estimate flag و warning |
| benchmark_observation | instrument_id, observation_id, compatible_basis | shared; reuse quote؛ دلار/طلای درست؛ سری تعدیل‌شده جدا با provenance |
| performance_projection | owner, portfolio/position, from/to, realized/unrealized?, cashflow, metric, coverage, reason, version | private؛ reproducible؛ جدا از market return |
| dossier_event / audit_event / outbox | owner, aggregate id, event kind, actor, timestamp, correlation, revision, receipt | private؛ کنترل دسترسی، تغییرات، session/admin events مجزا؛ outbox atomic با ledger؛ حداقل metadata در لاگ عمومی |

## 6. قواعد مالی / محاسبات و مثال دستی
مقادیر IRR integer دقیق، انتقال frontend decimal string نه JS float؛ تعداد decimal دقیق طبق unit، سهام/سکه integer؛ ضرب میانی arbitrary precision/round-half-even در مرز ثبت، نه تک‌تک مراحل؛ تقسیم هزینه lot با reconciliation با اصل (آخرین سهم باقی‌مانده). باقی‌مانده درصد با روش largest remainder و tie-breaker قبلی. UTC event+known_at، Tehran trade day، Persian display. هر محاسبه input revision + quote IDs + calculation version ذخیره شود.

- V(t)=q(t)×P(t). تغییر قیمت ابزار برابر P1/P0−1 فقط با دو نرخ هم‌مبنا/هم‌هویت؛ با بازده شخص متفاوت. اگر unknown qty/rate نتیجه unknown؛ fallback صرفاً آخرین معتبر در شش‌حالت موجود و عمر مجاز.
- CostRemaining = sum باقی‌مانده بهای lots (هزینه خرید تخصیصی شامل کارمزد معلوم). Unrealized = value − CostRemaining فقط با cost coverage کامل؛ جزء معلوم جدا. Realized = sale proceeds−sell fees−consumed lot costs؛ cash dividend/interest/cost به رویداد جدا با عدم دوباره‌شماری. سود اقتصادی = realized + unrealized + attributable income − سایر هزینه‌های مرتبطِ قبلاً لحاظ‌نشده، برای بازه/حساب با مرز روشن؛ مجهولات suppress.
- مثال ساختگی: 1000 سهم نماد A × 2000 ریال + 10,000 ریال هزینه خرید = 2,010,000 ریال. قیمت روز 2500، ارزش 2,500,000، سود تحقق‌نیافته 490,000 (24.38% بهای خرید). فروش 400 سهم با 2600 و 4,000 کارمزد: عایدی خالص 1,036,000؛ cost consumed 804,000؛ سود تحقق‌یافته 232,000. مانده 600 سهم، cost 1,206,000 و با نرخ 2500 ارزش 1,500,000، سود تحقق‌نیافته 294,000؛ مجموع 526,000 ریال در نبود درآمد/هزینه دیگر. نماد B با قیمت خودش، حتی اگر تعداد برابر باشد. همه اعداد صرفاً fixture و نه نرخ واقعی.
- ارزش کل سرمایه شامل حساب نقد اگر در scope سبد است؛ معامله خرید/فروش داخلی گردش بین نقد و سهم است. contribution خارجی و withdrawal بازده نیست. تغییر ثروت V1−V0−net external flows با حدود روشن; TWR زنجیره بازده زیر‌بازه‌ها با valuation قبل/بعد جریان خارجی در صورت پوشش کافی؛ MWR/XIRR اختیاری با جریان‌های زمان‌دار، حل معتبر یکتا و بازه کافی، نه درصد ساختگی. واحد هدف IRR/USD/gold طبق IFRM؛ تبدیل ارزش با نرخ همزمان مجاز، اگر جریان وجود دارد تبدیل در زمان جریان و محاسبه flow-aware در واحد هدف؛ نسبت ساده تنها در بدون جریان. 
- تقسیم سهم/افزایش سرمایه: اعمال رویداد تأییدشده با نسبت، تغییر تعداد و بهای واحد/کل هزینه حسب رویداد؛ حق تقدم/پرداخت حق/واریز آورده به event مستقل؛ سود نقدی receivable در صورت شمول و دریافت cash بدون دوباره‌شماری. قیمت خام برای ارزش امروز، شاخص adjusted total return فقط benchmark. توقف نماد و صف، ارزش آخرین معتبر (در حد سیاست) با نقدشوندگی مشروط؛ امکان فروش تضمین نمی‌شود. رویداد نامطمئن مانع بازده متاثر می‌شود.

## 7. API/runtime و persistence
پیشنهاد API-first: GET /api/v2/instruments?q=...&class=...; GET /instruments/{id}/quotes?basis=...&from=...&to=... (permission); POST /portfolios/{id}/ledger-events (authenticated owner inferred, idempotency-key + expected revision); GET /portfolios/{id}/positions; GET /valuation?at=...; GET /performance?from=...&to=...; GET /dossier/events?cursor=...; POST /ledger-events/{id}/corrections (append reversal/replacement). No order execution. 
گردش: انتخاب catalog → اعتبارسنجی identity/account/owner/type/qty → server validation + fee/date precision → اتمیک ledger/cash/lot/event/outbox (رد منفی موجودی، تکرار، اختلاف revision) → rebuild position → محاسبه نرخ qualified as-of → snapshot+coverage → M01/M02/M05 fit read model → UI. تغییر نرخ عمومی → dirty instruments/read models → batch revalue فقط impacted portfolios، no cross-owner payload → تصمیم/alert مجاز و idempotent. انتقال، فروش، اصلاح تاریخی و corporate action preflight/replay در ترتیب تعیین‌شده effective_at+seq؛ وضعیت ناقص pending نه انتشار عدد قطعی. ذخیره revision/day snapshots به‌جای ردیف per user per tick.
- PostgreSQL relational candidate برای دفتر خصوصی و تراکنش‌های ACID، RLS defense-in-depth، encryption envelope per tenant/application، audit segregation، migration tested; SQLite WAL فقط مسیر محلی/fixture فعلی. داده بازار در DB existing -tsetmc_05 باقی بماند، consumer index فقط داده مجاز و لازم نه کپی همه archive. time-series partition/index در source در صورت شواهد حجم؛ ingestion async، bounded retries; queue/outbox in local DB first، broker خارجی فقط بر اساس نیاز. 
- مدل عملکردی و جداول قبل از migration SQL معتبر شوند؛ schema/version of market canonical observation v1 not modified; قرارداد جدید ledger v2/backward adapter، backup migration explicit، unknown future reject. مهاجرت ردیف legacy equity_sample به UNRESOLVED_LEGACY_ASSET با مقدار معلوم، cost unknown؛ هرگز auto-select a ticker یا فرض قیمت فرضی as buy price. User confirms identity; opening balance with unknown date/cost; preserve previous snapshots labelled synthetic; no merge with current live projection.
- Security: admin account/roles و metadata عملیاتی ممکن است، حق خواندن پیش‌فرض پرونده مالی دیگران ممنوع؛ normal/pro فقط پرونده خود، pro menu فرق دارد نه حسابداری؛ entitlements و roles جدا. No financial plain text in logs, cache, analytics, backup or third-party API; per-profile key, explicit recovery/erase/retention with prior policy; owner authorization in service plus DB. Access logs and immutable/tamper-evident audit separate; authorized correction not hard delete accounting history (privacy deletion separately governed). Existing sandbox key design/deployment security G09 open.
- Scale: share latest quote per instrument/basis/time, not per owner; composite indexes (owner,account,instrument,seq), (owner,portfolio,cut), (instrument,basis,effective_at,known_at), idempotency unique. Count clients vs actual server concurrency; repeat 50/100 initial and 1000 mixed distinct synthetic profiles with transactions/corrections/market update/reads, p95≤2s read, no lost/duplicated events or leakage. Existing synthetic 1000 report is previous scope only, not ledger capacity.

## 8. Traceability, execution gates and acceptance
M01 current valuation / identification → instrument + position + quote; M02 performance → ledger+lots/cash/corporate actions+benchmark; M03 اسکن بازار → qualified catalog and prices; M04 دماسنج بازار → existing truthful historical ruler per instrument and authorized NAV basis; M05 تمرکز و نقدشوندگی → instrument-level exposure, coverage, settlement; integrated IFRM fit → owner/profile/goal + reliable valuations/liquidity and missing inputs block; M06 dossier → events/snapshots/corrections; M07 monitor → qualified changes, owner-only alerts. See exact active scope in task-list; names above are functional links, not renumbering original capabilities.

| Work package | acceptance / exit |
|---|---|
| IL01 Instruments & source | distinct same-symbol instruments, ticker rename history, ISIN/insCode mapping, delisted/closed, precision and fund class; actual approved source round-trip with raw receipts and date/basis/rights; no identity guessing. |
| IL02 Ledger | 100% deterministic oracle for multiple lots, partial sale, fees, no negative holdings, transfers, deposit withdrawals, currencies, corrected/reversed trade, concurrent writes/retries; cash/qty reconciliation. |
| IL03 Valuation + corporate action | all approved asset classes × six states; no rate leakage or zero fallback; split/dividend, rights/nonlinear cases, NAV vs close and halted; no market adjusted price used for current valuation. |
| IL04 Performance | market price return distinct from personal gains, external flow neutrality, FIFO costs + fee reconciliation, missing cost no P&L, periods/benchmark rate and known_at no look-ahead; independent expected amounts (examples above); TWR and MWR only when valid. |
| IL05 Client & dossier | quick entry 1–3 assets ≤3 min ≥80% actual target users, correct stock search, clear unknown cost, simple mobile/RTL/theme, correct user understanding daily price vs profit, histories and recovery. No synthetic user results accepted. |
| IL06 Privacy/access/scale | cross-user resource/id/role tests, concurrent idempotency, key recovery/restore, no plaintext egress, access audit, deployment proof; repeat mixed load including new ledger. |
| IL07 Integration / gates | preserve regression, per-source/market rights & G04/G07, legal G08, real user G06, deployment security G09, G10/11 acceptance; V07 optimizer remains NO-GO_LIVE, only descriptive authorized outputs. |

Dependencies: IL01 and IL02 in parallel after new contract approval; IL03 needs both; IL04 relies on accurate corporate events/cash; IL05 progressive UI uses typed fixtures while IL01–04 underway; IL06 continuous; IL07 last. No dates or timelines. Reuse-first: existing task03/contracts, qa, calendar, vault/permissions/history and facade; -tsetmc_05 is candidate data core, FUNDBASE evidence process only, Investment_04 presentation/assessment reference. Do not copy entire projects or add another retrieval scheduler. Treat unproven data rights, independence, identity, live contract, actual user and legal/security gate as open.
**Verdict:** Current synthetic registration intentionally cannot manage actual positions or trading performance. Instrument-aware accounting is a structural precondition, not additional graphical polish. Approve architecture and validation before production schema changes. Nothing in this document claims implementation, current rates, operational sources, legal acceptance or commercial release.
