# Product Charter — Investment_02

**Version:** 1.0  
**Status:** Strategic direction approved; commercial and regulatory validation pending  
**Date:** 2026-12-25

## 1. Product definition

Investment_02 is an **Iranian Individual Investor Co-pilot** for self-directed investing.

It is a research, discovery, portfolio-intelligence, monitoring and learning product. It helps individuals make their own investment decisions. The customer owns the decision, determines the amount and timing, chooses the broker/counterparty, and executes transactions independently.

### Explicitly not the product

- Not a broker or trading venue.
- Not a custodian; it never holds customer money or securities.
- Not a discretionary portfolio manager.
- Not a robo-advisor that automatically allocates or rebalances assets.
- Not an auto-trading bot or order-routing system.
- Not a promise of profit or a source of guaranteed signals.
- Not merely a charting terminal or a generic collection of indicators.

## 2. Target customer and job to be done

**Initial target hypothesis:** Iranian individual investors who already make their own decisions, have assets spread across more than one instrument or asset class, and find it difficult to see their total financial position, compare opportunities consistently, monitor risk and keep a disciplined decision record.

Core job:
> “Help me understand what I own, what is changing, what opportunities deserve research, what risks I may be overlooking, and why — so I can decide and act for myself.”

Potential segments to validate:
- Active retail investors who monitor listed shares and funds.
- Multi-asset households with a mix of equities, investment funds, gold, FX/cash and other assets.
- Time-constrained professionals who cannot monitor markets continuously.
- More experienced self-directed investors who want structured research, alerts and portfolio diagnostics.

Do not assume all segments are equally attractive. The first paying segment must be selected through interviews, observed usage and willingness-to-pay tests.

## 3. Product principles

1. **Investor autonomy:** explain and empower; do not silently take over.
2. **Evidence before conviction:** show source, timestamp, confidence, counter-evidence and missing data.
3. **Iran-first design:** account for inflation, currency depreciation, gold, fixed-income funds, leveraged funds, exchange-traded funds, market microstructure, price limits, queues, liquidity and local trading hours.
4. **Whole-portfolio view:** evaluate the investor's overall exposure, not only one brokerage account or listed share.
5. **Decision quality over signal quantity:** fewer explainable, useful insights are better than a stream of noisy alerts.
6. **No look-ahead bias:** historical tests must use only information actually available at the time.
7. **Human execution:** no automatic transactions in the initial model.
8. **Transparent limitations:** no silent substitution of demo, stale or estimated data for observed market data.
9. **Learning loop:** capture the investor's thesis, evidence, decision, action, and later outcome.
10. **Commercial discipline:** build only what a defined customer segment values enough to pay for.

## 4. Core product capabilities

### A. Investor profile and objectives
- Investment horizon, liquidity needs, risk tolerance and experience.
- Objectives and constraints captured in understandable language.
- Profile is used to contextualize education and portfolio diagnostics.
- Any use of profile to generate individualized security recommendations requires legal review first.

### B. Personal financial/investment map
- Consolidated view of assets and liabilities where user chooses to enter them.
- Initial asset categories: listed shares, ETFs and other funds, gold, FX/cash, fixed-income instruments, and user-defined assets.
- Manual entry and spreadsheet import first; broker connectivity only where lawful, secure and technically reliable.
- Separate nominal return from inflation-adjusted and currency-aware views where reliable reference data exists.

### C. Portfolio health and risk intelligence
- Asset allocation and concentration.
- Sector, issuer, instrument and asset-class exposure.
- Liquidity and exit constraints, including queues and trading restrictions where data supports them.
- Drawdown, volatility and historical stress scenarios with clear assumptions.
- Return attribution, fees, taxes and distributions where data is available.
- Exposure to inflation, FX and correlated risk factors.
- Data completeness and valuation confidence shown prominently.

### D. Opportunity discovery and research
- Market and instrument screeners.
- Structured comparison of candidate assets/funds.
- Fundamental, technical, liquidity, valuation and flow/context research modules where data quality supports them.
- Alternative hypotheses and reasons an idea may fail.
- Evidence-linked research briefs rather than unexplained scores.
- The system can rank research candidates as an internal discovery aid only after methodology, legal scope and validation are established. Public/personalized recommendations require separate regulatory review.

### E. Monitoring and alerts
- Watchlists and user-defined thresholds.
- Material changes in portfolio holdings, prices, fund NAV/premium-discount, liquidity, filings and relevant events when reliable feeds exist.
- Alerts should explain what changed, why it may matter, data time, and what remains uncertain.
- No alarmist language or implied obligation to trade.

### F. Decision journal and investment memory
- Record the question, thesis, evidence available at decision time, alternatives, risk, intended horizon and user's own decision.
- Record the actual action only if user chooses to enter it.
- Review outcomes after defined periods.
- Find analogous historical situations, including both successful and failed cases, and show what was knowable at the time.
- Prevent hindsight bias by preserving time-stamped snapshots.

### G. Learning and behavior support
- Explain concepts in context of the user's holdings and research.
- Identify behavioral patterns such as concentration, overtrading or repeated thesis drift only from sufficient user-provided data.
- Education is not a substitute for regulated advice.

## 5. Product experience

The product should answer five recurring questions:
1. Where do I stand? — whole financial/investment picture.
2. What changed? — relevant events and movements.
3. What deserves attention? — screened opportunities and risks.
4. Why should I care? — transparent evidence, scenarios and counterarguments.
5. What did I decide, and what did I learn? — decision journal and review.

## 6. Differentiation hypothesis

The opportunity is not to clone a global stock screener. The proposed differentiation is an Iran-aware, multi-asset investor workspace combining:
- a consolidated view across fragmented asset classes;
- portfolio diagnostics in an inflationary and currency-sensitive economy;
- fund-specific intelligence (NAV, premium/discount, flows, liquidity and holdings where observable);
- realistic execution/liquidity awareness in a market with queues and price limits;
- explainable research and alerts;
- a time-stamped investment memory and learning loop.

This differentiation is a hypothesis to test, not yet a proven competitive advantage.

## 7. Business model hypothesis

Initial hypothesis:
- Freemium entry: limited holdings, portfolio overview, basic watchlists and educational content.
- Paid individual subscription: deeper portfolio diagnostics, advanced research, custom alerts, historical comparisons and decision-journal analytics.
- Later possibilities: professional/analyst tools, employer/financial-education partnerships, or licensed institutional distribution (B2B/B2B2C).

Avoid revenue dependence on brokerage commissions, order flow or product placement that could undermine user trust. Any sponsorship or paid research must be disclosed and separated from ranking methodology.

Willingness to pay and local price points are unvalidated. Test before committing to a large build.

## 8. Legal and compliance boundary

Iranian securities regulation may treat recommendations to buy, sell or hold securities, forecasts about future price/supply-demand, and valuation opinions as investment advice. A product disclaimer does not automatically remove regulatory obligations.

Before public launch of any feature that ranks named securities for a particular user, issues explicit action-oriented signals, predicts price/valuation, or sells research recommendations:
- obtain a qualified Iranian securities-law review;
- map the exact feature and delivery channel to applicable rules;
- determine whether operation through a licensed investment-advisory entity or another authorized partner is required;
- document permitted product wording, audience, data use, contracts and controls.

Until that review is complete, the initial MVP should emphasize factual market data, portfolio tracking/diagnostics, neutral comparisons, general educational material and user-controlled research workflows. Do not market outputs as individualized buy/sell/hold advice.

## 9. Success measures

North-star candidate: **weekly active investors who complete a meaningful research or portfolio-review action and return to use the result.**

Commercial and product metrics:
- Activation: user adds a portfolio/watchlist and completes first useful review.
- Time-to-value: time to first trustworthy insight.
- Weekly/monthly active investors.
- Research-to-decision journal completion rate.
- Alert usefulness and dismissal/opt-out rates.
- Data accuracy, freshness, completeness and incident rate.
- Retention by cohort.
- Free-to-paid conversion and paid retention.
- Revenue per paying user, gross margin and support cost.
- Customer-reported decision clarity and confidence (not investment returns alone).

Do not use customer investment return as the sole product success metric; market conditions and user choices are outside product control.

## 10. Product governance

- Product-specific source of truth: this repository.
- Company-wide governance and cross-product policies: `mtaghipourpars-dotcom/Company`.
- Product owner: user, responsible for mission, customer, strategic direction, commercial boundaries and major approvals.
- AI collaboration: research, analysis, requirements, architecture proposals, implementation, tests, documentation and quality review within approved scope.
- High-impact legal, financial, data-access, security, public-launch and strategic changes require owner approval.
- Every completed recurring process becomes a reusable playbook.

## 11. Decision status

**Approved direction:** self-directed investing; user decides and executes.  
**Not yet approved/proven:** precise initial segment, paid feature set, local pricing, specific ranking/signal capability, data partnerships, regulatory route and launch readiness.