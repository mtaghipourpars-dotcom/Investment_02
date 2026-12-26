# Seeking Alpha Product Teardown
**Product discovery record | Investment_02 | 2026-12-26**

## 1. Executive summary

Seeking Alpha (SA) is best understood as a **research-discovery and investment-intelligence workspace** rather than a portfolio-accounting system or broker. Its product loop is:

**Discover → Screen → Evaluate → Compare evidence → Monitor → Revisit research**

Its distinctive value comes from combining three different evidence streams on the same security:
1. A proprietary quantitative rating (Quant);
2. A community/contributor analyst rating;
3. A sell-side/Wall Street consensus rating.

Around that synthesis it offers articles, financial metrics, earnings estimates and revisions, transcripts, AI-generated summaries, an AI research/search assistant (Ask SA), screeners, portfolio tracking, and alerts.

**Investment_02 implication:** adopt the research workflow and the separation of independent evidence types, not Seeking Alpha's ratings as a black-box verdict. The product should make opportunity discovery explainable, evidence-linked, localized to Iranian market structure, and explicitly non-executing under the approved Self-directed investing model.

## 2. Evidence standard and scope

This teardown is based on Seeking Alpha's public product pages and Help Centre documentation available on 2026-12-26, plus limited public community discussion. It is not a claim of authenticated hands-on testing of paid account workflows. Where product documentation is silent, the point is labelled as an inference or validation item.

Evidence classes used:
- **Documented:** explicitly described by Seeking Alpha.
- **Inference:** product/architecture interpretation based on documented behaviour.
- **Validate:** needs hands-on trial, customer evidence, or independent measurement.

Lawful public-source research only; no private customer data, access-control bypass, or proprietary source-code inspection.

## 3. Positioning and target users

### Positioning
Seeking Alpha describes Premium as an investment research service with ratings, screeners, AI research tools, and analysis coverage across more than 4,000 stocks and ETFs. It expressly says Premium is not a stock-pick service and does not provide personalized investment advice; a separate product, Alpha Picks, is positioned for explicit stock picks. [S1][S2]

### Likely primary user segments (inference)
- Self-directed retail investors who want to find and investigate securities without building a full research stack.
- Active equity investors who compare quantitative signals with analyst narratives and market expectations.
- Income/dividend investors using dedicated dividend grades and screens.
- Research-intensive users who need earnings transcripts, revisions, news and historical rating context.
- Higher-paying/professional users who want curated analyst rankings and additional research products.

### Jobs to be done
- Find securities matching an investment thesis or set of constraints.
- Quickly identify strengths and weaknesses in a security.
- Understand whether quantitative, contributor and sell-side views agree or diverge.
- Inspect the evidence beneath a rating rather than relying only on a label.
- Monitor changes in ratings, price, news and portfolio holdings.
- Reduce the time needed to digest earnings calls and large research libraries.

## 4. Core product journeys and information architecture

### Journey A — Discover an opportunity
1. Enter through a market/theme page, predefined list, stock/ETF screener, or search.
2. Build a screen using ratings, factor grades and conventional company/market filters.
3. Save a named screen and return to it later.
4. Open a symbol page to inspect ratings, underlying metrics, estimates, valuation and analysis.
5. Compare the candidate with peers or similar securities.
6. Add it to a portfolio/watchlist and configure alerts.

**Documented:** Premium screeners support Quant, SA Analyst and Wall Street ratings, company country, sector/industry and advanced filters such as Ratings, Quants, Trading, Dividend Grades and Earnings. Screens can be saved and named. A documented customized screener can use approximately 100 criteria. [S3][S4]

### Journey B — Evaluate a security
The symbol page acts as a convergence point:
- Ratings Summary: Quant, SA Analyst and Wall Street.
- Factor grades and underlying metric drill-down.
- Rating history.
- Financial statements/metrics and valuation.
- Earnings calendar, estimates, surprises and revisions.
- News, articles, transcripts and AI-generated insights.
- Price/ratings alerts.

**Design lesson:** keep the security identity stable while allowing users to move from high-level rating to the evidence and then to source material. A rating should be an entry point, not the final screen.

### Journey C — Research a thesis
1. Search articles, news, analyst views and transcripts.
2. Compare bullish and bearish arguments.
3. Check the contributor's rating history and the price performance since publication.
4. Revisit the research through Ask SA Research History.

The platform's analyst credibility mechanism exposes rating history and price movement since publication. [S5][S6]

### Journey D — Monitor a portfolio
- Add holdings and choose custom views/columns.
- View a portfolio-level aggregate Quant/Portfolio Health score.
- Receive alerts for price, news/content and rating changes.
- Receive daily portfolio digests.
- Follow earnings dates, transcripts and material updates.

The Portfolio Health score is an aggregate of the Quant ratings of the securities held; it is not a full risk model or a substitute for holdings-level exposure analysis. [S7][S8]

## 5. Quant Ratings and Factor Grades

### Publicly documented model shape
Seeking Alpha says its Quant Ratings evaluate stocks using more than 100 metrics derived from financial statements, price performance and analysts' estimates. Metrics are compared with peers in the same sector. The result is a 1.0–5.0 score and one of Strong Sell, Sell, Hold, Buy or Strong Buy. [S9]

Five visible factors:
1. Value
2. Growth
3. Profitability
4. Momentum
5. EPS Revisions

Each factor receives a letter grade from A+ to F. The overall rating is **not** a simple average of the five grades:
- Factors have different weights.
- Poor grades can cap the overall rating at Neutral.
- The documented disqualifying thresholds are D+ or worse for Growth, Momentum and EPS Revisions, and D- or worse for Value and Profitability.
- Size and risk adjustments also affect the overall rating, although they are not represented as one of the five visible factor grades.
- Ratings are recalculated daily before market open. [S9]

Coverage caveat: one FAQ says the Quant system covers about 5,600 stocks and excludes stocks without sell-side analyst coverage because analyst estimates and revisions are key inputs; it also says it does not cover foreign-exchange-listed stocks. Treat this as a dated product coverage statement, not a permanent coverage promise. [S9]

### ETF model is different
ETF Factor Grades use a different factor set: Momentum, Expenses, Dividends, Risk and Liquidity, compared with peers in the same asset category. Do not assume the stock model applies unchanged to funds. [S10]

### What is worth adopting
- Factor decomposition, with drill-down to raw/normalized metrics.
- Peer-relative scoring, provided peer-group definition is visible and versioned.
- Rating history with explanations of what changed.
- Explicit model rules for caps/disqualifiers.
- Distinct models for different asset classes.
- Daily refresh as a product pattern only where data and market cadence justify it.

### What must not be copied blindly
- A composite rating whose weights, thresholds or hidden adjustments cannot be audited by the user.
- Peer-relative ranks without an absolute market/regime context.
- A rating that depends on sell-side analyst coverage where the local market has sparse or uneven analyst estimates.
- A single score that blends long-horizon fundamentals with short-horizon momentum without explaining the intended horizon.

**Investment_02 requirement:** every calculated score must expose (a) the underlying input metrics, (b) peer universe and as-of date, (c) data coverage and missingness, (d) factor contribution, (e) methodology/version, (f) reason for score movement, and (g) confidence/limitations. Do not silently convert missing inputs into neutral or zero.

## 6. Analyst ratings and research credibility

### Three views are distinct
- **Quant Rating:** proprietary data-driven model.
- **SA Analyst Rating:** aggregate of contributor ratings published within the past 30 days.
- **Wall Street Rating:** third-party sell-side consensus collected by Seeking Alpha. [S5][S11]

The contributor rating is required on each article and is visible with the analyst's profile and rating history. SA exposes article title and price change since publication. The Top Analysts ranking is based on risk-adjusted recommendation performance, balancing average and median returns, win rate and maximum drawdown; recent picks receive more weight, picks lose weight over time, and inactivity can reduce rank. At least four scored picks in the past year and four in five years are required. Hold is not scored but closes an open Buy/Sell call. [S5][S6]

### Product value
This is stronger than a raw analyst consensus because it gives users a way to assess the analyst's track record and inspect the underlying article.

### Failure modes / unresolved questions
- Contributor ratings are opinions and contributors may not be licensed professionals; the platform itself discloses this. [S1]
- Rating aggregation over a rolling 30-day window can create apparent consensus shifts driven by article publication cadence.
- The Top Analyst eligibility floor is relatively low for a statistically robust track record; four scored picks should not be interpreted as high confidence.
- Return measurement rules (publication-time entry price, rating-change exit, maximum one-year holding period, corporate-action adjustments) affect comparability. [S6]
- Need to test how delisted securities, stale recommendations, overlapping calls, liquidity, transaction costs, short-sale feasibility and benchmark choice affect published rankings. These are validation questions, not claims that SA mishandles them.

**Adopt:** transparent analyst track record and evidence linking.
**Localize:** contributor expertise verification, local-market disclosure requirements, and performance attribution after realistic trading costs and liquidity.
**Validate:** ranking stability and statistical significance across market regimes.

## 7. Ask Seeking Alpha and AI research

### Documented capabilities
Ask SA is described as an AI-powered search/research assistant over content available on the Seeking Alpha website. It can:
- Retrieve Quant, SA Analyst and Wall Street ratings and financial metrics.
- Run natural-language stock/ETF screens using multiple constraints.
- Search articles, news, earnings-call insights, company research, sector research and ETF research.
- Support follow-up questions.
- Store prior questions in Research History. [S12][S13][S14]

Its declared data scope includes Seeking Alpha Quant ratings, analyst ratings, articles, news, SEC filings, earnings-call transcripts and ETF/mutual-fund data. [S15]

### Explicit limitations
- It is not a financial adviser and does not provide personalized investment recommendations, speculative price targets, trading timing, portfolio-management recommendations, tax or legal advice. [S16]
- Its answers are AI-generated, not human-reviewed, and accuracy/completeness/timeliness are not guaranteed. [S13]
- It currently cannot answer questions about historic data. [S17]
- Virtual Analyst/Summary Reports use content from the Seeking Alpha site, including third-party research, Quant ratings and company reports; the AI selects research based on relevance/date and analyst ratings and does not perform independent analysis. Reports may contain errors and are not editor-reviewed. [S18][S19]

### Architectural interpretation
Ask SA is closer to **retrieval and synthesis over a closed content corpus** than an autonomous investment research agent. That distinction matters. Its value is faster access and summarization, not proof that it has independently validated an investment thesis.

### Investment_02 design
Adopt a research copilot only if it:
- Retrieves from approved, licensed and versioned sources.
- Provides source-level citations and timestamps for every material factual claim.
- Distinguishes observed facts, calculations, estimates, inferences and opinions.
- Can show contradictory evidence and missing evidence.
- Does not invent historical data; historical questions must route to a deterministic point-in-time data service.
- Preserves research snapshots and query history with user controls.
- Cannot place orders, change portfolios or promote a strategy to production.

Combine AI synthesis with deterministic analytics. The model may explain results; it must not become the source of truth for financial calculations.

## 8. Data sources, freshness and provenance

Seeking Alpha publicly identifies:
- Quodd for real-time/delayed quotes; real-time sourced from Cboe BZX and delayed from Nasdaq UTP.
- S&P Global Market Intelligence for fundamentals, estimates and Wall Street analyst ratings.
- GICS for some sector/industry classifications.
- ClariFI / S&P Global Market Intelligence for backtest data and historical ratings performance. Seeking Alpha says its own methodology is used for portfolio strategy simulations. [S20]

The same source page states that data is informational, supplied as-is, and providers do not guarantee accuracy, completeness, timeliness or availability. It also warns against copying or redistributing data without permission. [S20]

**Implications for Investment_02:**
- Data licensing is a product architecture constraint, not a late-stage legal footnote.
- Every field needs source, observation time, effective/as-of time, retrieval time, update cadence, revision history and permitted-use scope.
- Separate market price freshness from financial-statement/estimate freshness.
- Build graceful degradation when a data provider is delayed or unavailable.
- Never display a single “last updated” timestamp for a screen assembled from sources with different cadences.

## 9. Alerts, retention and portfolio integration

Documented alert categories include content/news, ratings, price, analyst and portfolio digests. Users can select email and mobile push delivery and filter by contributor articles versus Seeking Alpha news. [S8][S21]

**Adopt:** event-driven alerts attached to portfolio/watchlist context; user control over channel and category; daily digest; direct transition from alert to evidence.

**Improve for Iran:** materiality ranking, quiet hours aligned to Tehran market hours, alert deduplication, stale-data suppression, and explicit severity/urgency. Alerts should distinguish:
- Market/price event;
- Company disclosure/corporate action;
- Fund NAV/holding change;
- Model/factor/rating change;
- Research/thesis contradiction;
- Data-quality/provider event.

A rating change caused by a peer-universe revision or data correction must not look like a market event.

## 10. Commercial model and entitlements

Public US web documentation states Premium at **$299 per year** (plus applicable taxes/VAT). The US App Store listing separately showed Premium Monthly at $49 and Premium Annual at $299 at the time checked. Prices, trial terms, tax and regional availability can differ by channel and can change. [S2][S22]

Premium includes research access, Quant ratings, screeners, comparison tools, financial history/metrics, portfolio health/tracking, alerts and AI-powered reporting/Ask SA. Premium is explicitly not the same as a stock-pick subscription; Alpha Picks and other Investing Groups are separate paid offerings. [S1][S2]

### Commercial lessons
- Monetize depth, workflow efficiency and recurring monitoring—not merely a one-time report.
- Use clear feature entitlements and distinguish research tools from managed recommendations.
- Avoid pricing complexity where several add-on subscriptions are needed to complete one user job.
- For Investment_02, test a demo-first paid value proposition around Portfolio Intelligence and recurring monitoring before investing in costly integrations or a full research-content marketplace.

## 11. Public community signal (anecdotal, not representative)

A public Reddit discussion from October 2026 shows one user who found Premium's Quant ratings and some analyst articles useful but questioned Alpha Picks after a short underperforming period, specifically because it encouraged buying securities they did not understand. This is a single anecdote, not statistically representative evidence. It does illustrate a product boundary worth preserving: **research tools should improve user understanding, not substitute for it.** [S23]

## 12. Failure modes and pessimistic testing

| Failure mode | Why it matters | Required control in Investment_02 |
|---|---|---|
| Composite score hides weak factor or data defect | User trusts label, misses risk | Full factor drill-down, missing-data state, score decomposition |
| Peer-relative score looks like absolute value | A stock can rank best in a weak sector | Show absolute metrics and market/regime context alongside peer rank |
| Analyst consensus reflects publication activity | More articles can look like stronger conviction | Show count, age, dispersion, source and rolling window |
| Analyst track record is statistically thin | Rank may be noisy | Minimum sample thresholds, confidence intervals, drawdown and cost-adjusted results |
| AI summary omits counter-evidence | Confirmation bias and hallucination | Evidence citations, counter-thesis, source coverage, human-readable uncertainty |
| Historical data is not point-in-time | Backtest leakage / false validation | Immutable as-of snapshots and point-in-time data validation |
| Data vendor outage or revision | Stale/incorrect ranking or alert | Source health, freshness gates, revisions and graceful degradation |
| Alert fatigue | User disables notifications | Materiality, deduplication, user preferences and quiet hours |
| Data rights misunderstood | Legal and commercial exposure | Entitlement and licence registry at field/dataset level |
| Model drift / regime change | Ratings stop generalizing | Out-of-sample monitoring, model versioning, challenger review and kill switch |

### Backtest and performance claims
Seeking Alpha publishes historical performance for Quant Strong Buy and Strong Sell strategies, including comparisons with benchmarks. Its pages warn that past performance is no guarantee of future results. [S24][S25]

For our own validation, require:
- Point-in-time universe including delisted securities;
- No look-ahead or survivorship bias;
- Reproducible entry/exit rules and rating timestamps;
- Dividends, splits, fees, taxes, spreads, market impact and liquidity constraints;
- Benchmark chosen before testing;
- Out-of-sample and walk-forward evaluation;
- Regime, sector and market-cap breakdown;
- Turnover, capacity, drawdown, hit rate and confidence intervals;
- Published methodology and versioned results.

Do not infer that SA's public performance claims satisfy every item above; its public pages reviewed here do not disclose enough detail to verify all of them.

## 13. Iran localization matrix

| Seeking Alpha pattern | Iran reality | Investment_02 treatment |
|---|---|---|
| Sector-relative factor ratings | Sector classifications and accounting quality may be uneven; peer groups can be small | Localize taxonomy and peer universe; show sample size and peer coverage |
| Analyst EPS revisions | Sell-side estimate coverage is sparse and not consistently structured | Do not make analyst revisions a mandatory factor; use disclosure-derived estimates only where defensible |
| Financial metrics and valuation | Inflation, FX, accounting periods, restatements and nominal figures distort comparisons | Normalize units/periods; show nominal vs real; preserve original reported values and conversion assumptions |
| Price momentum | Price limits, queues, halts and thin order books distort tradable momentum | Add tradability, queue, volume and execution-probability layers; distinguish theoretical return from executable return |
| Market data feeds | TSETMC/BRSAPI availability, latency and terms differ | Build provider adapters and data-rights controls; show source/freshness/latency |
| Company filings | Codal disclosures can be revised or arrive at irregular times | Version disclosures, preserve publication and effective dates, track revisions |
| ETF grades | Local funds include fixed-income, gold, leveraged and mixed funds | Separate fund models by type; include NAV, premium/discount, liquidity, holdings freshness and distribution |
| US dollar pricing | Local willingness/ability to pay and payment rails differ | Price in local currency with inflation/FX-aware review; avoid USD assumptions |
| US market schedule | Tehran session and holidays differ | Tehran calendar/timezone and session-aware alerting |
| Personalized stock picks | Legal/regulatory exposure in Iran requires review | Research and education first; action-like/personalized recommendations remain gated |

### Local quant research design
Do not copy Value/Growth/Profitability/Momentum/EPS Revisions as a fixed five-factor recipe. Build factor families that match available local data:
- Financial quality and cash-flow quality;
- Valuation with inflation/FX and accounting caveats;
- Growth and operating trend;
- Price/volume momentum;
- Liquidity and execution probability;
- Corporate-action/disclosure/event risk;
- Fund-specific NAV, premium/discount, holdings and distribution factors.

Each factor should be independently switchable by instrument type and data coverage. A factor should be excluded or marked unavailable when its input evidence is inadequate.

## 14. Feature disposition for Investment_02

| Capability | Disposition | Rationale |
|---|---|---|
| Unified security research page | Adopt | Reduces navigation and connects evidence |
| Three-view ratings (quant/analyst/sell-side) | Combine / Localize | Preserve source separation; only use local analyst consensus if credible coverage exists |
| Five-factor Quant model | Localize / Validate | Factor taxonomy must fit Iran and asset class |
| Underlying metric drill-down | Adopt | Essential explainability |
| Quant rating history and reason for change | Adopt | Supports trust and learning |
| Custom multi-criteria screeners | Adopt | Core opportunity discovery |
| Saved screeners | Adopt | Repeatable research workflows |
| Predefined strategy screens | Adopt / Validate | Useful onboarding; must be locally meaningful and tested |
| Analyst articles/community ratings | Defer / Validate | Requires contributor quality, moderation, legal and commercial model |
| Analyst track record | Adopt / Localize | Cost/liquidity-adjusted local performance and minimum sample |
| Wall Street/sell-side consensus | Reject as direct copy | Local coverage does not map to US sell-side data ecosystem |
| Earnings estimates/revisions | Localize / Validate | Use structured local data only where coverage is reliable |
| Transcripts and AI call summaries | Adopt / Localize | Codal disclosures, board/analyst calls and issuer material where lawful and available |
| Ask SA-style research assistant | Combine | Retrieval over licensed local data plus deterministic tools and evidence citations |
| Portfolio Health aggregate Quant score | Reject as single score; Combine | Build multi-dimensional portfolio diagnostics instead of a single health label |
| Portfolio/watchlist alerts | Adopt | Recurring value and monitoring loop |
| Price/rating/news alert categories | Localize | Add queue, NAV, disclosure, corporate-action and data-quality events |
| Paid stock-pick service | Defer / Reject for initial model | Conflicts with Self-directed investing and legal gate |
| Investing Groups / paid author marketplace | Defer | High moderation, quality and commercial overhead |

## 15. Implications for the integrated Investment_02 architecture

Seeking Alpha's strongest patterns map into existing capability areas; they do not justify a new standalone product.

1. **Opportunity Research Workbench**
   - Screen builder, saved screens, candidate lists, compare, factor/metric explorer, thesis and counter-thesis.
   - Each candidate becomes a research case, not an automatic buy signal.

2. **Market & Instrument Intelligence**
   - Canonical instrument page, financial/market metrics, disclosures, estimates, valuation, fund-specific analytics and source lineage.

3. **Research & Agent Orchestration**
   - Retrieval/synthesis assistant, query planning, evidence collection, counter-evidence retrieval, bounded agents, reviewer and deterministic calculations.
   - AI output remains a draft/synthesis with citations and uncertainty.

4. **Monitoring & Alert Centre**
   - Material events and model changes linked to watchlists, portfolios and saved research.

5. **Portfolio Intelligence**
   - Portfolio context and exposure/quality diagnostics. Do not reduce it to an aggregate Quant score.

6. **Investment Memory & Learning**
   - Persist research snapshots, thesis revisions, evidence changes and subsequent outcomes.

### Proposed user flow
**Screen → Candidate → Instrument page → Evidence & counter-evidence → Research case → User decision → Watch/monitor → Review thesis.**

This is consistent with Self-directed investing: the platform improves discovery and understanding; the user retains investment decision and execution.

## 16. Executive simulation

- **CEO:** The product's value is a faster, more disciplined research decision—not a copy of a US rating brand.
- **CFO:** Licensing, data quality and ongoing research/AI costs can overwhelm the economics if the scope expands into analyst publishing and paid picks too early.
- **Engineering:** Need versioned factors, canonical instruments, deterministic calculations, reproducible point-in-time snapshots and explainable score changes.
- **Operations/Market data:** Local market microstructure must be first-class; price movement without tradability is misleading.
- **Supply/Data:** Provider rights, availability and data lineage are release gates, not procurement afterthoughts.
- **CHRO/Research quality:** Analyst/community content requires moderation and credibility controls; do not open an unbounded publishing platform in MVP.
- **Digital/Architecture:** Ask SA-like capability should be a retrieval/synthesis layer over shared domain services, not an independent data island.
- **Commitment Manager:** No broad screen/ratings launch until coverage, latency, factor validity, legal boundaries and load are demonstrated.

## 17. RACI and business rules

| Workstream | A | R | C | I |
|---|---|---|---|---|
| Product positioning and feature disposition | Product Owner/CEO | Product Lead (AI-led) | CFO, Legal, Research | All delivery roles |
| Factor definitions and methodology | Research/Product Lead | Quant Research Agent + Data Agent | Engineering, Risk Reviewer | Product Owner |
| Data licensing and provider controls | Product Owner/CEO | Data/Procurement Lead | Legal, Engineering, CFO | Product |
| Deterministic metrics and score engine | Engineering Lead | Data/Quant Engineering Agents | Research, QA | Product Owner |
| AI research assistant and safety | Engineering Lead | Agent Platform + Research Agents | Security, Legal, Research | Product Owner |
| Local market and instrument coverage | Product Lead | Market Data/Research Agents | Data, Legal, Engineering | Product Owner |
| Release and model approval | Product Owner/CEO | Release/QA Lead | Security, Research, Data, Legal | All teams |

### Non-negotiable business rules
1. Every displayed metric/rating carries source, as-of time, freshness, coverage and methodology version.
2. No missing input is silently treated as zero or neutral.
3. A factor score cannot be displayed as reliable when minimum coverage/sample requirements fail.
4. Every model change is versioned and reproducible; production model promotion requires explicit approval and validation.
5. AI may retrieve, compare and explain; it may not invent data, execute trades or autonomously change production models.
6. Research outputs must show counter-evidence and limitations.
7. No personalized action recommendation or order execution in initial release; legal review is a hard gate for any expansion.
8. Data rights and permitted use must be verified before ingestion, storage, display, export or model training.
9. Alert generation must suppress stale, duplicate and low-confidence events.
10. The system must preserve the approved cross-cutting requirements: security, privacy, tenant isolation, 1,000 concurrent users and graceful provider failure.

## 18. Open validation items

- Verify current Premium/Pro entitlements and pricing by region and channel before commercial comparison.
- Inspect live screen-builder interactions and comparison tools in a legitimate trial.
- Validate whether Ask SA citations are consistently attached at claim level and how source conflicts are presented.
- Test how portfolio score handles cash, ETFs, missing ratings and stale holdings.
- Verify current watchlist vs portfolio alert differences, delivery timing and limits.
- Obtain complete public methodology for Quant backtests and examine point-in-time universe, costs, delistings and turnover.
- Evaluate user willingness to pay for research workflow versus analyst content.
- For Iran, validate data licensing, source continuity, regulatory classification and factor coverage before any launch promise.

## 19. Final operational verdict

**[⚠️ Adopt selectively, subject to data, explainability and legal gates]**

Seeking Alpha's strongest transferable assets are:
- Multi-criteria opportunity discovery;
- Factor-level explanation and rating history;
- Separation of quantitative, contributor and sell-side viewpoints;
- Research-to-monitoring continuity;
- AI-assisted retrieval/synthesis over a bounded evidence corpus.

Do **not** adopt a black-box composite recommendation, a generic US factor recipe, an aggregate portfolio-health score as a complete risk measure, or an open-ended analyst marketplace in the initial product.

**The key product decision:** Investment_02 should combine Morningstar's portfolio diagnostics with Seeking Alpha's opportunity research and monitoring, while Sharesight's accounting ledger remains the foundation for trustworthy portfolio state. The product architecture remains integrated; these are capability patterns, not separate cloned applications.

---

## Sources

- [S1] Seeking Alpha Premium overview and disclaimers: https://seekingalpha.com/subscriptions/premium
- [S2] What is Seeking Alpha Premium? https://help.seekingalpha.com/what-is-seeking-alpha-premium
- [S3] Screeners and discovery: https://help.seekingalpha.com/premium/what-are-screeners-and-how-can-i-discover-stocks-using-them
- [S4] Customized screener filters: https://help.seekingalpha.com/premium/how-to-use-filters-to-create-a-customized-stock-screener
- [S5] SA Analyst ratings and history: https://help.seekingalpha.com/premium/what-are-sa-analysts-ratings-and-how-do-i-use-them
- [S6] Top Analyst ranking methodology: https://help.seekingalpha.com/how-are-top-analysts-picked
- [S7] Portfolio tracker features: https://help.seekingalpha.com/what-are-the-key-features-of-seeking-alphas-portfolio-tracker
- [S8] Portfolio alerts: https://help.seekingalpha.com/how-do-i-set-up-real-time-alerts-for-my-seeking-alpha-portfolio
- [S9] Quant Ratings and Factor Grades FAQ: https://help.seekingalpha.com/premium/quant-ratings-and-factor-grades-faq
- [S10] ETF Factor Grades: https://help.seekingalpha.com/premium/what-are-etf-factor-grades-and-where-can-i-find-them
- [S11] Wall Street Analyst Ratings: https://help.seekingalpha.com/premium/what-are-wall-street-analyst-ratings-on-seeking-alpha
- [S12] Ask SA overview: https://help.seekingalpha.com/what-is-ask-seeking-alpha-or-ask-sa
- [S13] Ask SA capabilities and limitations: https://help.seekingalpha.com/what-can-ask-sa-do-for-me
- [S14] Ask SA Research History: https://help.seekingalpha.com/can-i-save-ask-sa-results
- [S15] Ask SA data sources: https://help.seekingalpha.com/what-data-sources-does-ask-sa-use
- [S16] What Ask SA will not do: https://help.seekingalpha.com/what-ask-sa-wont-do
- [S17] Ask SA historical data limitation: https://help.seekingalpha.com/can-i-ask-about-historic-data
- [S18] Virtual Analyst report content: https://help.seekingalpha.com/what-content-is-the-virtual-analyst-report-based-on
- [S19] AI use in summary reports: https://help.seekingalpha.com/does-seeking-alpha-use-ai-to-generate-these-reports
- [S20] Market data sources and disclaimers: https://help.seekingalpha.com/basic/where-do-you-source-your-market-data-from
- [S21] Email alert controls: https://help.seekingalpha.com/basic/how-do-i-manage-my-email-alerts
- [S22] Premium price: https://help.seekingalpha.com/what-is-seeking-alpha-premium
- [S23] Public Reddit discussion (anecdotal): https://www.reddit.com/r/SeekingAlpha/comments/1x0qkew/my_alpha_picks_sleeve_is_down_14_since_february/
- [S24] Quant performance page: https://seekingalpha.com/performance/quant
- [S25] Quant sell ratings performance: https://about.seekingalpha.com/quant-sell-ratings/
