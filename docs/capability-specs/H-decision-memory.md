# H — دفتر تصمیم و یادگیری | WHAT / HOW / PROOF

Baseline v1 candidate · 2026-12-28 · [Index](README.md) · [روش توسعه](../capability-to-architecture-playbook.md)

## H1
**پرونده تصمیم — P0 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** ثبت دلایل، شواهد موافق و مخالف، شرط ابطال، تصمیم شخصی/عدم اقدام و مرور آینده با snapshot immutable.
- **بازیگر و محدوده:** کاربر ثبت‌کننده؛ مهمان فقط draft محلی تا consent
- **دامنه مصوب کاتالوگ:** ثبت ایده، شواهد موافق و مخالف، شرط ابطال، تصمیم شخصی و تاریخ مرور
- **ردیابی شواهد:** IR39، IR42؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** B1 profileVersion/actor، A1 or A3 scope، D/F/G evidence & calculation refs، thesis/counterthesis/falsifier، decision text/review date
- **خروجی و وضعیت:** DecisionRecord & immutable EvidenceSnapshot، creationAt، links/versions؛ amendments separate
- **وابستگی/همکاری:** [A1](A-workspace.md#a1)، [A3](A-workspace.md#a3)، [B1](B-profile.md#b1)، [D1](D-portfolio-analytics.md#d1)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) no-action یک انتخاب معتبر؛ شواهد ناموجود label، متن آزاد encode و permission. ۲) snapshot refs: scope/units/time/data/method/coverage/profileVersion، source version immutable. ۳) تغییر تصمیم amendment linked، نه بازنویسی؛ review future یا not set explicit. ۴) consent export/delete subject to retention policy؛ no ledger event/automatic execution.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** ثبت «هیچ اقدامی نکردم» ممکن باشد و تغییر داده، تصویر اولیه را بازنویسی نکند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| H1-01 | کاربر no action با دلیل و تاریخ مرور ثبت کند | decision معتبر؛ no C3 event. | سناریوی پذیرش |
| H1-02 | ثبت با v1/18%، سپس correction v2/16.5% | original v1 و18% unchanged؛ amendment link ممکن. | سناریوی پذیرش |
| H1-03 | متن شامل HTML/script یا actor دیگر درخواست record | متن inert، actor غیرمجاز رد؛ عدم افشا. | سناریوی پذیرش |
| H1-04 | guest بدون رضایت ذخیره durable | no persisted record؛ draft temporary. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

---

## H2
**مرور نتیجه — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** مقایسه نتیجه با فرضیه در افق تعریف‌شده، علت‌های خطای مستند، نمونه مشابه و یادگیری بدون hindsight bias.
- **بازیگر و محدوده:** مالک تصمیم؛ داده و outcome method معتبر
- **دامنه مصوب کاتالوگ:** تقویم تصمیم، افت، نتیجه در افق انتخابی، دلایل خطا و نمونه‌های مشابه
- **ردیابی شواهد:** IR43؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** H1 immutable decisions، E1/E7 historical snapshots، D2/D3 metrics، outcome definition/version/horizon، labels
- **خروجی و وضعیت:** ReviewRecord: due/completed/unknown، measured outcome/drawdown، error hypothesis، sample counts/stats and links
- **وابستگی/همکاری:** [H1](H-decision-memory.md#h1)، [D2](D-portfolio-analytics.md#d2)، [D3](D-portfolio-analytics.md#d3)، [E1](E-market-data.md#e1)، [E7](E-market-data.md#e7)
- **قواعد و رفتار استثنا:** ۱) review در horizon صحیح، rule success قبل از outcome versioned؛ no-action به خودی خود success/fail نیست. ۲) outcome با روش ثابت و داده هم‌دوره، missing/pending جدا؛ تعداد نمونه‌ها و نرخ فقط denominator eligible. ۳) تحلیل خطا بر اساس شواهد/فرضیه، نه علیت ادعایی؛ مشابهت معیار روشن. ۴) original decision preserved، review append، عدم تولید توصیه قطعی.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** موفق و ناموفق با تعریف ثابت و اندازه نمونه گزارش شوند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| H2-01 | 5 تصمیم با rule ثابت؛ success2 fail2 unknown1 | n=5، eligible=4، success rate50%، unknown1 جدا. | OR-20 |
| H2-02 | افق هنوز تمام نشده یا داده ناقص | pending/unknown نه failure. | سناریوی پذیرش |
| H2-03 | review بعد از correction | original H1 unchanged، outcome با evidence version جدید و روش ثبت‌شده. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.
