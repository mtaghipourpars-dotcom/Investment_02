# Prior Discussions, Decisions and Evidence Register

**Archive date:** 2026-12-25  
**Purpose:** Carry forward retrievable decisions and useful prior work without pretending to possess verbatim transcripts that are not available.

## 1. User's explicit product choice
The user prefers **Model 2: Self-directed investing**:
- We provide ideas and analytical support.
- The individual invests independently.
- The user retains the investment decision, amount, timing and execution.
- The product should not manage the customer's money or trade on their behalf.

## 2. Prior product framing
A prior strategic discussion proposed an “Iranian Individual Investor Co-pilot” with:
- investor profile and objectives;
- multi-asset investment map;
- portfolio health and monitoring;
- decision support and opportunity research;
- learning and investment decision journal.

The user then explicitly selected self-directed investing as the governing model. This archive records the retrievable summary of that discussion, not a verbatim transcript.

## 3. Previously discussed Iran-market research and technical context
The user has worked on an Iran-market short-term decision-support research project in repository `mtaghipourpars-dotcom/-tsetmc_05`.
Retrievable prior context includes:
- TSETMC and BRSAPI data sources.
- A local historical database reported at approximately 2.5 GB.
- Interest in data-first research and backtesting rather than generic indicator-based signals.
- Need to model queue position, liquidity and execution probability.
- Local trading session previously discussed as approximately 08:45–12:30.
- Initial universe previously included Mowj, Ahrom, Ayar, Alton and Etemad.
- A separate research hypothesis concerned tracking disclosed holdings of leveraged funds and distinguishing actual quantity changes from weight/valuation changes.
- A preference for “trading memory”: time-stamped prior situations, what was knowable then, failures, exceptions and subsequent outcomes, rather than relying only on indicators.

These are prior research contexts, not automatically approved MVP requirements. The new self-directed product may reuse relevant research components only after product fit, data rights, validation and regulatory review.

## 4. Earlier Investment code assessment — important distinction
A prior static review of the separate `Investment` repository identified:
- In-memory persistence in `lib/db.ts`; user/session/portfolio-like records may reset on process restart.
- Firebase authentication and Firestore access-control foundations, but no complete security audit.
- Static/hardcoded fundamental data arrays.
- Quant/backtest outputs generated from assumptions or seeded pseudo-random paths rather than validated historical observations.
- Trading strategy statistics and signals based on fixed/demo data.
- Demo notices such as `DEMO_BACKTEST` and `DEMO_SIGNALS`.
- Market provider fallback paths that can return demo/delayed data.
- No test/lint scripts found in the inspected package metadata.
- Actual build/runtime tests were not performed during that static review.
- The deployed product URL `https://investment1.ai.studio` could not be inspected in that review.

This review applies to the old repository snapshot, not automatically to Investment_02. Do not assume any old feature is production-ready or reuse it without re-audit.

## 5. Earlier user preferences relevant to the product
- Prefer a gradual, evidence-led path over bold unsupported risk.
- Avoid generic “buy/sell signal” products without rigorous validation.
- Distinguish data facts, assumptions, inferred flows and model estimates.
- Do not repeat completed work or ask already answered questions.
- Convert successfully completed recurring processes into documented playbooks.
- Validate a demo and willingness to pay before an expensive pilot or broad build.
- The company should build products that can be sold; marketing, product development and sales all matter.

## 6. What this archive does and does not contain
This document captures retrievable summaries and decisions from prior conversations and the current product discussion. It is **not** a complete verbatim export of every previous chat message. Full raw transcripts were not available to this session for direct archival. No claim of complete transcript preservation is made.

If a complete verbatim archive is later supplied as an export/file, it can be added as a separate dated archive without replacing this decision-oriented summary.

## 7. External benchmark evidence
The global benchmark and source links are recorded in [global-benchmark-and-validation.md](global-benchmark-and-validation.md). The Iran-specific regulatory issue is also summarized there and in [iran-market-product-model.md](iran-market-product-model.md).

## 8. Evidence discipline
Every future product claim should be tagged as one of:
- **Observed fact:** directly sourced data or user research.
- **Calculated:** derived by a documented formula from observed inputs.
- **Inferred:** reasoned from indirect evidence; uncertainty must be shown.
- **Estimated/modelled:** output of a statistical or AI model with assumptions.
- **Simulated/demo:** illustrative only; never present as live or factual.

Maintain timestamps and source lineage. Do not use future information in historical tests.