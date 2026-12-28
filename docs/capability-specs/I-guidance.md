# I — توضیح و راهنمایی | WHAT / HOW / PROOF

Baseline v1 candidate · 2026-12-28 · [Index](README.md) · [روش توسعه](../capability-to-architecture-playbook.md)

## I1
**توضیح در محل — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** فهم و بازسازی مفهوم، عدد، مخرج، فرمول، محدودیت و کیفیت داده در همان مسیر.
- **بازیگر و محدوده:** هر actor با دسترسی به metric؛ مهمان مثال عمومی
- **دامنه مصوب کاتالوگ:** تعریف شاخص، مثال فارسی، فرمول و محدودیت در همان صفحه
- **ردیابی شواهد:** IR17، IR33؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** MetricDefinition version/locale، CalculationSnapshot from D/E/F/G/H، provenance/coverage/source references
- **خروجی و وضعیت:** ContextHelp: فارسی، definition/unit/period/denominator/method، worked example، caveats و لینک شاهد
- **وابستگی/همکاری:** [D1](D-portfolio-analytics.md#d1)، [D2](D-portfolio-analytics.md#d2)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)
- **قواعد و رفتار استثنا:** ۱) definition با همان metricId/methodVersion مورد استفاده؛ از formula متفاوت با موتور جلوگیری. ۲) مثال عددی با داده synthetic label، step-by-step، missing/unknown/coverage explicit. ۳) برچسب sample/actual و واحد/دوره در RTL؛ توضیح هشدار کیفیت برای همه tierها. ۴) اگر سنجه نامعتبر است علت به جای توضیح عدد قطعی، no personalized recommendation.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** کاربر بتواند رقم را با داده مثال بازسازی کند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| I1-01 | D3 metric v1: direct10+30×.2 | مثال 16% با مخرج کل مشخص، داده نمونه. | سناریوی پذیرش |
| I1-02 | D2 method v2 در UI اما help v1 | عدم نمایش توضیح ناسازگار، flag version mismatch. | سناریوی پذیرش |
| I1-03 | J1 اشتراک منقضی یا metric unknown | هشدار کیفیت و تعریف پایه قابل دسترس؛ علت unavailable. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.
