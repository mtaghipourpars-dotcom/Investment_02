# Decision Log — Investment_02

## DEC-001 — Product model: Self-directed investing
- **Date:** 2026-12-25
- **Decision:** Investment_02 follows the Self-directed investing model.
- **Meaning:** Product provides ideas, research, analysis, portfolio intelligence and monitoring. The individual makes the investment decision and executes it.
- **Exclusions:** no custody, discretionary management, automated rebalancing, broker execution or autonomous trading in the initial model.
- **Status:** Approved by product owner.

## DEC-002 — Separate product repository
- **Date:** 2026-12-25
- **Decision:** All Investment_02 product-specific decisions, plans, requirements, research, technical work and changes are stored in mtaghipourpars-dotcom/Investment_02.
- **Company repository:** company-wide governance and cross-product agreements only.
- **Previous Investment repository:** historical/technical reference; no further product changes there unless explicitly approved.
- **Status:** Approved by product owner.

## DEC-003 — Iranian Individual Investor Co-pilot positioning
- **Date:** 2026-12-25
- **Decision:** Position the product as an Iran-aware intelligent companion for individual investors, not as a robo-advisor or trading bot.
- **Status:** Proposed and approved as strategic direction; customer validation pending.

## DEC-004 — Demo-first validation
- **Date:** 2026-12-25
- **Decision:** Start with a focused Portfolio Intelligence demo, validate customer problem and willingness to pay, then expand to opportunity research.
- **Status:** Approved as recommended roadmap; exact initial segment and offer remain to be tested.

## DEC-005 — Research before personalized signals
- **Date:** 2026-12-25
- **Decision:** Do not build or market personalized buy/sell/hold recommendations, explicit price forecasts or actionable security rankings until legal/regulatory scope and authorization path are reviewed.
- **Status:** Guardrail adopted pending qualified Iranian legal review.

## DEC-006 — Evidence and data provenance
- **Date:** 2026-12-25
- **Decision:** Every metric and insight must distinguish observed, calculated, inferred, estimated and simulated data, with source and timestamp. No silent demo fallback.
- **Status:** Approved.

## DEC-007 — Historical conversations and archive limits
- **Date:** 2026-12-25
- **Decision:** Preserve retrievable prior decisions and discussion summaries in the repository. Do not claim that verbatim full transcripts of all account chats have been archived when only summaries/context are accessible.
- **Status:** Approved.

## DEC-008 — Global benchmark
- **Date:** 2026-12-25
- **Decision:** Use Morningstar, Seeking Alpha, Sharesight and TradingView as relevant benchmark families; use robo-advisors as contrast, not the chosen product model.
- **Status:** Initial desk benchmark; detailed hands-on competitive review remains future work.

## DEC-009 — Agentic opportunity research with human execution
- **Date:** 2026-12-25
- **Decision:** Agents may dynamically discover research candidates, select approved analyses, propose falsifiable new hypotheses/tools and run backtests in an isolated research environment. The investor remains responsible for all investment decisions and execution.
- **Controls:** deterministic services own data, calculations, scoring and backtest mechanics; agents orchestrate and interpret. New methods require validation, independent challenge and versioned approval before production use. No order placement or autonomous strategy promotion.
- **Status:** Approved product direction; detailed implementation and validation remain staged.

## DEC-010 — Iran market opportunity research track
- **Date:** 2026-12-25
- **Decision:** Preserve the previously discussed Iran-market opportunity discovery problem as a product research track: scan a supported universe, monitor meaningful condition changes during the local session, and deliver evidence-linked research briefs/alerts for a time-constrained self-directed investor.
- **Constraints:** TSETMC/BRSAPI access, the reported historical database, candidate universe, session calendar and execution assumptions must be audited. Public action-oriented rankings/signals remain gated by legal review and validation.
- **Status:** Approved as a research track, not as an unconditional public feature commitment.

## DEC-011 — Foundational capacity, profile and security requirements
- **Date:** 2026-12-26
- **Decision:** Investment_02 must be architected and verified for 1,000 concurrent users; every user must have a complete and useful personal profile; Safety & Security is a non-negotiable, release-blocking requirement.
- **Controls:** 1,000-user capacity must be demonstrated through realistic load testing, not inferred from architecture claims. Profile design must be purpose-limited and user-controllable. Security and privacy must be built into identity, authorisation, tenant isolation, data, APIs, agent workflows, operations and release gates.
- **Status:** Approved by product owner. Detailed performance SLOs, workload mix and implementation choices remain to be validated and documented in [non-functional-requirements.md](non-functional-requirements.md).

## DEC-012 — Integrated product architecture before detailed technical architecture
- **Date:** 2026-12-26
- **Decision:** Before major technical implementation or locking the technology stack, complete an integrated product architecture through the following sequence: (1) reverse-engineer leading international products and extract proven capabilities/workflows; (2) localize them for Iran; (3) analyze leading domestic products and competitors and incorporate relevant strengths; (4) consolidate into one integrated capability map, domain model, user journeys and staged release architecture; (5) validate the product architecture; (6) derive the technical architecture and implementation stack.
- **Principles:** The product is one integrated architecture developed incrementally, not a collection of disconnected clones. Competitor features are evidence to evaluate, not requirements to copy. Use lawful public documentation, legitimate demos and observed workflows; do not access private data or proprietary source code without authorization.
- **Status:** Approved by product owner. See [integrated-product-architecture.md](integrated-product-architecture.md).
