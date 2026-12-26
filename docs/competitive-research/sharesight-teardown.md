# Sharesight Product Teardown — v0.1
Date: 2026-12-26
Status: Evidence-backed desk research; not hands-on account validation.

## 1. Executive assessment

Sharesight is best understood as an investment record, portfolio accounting and performance-reporting workspace for self-directed investors and professional portfolio administrators. Its defensible product core is not the dashboard; it is the conversion of transaction history, cash flows, income, corporate actions, prices and FX into a reconciled portfolio view and explainable performance reports.

For Investment_02, the strongest transferable lesson is to treat portfolio intelligence as a trustworthy accounting and evidence problem before treating it as a visualization problem.

Evidence labels:
- Confirmed: explicitly described in official Sharesight pages/help documentation.
- Inference: product/architecture interpretation from documented behaviours.
- Validate: requires live account walkthrough, user testing, or further documentation.

## 2. Positioning, target customers and jobs-to-be-done

### Confirmed
Sharesight positions itself around showing investment performance across brokers and assets, dividend tracking, tax reporting and portfolio reporting. It serves individual investors and business users such as accountants, financial advisers and family offices.

### Inferred jobs
1. Know the actual return on investments, not just current market value.
2. Consolidate holdings spread across brokers and asset types.
3. Reduce manual work in recording trades, dividends and corporate actions.
4. Understand the sources of portfolio return: capital gains, income and FX.
5. Inspect concentration, diversification, look-through exposure and drawdown.
6. Produce reports for personal review, tax preparation or professional/client servicing.

### Product implication
Investment_02 should define the primary job as understanding and monitoring my financial position and investment outcomes rather than simply seeing my stock portfolio.

## 3. Onboarding and portfolio setup

### Confirmed
- A new portfolio is automatically created based on the tax-residency country selected at signup.
- Portfolio currency, tax settings, functionality and reporting are linked to that tax residency.
- Tax residency cannot be changed after portfolio creation; a different tax-residency context requires recreating the portfolio.
- Users may enter full historical buy/sell transactions or use opening balances and record subsequent activity from that point.
- Entry paths include broker import, spreadsheet import and manual entry.
- Trades imported from brokers/files do not automatically bring cash balances and cash transactions; cash tracking requires a Cash Account.

### Inference
The portfolio is a tax/accounting boundary, not merely a visual folder. The onboarding choice has downstream consequences for currency and reporting.

### Investment_02 implications
- Separate the user's overall workspace from one or more investment accounts/portfolios.
- Make the opening-balance path a first-class onboarding route, with explicit history-completeness status.
- Never imply that opening-balance portfolios support the same historical attribution as fully imported ledgers.
- Avoid making a country/tax configuration irreversible in our own model unless a verified legal/accounting constraint requires it.

## 4. Account, portfolio, holding and instrument model

### Confirmed
The UI distinguishes account-level functions, individual portfolios, consolidated portfolio groups and portfolios shared by others. Holdings can include listed securities and custom/unlisted investments; unsupported assets can be represented as Custom Investments with manually maintained prices. Business functionality can make a custom instrument visible across portfolios, with restrictions designed to prevent client users from changing shared instrument prices.

### Inference: conceptual entities
- User account
- Portfolio / tax entity
- Portfolio group / consolidated view
- Holding (instrument-position relationship)
- Instrument / security master
- Trade and income event
- Cash account and cash transaction
- Custom instrument and manual valuation
- Sharing principal, role and permission
- Classification / custom group / label

This is a conceptual reconstruction, not a claim about Sharesight's internal database schema.

### Investment_02 implications
Do not collapse Instrument, Holding, Portfolio, Account and Transaction into one entity. The same instrument can be held in multiple portfolios, at different cost bases and with different ownership/context.

## 5. Transaction ingestion and data correction

### Confirmed
Sharesight documents these entry routes:
- Direct broker integrations where supported.
- Broker-specific and generic spreadsheet/CSV imports.
- Manual trade and adjustment entry.
- Trade-confirmation email ingestion for supported brokers.
- Dividend and adjustment records generated automatically for supported holdings, or entered manually.
- An AI importer that can process CSV, PDF, image and screenshot inputs, extract/map trade data, and requires the user to review before confirming.
- An inbox for contract-note emails where users can inspect import status, open the original document and request a copy.

### Inference
The importer is a staged ingestion pipeline, not a direct write-through. The review-before-confirm step is a critical control because a misread trade corrupts cost basis, holdings and all downstream returns.

### Investment_02 implications
Adopt a canonical staged workflow:
1. Receive source file/API event.
2. Preserve immutable original source and metadata.
3. Parse candidate events.
4. Normalize instrument, dates, quantity, price, currency, fees and event type.
5. Run validation and duplicate detection.
6. Present confidence and exceptions to user.
7. Obtain explicit confirmation where needed.
8. Post confirmed events to the authoritative ledger.
9. Recompute derived positions and analytics reproducibly.

AI may extract and suggest mappings; deterministic validation and ledger posting must remain outside the LLM.

## 6. Ledger events, dividends and corporate actions

### Confirmed
- Buys and sells are core imported trade events.
- Dividends and adjustments may be generated automatically for supported holdings or entered manually.
- Dividend reinvestment records both the dividend and the purchase of new shares; otherwise holding quantity and cost base can become inaccurate.
- Automatic DRP coverage is limited to selected ASX/NZX holdings with available data; other holdings require manual recording.
- Documented automated corporate actions include splits, reverse splits, bonus shares and special dividends across supported markets, while return of capital and name changes are limited to selected markets.
- Cash accounts can include balances, interest, fees and FX gains/losses; cash balances contribute to total portfolio value. Cash performance is configurable per portfolio.

### Inference
A robust ledger must represent event types explicitly. A quantity change is not enough: a split, bonus issue, DRP, purchase and correction have different economic and reporting consequences.

### Investment_02 implications
Create an event taxonomy with source, effective date, booking date, units/currency, gross/net amount, fee/tax fields, linked instrument, correction/reversal linkage and confidence. Support correction history rather than silent overwrites.

## 7. Performance methodology

### Confirmed
- Sharesight uses a dollar-weighted / money-weighted approach, documented as Modified Dietz, accounting for the size and timing of cash flows.
- It calculates Average Years Invested (AYI) by weighting the time each capital contribution has been invested by the amount contributed.
- If AYI is at least one year, returns are annualized; below one year, it shows holding-period return rather than extrapolating a short period to an annual rate.
- It exposes components such as capital gain, dividend/income and currency gain.
- The return-index graph starts at 10,000 and represents the growth of a fixed hypothetical investment; documentation warns that this is not actual dollar growth when invested capital varies.
- Benchmark comparison assumes equal capital invested in the portfolio and benchmark during the period; multiple capital fluctuations can make the comparison less fair.
- Open-position and open-plus-closed-position views are available. For partial sells, Sharesight documents average-cost treatment across buy parcels for cost base and realized/unrealized gains.
- Cash performance can be included when enabled.

### Critical product insight
The product does not merely show a percentage; it provides explanatory documentation about what that percentage means and where comparisons can mislead. That is an important trust pattern.

### Investment_02 implications
- Provide at least investor-experience return and a separate cash-flow-neutral performance view where relevant.
- Label methodology, date range, currency, cash-flow treatment, open/closed position treatment and data coverage.
- Do not present benchmark comparison as perfectly apples-to-apples when the cash-flow pattern differs.
- Do not annualize short-period returns by default when the result could mislead.
- Add reproducible calculation fixtures and regression tests for cash flows, partial sells, FX, dividends, fees and corporate actions.

## 8. Reporting and analytical surfaces

### Confirmed report families
Performance:
- Performance Report
- Sold Securities Report
- Future Income Report
- Contribution Analysis
- Multi-Currency Valuation
- Multi-period
- Calendar

Asset allocation:
- Diversity
- Exposure
- Drawdown Risk

Tax/compliance:
- Taxable Income
- Capital Gains Tax
- Historical Cost
- All Trades

Reports can be exported to spreadsheet, PDF or Google Drive, depending on the report/plan.

### Diversity
Diversity can group holdings by market, currency, sector, industry, investment type, country, no grouping or custom groups. It is date-selectable and exportable.

### Exposure
Exposure looks through supported ETFs and managed funds to underlying holdings, identifies overlaps and can consolidate portfolios. Coverage is not universal; the help page lists specific markets and fund identifiers.

### Contribution analysis
Shows how each holding contributes to overall performance, including capital gains, total return, dividends and currency gains, with dollar and percentage measures. Custom groups allow comparison of user-defined asset allocations.

### Drawdown
Drawdown report compares return with maximum drawdown and RoMaD. Documentation explicitly states it does not cover overall volatility, loss frequency, recovery speed or drawdown duration, and excludes certain custom/crypto/FX assets.

### Future income
Forecasts paid, announced, pending and estimated dividend/interest payments up to 36 months. Estimated amounts are explicitly indicative and may change; the system may omit estimates when payment history is insufficient or inconsistent.

### Investment_02 implications
Adopt the report taxonomy and the principle of separating realized/observed income from announced/pending/estimated income. Every estimate should carry a status, source and uncertainty note. Do not treat all reports as equally reliable or complete across asset types.

## 9. UI information architecture and core journeys

### Confirmed navigation model
The portfolio surface has contextual navigation including Tasks, Tools, Tax and Settings; available options differ for individual, consolidated and shared portfolio types. Account-level navigation includes portfolios, custom groups, preferences, custom instruments, plans/billing, sharing/permissions, connections and API access.

Portfolio filters include date range, grouping, closed-position inclusion and graph visibility. The investment table can be configured to show or hide columns and to display dollar or percentage values. Visualizations include Growth, Value, stacked Value, Performance Index and Treemap views.

### Inferred core journey
Create portfolio → add historical activity/opening balance → inspect portfolio summary → drill into holding → inspect trades/income and performance → run reports → compare against benchmark → share/export.

### Investment_02 implications
- Keep account-wide workspace navigation separate from portfolio-context navigation.
- Use progressive drill-down: total position → allocation/group → holding → transaction/event evidence.
- Make date range, currency and inclusion filters visible and persistent in the analytical context.
- Avoid a dashboard that cannot explain how a card or metric was produced.

## 10. Benchmarking and comparison

### Confirmed
Users can select listed ETFs, unit trusts, managed funds or ordinary shares from Sharesight's instrument database as a benchmark. Benchmarking is a paid-plan feature. The benchmark is stored at portfolio level and appears in portfolio/holding summaries and the performance-index graph.

Sharesight's rationale for ETF benchmarks is that an investable ETF reflects costs and some real-world factors better than a theoretical index. It also documents limitations when cash flows vary.

### Investment_02 implications
Allow users to select a benchmark appropriate to the question: market index, investable ETF/fund, peer group or user-defined benchmark. Show benchmark methodology and mismatch warnings.

## 11. Security, privacy and sharing

### Confirmed public statements
Sharesight documents password authentication and Google sign-in, optional 2FA, TLS in transit, encryption at rest, access logging, backups, redundancy and disaster recovery. It states that support staff access portfolio data only as needed to resolve a support matter raised through official support channels. Its public pages claim SOC 2 and GDPR compliance.

Sharing roles documented for business/client workflows include:
- Read Only
- Read and Write (can change holdings/trades/dividends but not portfolio settings or invite users)
- Admin (can modify data and selected settings, but has specified limits)

### Limits of evidence
These are vendor-described controls. This desk research does not inspect an audit report, penetration-test results, architecture or implementation. Compliance claims should not be treated as independently verified security assurance.

### Investment_02 implications
The user requirement for Safety & Security is stricter than a feature checklist. Use server-side authorization, tenant isolation, least privilege, audit trails, 2FA, encryption, secure secrets, backup/restore tests and explicit data-sharing revocation. Distinguish view, data-edit, portfolio-admin and account-admin permissions.

## 12. Pricing and entitlement design

### Confirmed snapshot
The public US pricing page currently shows Free (1 portfolio, 10 holdings, 1 custom group), Starter (1 portfolio, 30 holdings, 3 groups), Standard (4 portfolios, unlimited holdings, 5 groups) and Premium (10 portfolios, unlimited holdings, 10 groups), with monthly/annual prices displayed. Feature access is tiered. The Help Centre also documents plan evolution/retired Starter and region-specific variants, so pricing/plan names should be treated as a dated market snapshot, not universal constants.

### Inference
Monetization is based on portfolio/holding scale and advanced reporting capabilities, not solely on access to the basic tracker. Business is a distinct professional workflow for managing client portfolios and permissions.

### Investment_02 implications
Entitlement design should be configurable and server-enforced. Avoid hard-coding plan names into business logic. Test willingness to pay around recurring decision value (portfolio review, monitoring, opportunity research), not just number of holdings.

## 13. Limitations and failure modes visible in documentation

1. Broker coverage is finite; unsupported brokers need file/manual paths.
2. Imported broker trades do not automatically reconcile all cash movements.
3. Corporate-action automation varies by market and event type.
4. DRP automation is limited to selected markets/securities.
5. Exposure look-through covers only specified markets/funds.
6. Future-income estimates can be absent or change; the vendor labels them indicative.
7. Tax reports rely on third-party data and the vendor instructs users to verify figures against actual statements.
8. Benchmark returns may not be comparable under material cash-flow variation.
9. Return-index charts can imply hypothetical fixed-capital growth rather than actual dollar growth.
10. Some risk measures explicitly omit dimensions such as volatility, recovery time and duration.

These are not necessarily defects; they reveal where the product communicates boundaries and where data coverage constrains functionality.

## 14. Iran localization matrix

| Sharesight pattern | Iran-specific adaptation | Key risk/control |
|---|---|---|
| Broker feeds/import | TSETMC/BRSAPI where permitted, broker files, manual entry, receipt/PDF ingestion | Provider permission, schema drift, duplicate detection |
| Instrument master | TSETMC instrument identity, symbol history, market/board, fund identifiers | Symbol changes and duplicate/ambiguous tickers |
| Cash account | Rial/toman cash, broker cash, bank deposits, fund settlement balances | Unit confusion and incomplete bank/broker cash data |
| Corporate actions | Capital increase, bonus shares, rights, symbol changes, suspensions, dividend and fund distributions | Effective dates, eligibility and Codal evidence |
| FX reporting | Rial/toman plus user-defined reference FX rates and gold/FX exposures | Multiple rates, provenance and no false official-rate assumption |
| Tax reports | Localized records only after legal/accounting validation | Do not copy foreign tax logic |
| Market prices | TSETMC daily/intraday data with freshness status | Delay, outage, revisions and market microstructure |
| Portfolio performance | Nominal and real return, inflation/FX/gold comparison | CPI source, period alignment and methodology transparency |
| Future income | Announced distributions vs model estimates | Strict separation of observed, announced and estimated |
| Exposure/diversity | Sector, industry, instrument type, fund look-through and issuer concentration | Incomplete fund holdings and stale disclosures |

## 15. Feature disposition for Investment_02

| Capability/pattern | Disposition | Reason |
|---|---|---|
| Multiple portfolios/accounts and consolidated view | Adopt | Core to a unified investor workspace |
| Opening balance and full-history onboarding | Adopt | Balances adoption friction with analytical completeness |
| Multi-path import and manual entry | Adopt | Required for heterogeneous local sources |
| AI-assisted file extraction with review | Localize | High leverage, but deterministic validation and user confirmation required |
| Immutable transaction/event ledger | Adopt | Foundational correctness requirement |
| Automatic corporate actions | Localize | High value but local event taxonomy and source quality differ |
| Cash account and cash performance | Adopt | Necessary for total position and return |
| Money-weighted return | Adopt | Useful for investor-experience performance |
| Time-weighted/flow-neutral view | Combine | Needed for strategy/asset comparisons |
| Detailed return components | Adopt | Makes results explainable |
| Diversity and custom groups | Adopt | Useful portfolio intelligence |
| Fund look-through exposure | Validate | Depends on reliable holdings disclosures and update frequency |
| Drawdown and RoMaD | Combine | Useful but must disclose omissions and not overstate risk coverage |
| Future income | Localize/Validate | Strong recurring utility; forecasts must be status-labelled |
| Tax reports | Defer/Localize | Iranian tax applicability and correctness need specialist validation |
| Benchmarking | Adopt/Localize | Benchmarks should include Iran-relevant alternatives and cash-flow caveats |
| Portfolio sharing and granular permissions | Adopt | Useful for household/adviser workflows; privacy-critical |
| Business/client portfolio operations | Defer | Separate commercial segment, not necessary for first consumer release |
| Xero/accounting integrations | Reject for initial Iran scope | Low immediate local fit unless a validated segment demands it |

## 16. Critical failure tests for Investment_02

- Can we reproduce a portfolio's value and return from immutable source events?
- Can we identify the exact data source, timestamp, freshness and transformation behind every price and metric?
- Can we detect missing cash movements, duplicate imports and inconsistent broker statements?
- Can we process a symbol change, split, capital increase or dividend without silently corrupting cost basis?
- Can we explain why two return methodologies produce different values?
- Can a user distinguish a confirmed distribution from an estimated one?
- Can a stale or missing price never silently appear as current?
- Can user A's transaction history, documents, research memory and agent context never leak to user B?
- Can all permissions be enforced server-side and audited?
- Can the service degrade safely when TSETMC/BRSAPI or an AI provider is unavailable?

## 17. Decisions and next research

### Provisional product decisions
1. Portfolio accounting and data trust precede sophisticated opportunity signals.
2. Opening-balance onboarding is allowed but must disclose history limitations.
3. The ledger is deterministic and event-based; AI is an ingestion/research assistant, not an accounting authority.
4. Portfolio return must be method-labelled and decomposable.
5. Cash, income and corporate actions are first-class parts of the investor position.
6. All estimates and data freshness states must be visible.
7. Security, tenant isolation and access control are cross-cutting release gates.

### Open validation questions
- Exact calculation and handling of fees, taxes, foreign withholding and different event types in each market.
- Full broker connector coverage and failure/retry semantics.
- Detailed report filters, export fidelity and mobile workflows.
- Exact plan entitlements by region and the transition from legacy plans.
- Live user experience for onboarding, correction, reconciliation and alert management.

### Next step
Complete the Morningstar Investor teardown using the same evidence standard, then Seeking Alpha and TradingView. After international teardowns, complete formal domestic competitor teardown and consolidate feature dispositions into the integrated product architecture.

## 18. Primary official sources

- https://www.sharesight.com/portfolio-tracker/
- https://www.sharesight.com/features/
- https://www.sharesight.com/us/pricing/
- https://help.sharesight.com/us/adding-your-investments-into-sharesight/
- https://help.sharesight.com/us/import_bulk_trades/
- https://help.sharesight.com/us/ai-importer/
- https://help.sharesight.com/how-sharesight-automatically-handles-corporate-actions/
- https://help.sharesight.com/us/drp/
- https://help.sharesight.com/cash-account-performance/
- https://help.sharesight.com/performance_calculation_method/
- https://help.sharesight.com/us/absolute-and-annualised-return/
- https://help.sharesight.com/us/benchmarking/
- https://help.sharesight.com/us/reports/
- https://help.sharesight.com/us/diversity_report/
- https://help.sharesight.com/us/exposure-report/
- https://help.sharesight.com/us/drawdown-risk-report/
- https://help.sharesight.com/future_income/
- https://help.sharesight.com/us/how-sharesight-protects-your-data/
- https://help.sharesight.com/us/show_portfolio/
- https://help.sharesight.com/us/share_with_client/
