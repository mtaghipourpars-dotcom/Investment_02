# Morningstar Investor Product Teardown — v0.1
Date: 2026-12-26
Status: Evidence-backed public-product research; no claim of full hands-on account validation.

## 1. Executive assessment
Morningstar Investor is an integrated investment-research and portfolio-diagnostics workspace. Its product strength connects Find (idea lists, screeners, ratings and research), Evaluate (valuation, analyst views, comparisons and custom data views), and Monitor (portfolio tracking, allocation, risk, overlap and alerts).

Its signature portfolio capability is not a simple allocation chart. Portfolio X-Ray classifies direct and indirect holdings and compares exposure with a selected benchmark; Stock Intersection aggregates underlying company exposure across funds and direct securities. These diagnostics connect to portfolio review and potential rebalancing.

For Investment_02, the transferable lesson is: portfolio intelligence must look through wrappers (funds/ETFs) to economic exposures underneath, but every look-through result must disclose source date, coverage and unclassified residual. A persuasive chart without data freshness and coverage controls can create false confidence.

Evidence labels: Confirmed = explicitly stated in official documentation; Inference = product/architecture interpretation; Validate = requires live account walkthrough or further methodology/user testing.

## 2. Positioning, target users and jobs-to-be-done

### Confirmed positioning
Morningstar describes Investor as a service to discover opportunities, evaluate investments and build a stronger long-term portfolio. Its subscription includes pre-built investment idea lists, screeners, editorial reporting, ratings/valuation metrics, analyst research, comparison/watchlists, portfolio analysis and tracking, allocation/diversification assessment, email notifications and target-price alerts. The public product flow is framed as Find → Evaluate → Monitor.

### Inferred primary users
- Self-directed investors who want independent research and portfolio diagnostics.
- Investors with multiple funds/ETFs who need to understand underlying exposure.
- Long-term investors comparing current portfolio construction with a target or benchmark.
- Investors screening and comparing securities using valuation, quality, risk and performance fields.

### Jobs-to-be-done
1. Find candidate investments without manually inspecting the entire universe.
2. Decide whether a candidate merits further research using valuation, quality, risk and analyst evidence.
3. Understand what the current portfolio actually owns, including indirect holdings inside funds.
4. Detect concentration and overlap hidden by multiple fund wrappers.
5. Compare actual exposure with a benchmark or target allocation.
6. Review portfolio performance using both total/holding return and personal return.
7. Track material changes to holdings and watchlists.

### Investment_02 implication
Connect Opportunity Research to Portfolio Intelligence. A candidate should not be evaluated only as an isolated ticker: the user should be able to ask what adding it would do to existing concentration, overlap, sector/style exposure and portfolio risk.

## 3. Portfolio creation and data-ingestion model

### Confirmed input modes
Morningstar Investor documents three distinct ways to populate a portfolio:
- Manually add holdings and transaction details.
- Import holdings from files.
- Link an account at a financial institution or brokerage.

Manual/imported holdings can capture transaction information, cost basis, performance and gain/loss analysis. Linked accounts are designed for lighter tracking of current balances and overall allocation; linked account holdings do not include cost basis and are not compatible with portfolio-level performance charting.

### File import
The current Import Holdings workflow accepts PNG, JPG/JPEG, PDF, XLSX, CSV and TXT. Expected data includes ticker/security name, quantity and preferably cost basis. Users can review and correct extracted quantities and cost bases before confirming.

Important documented caveats:
- Imported holdings are added as new holdings.
- The import assigns today's date to the holding initially; users may correct it afterwards.
- Existing holdings are not updated/replaced. If the import contains a holding already present, it can create a duplicate position.
- If cost basis is absent, current market price is applied as purchase price, which may reduce accuracy of performance analysis.
- The workflow is recommended on desktop for best results.

### Product insight: three modes are not equivalent
A linked account gives current-position visibility but not the same historical analytical depth as a transaction-level portfolio. Importing a statement creates editable holdings, but import semantics can create duplicates and misleading acquisition dates unless reviewed.

### Investment_02 implications
- Distinguish Position Snapshot from Transaction Ledger in the domain model and UI.
- Display data completeness explicitly: balance-only, cost-basis-known, transaction-history-complete, reconciled.
- Do not silently convert unknown cost basis into a real historical cost. If a default is necessary, label it and qualify performance outputs.
- Make import matching/upsert/duplicate review explicit. Do not copy duplicate-prone semantics.
- Preserve source document, extraction output, user corrections and confirmation history.
- File import must not post directly to the authoritative ledger without validation.

## 4. Portfolio model, holdings and custom views

### Confirmed
- Users can create multiple portfolios; current Help Centre material documents up to 25 portfolios.
- Portfolios may represent goals or purposes.
- Holdings can be added manually as stocks, funds, cash, ETFs, indices and bonds, with documented limitations for individual bonds in the import feature.
- Holdings tab offers pre-populated views such as Portfolio Summary and Gain/Loss.
- Users can create custom views by choosing data points, filters and column order.
- A custom view can show blank cells when selected metrics do not apply to a holding type.

### Inference: conceptual entities
- User
- Portfolio / investment goal
- Account connection
- Position snapshot
- Transaction / holding history
- Security master
- Fund / ETF
- Underlying fund constituent
- Benchmark
- Custom view definition
- Watchlist
- Target price / alert
- Portfolio scenario / duplicate
- Classification and source-date metadata

This is a conceptual product reconstruction, not Morningstar's internal database schema.

### Investment_02 implications
- Maintain separate user-defined portfolios/goals and real-world brokerage accounts.
- One instrument may appear in multiple portfolios/accounts and must not be globally deduplicated at holding level.
- Custom views are valuable, but explain “not applicable”, “not covered” and “data unavailable” separately.
- Support saved analysis layouts for repeated reviews, not just arbitrary table customization.

## 5. Portfolio X-Ray: core diagnostic engine

### Confirmed X-Ray views
Morningstar's current help page describes Asset Class, Stock Sector, World Regions, Fees and Expenses, Stock Stats, Equity Style Box and Fixed-Income Style Box.

For each X-Ray view, the Holdings Breakdown table shows how each security contributes to the total and identifies holdings driving overweight or underweight exposure relative to a selected benchmark. The user selects a benchmark, from more aggressive stock-heavy mixes to more conservative bond/cash-heavy mixes.

### Analytical dimensions
- Asset class: allocation across stocks, bonds, cash, other and unclassified exposure.
- Stock sectors: sector concentration; current help page refers to 12 sectors while older methodology material describes 11 industry sectors grouped into cyclical, sensitive and defensive super-sectors. Treat taxonomy/version as data metadata rather than hard-coded assumptions.
- World regions: geographic exposure of stock positions.
- Fees and expenses: holding-level fees and weighted average expense ratio for the overall portfolio.
- Stock stats: valuation and financial ratios such as price/book and price/earnings.
- Equity Style Box: exposure by market capitalisation (large/mid/small) and value/blend/growth.
- Fixed-Income Style Box: exposure by interest-rate sensitivity/duration and credit quality.

### Look-through logic
Morningstar states that it analyses the portfolio of each mutual fund to classify underlying stock, bond and cash positions into asset class, sector, region and style. Aggregate portfolio style can reflect both directly held securities and securities held indirectly through managed products.

### Important limits
- Some holdings may remain “Not Classified” due to missing or unavailable classification data.
- Fixed-income style describes only the bond portion; it does not cover cash, stocks or unclassified holdings.
- Fixed-income style calculations depend on credit-quality and duration data. A methodology paper describes a 90% asset-weight coverage threshold in its specified context; do not generalize that threshold to every current Investor view without confirming applicable methodology.
- Holdings Breakdown is not available for every X-Ray view; Morningstar's release note specifically excluded Fixed-Income Style from the new breakdown at that time.

### Investment_02 implications
Adopt the diagnostic pattern, not necessarily Morningstar's exact classifications:
1. Build an exposure graph from portfolio → fund/ETF → underlying security.
2. Weight each underlying exposure by portfolio position size and fund constituent weight.
3. Aggregate by issuer, sector, asset class, industry, geography and other relevant dimensions.
4. Preserve as-of date, source, coverage ratio, unclassified weight and stale-data status at every level.
5. Compare with user target allocation or a meaningful local benchmark.
6. Drill down from aggregate overweight to exact holdings and source disclosures.

Do not label look-through output “actual current exposure” when underlying fund holdings are stale or incomplete.

## 6. Stock Intersection: hidden concentration across funds

### Confirmed
Stock Intersection is particularly useful for portfolios containing mutual funds or ETFs. The current Investor Help Centre describes a table of the top 50 stocks concentrated in an individual portfolio, identifying overlap and over-concentration. Its example explains how the same company contributes to total portfolio weight through two funds.

### Inferred calculation
For a company, total look-through exposure can be conceptualized as:

Direct company weight + sum of (portfolio weight of each fund × company weight inside that fund).

This is an explanatory conceptual formula, not a claim about Morningstar's exact proprietary implementation.

### Critical data freshness risk
An older official Morningstar enterprise Stock Intersection report explains that fund constituent disclosures may be delayed: funds may report only twice yearly and can have up to two months to publish. That report says underlying holdings can therefore be up to eight months old at publication. This is evidence of a structural risk in look-through analysis, not proof that every current Investor fund record has that exact age.

### Investment_02 implications
- Treat fund look-through as dated evidence, not a live feed.
- Show constituent date for every fund contributing to a company exposure.
- Calculate a weighted freshness/confidence indicator for aggregated company exposure.
- Show direct and indirect exposure separately, then combined.
- If fund holdings are unavailable, do not assume zero exposure; show “unknown / not covered”.
- For Iranian funds, Codal disclosures and fund websites may have differing publication frequency and completeness; stale composition should visibly reduce confidence.

## 7. Rebalancing and decision support

### Confirmed
Morningstar's rebalancing guidance uses X-Ray Holdings Breakdown to compare current exposure against benchmarks or target levels for asset class, sectors, regions and style. The system analyses fund holdings to classify underlying exposures and helps identify securities contributing to overweight/underweight areas.

### Inference
The workflow is diagnostic-first: identify a gap → identify holdings creating it → consider which holdings might address it → evaluate candidate changes.

### Investment_02 implications
Adopt “what-if before action” scenarios. Show projected portfolio composition after a hypothetical addition or reduction. Never silently turn a diagnostic into an order or personalized instruction. In the Self-directed investing model, the user retains decision and execution.

## 8. Performance charting: total return versus personal return

### Confirmed
Morningstar documents two distinct measures:
- Total return: theoretical performance of holdings over a period, accounting for start/end values and distributions.
- Personal return: investor-specific return that also accounts for capital added to or withdrawn from the portfolio.

The current Investor Performance Charting Help Centre says performance charting requires exact transaction information (when holdings were bought/sold and at what price). Manually added holdings have this information and are eligible; linked accounts do not include the required transaction data and are not compatible with portfolio performance charting.

Morningstar also documents calendar-year and monthly return views and selected index benchmarking.

### Important calculation distinction
Morningstar's general total-return documentation varies by security type:
- Stock return includes adjusted price change and dividends, with dividends treated as a cash payout at period end rather than reinvested in that specific stock total-return display.
- Mutual fund total return assumes reinvestment of income and capital-gain distributions using actual reinvestment NAV.
- ETF/closed-end fund return assumes reinvestment of distributions using market-price changes.
- Returns over one year are annualized in the documented context.

Do not assume one identical return algorithm across every security type or report.

### Investment_02 implications
- Distinguish investor-experienced return from instrument/strategy return.
- Make cash-flow availability a prerequisite for personal return.
- Avoid presenting personal return for balance-only linked/snapshot data.
- State reinvestment assumptions and treatment of dividends/distributions by asset type.
- Use explicit method/version metadata and test fixtures.

## 9. Research-to-portfolio workflow integration

### Confirmed
Morningstar subscription content combines Best Investment lists and screeners, ratings/valuation metrics and analyst reports, Compare and Watchlist tools, portfolio analyzer/tracking, and email notifications/target-price alerts.

The public product page demonstrates screener filters, comparison, portfolio holdings, X-Ray, overlap notices, watchlists and target-price alerts in one connected product experience.

### Inferred journey
Find a candidate → screen → inspect security report and analyst evidence → compare alternatives → add to watchlist → assess effect on current portfolio → monitor price/rating/research changes.

### Investment_02 implications
This is the most strategically important connection to the integrated product architecture. Opportunity Research and Portfolio Intelligence should not be separate products. A candidate research case should reference user portfolio context, while maintaining clear boundaries between general research and personalized investment advice.

## 10. Alerts, watchlists and retention

### Confirmed
Morningstar lists email notifications and target-price alerts among subscription features. Its public walkthrough shows alerts for price reaching a target and notifications when a new analyst note is published, as well as alerts when price, ratings or analyst views change.

### Investment_02 implications
Adopt configurable event-based monitoring:
- Price/valuation threshold.
- Rating or model change, if validated models exist.
- Fund composition/NAV/distribution disclosure update.
- Material portfolio concentration or risk change.
- Research thesis invalidation evidence.
Alerts should include triggering evidence, timestamp, freshness and link to the relevant holding/research case.

## 11. Pricing, entitlements and onboarding

### Confirmed snapshot
The current public US page shows a 7-day free trial that automatically renews unless cancelled, and a public price snapshot of USD 249 billed annually or USD 34.95 monthly. Prices and promotions may change; this is not a universal price across regions.

The subscription combines research, data, screeners, portfolio analysis and monitoring rather than charging only for portfolio count.

### Investment_02 implications
- Avoid copying exact price/plan structure.
- Test willingness to pay around a recurring workflow: portfolio review, evidence-based opportunity research and meaningful monitoring.
- Entitlements should be configurable and enforced server-side.
- Demo-first validation should test whether users value the integrated loop, not merely a standalone X-Ray-like chart.

## 12. Limitations and failure modes

1. Linked accounts lack cost basis/transaction detail for the same performance depth as manually maintained portfolios.
2. Imported holdings can be duplicated because imports add new positions rather than updating existing ones.
3. Imported holdings initially receive today's date; users must correct dates where needed.
4. Missing cost basis may default to current price and reduce historical performance accuracy.
5. X-Ray classifications can be unavailable, leaving unclassified exposure.
6. Fund look-through is only as current as underlying fund disclosure; stale holdings can misstate current exposure.
7. Stock Intersection's top-50 display is a useful shortlist, not necessarily a complete disclosure of every underlying holding.
8. Fixed-income style analysis covers bond exposure, not the entire portfolio risk profile.
9. A style box is a classification, not a complete risk model; duration and credit quality do not cover liquidity, inflation, currency, default correlation or market microstructure.
10. Custom views can display blank fields when metrics do not apply to all holding types.
11. Performance calculations differ by instrument type and require correct transaction/cash-flow data.
12. Benchmark selection can mislead if the benchmark does not match the user's objective, currency, risk or investable universe.

## 13. Iran localization matrix

| Morningstar capability | Iran-specific adaptation | Critical control |
|---|---|---|
| Asset-class allocation | Stocks, fixed-income funds, gold funds, leveraged funds, commodity funds, cash, FX and user-defined assets | Classification rules and source |
| Sector exposure | TSE/IFB industry and issuer taxonomy | Versioned sector mapping |
| Look-through | Fund composition from Codal/fund disclosures | Report date, freshness, missing holdings |
| Stock Intersection | Direct stock + indirect fund exposure | Do not infer missing constituents as zero |
| Equity Style Box | Local market-cap tiers and value/growth proxies, if data supports them | Avoid importing US definitions uncritically |
| Fixed-income style | Duration, maturity, credit/liquidity proxy for local fixed-income funds | Data availability and methodology limitations |
| Fees & expenses | Management fees, performance fees and other fund costs from prospectuses/disclosures | Distinguish disclosed fees from realized investor costs |
| Benchmark | Relevant TSE/industry indices, gold/fixed-income alternatives and user-defined benchmarks | Currency, period and investability alignment |
| Performance | Total return, personal return, nominal/real return and cash-flow effects | Transaction completeness and CPI provenance |
| Rebalance scenario | Hypothetical allocations under Iran market constraints | Liquidity, price limits, queues and trading costs |
| Alerts | Price, NAV, premium/discount, fund composition, disclosure and risk events | Provider outage and stale-data handling |

## 14. Feature disposition for Investment_02

| Capability/pattern | Disposition | Reason |
|---|---|---|
| Find → Evaluate → Monitor connected journey | Adopt | Fits integrated product direction |
| Portfolio X-Ray concept | Adopt/Localize | High-value diagnostics for actual exposures |
| Holdings Breakdown by source security | Adopt | Explainability and drill-down |
| Benchmark-relative overweight/underweight | Adopt/Localize | Useful if benchmark is relevant and configurable |
| Stock Intersection / fund look-through | Adopt/Validate | Strong differentiation, but local disclosure freshness is a constraint |
| Equity Style Box | Localize/Validate | Requires robust local classification and valuation data |
| Fixed-Income Style Box | Validate/Localize | Requires duration/credit/liquidity inputs not uniformly available |
| Weighted expense ratio | Adopt/Localize | Useful for fund cost transparency |
| Custom views | Adopt | Repeated investor workflows differ |
| Total vs personal return | Adopt/Combine | Different analytical questions |
| File import with review | Adopt/Improve | Do not inherit duplicate-prone semantics |
| Linked balance-only accounts | Defer/Localize | Local provider availability and security risk |
| Target-price alerts | Adopt | User-defined monitoring |
| Analyst-rating change alerts | Combine | Use evidence/model change events, not copied proprietary ratings |
| Hypothetical portfolio duplicate/scenario | Adopt | Safe what-if analysis without changing actual holdings |
| Professional advisor practice management | Defer | Different customer and compliance model |

## 15. Critical failure tests for Investment_02

- Can the system distinguish actual direct holdings from indirect fund exposure?
- Can every look-through constituent be traced to a disclosure date and source?
- Does the system show unclassified/unknown percentage rather than hiding it?
- Can stale fund portfolios be prevented from masquerading as current exposure?
- Can the same issuer be aggregated across direct shares and several funds without double-counting?
- Can the user inspect which positions create an overweight relative to the chosen benchmark?
- Does a benchmark match the user's currency, investment universe and objective?
- Does performance charting refuse or qualify outputs when transaction history is incomplete?
- Can a hypothetical rebalance be tested without changing actual holdings?
- Can every alert be traced to a condition, data point, source and timestamp?
- Can 1,000 concurrent users run diagnostics without unbounded synchronous look-through workloads?
- Can tenant isolation prevent one user's portfolio, uploaded statements, custom views or research context appearing to another user?

## 16. Executive simulation

- CEO: Morningstar's advantage is the connected Find/Evaluate/Monitor journey. Investment_02 should make portfolio context available to research workflows without becoming a generic content portal.
- CFO: Look-through and performance claims are credible only if underlying holdings, cost basis, cash flows and dates are known. Unknown data must remain visible.
- Engineering: Fund look-through is a weighted graph with temporal data, not a flat portfolio table. Constituent snapshots must be versioned and queryable as-of a date.
- Data/Supply: Codal and fund disclosure coverage, revisions and delays are product dependencies. A provider outage or stale statement must degrade confidence rather than silently reuse old data.
- Commitment Manager: Do not promise complete real-time fund exposure unless source coverage and update frequency support that promise.
- Security: Uploaded statements, linked accounts and personal research data require strict tenant isolation, least privilege, retention controls and auditability.

## 17. RACI and business rules

| Workstream | A — Accountable | R — Responsible | C — Consulted |
|---|---|---|---|
| Product disposition and prioritization | Product owner / CEO | Product analysis team | Marketing, finance, engineering |
| Exposure taxonomy and benchmark definitions | Product owner | Investment/data research | Financial domain reviewer |
| Look-through engine and temporal constituent data | Engineering/data lead | Data and engineering agents | Product, QA |
| Import and reconciliation workflow | Product owner | Engineering + extraction agents | User research, finance |
| Performance calculation | Financial methodology owner | Deterministic calculation service | Engineering, QA |
| Security and tenant isolation | Security/technical owner | Engineering | Product owner |
| Iran data-source coverage | Data owner | Data operations | Product, legal/compliance |

Business rules:
1. Unknown constituent data is never equivalent to zero exposure.
2. Every fund look-through result carries source date and coverage status.
3. Balance-only portfolios cannot claim transaction-level personal performance.
4. A hypothetical rebalance never modifies the real portfolio.
5. Benchmark comparison must expose benchmark identity and period.
6. Alerts are informational; the product does not execute orders.

## 18. Provisional decisions and next research

### Provisional decisions
1. Add portfolio look-through and issuer-level overlap as a core capability in the integrated architecture.
2. Treat constituent data as temporal snapshots with source, date, coverage and confidence.
3. Connect Opportunity Research to portfolio impact analysis.
4. Support custom views and what-if portfolio scenarios.
5. Separate total return from investor personal return and enforce data-completeness prerequisites.
6. Use transparent local benchmarks and local asset classifications rather than importing US-centric classifications wholesale.

### Open validation questions
- Exact current calculation details for each X-Ray field and coverage threshold in consumer Investor.
- How current holdings dates and stale-data warnings are surfaced in current Investor UI.
- Exact fee data coverage and treatment of indirect fund expenses.
- Full import parsing/reconciliation behaviour for mixed files and duplicate securities.
- Linked-account provider coverage and refresh/error semantics.
- Exact limits and entitlements for portfolio counts, watchlists, alerts and custom views across markets.
- Mobile workflow parity for X-Ray, Stock Intersection and file import.

### Next benchmark
Proceed to Seeking Alpha teardown, focusing on Opportunity Research: screeners, factor/quant ratings, analyst research, comparison, alerts, portfolio health and the boundary between research scores and action recommendations. TradingView follows for monitoring, charting and alert workflows. Domestic competitor teardowns remain after the international benchmark sequence.

## 19. Primary official sources
- https://www.morningstar.com/mm/investor/learn2
- https://www.morningstar.com/tools/portfolio
- https://www.morningstar.com/help-center/portfolio/xray
- https://www.morningstar.com/help-center/portfolio/stock-intersection
- https://www.morningstar.com/help-center/portfolio/rebalance-portfolio
- https://www.morningstar.com/help-center/portfolio/performance-charting
- https://www.morningstar.com/help-center/portfolio/manually-added-holdings-vs-linked-accounts
- https://www.morningstar.com/help-center/portfolio/import-holdings-to-portfolio
- https://www.morningstar.com/help-center/portfolio/custom-views-portfolio
- https://www.morningstar.com/help-center/portfolio/holdings-tab
- https://www.morningstar.com/help-center/portfolio/duplicate-portfolio
- https://www.morningstar.com/help-center/portfolio/link-account
- https://www.morningstar.com/whats-new/x-ray-holdings-breakdown
- https://www.morningstar.com/whats-new/import-your-portfolio-in-minutes
- https://www.morningstar.com/whats-new/release-notes-08-20-24
- https://www.morningstar.com/investing-definitions/morningstar-style-box-
- https://www.morningstar.com/investing-terms/fixed-income-style-box-funds
- https://workstation.morningstar.com/support/article/blt7647f4025ff4314a/ThePortfolioX-RayReport?lang=en-us
- https://admainnew.morningstar.com/WebHelp/PAS/PAS_Reports/Analytical_Reports/Stock_Intersection_Report.htm
