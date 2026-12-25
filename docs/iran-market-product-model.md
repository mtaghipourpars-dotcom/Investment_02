# Iranian Self-Directed Investor Co-pilot

**Date:** 2026-12-25  
**Status:** Proposed product model; hypotheses require validation

## 1. Positioning

An intelligent co-pilot for Iranian individuals who invest for themselves.

It brings together the investor's financial/investment picture, Iran-specific market and fund information, research tools, monitoring and a personal decision journal. The product explains what is known, what changed and what deserves further investigation. The investor makes and executes every investment decision.

Positioning statement:
> «تصویر روشن‌تری از دارایی‌ها، فرصت‌ها و ریسک‌ها داشته باش؛ تصمیم و اختیار سرمایه‌گذاری همیشه دست خودت است.»

Avoid positioning as a signal-selling channel, guaranteed-return system, portfolio manager or broker.

## 2. Iran-specific investment universe

Initial coverage should be staged and based on data availability:
- Listed equities.
- Exchange-traded funds: equity, fixed-income, gold, commodity and leveraged funds.
- Gold exposure (funds and, where user-entered, physical gold).
- FX and cash balances.
- Fixed-income and deposit-like instruments.
- User-defined assets (property or other holdings) as manually valued items, not falsely precise market feeds.

The product must distinguish market-traded instruments from manually valued assets and show valuation timestamps.

## 3. Local market realities to model

- Persistent inflation and changing purchasing power.
- Currency depreciation and FX exposure.
- Gold as an important household investment/hedge.
- Fixed-income funds and bank deposit alternatives.
- Leveraged funds and their path/debt/volatility risks.
- ETF NAV, market price, premium/discount and timing differences.
- Liquidity, bid/ask spread, order-book depth, queues and execution probability.
- Price limits, trading halts, market holidays and session boundaries.
- Corporate actions, dividends, capital increases and fund distributions.
- Fragmented information and different publication/update times.
- Data gaps, delayed quotes, revisions and inconsistent identifiers.

A return dashboard must avoid presenting nominal rial returns as the complete story. Where defensible data exists, show inflation-adjusted and currency-relative views with source/methodology disclosure.

## 4. Proposed user journey

1. **Create investor context:** horizon, objectives, liquidity needs, constraints and experience.
2. **Build a financial map:** enter/import holdings and cash/other assets; choose what to include.
3. **Understand portfolio health:** allocation, concentration, drawdown, liquidity and inflation/FX exposure.
4. **Explore opportunities:** filter and compare instruments using transparent metrics and source-linked research.
5. **Monitor changes:** alerts explain what changed and the evidence behind it.
6. **Record own decision:** user logs thesis, alternatives, intended horizon and actual action if desired.
7. **Review and learn:** compare outcomes with the original thesis and similar historical situations.

## 5. MVP recommendation

### First demo: Portfolio Intelligence for the Iranian individual investor

This is the recommended first demo because it is tangible, recurring and can deliver value without starting with personalized buy/sell calls.

Scope:
- Manual portfolio entry and CSV/Excel import.
- Shares, funds, gold, FX/cash and fixed income.
- Current value and cost basis with explicit source/timestamp.
- Asset allocation and concentration.
- Nominal return; real return only when a defensible inflation series and methodology are available.
- Portfolio risk/health diagnostics: concentration, liquidity flags, drawdown from available history, fund premium/discount where supported.
- Data quality/freshness panel.
- A concise, explainable portfolio review report.
- Watchlist and basic user-defined alerts.
- Decision journal in a simple first version.

Out of MVP:
- Broker order execution.
- Custody or money movement.
- Automatic portfolio rebalancing.
- Fully personalized buy/sell/hold recommendations.
- Intraday algorithmic trading signals.
- Claims of predictive accuracy or guaranteed return.
- Complex social/community features.
- Full coverage of every asset class before data quality is proven.

### Second demo: Opportunity Research Workbench

After the first demo is tested:
- Screener for a narrow, data-supported universe.
- Side-by-side instrument/fund comparison.
- Explainable research brief with evidence and counterarguments.
- Event and change monitoring.
- Historical analogues and decision memory.
- Ranking of research candidates only after backtesting, methodology disclosure and legal clearance.

## 6. Fund intelligence as a potential wedge

A potentially distinctive Iranian module is fund intelligence, particularly for gold, fixed-income and leveraged funds:
- Market price versus NAV and premium/discount.
- AUM and units outstanding changes when reliable.
- Published portfolio holdings and their publication time.
- Distinguish change in holding weight from change in quantity and from price-driven valuation change.
- Liquidity, spread, order-book depth and execution constraints.
- Flow/creation-redemption estimates only where the underlying data supports the inference.
- Never describe inferred fund-manager trades as confirmed trades without transaction evidence.
- Preserve publication timestamps to avoid look-ahead bias.

This is a research hypothesis, not a proven source of alpha. Test whether users value it and whether the data can be gathered consistently.

## 7. Data and trust architecture requirements

Every displayed datum should carry:
- Instrument identity and stable identifier.
- Source/provider.
- Observation or publication timestamp.
- Retrieval timestamp.
- Delay/freshness status.
- Currency and unit.
- Raw versus adjusted status.
- Quality/completeness status.
- Whether observed, calculated, inferred, estimated or simulated.

Critical rules:
- Never silently replace missing live data with demo/static values.
- Preserve the original value and provenance.
- Make stale or unavailable data visible.
- Keep adjusted and unadjusted price series distinct.
- Corporate actions must be handled consistently.
- Backtests must use point-in-time data and realistic costs, spread, liquidity and execution assumptions.
- For fund holdings, distinguish reported portfolio snapshots from actual transactions.
- Maintain an auditable history of methodology and model versions.

## 8. Regulatory and communication guardrails

Iranian securities rules may classify recommendations to buy/sell/hold, forecasts of security prices or supply/demand, and security valuation opinions as investment advice. The exact product boundary must be reviewed by qualified Iranian counsel and, where necessary, the regulator/licensed partner.

Until that review:
- Focus MVP on factual data, user-entered portfolio tracking, descriptive diagnostics, neutral comparisons and general education.
- Avoid personalized action language such as “buy this”, “sell now”, “hold” or a user-specific target price.
- Do not use a disclaimer as a substitute for regulatory compliance.
- Do not sell a ranked security list or actionable signal without a cleared legal operating model.
- Maintain clear disclosures about data delay, uncertainty and conflicts of interest.

## 9. Monetization hypotheses

- Free: basic portfolio, limited holdings, essential data and basic education.
- Premium individual: multiple portfolios, richer diagnostics, advanced fund intelligence, custom alerts, history, exports and decision-journal insights.
- Later: licensed B2B distribution, professional research tools or partnerships with regulated financial institutions.

Pricing must be tested in toman and against real purchasing power. Subscription price should be tied to recurring value, not number of alerts or artificial feature gates.

## 10. Initial product hypotheses to test

H1. Investors have a meaningful unmet need for a consolidated view of financial assets beyond one brokerage account.  
H2. Inflation- and FX-aware portfolio reporting is valuable enough to drive repeat use.  
H3. Fund NAV/flow/liquidity intelligence is a differentiated reason to subscribe.  
H4. Time-constrained investors value explainable alerts more than continuous charts.  
H5. A decision journal and historical analogues improve perceived discipline and retention.  
H6. A meaningful subset will pay for portfolio intelligence before paying for buy/sell signals.

For each hypothesis, record evidence, counter-evidence, sample size, test date and decision.