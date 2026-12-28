# J — اشتراک و خدمات | WHAT / HOW / PROOF

Baseline v1 candidate · 2026-12-28 · [Index](README.md) · [روش توسعه](../capability-to-architecture-playbook.md)

## J1
**اشتراک — P1 · Specified (candidate) · product acceptance NOT RUN**

### WHAT — نیازمندی عملکردی
- **هدف:** نمایش طرح، سقف و قیمت تومانی، تمدید و entitlement؛ حفظ تاریخچه و هشدارهای ایمنی بعد از انقضا.
- **بازیگر و محدوده:** کاربر/مدیر مجاز؛ payment provider انتخاب نشده
- **دامنه مصوب کاتالوگ:** نمایش سقف طرح، قیمت تومانی، هزینه خدمت، تمدید و خروجی در پایان اشتراک
- **ردیابی شواهد:** IR01، IR26، IR42؛ [کاتالوگ اصلی](../features-and-functions.md)، [منشأ و دلیل انتخاب](../demo-coverage.md). مرجع به معنی اثبات عملکرد محصول رقیب نیست.

### HOW — طراحی عملکردی و قرارداد
- **ورودی:** B1 account/actor، PlanVersion، entitlement policy، subscription status/expiry، payment evidence verified
- **خروجی و وضعیت:** EntitlementDecision، billing state/trail، upgrade/expiry reason، export access، plan costs information
- **وابستگی/همکاری:** [B1](B-profile.md#b1)
- **قواعد و رفتار استثنا:** ۱) قیمت/واحد تومان و مدت و محدودیت صریح، provider/payment contract pending؛ state trial/active/expired/cancelled با transition معتبر. ۲) entitlement در server-side تصمیم آینده و نه فقط UI؛ auth B1 قبل از entitlement. ۳) webhook duplicate/idempotency و grant فقط پس از payment verified؛ ناموفق/ناشناخته fail closed. ۴) expiry history حذف نمی‌کند؛ خروجی/هشدار کیفیت/امنیت پایه حفظ، شرایط واقعی حقوقی/بازپرداخت نیازمند approval.
- **الزامات مشترک:** [قراردادهای سراسری](README.md#global-contracts) و [جداسازی مالکیت داده](README.md#ownership)؛ اجرای واقعی تابع الزامات امنیت، داده و محدوده منتخب است.

### PROOF — معیار و روش اثبات
**معیار اصلی کاتالوگ:** انقضا تاریخچه را حذف نکند و هشدار کیفیت داده رایگان بماند

| Test ID | داده/پیش‌شرط و عملیات | نتیجه مورد انتظار مستقل | مرجع نمونه |
|---|---|---|---|
| J1-01 | active→expired در T؛ کاربر premium درخواست و export history | premium denied؛ تاریخچه و export طبق policy محفوظ، هشدار کیفیت visible. | سناریوی پذیرش |
| J1-02 | پرداخت pending یا webhook duplicate | pending no grant؛ duplicate یک transition. | سناریوی پذیرش |
| J1-03 | کاربر طرح premium اما حساب دیگر | authorization denial قبل از entitlement. | سناریوی پذیرش |

**وضعیت:** همه موارد فوق برنامه آزمون پذیرش هستند و بر روی محصول کامل اجرا نشده‌اند (NOT RUN). اگر OR ذکر شده باشد، فقط جواب نمونه مستقل با checker مرجع کنترل می‌شود؛ موفقیت OR جایگزین آزمون قابلیت نیست. شاهد محدود V3 و نواقص در [ممیزی](../product-audit-v3.md) باقی می‌ماند.

## افزوده مدل تجاری (پیشنهادی) — 2026-12-28
[مدل درآمدی و Unit Economics](../monetization-model.md) · [دموی V4](../../prototype-v4/README.md). UI و مدل حالت آزمایشی قیمت/طرح/دوره/پرداخت ساختگی/انقضا تدوین شده‌اند؛ نه کنترل حق دسترسی واقعی. معیارهای J1-01/02/03 همچنان NOT RUN در محصول کامل. هیچ قیمت یا شرایط پرداختی به‌عنوان تصمیم تصویب‌شده ثبت نشده است.
