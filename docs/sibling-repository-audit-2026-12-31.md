# ممیزی شش مخزن و تصمیم استفاده مجدد — ۱۴۰۵/۱۰/۱۰ (2026-12-31)
**نوع شواهد:** خواندن GitHub در commitهای زیر، بررسی tree و سورس/مستندات منتخب مرتبط، تطبیق SHA بین مخازن، و آزمون مستقل فایل‌های آرشیو. این ممیزی نه اجرای شش سامانه، نه ممیزی نفوذ، نه تأیید قانونی/حقوق داده است. 566 مدخل فایل در شش tree اصلی (از جمله فایل‌های یکسان، باینری و خروجی تولیدشده)؛ 409 blob متنی یکتا مرتبط و 18 فایل داده آرشیو خوانده شدند. شاخه فعلی محصول نیز جداگانه بررسی شد. منابع پین‌شده قابل بازخوانی‌اند. هیچ راز/داده مشتری/داده خام بازار در این commit کپی نمی‌شود.

## ۱. خط مبنا و ماهیت هر مخزن
| مخزن | commit شاخه main | فایل | حکم |
|---|---|---:|---|
| مخزن هم‌خانواده خصوصی | retained in owner-only audit | 94 | مرجع مقایسه مالک؛ جزئیات خصوصی منتشر نمی‌شود |
| Investment_04 | 8efcc8b1e4bea49972242cf2cd83f330da77342d | 94 | همان خانواده محصول؛ گریز احراز هویت فعال؛ منبع الگو نه استقرار |
| Investment_02 | 948229b861d66ffb72055788899c37d217c46abe | 142 | مرجع محصول، main محافظت‌شده؛ نسخه جاری sandbox در 5f59b0e4b7c2581f9995431072e9e3c99b945994 پیش از ممیزی (155 فایل) |
| tsetmc_04 | 565f1fac4bb01e6b02bc8a7369de7931ee607577 | 75 | 60 مشخصات مهارت، بدون موتور عملیاتی |
| -tsetmc_05 | ae331a83b0d9d3c3eeea048e4d3f1045208bda97 | 129 | سرویس واقعی داده/آرشیو و شواهد اجرای داخلی قبلی؛ اتصال زنده تأیید نشده |
| FUNDBASE | 031ce9a2cc53c02b83e07fb193002b414c85a009 | 32 | محیط ثبت شواهد Phase00، نه پایگاه اطلاعات صندوق‌ها؛ Phase01 مسدود |

## ۲. مخزن هم‌خانواده / Investment_04: یک خانواده، نه دو محصول مستقل
از 94 فایل هر مخزن، 85 مسیر با hash یکسان، 8 مسیر با hash متفاوت (AuthContext, AuthGate, Topbar, access-policy, server-auth, next.config و دو favicon)، یک favicon جدید در dist و حذف bun.lock. مدل مالی، API و providerها مشترک‌اند. بنابراین آمار قابلیت‌ها دو بار شمرده نمی‌شود. stack: Next App Router/React/TypeScript/Firebase؛ package بدون test script، در tree آزمون خودکار اختصاصی و CI مشاهده نشد؛ build تازه در این ممیزی اجرا نشده.

| قابلیت موجود | شاهد سورس | بلوغ/خطر | تصمیم Investment_02 |
|---|---|---|---|
| مرور بازار، 13 نوع شاخص/دارایی | lib/assets.ts, lib/market-data.ts, components/DashboardClient.tsx | 5 جریان قیمت منتخب و بقیه demo؛ برخی شاخص‌های خودرو/ملک/صندوق نمایشی | نمایش جمع ساده و برچسب منبع؛ نه انتقال dashboard |
| نمودار و تحلیل | lib/indicators.ts, lib/technical-pro.ts, components/AssetChart.tsx | RSI/MACD/BB/MA/Stoch/ATR/OBV/ADX، الگوها و سطوح؛ محاسبه دارد اما validation مستقل و داده واقعی اثبات نشده | نمایش روند ساده؛ تکنیکال پیشرفته موکول |
| اتصال داده | lib/providers.ts, lib/cache.ts | 24ayar، Navasan/GitHub، CoinGecko، TSETMC؛ timeout و cache؛ بخش‌هایی زمان دریافت را به‌عنوان updatedAt می‌زنند | نامزد منبع، نه مجوز/اثبات استقلال؛ adapter فقط بعد از G04/G07 |
| پرتفوی واقعی/کاغذی، watchlist، ثبت خرید/فروش | app/api/portfolio/route.ts, lib/db.ts | حافظه process؛ fallback صفر/قیمت فرضی؛ ابهام جریان وجوه و بازده | UX ثبت سریع، snapshot و دفتر رویداد نسخه‌دار؛ محاسبات canonical فعلی |
| پرسشنامه ریسک | lib/risk-engine.ts | 10 سؤ‌ال 5 محورِ تحمل، ظرفیت، تجربه، دانش، رفتار / 4 پروفایل؛ scoring با کالیبراسیون اثبات‌نشده | حداکثر 3–5 سؤال ساده؛ توصیفی، بدون پیشنهاد دارایی |
| تحلیل بنیادی و غربالگر | lib/fundamental-data.ts, app/api/screener/route.ts | صورت مالی، قیمت، ارزش منصفانه، گزارش و نمادهای static؛ غربالگر اجرایی روی داده موجود | فیلتر عینی نوع/نقدشوندگی پس از داده معتبر؛ ارزش منصفانه و توصیه رد برای MVP |
| مدل‌های تخصیص و معامله | lib/quant-models.ts, app/api/models/* | ثابت‌های بازده/ریسک، مسیرهای pseudo-random، DEMO_BACKTEST / DEMO_SIGNALS؛ Markowitz/Monte Carlo واقعی اثبات نشده | عدم انتقال موتور یا ارقام؛ پژوهش جدا بعد از validation |
| هشدار قیمت/تکنیکال | app/api/alerts/route.ts | GET وضعیت را تغییر می‌دهد؛ فعال‌سازی صرف مقایسه سطح با نرخ حتی اگر demo/stale؛ کانال email/telegram انتخاب‌شدنی اما تحویل اثبات نشده، fundamental/portfolio اجرا نشده | عبور واقعی از آستانه، dedup/opt-in، outbox در آینده، جداسازی freshness |
| آموزش و paper trading | lib/career-engine.ts, app/api/career/* | امتیاز، Quest و درس، مجازی | راهنمای در محل به جای XP/بازی؛ paper trading موکول |
| UAM، دعوت، نقش، زمان مجاز، گزارش | lib/access-policy.ts, lib/access-service.ts, lib/server-auth.ts, firestore.rules | مقایسه خصوصی: verifyIdToken + RBAC، اما آزمون و isolation اثبات‌نشده؛ نگاشت UID عددی در حافظه؛ store مالی ناپایدار؛ وجود تنظیمات آزمایشی قدیمی نیازمند پاکسازی | الگوی وظایف و سیاست deny-by-default، UID پایدار، تست منفی، نه import مستقیم |
| تفاوت امنیتی Investment_04 | lib/access-policy.ts, lib/server-auth.ts, components/AuthGate.tsx و AuthContext.tsx | **بحرانی:** سیاست ورود در نسخه آزمایشی fail-closed نیست؛ تفکیک هویت و اعتبارسنجی سرور باید اصلاح شود. جزئیات در گزارش خصوصی مالک؛ شواهد exploit یا deployed state در دست نیست. | ممنوعیت استفاده کد/استقرار فعلی برای داده مشتری؛ اصلاح و تست جدا در مخزن مبدأ |

## ۳. tsetmc_04 — کتابخانه ضابطه طراحی
تمام 60 فایل SPECIFICATION هستند؛ عنوان‌ها از MASTER_CATALOG و قرارداد common output خوانده شدند. validator ساختار مخزن و workflow validation؛ بازاجرای validator روی 60 فایل پین‌شده در این ممیزی موفق بود (فقط ساختار/شناسه/وضعیت، نه صحت مدل مالی)؛ نه broker، تحلیل اجرایی، API زنده یا DB. 
- قابل تبدیل به ضوابط هسته (نه 60 قابلیت UI): 01–07, 11, 23–25, 33–35, 38–42, 44–47, 50–52, 56, 60: شناخت ابزار، منشأ/کیفیت، رویداد شرکتی، نقدشوندگی، عملکرد، هشدار، کنترل کیفیت، تقویم، حاکمیت و بازتولید.
- فقط به‌عنوان پژوهش یا توسعه آتی: 08–10,12–22,26–30,36–37,43,48–49,53–55,57–59: تکنیکال، بنیادی، احساسات، خبر، بک‌تست، شبیه‌سازی، ML/AI، مدل‌های کمی، گراف و twin. 36/37/55 رویه مهندسی‌اند، نه قابلیت مشتری. 
- 31–32: paper و سفارش خارج از MVP. 34 فقط اصل تطبیق/audit کاربرد دارد، نه تطبیق سفارش واقعی.
- data classes LIVE/HISTORICAL/SIMULATED/DEMO/ASSUMPTION و زمان رویداد/دریافت، source_id/raw_ref، schema version و عدم overwrite خام با قرارداد v1 فعلی سازگارند؛ **طرح موجود را جایگزین نمی‌کنند**.

## ۴. -tsetmc_05 — بهترین نامزد استفاده مجدد
### ۴.۱ سرویس و داده
market_data_service/src/api: client، TSETMC/TSE registry با 136 مسیر/19 خانواده و BrsApi با 16 دسته. scope شناسایی endpoint به معنی endpoint تأیید شده نیست. src/services: normalization، mapper، sync، tsetmc_sync، import_repository، collection، locking؛ SQLAlchemy/migrations تا 0003، PostgreSQL و SQLite مسیر محلی؛ FastAPI read API، CLI، scheduler، worker و job queue. 
- دریافت آرشیو/پاسخ و خطاها با منشأ؛ Decimal، عدم تبدیل صفر به null، رد حجم کسری؛ داده خام و normalized؛ جداسازی source؛ rate limit/backoff/circuit-breaker؛ صف دریافت قابل مکث؛ GET از DB، نه درخواست upstream. 
- نگاشت ساختاریافته price history/market watch/indices/client types/trades؛ سایر خانواده‌ها در archive/observations نه همگی canonical. قواعد نام نماد، ID ابزار و corporate action باید با invariantهای Investment_02 تطبیق پیدا کند؛ polling ساعت ثابتی دارد و تقویم رسمی چندبازاری را اثبات نمی‌کند.
- HTTP read token اختیاری و توکن ثابت مدیریت در تنظیمات، برای سرویس عمومی کافی نیست؛ مسیر API داخلی جدا و حفاظت network/auth، محدودیت دسترسی، retention، migration، backup و load لازم. هیچ credential مبدأ منتقل نمی‌شود.
- گزارش LIVE_VALIDATION_FA در 12 Nov: PostgreSQL 16.2 و HTTP، 199 تست و 10227 رکورد قبلاً گزارش شده‌اند؛ NATIVE_RUNTIME_VALIDATION 207 pass/1 skip (SQLite, Linux). اینها شواهد تاریخی source هستند، نه بازاجرای فعلی. 8 درخواست runner عمومی بدون داده؛ TSETMC 503/timeout و BrsApi 403 گذشته، اتصال/حقوق جاری باز. اجرای مستقیم Windows و Docker در آن گزارش‌ها کامل اثبات نشده‌اند.
- Engine A replay روزانه 8 صندوق در گزارش، نه اجرای واقعی؛ Engine B short horizon و C integration ناتمام. Tree عمدتاً اسناد تحقیق، داده، market_data_service دارد؛ مسیرهای ریشه src/data/processed/reports/artifacts ادعایی README مشاهده نشدند. بازده گذشته، سفارش، صف، تضمین نقدشوندگی یا signal منتقل نمی‌شود.

### ۴.۲ یافته تازه از تحقیق آرشیو (بازاجرای واقعی)
18 فایل Data با Git blob SHA و اندازه مطابق commit پین‌شده، هشت تاریخچه و ده snapshot. ابزار جدید `task03/acceptance/repository_fund_audit.py` مستقل از runtime، روی هر 18 فایل اجرا شد و JSON فقط metadata/stats تولید کرد.
- 10,227 رکورد روزانه، بدون تاریخ تکراری داخلی، 8 صندوق از 2015/03/15 (قدیمی‌ترین) تا 2026/11/11؛ 10,216 از 10,219 جفت روز مشاهده‌شده، OPEN=close قبلی (99.97%)؛ OPEN را قیمت اجرای واقعی یا قیمت اولین معامله نگیرید. FIRST صرفاً مقدار ثبت‌شده است.
- سه رکورد OHLC پرچم‌گذاری شد (Alton/Ayar/Kahroba، 2025/12/10)؛ رابطه first/close با high/low نیازمند بررسی از منبع؛ هیچ اصلاح یا حذف خاموش. 
- 10 فایل دیده‌بان، جمع 22,869 ردیف (symbol-day observation، نه تعداد نماد یکتا کل)، بدون تکرار نماد درون فایل؛ 197 اولین قیمت صفر؛ 7,093 مقدار ارزش معاملات در scientific notation (تقریب نمایش Excel، نه turnover دقیق). فایل‌ها تاریخ روز را دارند نه زمان ثبت دقیق؛ snapshot تاریخچه دفتر سفارش نیست.
- دادهٔ آرشیو دارای نام نماد، OHLC/value/volume/count است ولی واحد قطعی، ISIN/ins_code، adjustment method، زمان واقعی انتشار، NAV، تقسیم سود/افزایش سرمایه، مجوز استفاده تجاری و استقلال منبع تثبیت نشده‌اند. هیچ canonical observation یا نرخ مصرف مشتری تولید نشده. نبود این موارد per G04/G05/G07 نیاز به تکمیل دارد.
- مبدأ raw به repo جدید کپی نشده؛ بازاجرا از فایل‌های همان commit با دستور زیر. هر اختلاف hash/size/schema به خطا می‌انجامد. شواهد و manifest قابل ممیزی‌اند.

```sh
cd task03
python acceptance/repository_fund_audit.py /path/to/pinned-tsetmc05-checkout acceptance/new-audit.json
python -m unittest test_repository_fund_audit -v
```

## ۵. FUNDBASE — روش اخذ شواهد، نه موتور صندوق
- server.ts: Express/Vite، health، workspace summary/docs/specs، probe و evidence ingest با بررسی فیلدهای redaction؛ نوشتن evidence/index.json. UI شامل Overview/Docs/Specs/Evidence. این کنترل regex معادل بررسی امنیت کامل نیست؛ عدم دسترسی عمومی و sanitization واقعی لازم است.
- docs/STATE, FINAL_AUDIT, BLOCKERS, SOURCE_MATRIX و ACCEPTANCE: Phase00 گزارش PASS build/lint/dev؛ Phase01 blocked (تنها shell HTML target ثبت شده)، 0 route/0 feature/0 field/0 formula؛ هر 6 فایل specs خالی/blocked. FIPIRAN/CODAL/TSETMC candidate نه upstream تأییدشده.
- انتقال: الگوی evidence registry، منشأ، redaction، تفاوت observed/assumption و reconstruct صرفاً رفتارهای مجاز. هیچ UI، محتوا، فرمول proprietary یا database محصول هدف بازتولید نمی‌شود. شناسنامه صندوق آینده مستقل، مبتنی بر داده دارای حقوق و توضیح ساده.

## ۶. مرجع فعلی Investment_02 و مسیر ترکیب (بدون تغییر هویت)
اصل: چهار سؤال مشتری، 7 M، سه ستون گاوصندوق/داده/تصویر روشن؛ 33 قابلیت disposition ثابت. main freeze و sandbox conditional پابرجاست. این ممیزی به main merge نمی‌شود؛ فقط audit پژوهشی کنار acceptance اضافه شده. 
| M | ارتقا از مخزن دیگر | تناسب مشتری | معیار پذیرش آینده |
|---|---|---|---|
| M01 ارزش دارایی | ثبت سریع، جست‌وجوی ابزار name+ID، سازگاری قیمت TSETMC، unit و coverage | اول فقط نام و مبلغ/تعداد | همه asset identity/IRR/toman، null نه صفر، snapshot دقیق |
| M02 عملکرد | دفتر رویداد، اصلاح corporate action، مقایسه بستن هم‌زمان بازار | پول من نسبت به گذشته/دلار/طلا چه تغییری کرد؟ | cash flow/dividend/units adjusted، no look-ahead، داده ناقص منع انتشار |
| M03 تصویر بازار | registry/provider receipt، snapshot و آرشیو 8 صندوق | بازار و وضعیت نرخ، نه سیگنال | G04 2 منبع مستقل، 7 روز ≥95% معتبر؛ تفکیک calendar/age, no demo-as-live |
| M04 دماسنج توصیفی | جست‌وجوی صندوق، price basis, audit evidence FUNDBASE | جایگاه تاریخی؛ نوع صندوق، نرخ معتبر، زمان و توضیح کوتاه | ISIN/ins_code، NAV ابطال/صدور/بازار جدا، حقوق و provenance، G05/G08؛ NAV نمایش داده نشود تا پذیرش |
| M05 ریسک | ظرفیت/تحمل/نقدشوندگی توصیفی و تاریخچه، عدم استفاده از turnover تقریبی برای توان خروج | تمرکز و امکان تبدیل و افت ارزش | محاسبات منطبق، شرایط تسویه واقعی، بدون برچسب توصیه |
| M06 پرونده | الگوی RBAC هم‌خانواده + append-only events + profile history فعلی | مالکیت شخص، پشتیبان امن | UID پایدار، consent، restore، cross-user negative، G09، عدم guest bypass |
| M07 هشدار | شکل API alerts و پایش worker، اما rule engine فعلی مرجع | یادآور با انتخاب خود کاربر | آزمون crossing/cooldown/quality، durable outbox، عدم alert روی demo/stale |

## ۷. بسته‌های عملیاتی پس از ممیزی (ترتیب وابستگی، بدون زمان‌بندی)
| Task | مالک نقش | ورودی -> خروجی | شرط پذیرش |
|---|---|---|---|
| R01 (انجام داخلی) | Data+QA | commit/18 files -> audit manifest/report/test | hash match، 8+10، حفظ ناهنجاری، no live، regression |
| R02 | Data | R01 + rights + permitted network + TSETMC service interface -> isolated ingestion adapter | normalization canonical، نرخ/هویت/وقت مستقل، source rights، G04؛ no bulk import |
| R03 | Financial Domain | R02 + NAV + corporate actions + settlement rules -> portfolio valuation & return | vectors 21 types×6 states، not unknown to zero، price/NAV separated، partial value |
| R04 | Security/Data Identity | Total UAM concepts + dossier -> authenticated persistent personal journal | separate UID, invite/consent, no guest, cross-user tests, restore/retention, G09 |
| R05 | Domain/UX | R03/R04 → descriptive fund details/filters/alerts and simplified four questions | G06 with 10 actual target persons; 8/10 under 2 min, no implied signal; G08 |
| R06 | QA/Platform | R02–05 -> pilot and commercial gates | real browser all, 50/100 concurrent mixed workload; 1000 later, fee-only payment with authorized PSP, not custody |

No new architecture monolith/microservice switch or vendor commitment; reuse market-data service as out-of-process candidate only when evidence warrants it. Do not deploy Investment_04 auth-bypass; do not copy quant models. 33 disposition crosswalk: `docs/sibling-reuse-traceability.json`.  No user data, regulated advice, commercial/public launch or data licensing implied by research.
