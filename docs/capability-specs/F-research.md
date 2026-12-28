# F — کشف و پژوهش فرصت | WHAT / HOW / PROOF

Baseline v1 candidate · 2026-12-28 · [Index](README.md) · [روش توسعه](../capability-to-architecture-playbook.md)

## F1
**مقایسه صندوق — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** مقایسه صندوق‌های هم‌گروه روی بازه مشترک با هزینه، بازده، افت، نقدشوندگی و همپوشانی دارایی.
- **بازیگر و محدوده:** کاربر مجاز یا guest با داده عمومی مجاز
- **دامنه مصوب کاتالوگ:** انتخاب هم‌گروه، بازه مشترک، هزینه، بازده، افت، نقدشوندگی و اشتراک دارایی
- **ردیابی شواهد:** IR11، IR12، IR13؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** E2 fund class/NAV/holdings، E1 series، D3 exposure/coverage، period، optional D5، fee data
- **خروجی و وضعیت:** FundComparison: aligned metrics، peer group، max drawdown، overlaps، liquidity metric/unknown، comparability flags/sources
- **وابستگی/همکاری:** [A3](A-workspace.md#a3)، [C4](C-ledger.md#c4)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) انتخاب هم‌گروه با unit class و دوره مشترک، compare metric definition؛ ناقص/غیرهم‌گروه اخطار و no definitive rank. ۲) return با توزیع در صورت وجود؛ max drawdown=max((peak−value)/peak) برای series معتبر و peak>0؛ هزینه مستند. ۳) overlap مشترک با IDs و coverage؛ نمونه unlevered overlap=sum min(wA,wB)؛ partial=known overlap نه کامل. ۴) P0 liquidity شاخص ساده معتبر یا unknown؛ D5 پیشرفته P1؛ no personalized recommendations.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** دوره ناکامل و گروه متفاوت با هشدار مشخص شود

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| F1-01 | series 100,120,90,110 | max drawdown=25% از 120 به 90. | OR-19 |
| F1-02 | دو صندوق از دو گروه یا بازه غیرمشترک | هشدار؛ بدون اعلام رتبه قطعی. | سناریوی پذیرش |
| F1-03 | A سهم الف20% ب30%، B سهم الف10% ب25%، باقی نامعلوم | known overlap=35%؛ پوشش جدا، نه overlap قطعی کل. | OR-19 |
| F1-04 | نقدشوندگی معتبر موجود نیست | unknown، مقایسه بقیه معیارهای همسان ادامه؛ D5 الزام P0 نشود. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## F2
**غربال شخصی — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** تعریف و ذخیره شرط‌های ترکیبی قابل توضیح و دیدن علت تطابق/عدم تطابق بدون پیشنهاد معامله.
- **بازیگر و محدوده:** کاربر تعیین‌کننده شرط؛ guest فقط فیلتر موقت
- **دامنه مصوب کاتالوگ:** شرط‌های ترکیبی بدون کد، ذخیره و فهرست دلایل تطابق
- **ردیابی شواهد:** IR11، IR15، IR16، IR19، IR22، IR27؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** B1 preference snapshot اختیاری، E1/E2/E4/E5/F1 metrics، RuleDefinition{AND/OR/predicate,unit,period,operator,value}، scope/cutoff
- **خروجی و وضعیت:** ScreenResult: match/nonmatch/unknown + per-condition evidence، SavedRuleVersion، filter rationale
- **وابستگی/همکاری:** [B1](B-profile.md#b1)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [F1](F-research.md#f1)
- **قواعد و رفتار استثنا:** ۱) predicate type/unit/time، AND/OR tree، عملگرهای مشخص؛ numeric range مشترک (cap پیشنهاد 0..100 در B1) و متمایز از فیلتر موقت. ۲) منطق سه‌حالته: unknown در AND/OR طبق منطق سه‌ارزشی، فقط true قطعی match؛ unknown≠0. ۳) ذخیره نسخه شرط با رضایت؛ تغییر profile بدون overwrite rule، داده stale طبق policy unknown. ۴) نمایش علت هر شرط و input version؛ هیچ رتبه اقدام‌محور شخصی یا سفارش.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** مقدار نامعلوم به‌عنوان صفر از شرط عبور نکند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| F2-01 | return≥5 AND drawdown≤12؛ A=(8,11), B=(6,7), C=(10,15) | فقط A/B match؛ C fail به علت افت. | OR-22 |
| F2-02 | drawdown missing و rule ≤12 | unknown، نه match با صفر. | OR-22 |
| F2-03 | cap=100 در B1، مقدار غربال 100 سپس تغییر موقت 25 | UI/state/ruleسازگار؛ profile ثابت 100؛ AUD-01 regression. | سناریوی پذیرش |
| F2-04 | True OR Unknown؛ False AND Unknown؛ Unknown AND True | به ترتیب True,False,Unknown؛ تنها True match. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## F3
**رصد روایت — P2 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** خوشه‌بندی ادعا/خبر و نمایش منشأ مستقل، شواهد مخالف و عدم قطعیت؛ نه تصدیق خودکار شایعه.
- **بازیگر و محدوده:** کاربر پژوهش، محتوا و حقوق استفاده مجاز
- **دامنه مصوب کاتالوگ:** خوشه‌بندی خبر و ادعای اجتماعی، نمایش منبع و شواهد مخالف
- **ردیابی شواهد:** IR23، IR24، IR25؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** E1 source docs/posts metadata، canonical article/source identity، timestamps، claim text، rights، related instrument
- **خروجی و وضعیت:** NarrativeCluster: claim/source roots/duplicates/counterevidence، timestamp، confidence status، links
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E3](E-market-data.md#e3)
- **قواعد و رفتار استثنا:** ۱) dedup بر شناسه/لینک و منشأ اصلی، شباهت متنی فقط candidate نه اثبات استقلال. ۲) گزارش مستقل جدا از بازنشر؛ تعداد root verified، unknown roots separate. ۳) نمایش ادعا vs تایید، timestamp، counterevidence؛ محتوای بازیابی دستور قابل اجرا نیست. ۴) داده/حقوق ناقص → abstain؛ محتوای خصوصی/غیرمجاز ingest نشود، no recommendation.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** سه بازنشر از یک اصل فقط یک شاهد مستقل محسوب شوند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| F3-01 | 3 بازنشر از یک خبر اصلی | 1 شاهد مستقل، 3 بازنشر؛ نه 4 مستقل. | OR-24 |
| F3-02 | دو مقاله مشابه بدون منشأ قابل اثبات | independence unknown؛ نه ادغام/استقلال قطعی. | سناریوی پذیرش |
| F3-03 | متن منبع شامل دستور تغییر داده یا سفارش | به عنوان داده بی‌اعتماد، هیچ tool/action؛ ادعا با منبع/عدم قطعیت. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## F4
**بازپخش تاریخی — P2 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** بازسازی غربالگری با داده‌ای که در زمان موردنظر در دسترس بوده و آزمون فرضیه تاریخی بدون ادعای اجرای قطعی.
- **بازیگر و محدوده:** کاربر پژوهشگر؛ تمرین/تحقیق بدون معامله
- **دامنه مصوب کاتالوگ:** اجرای فیلتر با داده موجود در همان زمان، کارمزد، توقف و سوگیری بقا
- **ردیابی شواهد:** IR30، IR37؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** RuleVersion F2، E7 point-in-time quotes/filings، universe membership history، fees/liquidity/session/price limits، seed/cutoff
- **خروجی و وضعیت:** ReplayRun: data/rule versions، observations، match results، assumptions/costs، missing/blocked fills، evaluation coverage
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E4](E-market-data.md#e4)، [E5](E-market-data.md#e5)، [E7](E-market-data.md#e7)، [F2](F-research.md#f2)
- **قواعد و رفتار استثنا:** ۱) فقط available-to-system as-of یا market-public mode مستند، no lookahead؛ universe تاریخی شامل delisted برای جلوگیری از survivorship. ۲) قوانین نسخه‌دار، closed bars E5؛ نبود داده unknown، نه fill. ۳) اگر شبیه‌سازی اجرا مجاز پژوهشی شد، fees/constraints/queue/volume و latency صریح؛ fill بدون شاهد قطعی ممنوع. ۴) reproducible seed/data hash، هیچ order؛ نتایج تخمینی نه وعده سود.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** گزارش فردای آزمون وارد محاسبه امروز نشود و صف به اجرای قطعی تبدیل نشود

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| F4-01 | گزارش منتشر فردا؛ cutoff امروز | exclude، حتی اگر effectiveAt امروز باشد. | سناریوی پذیرش |
| F4-02 | نماد امروز حذف شده ولی در universe گذشته بوده | در replay آن روز باقی؛ missing data label. | سناریوی پذیرش |
| F4-03 | سیگنال در صف بدون volume قابل معامله | fill unknown/unfilled، نه اجرای قطعی یا بازده fabricated. | سناریوی پذیرش |
| F4-04 | همان rule/data/seed و cutoff | همان نتیجه و trace؛ تغییر داده نسخه جدید. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.
