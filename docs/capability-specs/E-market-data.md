# E — داده و هوشمندی بازار | WHAT / HOW / PROOF

Baseline v1 candidate · 2026-12-28 · [Index](README.md) · [روش توسعه](../capability-to-architecture-playbook.md)

## E1
**کیفیت داده — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** ثبت منشأ، زمان، کیفیت، واحد و حق استفاده؛ تمایز داده واقعی، نمونه، برآورد و دستی.
- **بازیگر و محدوده:** data steward و سرویس مجاز؛ مصرف‌کنندگان دیگر read-only
- **دامنه مصوب کاتالوگ:** منبع، مشاهده، انتشار، دریافت، واحد، نسخه، تأخیر و وضعیت واقعی یا دمو برای هر ورودی
- **ردیابی شواهد:** IR10؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** ProviderObservation، sourceId/license metadata، effectiveAt/publishedAt/retrievedAt، instrumentId، unit/value، quality flags، sourceVersion
- **خروجی و وضعیت:** ObservationVersion، availability/quality/coverage state، freshness reason، source evidence
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)
- **قواعد و رفتار استثنا:** ۱) append immutable record، payload hash/source ref/time/unit/license flag. زمان canonical با TZ صریح، نمایش تهران/شمسی؛ publish و retrieval جدا. ۲) تازگی بر اساس SLA نوع داده/جلسه نه عدد دلخواه؛ policy TBD؛ missing/stale/invalid/conflict/demo labels و reason. ۳) source outage → last-known با timestamp و stale، یا unavailable؛ never silent synthetic fallback. ۴) حق استفاده قبل ingestion/redistribution؛ داده نمونه جدا؛ consumer abstains if required freshness absent.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** قطع منبع، برچسب کهنگی بدهد و با داده ساختگی جایگزین نشود

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| E1-01 | quote 100 time T، provider قطع و policy stale | last known 100 با stale و T، نه نرخ ساختگی جدید. | سناریوی پذیرش |
| E1-02 | unit یا source timestamp ناقص، source rights نامعلوم | quarantine/unavailable؛ عدم انتشار factual. | سناریوی پذیرش |
| E1-03 | effective=t0,published=t1,retrieved=t2، cutoff=t0 | در replay دانسته‌شده در آن زمان ناموجود؛ سه زمان حفظ. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## E2
**شناسنامه صندوق — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** نمایش نوع واحد، NAV، قیمت، AUM، ترکیب و تاریخ افشا با مقایسه قابل اتکا.
- **بازیگر و محدوده:** کاربر/guest، sources مجاز fund metadata
- **دامنه مصوب کاتالوگ:** مقایسه قیمت و NAV هم‌زمان، نوع واحد، AUM و تاریخ افشای ترکیب
- **ردیابی شواهد:** IR12، IR16؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** C4 fund/shareClassId، E1 quote/NAV/AUM/holdings source records، E7 revisions، policy time alignment
- **خروجی و وضعیت:** FundSnapshot: price/NAV/premium، unit type، AUM/holding dates/coverage، quality and reasons
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) NAV و قیمت هم نوع واحد، واحد پول و as-of سازگار؛ premium=price/NAV−1 اگر NAV>0. ۲) اختلاف زمان با policy مصوب/صریح؛ تا تعریف و تحقق policy، مقایسه ناهم‌زمان invalid. ۳) تاریخ ترکیب افشا جدا از NAV/price؛ holdings coverage/unknown برای D3. ۴) AUM/نوع واحد نامعلوم label؛ correction از E7 نه overwritten.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** قیمت ۱۰۵ و NAV برابر ۱۰۰ حباب ۵٪ بدهد. NAV صفر یا ناهمزمان نتیجه معتبر نسازد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| E2-01 | price105 NAV100 هم‌زمان و هم‌نوع | premium=5%. | OR-16 |
| E2-02 | NAV صفر/منفی یا زمان/نوع واحد ناسازگار | no valid premium، reason. | OR-16 |
| E2-03 | ترکیب 1 ماه قدیمی و NAV امروز | هر timestamp جدا؛ D3 quality/coverage مطابق ترکیب نه NAV. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## E3
**کدال — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** اتصال هر عدد مالی به گزارش/ردیف، دوره، مقیاس، حسابرسی و نسخه اصلاحی.
- **بازیگر و محدوده:** data steward مجاز و کاربر پژوهش
- **دامنه مصوب کاتالوگ:** اتصال شاخص به سطر صورت مالی، دوره، مقیاس، وضعیت حسابرسی و اصلاحیه
- **ردیابی شواهد:** IR08، IR14، IR18، IR20، IR21؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** E1 filing observations/source document metadata/license، C4 issuer/instrumentId، E7 revision، row key/period/consolidated flag/scale
- **خروجی و وضعیت:** FilingFacts with original and normalized units، reportId/version/rowId، diff and sourceRefs
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) گزارش را با شناسه پایدار، دوره، نوع صورت و تلفیقی/غیرتلفیقی، scale و status حسابرسی نگه دارد. ۲) ردیف قابل ردیابی و normalization با C4؛ unknown/negative≠zero. ۳) اصلاحیه append با diff هم‌ردیف/هم‌دوره، عدم همسانی label، original retrievable. ۴) عدم parse معتبر/rights=quarantine، تحلیل K1 ممنوع بدون شاهد.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** نسخه جدید با تفاوت مقادیر مشخص شود و نسخه قبلی قابل بازیابی بماند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| E3-01 | سود خالص 40 میلیارد اولیه، اصلاح 35 میلیارد هم‌دوره | diff −5 میلیارد؛ v1 و v2 و row IDs قابل بازیابی. | سناریوی پذیرش |
| E3-02 | صورت تلفیقی vs مستقل یا scale مبهم | عدم مقایسه قطعی، reason. | سناریوی پذیرش |
| E3-03 | cutoff پیش از انتشار اصلاحیه | فقط اولیه؛ G2 پس از نسخه واجد شرایط. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## E4
**تابلوی بازار — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** عرض بازار، صف‌ها، سرانه، خالص جریان حقیقی/حقوقی و تغییر سهامدار عمده با فرمول و پوشش.
- **بازیگر و محدوده:** کاربر بازار و داده مجاز exchange observations
- **دامنه مصوب کاتالوگ:** عرض بازار، صف، سرانه، جریان حقیقی و حقوقی و تغییر سهامدار عمده
- **ردیابی شواهد:** IR14، IR15، IR26، IR27، IR28، IR29؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** C4 instruments/universe، E1 quotes/trades/orderbook/participants/shareholder snapshots، session/time، market state
- **خروجی و وضعیت:** MarketMetrics: universe/filter، up/down/unchanged/unknown، queues، per-capita/money flow، ownership changes، formula/source refs
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)
- **قواعد و رفتار استثنا:** ۱) universe/session & quote type مشخص؛ breadth up/down نسبت به قیمت مرجع هم‌نوع، missing جدا. ۲) جریان خالص حقیقی=ارزش خرید−فروش حقیقی؛ سرانه=ارزش/تعداد خریدار یا فروشنده همان cohort اگر denominator>0؛ participant definition/coverage صریح. ۳) صف خرید/فروش فقط داده معتبر محدودیت و دفتر؛ توقف جدا؛ تغییر سهامدار فقط گزارش/مقایسه snapshot نه اثبات معامله. ۴) آخرین معامله≠پایانی؛ missing/zero denom نامعلوم.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** فرمول، پوشش نماد، مخرج صفر و تفکیک پایانی و آخرین معامله روشن باشد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| E4-01 | universe 5: up=2 down=1 unchanged=1 missing=1 | عرض بازار 2/1/1، coverage 4/5، missing 1. | سناریوی پذیرش |
| E4-02 | خرید حقیقی 100 فروش70؛ خریدار10، فروشنده0 | net=30؛ سرانه خرید10؛ فروش unavailable. | OR-17 |
| E4-03 | فقط آخرین معامله 110، پایانی100 | دو نوع قیمت جدا؛ نمودار/فیلتر label دقیق. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## E5
**نمودار — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** نمودار هم‌مقیاس، تعدیل معتبر، رخداد و کندل بسته برای تحلیل و مقایسه.
- **بازیگر و محدوده:** کاربر دارای access to price series، guest در داده عمومی
- **دامنه مصوب کاتالوگ:** مقایسه نرمال‌شده، تعدیل، نمایش رخداد و کندل بسته
- **ردیابی شواهد:** IR22، IR31، IR32؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** E1 versioned OHLC/price/corporate actions، C4، period/session/cutoff، adjustment method، normalization base
- **خروجی و وضعیت:** ChartSeries raw/adjusted، base=100 index، event markers، closed/open flags، coverage/gaps
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) زمان session و cutoff، OHLC سازگار؛ کندل ناتمام جدا و نه سیگنال historical closed. ۲) تعدیل فقط عوامل مستند با methodVersion، raw حفظ؛ خط عدم انتشار داده خالی، interpolation بدون label ممنوع. ۳) normalized index=price/base×100 در base مثبت و series هم‌نوع؛ comparison common period/FX policy. ۴) تغییر raw/adjusted هم data و legend/method را عوض کند؛ events source-linked.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** تغییر تعدیل روی عنوان و داده اثر یکسان بگذارد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| E5-01 | series 100,110 common base100 | index100,110؛ رشد10%. | OR-18 |
| E5-02 | raw100→50 پس از split 2:1، adjustment fixture | سری تعدیل‌شده 50→50، رشد صفر؛ raw حفظ و رخداد نشان داده شود. | OR-18 |
| E5-03 | آخرین کندل هنوز open، یا base=0/missing | open مشخص؛ not included in closed replay، index unavailable. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## E6
**ژورنال صندوق اهرمی — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** تغییر وزن و数量 ترکیب صندوق اهرمی را از تغییر قیمت/تعداد واحد جدا و بدون نسبت دادن بی‌دلیل معامله تحلیل کند.
- **بازیگر و محدوده:** کاربر پژوهشگر؛ فرضیه مالک، منابع افشا مجاز
- **دامنه مصوب کاتالوگ:** مقایسه تعداد، وزن، تغییر قیمت و واحدهای منتشرشده بین دو افشا
- **ردیابی شواهد:** فرضیه مالک؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** E2 fund snapshots و E7 versions، C4 instrumentIds، E1 price/qty/holding weight/units outstanding/disclosure dates
- **خروجی و وضعیت:** LeveragedFundJournal: delta quantity/weight/units/price، intervals، evidence، unknown/confidence
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) دو افشای هم‌نوع و تاریخ واقعی، match stable instrumentId. ۲) Δqty، Δweight و Δprice جدا؛ تغییر واحدهای صندوق و corporate action در تفسیر لحاظ شود؛ قیمت/تعداد ثابت مجهول تفکیک impossible. ۳) وزن با تعداد ثابت، معامله قطعی نیست؛ حتی delta qty ممکن است رخداد غیرمعاملاتی. ۴) فقدان افشای روزانه، فاصله واقعی و unknown؛ no invented transaction/automated copy.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** تغییر وزن با تعداد ثابت معامله تلقی نشود. در نبود افشای روزانه فاصله واقعی نشان داده شود

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| E6-01 | qty 10000 در هر دو افشا، وزن 8→10% | Δqty=0، +2 pp؛ معامله اثبات نشده. | سناریوی پذیرش |
| E6-02 | افشا 30 روز فاصله و قیمت مفقود | interval=30 روز؛ تفکیک price effect unavailable، no daily journal fabrication. | سناریوی پذیرش |
| E6-03 | split 2:1 موجب qty دو برابر | corporate action flag؛ نه خرید قطعی. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## E7
**ردیابی بازنگری — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** نگهداری زنجیره نسخه‌های گزارش/قیمت، بازپخش واقعی as-of و ارتباط اصلاحیه با تغییر تحلیل.
- **بازیگر و محدوده:** data steward و مصرف‌کننده read-only
- **دامنه مصوب کاتالوگ:** تفکیک زمان مؤثر و انتشار، نگهداری نسخه گزارش اولیه و اصلاحی و اختلاف اثر روی سبد
- **ردیابی شواهد:** IR01 IR02 IR11؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** E1 ObservationVersion، natural key، source version/revision hash، effective/published/retrieved، correctionOf
- **خروجی و وضعیت:** VersionChain، asOf query results (published AND received cutoff برای replay داخلی)، correction diff event/idempotency
- **وابستگی/همکاری:** [E1](E-market-data.md#e1)
- **قواعد و رفتار استثنا:** ۱) immutable append linked to previous version، same hash/source version dedup. ۲) تعریف cutoff modes: available-to-system requires publishedAt≤t AND retrievedAt≤t؛ market-public only اگر publication معتبر و روش دسترسی جدا، never use future info. ۳) نسخه معتبر آخر در cutoff؛ تعارض ترتیب/زمان با status quarantine. ۴) رخداد diff id و affected scope؛ D3/G2/H1 original preserved.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** بازپخش قبل از اصلاحیه فقط مقدار قبلی را نشان دهد و گزارش اصلاحی به هر دو نسخه پیوند دهد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| E7-01 | v1 published T1 retrieved T2؛ v2 correction published T3 retrieved T4؛ cutoff بین T2/T3 | فقط v1، v2 ناموجود. | OR-21 |
| E7-02 | cutoff بین T3/T4 در available-to-system | v1 تا دریافت T4؛ market-public mode جدا با label. | OR-21 |
| E7-03 | v2 دوبار دریافت با hash یکسان | یک version/event؛ H1 snapshot قبلی تغییر نکند. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.
