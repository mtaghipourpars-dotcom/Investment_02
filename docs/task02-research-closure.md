# Task02 continuation — actual independent-path research (not operational approval)
Parent 9ff43816be251f88992252daf5a60468701162b9. Date 2026-12-30. Prior gate criteria and archive preserved. Research only; production feed remains disabled.

## New actual source path
- NerkhAra [API and terms](https://nerkhara.com/en/api/) explicitly permits commercial use by its publisher with attribution, link and data timestamp; [method](https://nerkhara.com/en/methodology/) describes TGJU/Bonbast free-market inputs. API is keyless, refresh 10 minutes; research requests within limits. This is a material alternative to key-required candidates, not verification of the full chain of rights or distinct upstream market evidence. No claim that two contributing sources reported by API are two separately authenticated provider observations.
- Actual HTTPS requests received 200 for gold-18k, coin-emami and usd. Raw text SHA-256, server headers subset, actual UTC receive time, timestamp, explicit IRT->IRR conversion and age were captured in [initial-capture.json](../task02/research-evidence/initial-capture.json). Three of three met the *research* freshness bound (15 minutes, not pre-approved G04 polling bound); approximately 7m49s–7m56s old on arrival. No quote is production-qualified.
- EZRate [API](https://ezrate.me/en/api) and [API terms](https://ezrate.me/en/legal/api) describe a potentially distinct collection methodology and an account/key; caching/attribution conditions and raw resale restriction apply. No credentials obtained; no account impersonation or purchase. Iran Market [data terms](https://iran-market.github.io/docs/) explicitly pass through original provider rights; [PriceDB](https://github.com/margani/pricedb) reads TGJU, so neither counts as independent of NerkhAra. 
- Prior AlanChand archive retained byte-for-byte; no automated live scraping. No data-service signup, contact, payment or legal acceptance on behalf of owner.

## Empirical challenge to the thermometer
Actual NerkhAra historical CSV responses for all three series were downloaded twice, matching SHA-256 each time. 3,747 gold, 3,753 coin, 3,748 usd rows compared against AlanChand daily history over prior evaluation window 2026-06-29 to 2026-12-29. Both providers use published daily data; same date is not necessarily same pricing instant. Differences normalized as |other-base|/base:
| Market | Matched days | Median absolute difference % | P95 difference % | Max difference % |
|---|---:|---:|---:|---:|
| Gold 18K | 184 | 0.471 | 2.006 | 4.496 |
| Emami coin | 184 | 0.277 | 1.343 | 3.160 |
| USD | 184 | 0.426 | 1.542 | 2.079 |

No days above 5% for any series. This does not establish accuracy: no ground-truth trade observations or independence verified. For the existing provisional 25th/75th prior-90-day percentile thresholds, **81/184 days disagree in categorical thermometer output**, i.e., 44.02% of the matched period. Only 103/184 agree (42 high, 42 balanced, 19 low). Increasing required samples from 60 to 75 did not resolve disagreement. 20th/80th and 30th/70th sensitivity yielded 67 and 71 disagreements respectively; do not select a threshold after the fact to claim acceptance. No reclassification of the approved gate. A fail-closed research policy now emits UNKNOWN_SOURCE_DISAGREEMENT on conflict, UNKNOWN_MISSING on absent/invalid output; neutral Persian candidate text «منابع در توصیف این وضعیت هم‌نظر نیستند؛ نتیجه نامشخص است» (not legal-approved). Do not expose a high/low action signal or silently average classifications. Research guard is not a production decision rule. No historical point-in-time editions proved. Coin metal-only proxy remains provisional; [reported official spokesperson specifications](https://nournews.ir/fa/news/171531/) corroborate the prior 8.136g/900 fineness assumption, not authoritative certification of every quoted instrument.

The [comparison confirmation](../task02/research-evidence/archive-comparison-confirmation.json) includes raw response metadata/digests, statistics and sensitivity. Private raw checkpoint Investment_02_Task02_NerkhAra_Research_2026-12-30.zip is retained in owner Library; no bulk re-publication in public repo before upstream verification. Actual bytes re-downloaded matched the initial hashes, checkpoint validated. Replay from extracted private files (outside repo) using command below produces exact report. No original known-at editions created.

## Repeatability
From task02:
    python3 research_capture.py capture research-evidence/new-capture.json
    python3 research_capture.py compare /tmp/new-comparison.json --private-archive-dir /tmp/private-data
    python3 research_capture.py compare /tmp/replay.json --private-archive-dir /tmp/extracted-checkpoint --replay-manifest /tmp/extracted-checkpoint/MANIFEST.json
    python3 -m unittest discover -v
Paths must be new; no overwrite. Retain dated receipts; independent assessment of provenance, actual eligible schedule and comparable definition still required. Research capture fails closed on unknown identity/unit/stale data, future timestamps and network failure. No private customer data is accepted by research capture. 

## Legal and customer follow-up
Secondary law reproductions checked: [law text](https://www.ekhtebar.ir/قانون-بازار-اوراق-بهادار-جمهوري-اسلام/) and [Article 1](https://ibahoosham.ir/divanlaw/law/dvn2-30662). Article 1 definition of investment adviser concerns advice on securities transactions; financial information processing is separately listed among financial institutions. These references are not an authoritative current regulator determination or a legal opinion. Preserve original inquiry; expressly ask whether source-based descriptive summaries, disagreement display, user-controlled alert thresholds, name and subscription model fall within regulated activities. No claim that informational copy itself establishes exemption. No public/paying launch. Authorization for representative and regulated determination absent, draft not sent. Customer research requires actual consent and 10 distinct people, not synthetic personas or agents; zero interviews evidenced. Existing questionnaire and workbench ready, no personal-data collection.

## Final status
G04 partial actual one-source research; no actual seven-day completed window or 2 independent authorized providers. G05 materially advanced but disagreement shows unresolved model validity and point-in-time limitations. G06 blocked pending actual human participants. G07 source-publisher permission now documented for NerkhAra, downstream rights chain open. G08 written regulator/qualified legal determination absent. G09 existing local security tests passed, real environment remains unverified. No waivers. Task02 NOT PASSED; public launch and Task03 remain gated.

## Bounded follow-through activated
A seven-occurrence daily research-capture automation was created and confirmed active, starting 2026-12-31, Asia/Tehran (around midday; flexible scheduling). It will attempt one actual research capture per day, write date-keyed evidence to task02/research-evidence/daily/ without overwrites, retain actual errors and report after the seventh run. This does not constitute a frozen G04 eligible-poll schedule, and no run or response has yet occurred. No new public feature, purchase, or gate waiver. Actual successful and failed future runs must be inspected; cancel after the bounded recurrence if necessary.

## شاهد پژوهشی دوم در برش مرورگر
در ۲۰۲۶-۱۲-۳۰ درخواست‌های واقعی مجدد NerkhAra (سه بازار) با HTTP 200 و RESEARCH_VALID ثبت شدند: [task03-browser-followup.json](../task02/research-evidence/task03-browser-followup.json). دو نوبت قابل بازخوانی در یک روز، هنوز استقلال، G04 و حقوق کامل را اثبات نمی‌کند. داده خام پژوهشی وارد UI نمونه یا تاریخچه عمومی نشده است.
