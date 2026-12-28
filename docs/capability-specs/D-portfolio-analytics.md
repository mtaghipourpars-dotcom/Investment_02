# D — تحلیل و ریسک پرتفوی | WHAT / HOW / PROOF

Baseline v1 candidate · 2026-12-28 · [Index](README.md) · [روش توسعه](../capability-to-architecture-playbook.md)

## D1
**سلامت سبد — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** نمای ارزش و وزن‌ها، تمرکز، سهم فاقد قیمت و سهم قابل انتساب تغییر.
- **بازیگر و محدوده:** کاربر مجاز A1، یا مهمان فقط داده فرضی A3
- **دامنه مصوب کاتالوگ:** وزن، تمرکز، سهم فاقد قیمت و سهم هر دارایی از تغییر روزانه
- **ردیابی شواهد:** IR01، IR03، IR05؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** ScopeSnapshot، quantities/cash C3، canonical Instrument/units C4، as-of quote/manual E1، class/sector
- **خروجی و وضعیت:** ValuationSnapshot (knownValue، unknownPositions، weightDenominator، coverageMethod، concentration، contribution، sourceRefs)
- **وابستگی/همکاری:** [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [C3](C-ledger.md#c3)، [C4](C-ledger.md#c4)، [E1](E-market-data.md#e1)
- **قواعد و رفتار استثنا:** ۱) q×price با واحد و زمان همخوان، FX معتبر در صورت نیاز؛ قیمت ناموجود صفر نیست؛ وزن فقط روی مخرج معلوم با برچسب. ۲) اگر کل ارزش معلوم نیست، پوشش ارزش کل را نامعلوم اعلام؛ تعداد/ارزش آخرین قیمت را شاخص جدا و stale نمایش دهد. ۳) تجمع روی instrumentId یکتا و طبقه؛ مجموع وزن معلوم 100% گردکردن نمایش. ۴) تغییر روزانه از موقعیت و قیمت قابل مقایسه، residual/unknown، بدهی/ارزش صفر با روش مصوب یا عدم محاسبه.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** قیمت مفقود صفر نشود و مخرج وزن‌ها مشخص باشد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| D1-01 | ارزش دو دارایی 60،40 و cash 0 | کل 100؛ وزن 60/40؛ تمرکز بزرگ‌ترین 60%. | سناریوی پذیرش |
| D1-02 | دارایی دوم بدون قیمت | knownValue=60؛ کل/وزن کل نامعلوم؛ نه ارزش کل 60 قطعی. | سناریوی پذیرش |
| D1-03 | A1 دو scope متفاوت | ارزش و وزن از scopeId خود؛ هیچ تسهیم نادرست. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## D2
**عملکرد — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** محاسبه سود محقق/باز، درآمد، هزینه، بهای تمام‌شده، TWR/MWR با تفکیک واریز/برداشت.
- **بازیگر و محدوده:** کاربر scope مجاز؛ محاسبه قطعی توسط موتور مالی
- **دامنه مصوب کاتالوگ:** نمایش بهای تمام‌شده، سود محقق و باز، درآمد و هزینه مجزا، بازده زمان‌وزن و پول‌وزن
- **ردیابی شواهد:** IR02، IR04؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** C3 chronological ledger، C4 precision/currency، D1 valuations قبل/بعد flows، E1 price/time، methodVersion و lot policy
- **خروجی و وضعیت:** PerformanceSnapshot: gain، realized/unrealized، income/fee، return metrics/coverage، status/reason، evidence
- **وابستگی/همکاری:** [C3](C-ledger.md#c3)، [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1)
- **قواعد و رفتار استثنا:** ۱) P&L کل=V_end−V_start−net external flow، ارزش‌های هم‌واحد و scope ثابت؛ انتقال داخل scope صفر؛ سود و کارمزد اگر در cash مانده‌اند دوباره اضافه/کسر نشوند. ۲) lot basis با روش مصوب (پیشنهاد FIFO برای مثال آزمون، نه سیاست قطعی)؛ realized=net sale proceeds−allocated basis؛ unrealized=market−remaining basis. ۳) TWR ضرب (1+r_i)−1 با ارزش‌گذاری پیش/پس جریان؛ MWR/XIRR حل NPV=0 با تاریخ و cashflow از دید سرمایه‌گذار و ending value، ریشه نامعتبر/چندگانه یا ارزش نامعلوم=unavailable. ۴) دوره/واحد/مخرج و methodVersion صریح؛ no silent fallback.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** واریز بدون رشد قیمت سود نسازد و بازده غیرقابل محاسبه علت داشته باشد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| D2-01 | شروع100، واریز20، پایان120 | P&L=0؛ واریز سود نیست. | OR-07 |
| D2-02 | خرید10×10، خرید10×20، فروش12×25 بدون هزینه، روش نمونه FIFO | basis sold=140، proceeds=300، realized=160، remaining basis=160. | OR-08 |
| D2-03 | شروع100، قبل واریز110، بعد واریز 130، پایان143 | TWR=(110/100)×(143/130)−1=21%؛ P&L=23. | OR-09 |
| D2-04 | شروع100، یک سال بعد پایان110، بدون جریان دیگر | MWR=10%؛ قیمت پایان نامعلوم یا ریشه نامعتبر -> unavailable. | OR-10 |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## D3
**مالکیت غیرمستقیم — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** تجمیع سهام مستقیم و غیرمستقیم در صندوق‌ها و نشان دادن تمرکز پنهان بدون دوباره‌شماری سرمایه.
- **بازیگر و محدوده:** کاربر مجاز/مهمان با scope موقت
- **دامنه مصوب کاتالوگ:** تجمیع سهم مستقیم و سهم درون صندوق با تاریخ افشا، پوشش و مسیر محاسبه
- **ردیابی شواهد:** IR11، IR16؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** D1 whole scope یا A3 guest weights، E2 holdings با effective/published/retrieved/version، C4 IDs، E7 corrections
- **خروجی و وضعیت:** ExposureSnapshot: targetId، direct، indirect path، known contribution، unknown coverage، method/asOf، reconcilable weights
- **وابستگی/همکاری:** [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1)، [E2](E-market-data.md#e2)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) exposure path=portfolioWeight×holdingWeight (ضرب مسیرهای مجاز چندلایه)؛ جمع مستقیم و مسیرها؛ وزن پرتفو دوباره شمرده نشود. ۲) holdings با پوشش/نوع واحد/تاریخ صریح؛ تفکیک signed/leveraged داده، روش پیشرفته مشروط؛ چرخه recursion بدون تایید stop و unknown. ۳) گزارش ناقص: مقدار قابل انتساب حد قطعی کل نیست، دارایی نامعلوم≠cash. ۴) as-of E7، اصلاحیه محاسبه جدید با link قبلی؛ scope ثابت.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** ۱۰٪ مستقیم و ۳۰٪ صندوق با ۲۰٪ همان سهم، ۱۶٪ مواجهه می‌دهد. بخش نامعلوم جداست

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| D3-01 | 10% مستقیم+30% صندوق×20% سهم الف | 16% مواجهه قابل انتساب. | OR-11 |
| D3-02 | 10% مستقیم+30%×20%+10%×20%؛ اصلاح 20→15% در صندوق اول | 18%→16.5%؛ snapshot قبلی حفظ. | OR-11 |
| D3-03 | ترکیب صندوق دوم 10% نامعلوم | known contribution=16% در نسخه اولیه؛ 10% وزن صندوق نامعلوم نه صفر. | سناریوی پذیرش |
| D3-04 | صندوق A→B→A چرخه یا نوع واحد مبهم | محاسبه مسیر متوقف/unknown؛ عدم جمع نامتناهی. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## D4
**مقایسه عملکرد — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** مقایسه بازده پرتفوی با معیار هم‌دوره، قدرت خرید، FX و طلا با روش قابل بازسازی.
- **بازیگر و محدوده:** کاربر مجاز، benchmark/FX/gold/licensed inflation series موجود
- **دامنه مصوب کاتالوگ:** معیار هم‌دوره، بازده واقعی، ارزی و نسبت به طلا با احتساب توزیع
- **ردیابی شواهد:** IR13؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** D2 total-return compatible series، E1 benchmark/inflation/FX/gold observations، period and units، distribution policy
- **خروجی و وضعیت:** RelativePerformance: nominal, benchmark delta/ratio، real/FX/gold returns، comparability flags، provenance
- **وابستگی/همکاری:** [D2](D-portfolio-analytics.md#d2)، [E1](E-market-data.md#e1)، [C4](C-ledger.md#c4)
- **قواعد و رفتار استثنا:** ۱) period، cashflow treatment، currency و total-return vs price-only صریح؛ عدم هم‌دوره=not comparable. ۲) real=(1+r_nom)/(1+inflation)−1؛ بازده ارزی/طلایی=(1+r_nom)/(1+r_reference_IRR)−1 در صورت quote معتبر هم‌دوره. ۳) اختلاف درصدی r_port−r_benchmark به واحد percentage point، نه درصد تغییر. ۴) مقدار یا مخرج صفر/فقدان توزیع یا داده مفقود=unavailable/partial؛ no fabricated series.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** رشد ۲۰٪ و تورم ۲۵٪ در دوره یکسان معادل منفی ۴٪ واقعی باشد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| D4-01 | nominal 20%، inflation 25% | real=-4%. | OR-12 |
| D4-02 | portfolio 20%، FX price rises 50% | FX-denominated=-20% با فرض series و واحد سازگار. | OR-12 |
| D4-03 | benchmark ناقص یا price-only و portfolio total return | هشدار مقایسه غیرهمسان، عدم ادعای outperformance قطعی. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## D5
**نقدشوندگی — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** نمایش محدودیت واقعی خروج، صف/توقف، اسپرد و سناریوی فروش فرضی بدون تضمین انجام معامله.
- **بازیگر و محدوده:** کاربر مجاز/پژوهشی با quote depth مجاز
- **دامنه مصوب کاتالوگ:** نمایش صف، توقف، اسپرد، عمق و سناریوی خروج بخشی از سبد
- **ردیابی شواهد:** IR29؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** D1 positions، E4 marketState/orderbook، E1 quote timestamp/quality، price limits/session، requested qty
- **خروجی و وضعیت:** LiquiditySnapshot/ExitScenario: bid/ask spread، visible depth، covered qty، estimated cost range/unknown، limitation
- **وابستگی/همکاری:** [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1)، [E4](E-market-data.md#e4)
- **قواعد و رفتار استثنا:** ۱) اسپرد=(ask−bid)/mid اگر مظنه معتبر و midpoint مثبت؛ depth فقط حجم قابل مشاهده در snapshot، نه تضمین. ۲) سناریو با walk book در قیمت‌های مجاز تا مقدار درخواستی، باقیمانده unknown/unfilled؛ هزینه‌ها و assumption. ۳) halt/stale/queue/invalid quotes → زمان خروج و fill قطعی ممنوع؛ هیچ سفارش. ۴) F1 P0 فقط شاخص مجاز ساده/unknown؛ D5 پیشرفته P1 بدون ارتقای پنهانی.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** در توقف یا فقدان مظنه، زمان خروج قطعی نمایش داده نشود

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| D5-01 | bid=99 ask=101، mid=100 | spread=2%؛ quoteTime نشان داده شود. | OR-13 |
| D5-02 | depth 500 واحد، درخواست 800 | حداکثر 500 واحد پوشش مشهود؛ 300 نامعلوم، عدم تضمین. | OR-13 |
| D5-03 | نماد متوقف یا مظنه stale/missing | no exit estimate، هشدار؛ هیچ اجرای سفارش. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## D6
**آزمایش پوشش ریسک — P2 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** مقایسه سناریوی P&L با و بدون پوشش اختیار در سررسید؛ بدون اجرا یا توصیه.
- **بازیگر و محدوده:** کاربر پژوهشی با داده اختیار معتبر، فرض صریح و رضایت
- **دامنه مصوب کاتالوگ:** اتصال دارایی پایه به زنجیره، شبیه‌سازی چند قرارداد با هزینه و سررسید
- **ردیابی شواهد:** IR37، IR38، IR39، IR40، IR41؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** D1 underlying qty/cost، C4 instrument multiplier/contract type، E1/E5 chain quote/strike/expiry/premium، fees، scenario prices
- **خروجی و وضعیت:** HedgeScenario: multi-leg payout، unhedged vs hedged P&L، uncovered qty/expiry mismatch، assumptions & sourceRefs
- **وابستگی/همکاری:** [C4](C-ledger.md#c4)، [D1](D-portfolio-analytics.md#d1)، [E1](E-market-data.md#e1)، [E5](E-market-data.md#e5)
- **قواعد و رفتار استثنا:** ۱) هر leg signed quantity و multiplier؛ put payoff=max(K−S,0)، call=max(S−K,0)، P&L=payoff−premium برای long، علامت short معکوس؛ هزینه و exposure underlying جدا. ۲) فقط payoff در سررسید مشترک؛ برای سررسید مختلف بدون مدل معتبر قطعیت نده؛ premium/contract size و unit الزامی. ۳) اندازه پوشش ناکافی یا بیش‌پوشش، نقدشوندگی و سرمایه/تعهد احتمالی مشخص؛ روش pricing قبل سررسید خارج scope اولیه. ۴) سناریو isolated، no orders.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** مقایسه زیان و سود با و بدون پوشش، هشدار کسری اندازه قرارداد و نبود مسیر سفارش

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| D6-01 | یک سهم هزینه100، long put K90 premium4، S=65/160 | P&L بدون=-35/+60؛ با=-14/+56 بدون fee. | OR-14 |
| D6-02 | underlying=150 سهم، 1 قرارداد multiplier100 | 50 سهم بدون پوشش؛ output هشدار. | OR-14 |
| D6-03 | expiry/strike/multiplier/price نامعلوم یا mismatch | نامعتبر یا unavailable برای مقایسه؛ no order/ledger. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## D7
**مقایسه سناریو — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** تغییر فرضی وزن، مشاهده اثر تمرکز/ریسک/نقدشوندگی در کنار مبنا، بدون تغییر واقعی سبد.
- **بازیگر و محدوده:** کاربر مجاز یا guest با scope فرضی
- **دامنه مصوب کاتالوگ:** کاربر وزن فرضی را تعیین و تغییر تمرکز، ریسک و نقدشوندگی را با پوشش هر سنجه ببیند
- **ردیابی شواهد:** IR03 IR11؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** baseline D1/D3، optional D5، weights/constraints user، E1/E7 snapshot، scenarioId
- **خروجی و وضعیت:** ScenarioSnapshot: proposed weights، delta metrics coverage، assumptions، baseline refs، H1 hypothetical
- **وابستگی/همکاری:** [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [D1](D-portfolio-analytics.md#d1)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) وزن‌های نامنفی+sum=100 برای مدل unlevered کامل؛ برای partial/relative رفتار A3، leverage/short بدون مدل مصوب رد. ۲) محاسبه با همان داده/مخرج/روش baseline؛ اگر D5 پیشرفته در slice نیست نقدشوندگی unknown، نه عدد ساختگی. ۳) تفاوت سنجه‌ها، داده مفقود و timestamp واضح. ۴) فقط scenario store؛ نه C3، نه G1/G2 live؛ ثبت H1 فقط explicit.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** تغییر سناریو هیچ رویداد واقعی، هشدار سبد اصلی یا سفارش ایجاد نکند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| D7-01 | baseline A=30، fixed income=30، exposure=18؛ A=60 fixed income=0، فرمول 12+A/5 | 24%؛ delta=6 pp، baseline=18% دست‌نخورده. | OR-15 |
| D7-02 | وزن منفی یا 110% whole بدون leverage | رد و علت مشخص. | سناریوی پذیرش |
| D7-03 | ثبت/لغو scenario، بررسی ledger و alerts | هیچ حرکت/هشدار اصلی ایجاد نشود؛ only hypothetical H1. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.
