> **AI Studio — repository-only sync (existing Node.js migration):** Start with [machine execution prompt](studio/AI_STUDIO_SYNC_PROMPT.md) and [Node migration preservation contract](NODE_IMPORT_FIRST.md). If the workspace already has `server.js` and `server/*.mjs`, these instructions take precedence over Python launch/re-port instructions and `studio-native/` path assumptions in this document. Reuse the existing server, verify ST02–ST08 against pinned contracts, and import only missing handoff files. Fresh reference workspaces retain the original runtime path. No production or gate change.

> **مرجع قطعی UI مالک:** [HTML اصلی IFRM v1.0](studio/ui-reference/index.html) · [دستور اجرای دقیق UI برای AI Studio](studio/ui-reference/IMPLEMENTATION.md). ظاهر نسخه فعلی مرجع عملکرد است نه طرح هدف. توسعه UI طبق UI-REF-01 الزامی است؛ موتورهای موجود و گیت‌ها بدون تغییر.


## Latest owner UI integration (2027-01-01)
Read [step-by-step implementation](studio/BUILD_STEP_BY_STEP.fa.md) first. Exact owner source is `studio/ui-reference/index.html` (SHA-256 `08d2666a9d9a8c9aa70497048e6ed1b8c2ac9e843f6607efed45eb095025f54e`); earlier file retained as history. `npm start` now opens the synthetic candidate at localhost; `npm run studio:baseline-start` preserves original launch. The candidate delegates to the locked backend and adds read-only server fit + synthetic role management; see exact implementation in `studio-ui/`. Visual parity remains an acceptance task, not a claim. No hosting or release-gate change.


> **Google AI Studio handoff — شاخه اختصاصی**: از [راهنمای ورود](studio/README.md) و [MASTER_PROMPT](studio/MASTER_PROMPT.md) آغاز کنید؛ این شاخه بر پایه نسخه داخلی تایید فنی شده است، نه مجوز عرضه. از root با `npm run studio:check` و `npm run dev` راه‌اندازی می‌شود.

# Investment_02 — سامانه سبک‌وزن سرمایه شخصی
**Active baseline — Task01 / Product & Architecture Reset**. مخاطب: فرد ایرانی با دانش مالی کم یا متوسط. هدف: مشاهده و درک دارایی، عملکرد، بازار و ریسک؛ بدون توصیه خریدوفروش، معامله یا دریافت سرمایه مشتری. نام تجاری پیشنهادی: سارنگ؛ تأیید حقوقی نام باز است.
## مرجع فعال
- **[قانون معماری پنج ستون سارنگ (SP01–SP05)](docs/five-pillar-architecture.md)** — تصمیم مالک، معیار حاکم برای طراحی و توسعه؛ حفظ دروازه‌های عملیاتی.
- [دامنه مصوب و معماری منطقی](docs/lean-mvp-product-architecture.md)
- [تعیین تکلیف ۳۳ قابلیت](docs/capability-disposition.json)
- [دروازه‌های پذیرش](docs/acceptance-gates.md)
- [فهرست وظایف و وابستگی‌ها](docs/task-list.md)
- [پیش‌نویس استعلام حقوقی](docs/legal-inquiry-draft.md)
- [ثبت و حفاظت آرشیو](docs/archive-register.md)
- [شواهد Task01](docs/task01-evidence.md)
- [شواهد و موانع Task02](docs/task02-evidence.md) · [اجرای هسته Thin Slice](task02/README.md) · [رجیستری منابع](docs/source-register.json)
## مسیر توسعه
Task01 تنظیم دامنه و معماری، Task02 هسته داده و برش عمودی سپرده/طلا/دلار، Task03 MVP کامل و پذیرش. بدون زمان‌بندی تقویمی؛ تنها Task List و Gate. Task01 طراحی و تنظیم مخزن پذیرفته شده. Task02 هسته عملکردی اجرایی محلی با داده فرضی، آرشیو تاریخی دارای انتساب و تحلیل بازنگرانه را تحویل داده؛ دروازه‌های داده زنده، مشتری، حقوقی و امنیت عملیاتی باز هستند. Task03 به‌صورت محدود در Sandbox داخلی، همزمان با تکمیل Task02، مجاز است؛ Beta، عرضه عمومی و تجاری هنوز مجاز نیستند.
## تاریخچه (فقط مرجع)
[legacy/v1-archive](https://github.com/mtaghipourpars-dotcom/Investment_02/tree/legacy/v1-archive) · [snapshot ثابت پیش از بازتنظیم](https://github.com/mtaghipourpars-dotcom/Investment_02/tree/5c7ae7c230364016db87ff390be824c22f27fcaa). ۱۹۴ فایل قبلی شامل ۳۳ قابلیت، ۳۱ ADR، نسخه اجرایی سابق و شواهد، حفظ شده‌اند. هیچ‌یک به معنی دامنه فعال یا محصول آماده نیست. انتقال انتخابی فقط بعد از بررسی/تست و ثبت شواهد.

- [پیگیری تکمیل فاز ۲ و شواهد جدید](docs/task02-closure-followup.md) · [گزارش آزمون جدید](task02/closure-test-report.txt). نسخه تعاملی محلی: `cd task02 && python3 workbench.py` (فقط داده فرضی؛ بدون استفاده واقعی).

- [پژوهش عملی منابع جایگزین و اختلاف دماسنج](docs/task02-research-closure.md) · [شواهد واقعی API](task02/research-evidence/initial-capture.json).

- [معماری توسعه موازی مصوب محدود و ضوابط فنی](docs/task03-feature-level-gates-proposal.md).

- [T03.00 قرارداد داده نسخه ۱ و شواهد](docs/task03-contract-evidence.md) · [دستور اجرای آزمون](task03/README.md). فقط Sandbox داخلی؛ تأیید مستقل و دروازه‌های بیرونی باز.

- [T03.00-QA: قرارداد شش‌حالته و شروع سه مسیر موازی](docs/task03-qa-closure.md) — خط مبنای داخلی؛ هیچ مجوز انتشار یا داده واقعی مشتری صادر نشده است.

- [برش مرورگر و چهار سؤال مشتری](docs/task03-browser-slice.md) — Sandbox؛ داده نمونه، بدون پذیرش نهایی کاربر/امنیت/منابع.

- [مسیر بحرانی پذیرش و قفل موج دوم](docs/task03-gate-closure.md) — بازآزمایی راه‌انداز، داده واقعی پژوهشی و اختلاف آرشیوها؛ هر چهار دروازه باز و توسعه قابلیت جدید متوقف.

- [دور دوم مسیر بحرانی Task03](docs/task03-critical-path-round2.md) — GitHub Actions مستقل، کالبدشکافی ۳۷ اختلاف و آزمون پژوهشی hysteresis/نوروز، فرم انسانی بی‌نام؛ پذیرش عملیاتی هنوز باز.

- [خط مبنای پذیرش مشتری‌محور Task03](docs/task03-customer-first-acceptance.md) — چهار سؤال مشتری، اولویت P0، پوشش تاریخی معتبر، اصلاح متن نمونه و شواهد؛ بدون تغییر موتور محاسبه یا توسعه موج دوم.

### نمونه داخلی موج دوم — شاخه مشروط
این شاخه جداگانه طبق دستور مالک برای توسعه مبتنی بر فرض موفقیت مراحل قبلی ایجاد شده است؛ فرض، مدرک قبولی نیست. ۲۱ نوع ثبت دارایی، ۶ وضعیت کیفیت، ارزش معاملاتی ETF جدا از NAV و نرخ ابطال صندوق، چهار سؤال در همان رابط ساده. نمونه کامل با داده اختراعی و بدون ذخیره اطلاعات مالی واقعی. [شواهد و روش اجرا](docs/task03-wave2-conditional.md). شاخه main و دروازه‌های انتشار تغییر نکرده‌اند.

- [استاندارد طراحی بصری و UX سارنگ؛ مرجع Investment_04](docs/ui-design-standard.md) — پوسته تیره و نمودارهای خواندنی از Facade مشترک، بدون انتقال داشبورد حرفه‌ای یا تغییر دروازه‌های پذیرش.

- [اصل دائمی استفاده مجدد و شناخت سرمایه‌گذار](docs/reuse-first-investor-understanding.md) — Investment_02 محصول اصلی، -tsetmc_05 نامزد سرویس داده، سایر مخازن منابع دانش؛ توسعه پروفایل ریسک/رفتار مالی در M06 و مسیر مشروط تناسب پرتفوی.

- [IFRM v1.0 — معماری تثبیت‌شده چهار دانش در سه رکن / Adaptive Fit](docs/three-pillar-adaptive-fit-proposal.md) — تأیید مشروط معماری مالک؛ قواعد V01–V07 در بخش J؛ FIT00 باز، NO-GO_LIVE و بدون تغییر دامنه یا runtime.

- [IFRM integrated customer evaluation v3](docs/ifrm-integrated-v3.md) — isolated synthetic customer prototype, four descriptive fit axes, local temporary assessment and ownership, independent educational outlook. No real data or personal targets; prior scope/gates retained.

### IMP01 (internal only)
Source-contract replay for preferred candidate `-tsetmc_05`: [design and evidence](docs/imp01-data-core.md). No live integration or qualification claim.

### IMP02–08 (internal only)
Integrated market, investor, assets, fit, encrypted synthetic assessment history and acceptance: [design and evidence](docs/imp02-08-integrated.md). External gates remain open.

## Backend integrated (isolated synthetic branch)
[Run, architecture, API and acceptance evidence](docs/backend-integrated.md). New local server with authenticated per-account history and shared calculations; live/real-data and commercial gates remain OPEN.

## هسته مالی یکپارچه — شاخه داخلی sandbox/backend-integrated

نسخه دفتر سرمایه‌گذاری v2 از اجرای نمونه آموزشی جدا شده است. در حالت سرور محلی، پس از ساخت/ورود حساب **کاملاً فرضی**، در «دارایی‌های من» ابزار مشخص، خرید/فروش، مانده افتتاحیه، ثبت جریان وجه و اصلاحات را ثبت کنید. قیمت‌های ابزارهای آزمایشی مستقل‌اند؛ ارزش و سود/زیان از دفتر رمزنگاری‌شده بازسازی می‌شوند؛ ارزیابی توصیفی و پرونده تاریخچه به نسخه همان دفتر متصل‌اند.

[معماری و تحلیل شکاف](docs/instrument-portfolio-ledger-architecture.md) · [پیاده‌سازی، روش اجرا، شواهد و حدود پذیرش](docs/instrument-ledger-implementation.md).
هیچ داده واقعی مشتری/بازار، معامله، استقرار یا پذیرش تجاری مجاز نیست.

## ممیزی شش‌نقشی مشتری‌محور (SA-CR-01)
[اصلاحیه معماری و طراحی](docs/customer-architecture-review/architecture-amendment.md) · [ماتریس سناریوها](docs/customer-architecture-review/scenario-matrix.csv) · [شواهد و روش بازتولید](docs/customer-architecture-review/README.md). 414/414 آزمون منتخب، 62 چالش اجراشده (38 PASS، 24 GAP) و 10206 ترکیب مدل؛ 25 سناریوی برنامه‌ریزی‌شده هنوز اجرا نشده‌اند. هیچ تأیید انسانی، live یا گیت عملیاتی ایجاد نشده؛ پیشنهاد اصلاحیه برای تصمیم مالک، بدون تغییر runtime.

## مرز حاکم توسعه — SA-SCOPE-02
طبق دستور مالک، توسعه امکانات و داشبورد جدید متوقف؛ تمرکز فقط بر شناخت کافی تیپ مالی (نه روان‌شناسی جامع)، هویت دارایی، وضعیت، تناسب و سیاست هدف با داده معتبر بازار. [حدود تفصیلی و معیار توقف](docs/five-pillar-architecture.md#sa-scope-02). قراردادهای پیشنهادی قبل از کدنویسی تثبیت می‌شوند؛ هیچ PASS جدید یا مجوز داده واقعی ایجاد نشده است.
