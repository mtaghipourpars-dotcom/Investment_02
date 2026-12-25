# Prior Discussions, Decisions and Evidence Register

**Archive date:** 2026-12-25  
**Purpose:** Carry forward retrievable decisions and useful prior work without pretending to possess verbatim transcripts that are not available.

## 1. User's explicit product choice

The user prefers **Model 2: Self-directed investing**:
- We provide ideas, research, analysis and monitoring.
- The individual invests independently.
- The user retains the investment decision, amount, timing and execution.
- The product does not manage customer money or trade on their behalf.

## 2. Prior product framing

The strategic framing is an Iranian Individual Investor Co-pilot with investor profile/objectives, a multi-asset investment map, portfolio health and monitoring, opportunity research, learning and a time-stamped decision journal.

The user explicitly selected self-directed investing as the governing model. The product should support independent investors rather than become a robo-advisor or auto-trading service.

## 3. Iran-market opportunity research discussions

The user described a product/research problem for the Iran stock market:
- The system should examine, identify and rank stocks/funds and surface potential research opportunities and relevant entry/exit conditions.
- The user cannot continuously watch charts during the approximate 08:45–12:30 local trading session.
- The system should monitor the market and notify the user when meaningful conditions change.
- The user prefers discovery of opportunities, not a static list of generic indicators.
- The system should be able to select relevant analyses dynamically and, within controlled research boundaries, propose new hypotheses/tools and backtest them.
- Research and backtesting must be separate from real investment execution; the investor makes the final decision and executes independently.

These requirements are now captured as a research capability under the self-directed product, not as permission for automated trading or legally uncleared personalized advice.

## 4. Prior Iran-market technical context

The user has worked on an Iran-market short-term decision-support research project in repository mtaghipourpars-dotcom/-tsetmc_05. Retrievable context includes:
- TSETMC and BRSAPI data sources.
- A local historical database reported at approximately 2.5 GB.
- Data-first research and backtesting rather than generic indicator-based signals.
- Need to model queue position, liquidity and execution probability.
- Local trading session previously discussed as approximately 08:45–12:30.
- Initial universe previously included Mowj, Ahrom, Ayar, Alton and Etemad.
- A separate research hypothesis concerned tracking disclosed holdings of leveraged funds and distinguishing actual quantity changes from weight/valuation changes.
- A preference for time-stamped trading memory: prior situations, what was knowable then, failures, exceptions and subsequent outcomes.

These are prior research contexts, not automatically approved MVP requirements. Reuse requires repository/code audit, product fit, data rights, validation and regulatory review.

## 5. Agent architecture decisions

The selected architecture is hybrid:
- Deterministic software owns ingestion, data quality, calculations, scoring, backtest mechanics, persistence and audit.
- Agents own workflow planning, analysis selection, opportunity discovery, hypothesis generation, interpretation, counter-evidence and explanation.
- Agents can create research candidates in an isolated sandbox.
- New methods cannot be silently promoted to production.
- No agent may submit a real order, move money or change the user's portfolio.

The agent workflow and contracts are specified in docs/agent-architecture.md.

## 6. Earlier Investment code assessment — important distinction

A prior static review of the separate Investment repository identified:
- In-memory persistence in lib/db.ts; user/session/portfolio-like records may reset on process restart.
- Firebase authentication and Firestore access-control foundations, but no complete security audit.
- Static/hardcoded fundamental data arrays.
- Quant/backtest outputs generated from assumptions or seeded pseudo-random paths rather than validated historical observations.
- Trading strategy statistics and signals based on fixed/demo data.
- Demo notices such as DEMO_BACKTEST and DEMO_SIGNALS.
- Market provider fallback paths that can return demo/delayed data.
- No test/lint scripts found in the inspected package metadata.
- Actual build/runtime tests were not performed during that static review.
- The deployed product URL https://investment1.ai.studio could not be inspected in that review.

This review applies to the old repository snapshot, not automatically to Investment_02. Do not assume any old feature is production-ready or reuse it without re-audit.

## 7. Earlier user preferences relevant to the product

- Prefer a gradual, evidence-led path over bold unsupported risk.
- Avoid generic buy/sell signal products without rigorous validation.
- Distinguish data facts, assumptions, inferred flows and model estimates.
- Do not repeat completed work or ask already answered questions.
- Convert successfully completed recurring processes into documented playbooks.
- Validate a demo and willingness to pay before an expensive pilot or broad build.
- The company should build products that can be sold; marketing, product development and sales all matter.

## 8. Archive limitations

This document captures retrievable summaries and decisions from prior conversations. It is not a verbatim export of every previous chat message. Full raw transcripts were not available to this session for direct archival; no claim of complete transcript preservation is made. If a complete export is supplied later, it can be added as a separate dated archive without replacing this decision-oriented summary.

## 9. Evidence discipline

Every future product claim should be tagged as:
- **Observed fact:** directly sourced data or user research.
- **Calculated:** derived by a documented formula from observed inputs.
- **Inferred:** reasoned from indirect evidence; uncertainty shown.
- **Estimated/modelled:** output of a statistical or AI model with assumptions.
- **Simulated/demo:** illustrative only; never presented as live or factual.

Maintain timestamps and source lineage. Do not use future information in historical tests.
