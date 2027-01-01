# راهنمای انتقال سارنگ به Google AI Studio — STUDIO01

> **AI Studio — repository-only sync (existing Node.js migration):** Start with [machine execution prompt](../studio/AI_STUDIO_SYNC_PROMPT.md) and [Node migration preservation contract](../NODE_IMPORT_FIRST.md). If the workspace already has `server.js` and `server/*.mjs`, these instructions take precedence over Python launch/re-port instructions and `studio-native/` path assumptions in this document. Reuse the existing server, verify ST02–ST08 against pinned contracts, and import only missing handoff files. Fresh reference workspaces retain the original runtime path. No production or gate change.



## Latest owner UI integration (2027-01-01)
Read [step-by-step implementation](BUILD_STEP_BY_STEP.fa.md) first. Exact owner source is `studio/ui-reference/index.html` (SHA-256 `08d2666a9d9a8c9aa70497048e6ed1b8c2ac9e843f6607efed45eb095025f54e`); earlier file retained as history. `npm start` now opens the synthetic candidate at localhost; `npm run studio:baseline-start` preserves original launch. The candidate delegates to the locked backend and adds read-only server fit + synthetic role management; see exact implementation in `studio-ui/`. Visual parity remains an acceptance task, not a claim. No hosting or release-gate change.

نسخه داخلی ساختگی؛ مرجع نهایی اثبات‌شده: commit `7e0cfb3d1ff7fd669721e11a667680d432d155d6`، Run 53109938225 (روی sandbox/backend-integrated). شاخه انتقال: `studio/ai-studio-handoff`. جایگزین main یا مجوز عرضه نیست.

## ورود به AI Studio
1. از Build > + > Import from GitHub استفاده کنید. مستند رسمی: https://ai.google.dev/gemini-api/docs/aistudio-build-mode . مخزن Investment_02 و شاخه ویژه بالا را انتخاب کنید **فقط اگر امکان انتخاب شاخه وجود دارد**.
2. در نمای Code وجود package.json، studio/MASTER_PROMPT.md، studio/baseline-lock.json، task03/backend/api.py و task03/web/customer.html را بررسی کنید. اگر رابط فقط شاخه پیش‌فرض را وارد می‌کند، با main ادامه ندهید. برای محیط مهاجرت‌یافته Node.js، فقط فایل‌های تکمیلی را طبق [قرارداد انتقال](../NODE_IMPORT_FIRST.md) وارد کنید؛ پوشه‌های server/ و فایل‌های package موجود حفظ شوند. ZIP همان شاخه را از GitHub دریافت کنید؛ اگر ابزار وارد کردن ZIP/فایل‌های کامل را پشتیبانی نمی‌کند، از یک workspace دیگر یا مخزن واسط مجزا با تأیید مالک استفاده کنید. هیچ main را جایگزین نکنید و هیچ sync خودکاری به main انجام ندهید.
3. متن کامل MASTER_PROMPT.md را در گفتگوی Build وارد کنید. ماشین باید ابتدا ST00 را اجرا و محدودیت واقعی محیط را گزارش کند. یک پرامپت برای تولید مجدد از صفر نیست؛ هدف راه‌اندازی و توسعه کنترل‌شده نسخه موجود است.
4. در حالت Python 3.12 + Node.js 24، نصب وابستگی‌های پین شده، `npm run studio:check`، `npm run studio:smoke`، `npm run studio:oracle` و `npm test`. بعد `npm run dev` و باز کردن http://127.0.0.1:8765/ و /experience . اگر میزبان از PORT متفاوت، iframe یا proxy اجباری استفاده می‌کند، به هیچ عنوان Host/Origin/CSP را تضعیف نکنید؛ وضعیت BLOCKED_PREVIEW_ENV و مسیر توسعه محلی/خارج از Build را ثبت کنید.
5. بستر رسمی Build برای وب Node.js است و وجود Python/شبکه/دسترسی مرورگر تضمین نشده. نبود Python یعنی ST00 مسدود، نه مجوز جایگزینی موتور با mock. برای Node-only مسیر انتقال ایزوله ST02–ST07 در IMPLEMENTATION.md وجود دارد. تنها در صورت تکمیل آزمون‌های هم‌ارزی و بازبینی مستقل می‌تواند جایگزین نمونه Python در محیط Studio شود.
6. هیچ انتشار، حساب حقیقی، داده حقیقی، نرخ زنده یا پرداخت واقعی فعال نشود. دو مسیر UI / و /experience را دقیقاً از نسخه موجود حفظ کنید.

## اجرای مستقل از AI Studio (Python 3.12، Node 24)
```sh
python3 -m pip install -r task03/backend/requirements.txt
npm ci --ignore-scripts
npm run studio:check
npm run studio:smoke
npm run studio:oracle
npm test
npm run dev
```
ویندوز: Python 3.12 را نصب کنید و در صورت نیاز متغیر SARANG_PYTHON را برابر مسیر executable قرار دهید. برای داده منطقه زمانی تهران، در صورت فقدان IANA tzdb، محیط را با پشتیبانی معتبر Tehran آماده کنید؛ تقویم ثابت جایگزین نشود. داده نمونه سرور در پوشه جداگانه ~/.sarang-studio-synthetic ذخیره می‌شود؛ smoke از temp استفاده و سپس آن را حذف می‌کند. هیچ کلید یا دیتابیس به مخزن منتقل نشود.
## مراجع
- MASTER_PROMPT.md: متن اجرایی برای ماشین.
- IMPLEMENTATION.md: قرارداد وظایف ST00–ST08 و ترتیب وابستگی.
- baseline-lock.json: هش Git blob برای فایل‌های مرجع منتخب (نه ادعای فهرست کامل repo).
- oracle-cases.json: هفت درخواست/پاسخ واقعی Python، قابل استفاده در انتقال Node-only، فاقد داده حقیقی.
- test-plan.json و workflow studio-handoff: خط آزمون نسخه مرجع. اعداد سبز CI قبلی قابل انتقال به محیط Studio نیستند.

## UI مورد انتظار مالک — الزام جدید (UI-REF-01)
مرجع قطعی ظاهر خروجی، [فایل HTML اصلی مالک](ui-reference/index.html) است. [قرارداد دقیق UI و مراحل پیاده‌سازی](ui-reference/IMPLEMENTATION.md) و [توکن‌ها](ui-reference/ui-contract.json) را بخوانید؛ `npm run studio:ui-check` را اجرا کنید. نسخه فعلی صرفاً مرجع عملکرد است و ظاهر آن خروجی مطلوب نیست. ماشین موظف به ایجاد UI مطابق HTML شش تب مالک در هر دو مسیر Python/Node است؛ فقط پوسته، نه منطق مالی/رمزنگاری/داده نمونه داخل فایل. این مجوز اجرای UI-REF-01 است نه تأیید پیاده‌سازی یا عرضه.
