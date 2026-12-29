# Master Product Traceability Matrix — Recovery 1

33 capabilities; 113 acceptance scenarios. All remain NOT_ACCEPTED for operational release. Full machine-readable [matrix](master-product-traceability.json) includes individual inputs, expected outcomes, source links, data, security, revenue and dependencies.

| ID | source | selected value | Iran adaptation | implementation status | tests |
|---|---|---|---|---|---:|
| [A1](capability-specs/A-workspace.md#a1) فضای کار | Sharesight; IR06/07/26/31/35 | Consolidation without duplication | Deduplicate distinct Iranian brokerage accounts; private watchlists | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [A2](capability-specs/A-workspace.md#a2) مرور امروز | Sharesight; IR09/10/17/24/33/36 | Explain daily movement | Tehran cutoff, closed symbols, explicit unknown prices | REFERENCE_ONLY | 3 |
| [A3](capability-specs/A-workspace.md#a3) تحلیل مهمان | Morningstar; IR11 | Low-friction discovery | Iranian funds; distinguish whole weights and disclosed slice | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [B1](capability-specs/B-profile.md#b1) پروفایل توسعه‌پذیر | IR09; owner requirement | Personal context and history | Persian inputs; self-declared goals and explicit consent; never suitability score | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [C1](capability-specs/C-ledger.md#c1) ورود و تطبیق | Sharesight; IR02/34/35 | Reduce data entry and reconcile | Iran brokerage exports, Persian numerals, explicit rial/toman | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [C2](capability-specs/C-ledger.md#c2) استخراج از تصویر | IR02/43 | Reduce manual input | Persian OCR and uncertain rows; delete source image | SPECIFIED_UI_ONLY | 3 |
| [C3](capability-specs/C-ledger.md#c3) دفتر رویداد | Sharesight; IR04/08/34 | Accounting truth | Manual Iranian trade/cash records, transfer, distributions and fees | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [C4](capability-specs/C-ledger.md#c4) شناسه و واحد | Sharesight; IR05/06/07/36 | Avoid identification/units errors | Symbol aliases, gold fund vs physical, integer IRR | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [D1](capability-specs/D-portfolio-analytics.md#d1) سلامت سبد | Sharesight; IR01/03/05 | Understand concentration | IRR valuation; missing/stale quote not zero | PARTIAL_LOCAL_SYNTHETIC | 3 |
| [D2](capability-specs/D-portfolio-analytics.md#d2) عملکرد | Sharesight; IR02/04 | Separate return from contributions | Local fees and dividends; explicit method; avoid inflated return | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [D3](capability-specs/D-portfolio-analytics.md#d3) مالکیت غیرمستقیم | Morningstar; IR11/16 | See hidden ownership | Iranian fund disclosure lag, partial coverage and leverage | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [D4](capability-specs/D-portfolio-analytics.md#d4) مقایسه عملکرد | Sharesight; IR13 | Understand purchasing power | Same-period IR inflation, FX, gold benchmarks | REFERENCE_ONLY | 3 |
| [D5](capability-specs/D-portfolio-analytics.md#d5) نقدشوندگی | IR29 | Understand exit constraints | Price limits, suspension, queue and spreads; no guaranteed exit | REFERENCE_ONLY | 3 |
| [D6](capability-specs/D-portfolio-analytics.md#d6) آزمایش پوشش ریسک | IR37/38/39/40/41 | Explore hedges | Iranian option multiplier/expiry and scenario costs | REFERENCE_ONLY | 3 |
| [D7](capability-specs/D-portfolio-analytics.md#d7) مقایسه سناریو | Morningstar; IR03/11 | Compare hypothetical risk | Iran fund scenarios never alter real ledger | PARTIAL_LOCAL_SYNTHETIC | 3 |
| [E1](capability-specs/E-market-data.md#e1) کیفیت داده | IR10; benchmark provenance | Trust data | Source rights, effective/published/received date in Tehran; unknown fail closed | PARTIAL_LOCAL_SYNTHETIC | 3 |
| [E2](capability-specs/E-market-data.md#e2) شناسنامه صندوق | Morningstar; IR12/16 | Compare market vs intrinsic fund value | ETF market price vs appropriate NAV times/share classes | PARTIAL_LOCAL_SYNTHETIC | 3 |
| [E3](capability-specs/E-market-data.md#e3) کدال | Seeking Alpha; IR08/14/18/20/21 | Inspect financial evidence | Codal report/line/revision/scale | SPECIFIED_UI_ONLY | 3 |
| [E4](capability-specs/E-market-data.md#e4) تابلوی بازار | IR14/15/26/27/28/29 | Read trading environment | TSE/IFB queue, breadth, real/legal flows, closing vs last | REFERENCE_ONLY | 3 |
| [E5](capability-specs/E-market-data.md#e5) نمودار | TradingView; IR22/31/32 | Explore price history | Iranian sessions, corporate actions and adjustment | REFERENCE_ONLY | 3 |
| [E6](capability-specs/E-market-data.md#e6) ژورنال صندوق اهرمی | Owner hypothesis | Understand leveraged fund changes | Track disclosures for موج/اهرم etc.; weight change is not trade | SPECIFIED_UI_ONLY | 3 |
| [E7](capability-specs/E-market-data.md#e7) ردیابی بازنگری | IR01/02/11; reference methodology | Reproduce data known at decision time | Keep Iranian corrected filings and as-of/known-at separately | PARTIAL_LOCAL_SYNTHETIC | 3 |
| [F1](capability-specs/F-research.md#f1) مقایسه صندوق | Morningstar; IR11/12/13 | Choose comparable funds | Iran fund classes, period/fees/liquidity and overlap | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [F2](capability-specs/F-research.md#f2) غربال شخصی | TradingView; IR11/15/16/19/22/27 | Discover user-defined matches | Local filters and three-state unknown | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [F3](capability-specs/F-research.md#f3) رصد روایت | Seeking Alpha; IR23/24/25 | Reduce duplicated narratives | Persian news, distinguish independent sources | REFERENCE_ONLY | 3 |
| [F4](capability-specs/F-research.md#f4) بازپخش تاریخی | TradingView; IR30/37 | Test hypotheses without hindsight | As-known time, queues, suspended symbols, costs | SPECIFIED_UI_ONLY | 4 |
| [G1](capability-specs/G-monitoring.md#g1) هشدار کاربر | TradingView; IR02/40/43 | Reduce constant screen watching | Tehran time, consented channels, stale silence | REFERENCE_ONLY | 4 |
| [G2](capability-specs/G-monitoring.md#g2) اثر افشا | IR20/21; Seeking Alpha | Connect disclosures to holdings | Codal revision impact through direct and fund paths | REFERENCE_ONLY | 3 |
| [H1](capability-specs/H-decision-memory.md#h1) پرونده تصمیم | Seeking Alpha; IR39/42 | Preserve rationale, counterevidence | Persian thesis, no-action, immutable profile/evidence version | PARTIAL_LOCAL_SYNTHETIC | 4 |
| [H2](capability-specs/H-decision-memory.md#h2) مرور نتیجه | IR43 | Learn from outcomes | Horizon/calendar, denominator/sample and missing prices | REFERENCE_ONLY | 3 |
| [I1](capability-specs/I-guidance.md#i1) توضیح در محل | IR17/33 | Explain metrics in context | Persian example, units and limitations | SPECIFIED_UI_ONLY | 3 |
| [J1](capability-specs/J-subscription.md#j1) اشتراک | Sharesight; Morningstar; IR01/26/42 | Sustainable subscription | Toman displayed, exact IRR checkout, no custody | PARTIAL_LOCAL_SYNTHETIC | 3 |
| [K1](capability-specs/K-research-agent.md#k1) تحلیل مستند | Seeking Alpha; IR03/18/23 | Explain evidence and counterarguments | Persian grounded analysis, abstention and citations | SPECIFIED_UI_ONLY | 4 |
