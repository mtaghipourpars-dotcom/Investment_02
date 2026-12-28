# G — پایش و هشدار | WHAT / HOW / PROOF

Baseline v1 candidate · 2026-12-28 · [Index](README.md) · [روش توسعه](../capability-to-architecture-playbook.md)

## G1
**هشدار کاربر — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** پایش شرط تعریف‌شده کاربر و اطلاع‌رسانی فقط هنگام تغییر معتبر، با dedup، quiet hours و تاریخچه.
- **بازیگر و محدوده:** کاربر مالک rule/channel؛ executor فقط مجاز به انتشار اعلان
- **دامنه مصوب کاتالوگ:** شرط چندگانه، عبور از آستانه، سکوت، کانال مجاز، لغو و تاریخچه تحویل
- **ردیابی شواهد:** IR02، IR40، IR43؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** B1 authorized prefs/channel consent، F2 RuleVersion یا predicate، E1 fresh observations، scope، trigger state/history، timezone
- **خروجی و وضعیت:** AlertEvent، unique event key، delivery state queued/sent/failed/suppressed، audit trail، cancellation
- **وابستگی/همکاری:** [B1](B-profile.md#b1)، [E1](E-market-data.md#e1)، [F2](F-research.md#f2)
- **قواعد و رفتار استثنا:** ۱) condition true transition false→true طبق ruleVersion، unknown/stale/halt نمی‌تواند trigger معتبر باشد؛ initialization behavior صریح و پیشنهاد no alert until crossing. ۲) dedup rule/version/scope/transition event، retries idempotent؛ وضعیت در true تداوم اعلان تکراری ندارد. ۳) quiet hours تهران و channel permission؛ enqueue/suppress طبق preference مشخص؛ ثبت تحویل/خطا، user cancel stops. ۴) no order, no advice، K1 یا scenario حق trigger live ندارد.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** تداوم یک وضعیت پیام تکراری نسازد و داده کهنه محرک نباشد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| G1-01 | threshold ≥104؛ 102→105→106→103→105 | دو crossing event؛ در 106 تکرار ندارد. | OR-23 |
| G1-02 | 104 فقط observation stale یا unknown | no trigger، quality flag. | سناریوی پذیرش |
| G1-03 | crossing در quiet hours و channel لغو | queue/suppress طبق policy؛ عدم تحویل unauthorized. | سناریوی پذیرش |
| G1-04 | همان event retry سه بار | یک id، وضعیت delivery قابل پیگیری، نه سه اعلان. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## G2
**اثر افشا — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** اتصال اصلاحیه یا افشا به مواجهه مستقیم و غیرمستقیم و ثبت اعلان یکپارچه با تمام مسیرهای اثر.
- **بازیگر و محدوده:** کاربر scope مجاز؛ سرویس رویداد فقط خواندن holdings/analytics
- **دامنه مصوب کاتالوگ:** اتصال تغییر اطلاعیه به دارایی مستقیم و غیرمستقیم و ارجاع به یادداشت
- **ردیابی شواهد:** IR20، IR21؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** E3/E7 disclosure event/version diff، D3 exposure graph، A1 scope، G1 consent/delivery، H1 prior decision refs
- **خروجی و وضعیت:** ImpactEvent: affected instrument/scope/path، before-after known metrics/unknown، one alert/event key، journal link
- **وابستگی/همکاری:** [A1](A-workspace.md#a1)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)، [G1](G-monitoring.md#g1)، [H1](H-decision-memory.md#h1)
- **قواعد و رفتار استثنا:** ۱) match شناسه اثر با مسیر مستقیم و غیرمستقیم و cutoff؛ عدم تطبیق reliable unknown. ۲) recompute با same scope/method قبل/بعد؛ اثر داده‌ای از معامله واقعی جدا. ۳) dedup revisionId+scopeId+rule/category، همه pathها در یک event؛ no leak scope دیگر. ۴) ارجاع H1 بدون overwrite، delivery مطابق G1/رضایت.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** یک اصلاحیه مشترک تنها یک اعلان با همه مسیرهای اثر بدهد

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| G2-01 | اصلاحیه سهم الف 20→15% در صندوق آبی؛ مواجهه قبلی18% جدید16.5% | یک اعلان scope حاوی −1.5 pp و مسیرها؛ original محفوظ. | OR-11 |
| G2-02 | همان اصلاحیه دو بار و دو مسیر به یک دارایی | یک ImpactEvent، تمام مسیرهای distinct. | سناریوی پذیرش |
| G2-03 | ترکیب ناقص یا scope غیرمجاز | اثر unknown/رد؛ عدم اعلان قطعی یا افشای کاربر دیگر. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.
