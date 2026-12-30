# Task02.1 — market data qualification / historical research evidence

Evidence date: 2026-12-30 (Asia/Tehran). Scope: manual bank balances, Iranian domestic 18K gold per gram, full Imami coin, and free-market US dollar banknotes. No trade execution, advice, scraping, or live feed activation.

## Source decisions

| Market | Candidate A | Candidate B | Alternative |
|---|---|---|---|
| Gold 18K | AlanChand domestic 18K, IRR/g | TGJU geram18, IRR/g | Navasan 18ayar |
| Full Imami coin | AlanChand, IRR/coin | TGJU sekee, confirm exact type/unit and side | Navasan sekkeh |
| Free-market USD | AlanChand market exchange shop rates, IRR/USD | TGJU price_dollar_rl free-market banknotes, IRR/USD | Bonbast buy/sell in toman; Navasan Tehran bid/ask |
| Bank deposit | Human-entered balance and optional account label, date and correction | None required | No bank connection or generic deposit quote |

Distinct provider organizations are candidates, not proof of independent upstream observation. Require contractual permission, method and side, market/instrument identity, timezone, update calendar, stale TTL, declared primary/secondary, measured reliability and source-disagreement policy before activation. A candidate is not a fallback production feed. No published search figure is a live quote.

## Authorized historical acquisition

AlanChand's published [Terms/privacy and licensing](https://alanchand.com/en/privacy) distinguish daily historical data (including historical CSV, charts and quoted figures) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with attribution and link, from live prices for licensed API access. Its [methodology](https://alanchand.com/en/methodology) describes Tehran-time updates generally at five-minute intervals and daily closing archive at 23:55 Tehran; historic price dates and units must be interpreted according to that method, not as intraday observations. Source pages in English label IRR; Persian pages often label toman. Do not automate page scraping; use explicit published CSV download control for historical acquisition and licensed API for automated data access.

The web search tool located public archive pages and their official CSV links; opening CSV links through search produced an inaccessible result. Subsequently the cloud Chrome browser directly loaded the archive pages and used their visible "Full daily history (CSV)" controls. All three downloads succeeded on 2026-12-30. Raw downloads were inspected as CSV and SHA-256 hashed, not reconstructed from webpage text. Browser displayed source update times of 13:55 Tehran for 18K and 14:00 Tehran for coin/USD on 2026-12-30; those live page times are not acquisition times for daily rows and not evidence for live-feed permission.

**Attribution for all derived data:** AlanChand (https://alanchand.com/), daily historical price archive, retrieved 2026-12-30, CC BY 4.0, processed/filtered by Investment_02. Use the per-series links below and preserve the original source date, units, calculated flag, license, and transformations. No redistribution of live rates.

| Source series | Official CSV/download link | Data rows | Coverage | Raw SHA-256 |
|---|---|---:|---|---|
| 18K | https://alanchand.com/en/gold-price/archive/18ayar/csv | 5,375 | 2008-01-23 to 2026-12-29 | f20d837c52fd9f03e7c35f5edf737ca008d24f85acd8437f725e727d0e2a7054 |
| Full Imami | https://alanchand.com/en/gold-price/archive/sekkeh/csv | 5,663 | 2008-01-23 to 2026-12-29 | affbb7086585c5f2d201c67c28ad806d88c3e275e307f1cc1a6648e7d9c3c0ba |
| USD | https://alanchand.com/en/currencies-price/archive/usd/csv | 5,887 | 2008-01-23 to 2026-12-29 | bda827b71519a9b869d173a8412e6104ef9b637804196c0f9a09232ccb1d2dd0 |

Validation of source files: unique dates, positive integer values; 18K and coin columns date,price_irr,note, USD date,price_irr. Source labels 484 gold records and 59 coin records throughout full archive as "calculated"; no note column exists in USD, so missing flag must not be interpreted as certification. 2026-03-01 through 2026-12-29 inclusive (304 calendar days): gold 301 rows, 27 calculated, 274 unflagged; coin 301 rows, 31 calculated, 270 unflagged; USD 304 rows. "Unflagged" likewise does not establish that each is an independent market transaction. Never fill gaps silently or treat modeled dates as observed quotes. This is one provider's research series, not two-source live qualification. Historical functional/backtest validation can use these permitted daily records under strict date cutoffs and exclusion of flagged rows, with all limitations stated; it cannot establish predictive ability or upstream independence.

## Additional source evidence and rights

- TGJU [18K archive](https://www.tgju.org/profile/geram18/history), [annual charts](https://www.tgju.org/profile/geram18/charts-data/history), [coin](https://www.tgju.org/profile/sekee), [free-market USD history](https://english.tgju.org/profile/price_dollar_rl/history). Public historical-page search index examples only; production commercial ingestion/redistribution rights not established. No reliable API contract obtained.
- Bonbast [archive](https://www.bonbast.com/archive) labels sell/buy FX rates in toman; [disclaimer](https://www.bonbast.com/disclaimer) restricts competing products, bulk data and redistribution. Paid closed-platform conditions do not establish authorization for Investment_02; do not ingest or republish beyond individual research references.
- Navasan [official API guide](https://www.navasan.tech/webserviceguide/) lists 18ayar, sekkeh, Tehran USD buy/sell, historical OHLC range query, timestamps and Jalali dates; [API introduction](https://www.navasan.tech/en/api) advertises finite usage tiers including 120 calls/month. API key, production reuse permission, history availability, actual observations and independence unverified.
- For gold and USD, a central bank official rate that does not represent the free market is not a substitute. Retail price and sell-back price differ; no mixing coin types, banknotes/remittances, gold finenesses, bids/asks or uncertain market definitions.

## Research-only indexed examples (not model inputs, reference values or qualified production observations)

All examples accessed via public search index on 2026-12-30. Daily dates are source labels only, not simultaneous samples. Exact timestamps unknown except stated AlanChand daily-close methodology. Preserve unit and series semantics.

| Candidate / instrument | Source date | Source value | Type |
|---|---|---:|---|
| TGJU 18K | 2026-12-20 | 248,384,000 IRR/g | indexed daily close |
| TGJU coin | 2026-12-19 | 2,516,600,000 (source display, exact unit/type pending) | indexed close |
| TGJU USD | 2026-12-28 | 2,895,000 IRR/USD | indexed free-market close |
| AlanChand 18K | 2026-12-29 | 25,266,630 toman/g | indexed close; archive CSV 252,666,300 IRR/g |
| AlanChand USD | 2026-12-29 | 293,100 toman/USD | indexed close; archive CSV 2,931,000 IRR/USD |
| AlanChand USD | 2026-12-28 | 292,700 toman/USD | indexed daily close |
| AlanChand Imami coin | 2026-10-01 | 2,610,000,000 IRR/coin | indexed close |
| AlanChand Imami coin | 2026-10-31 | 2,600,000,000 IRR/coin | indexed close |
| Bonbast USD | 2026-12-28 | sell 287,300 / buy 287,100 toman/USD | indexed archived bid/ask |

The USD numbers on 2026-12-28 are not synchronized by side/timestamp; no compliant discrepancy rate or consensus price can be derived from them. Never average stale/unknown data to hide differences.

## Acceptance gate impact

- G04 remains BLOCKED: two distinct potential providers identified per market but upstream independence, commercial live permission, authenticated/reliably timestamped observations, actual seven-day eligible polling and qualified secondary fallback not demonstrated. Seven consecutive actual calendar days scheduled; score valid, fresh, authorized, comparable observations / eligible scheduled polls, >=95%. Predefine holidays/session calendar; don't retrospectively remove missed polls or count stale cache hits as fresh observations. One browser retrieval is not seven-day history.
- G05 historical evidence: explicit authorized one-provider source series acquired; actual backtest validity depends on no-lookahead horizon, 90-day warm-up and >=6-month evaluation, invalid/missing/flagged dates handled without lookahead, and independent acceptance review. No production-readiness or investment-performance inference from availability of these CSVs.
- G07 data rights: historical AlanChand CC BY 4.0 scope documented, live-commercial permissions still BLOCKED. Other providers not licensed by this work.
- Bank: manual source is a user's dated declaration; no generalized bank rate used to infer valuation, no ingestion of credentials, no payment or bank integration.
