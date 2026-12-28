# Integrated Product Architecture Blueprint

**Version:** 1.0-rc.1 — Product architecture candidate  
**Date:** 2026-12-28  
**Status:** Product architecture in discovery; not yet frozen  
**Product model:** Self-directed investing  
**Architecture principle:** One integrated investor workspace, developed incrementally through evidence-gated capability releases.

## 1. Purpose and sequencing decision

Investment_02 will be designed as an integrated product architecture before its detailed technical architecture and implementation stack are selected.

The agreed sequence is:

1. Reverse-engineer leading international products and extract proven capabilities and user workflows.
2. Localize those capabilities for Iranian investors, instruments, data, regulation, infrastructure and economics.
3. Analyze leading Iranian products and competitors; identify strengths, unmet needs and local expectations.
4. Consolidate the findings into one integrated product capability map, domain model, user journeys and release architecture.
5. Validate the product architecture and commercial priorities.
6. Translate the approved product architecture into technical architecture, technology choices, data design, security controls and capacity engineering.
7. Implement incrementally while preserving the integrated target architecture.

Technical discovery may identify constraints and inform the product architecture, but must not prematurely lock the product into a stack or service topology.

## 2. Product north star

Investment_02 is a self-directed investor workspace for Iranian individuals. It helps users understand their financial position, manage and evaluate portfolios, discover and investigate opportunities, monitor material changes, preserve their own investment reasoning and learn from outcomes.

The product informs and assists. The user owns the investment decision and execution.

It is not initially a broker, custodian, discretionary portfolio manager, robo-advisor, automated trading bot or guaranteed-signal service.

## 3. International reverse-engineering workstream

### 3.1 Benchmark portfolio

| Reference product | Primary capability domains to inspect | Questions to reverse-engineer |
|---|---|---|
| Sharesight | Portfolio ledger, performance, dividends, fees, FX, allocation, reports, imports | How are transactions entered/imported? How are returns calculated? How are corporate actions and missing prices handled? What is free vs paid? |
| Morningstar Investor | Portfolio X-Ray, overlap, risk, asset allocation, research, custom views, benchmarks | How does it reveal hidden concentration and look-through exposure? What data depth is required? How does the user move from diagnosis to investigation? |
| Seeking Alpha | Research library, quantitative factors, screeners, comparison, AI research, portfolio alerts | How are research ideas discovered, compared and explained? How are multiple evidence sources and analyst opinions presented? How is the boundary between research tools and recommendations handled? |
| TradingView | Charts, watchlists, screeners, multi-condition alerts, custom scripts | How are monitoring rules created and managed? How are alerts prioritized, delivered and configured? What should be integrated versus deliberately not rebuilt? |

This is a benchmark portfolio, not a final feature list. Add or remove reference products only when a clear capability gap justifies it.

### 3.2 Required reverse-engineering method

For each reference product, create a structured teardown with:

1. Product positioning and target user.
2. Core jobs-to-be-done and primary user journeys.
3. Information architecture, navigation and module boundaries.
4. Capability inventory, including edge cases and workflow transitions.
5. Inputs, outputs, calculations, data dependencies and update frequency.
6. Trust, explainability, provenance and error handling.
7. Identity, profile, permissions, privacy and security visible to users.
8. Notifications, automation and user control.
9. Subscription tiers, entitlements, upgrade triggers and commercial packaging.
10. Onboarding, activation, retention and recurring usage loops.
11. Failure states, limitations and support model.
12. What is reusable as a product pattern, what is unsuitable, and why.

Use public product documentation, official help pages, public demos/screenshots, trial access where legitimately available, and observed workflows. Do not attempt unauthorized access, scrape private customer data, copy proprietary source code or reproduce protected assets. The objective is functional and product-pattern analysis, not theft of implementation.

### 3.3 Feature disposition

Every observed capability receives one of these dispositions:

- Adopt: strong user value and suitable for the product.
- Localize: valuable but must change for Iran.
- Combine: capability overlaps with another module and should be integrated.
- Defer: valuable but not necessary for an early release.
- Reject: low differentiation, poor economics, excessive risk or inconsistent with self-directed positioning.
- Validate: promising but requires user or data evidence.

No capability enters the product architecture solely because a competitor has it.

## 4. Iranian localization lens

Every global capability must be tested against the following dimensions:

### Market and instrument localization
- Tehran market calendar, trading sessions, holidays and time zone.
- TSETMC instrument identifiers, market structure, price limits, queues, halts, order-book depth, liquidity and execution constraints.
- Shares, ETFs, equity funds, fixed-income funds, gold funds, leveraged funds, commodities, cash/FX and user-defined assets.
- NAV, market price, premium/discount, fund holdings, distributions and disclosure timing.
- Corporate actions, dividends, capital increases, symbol changes and suspensions.

### Economic localization
- Persistent inflation and purchasing-power changes.
- Rial depreciation and multi-currency exposure.
- Nominal return versus real return.
- Gold, FX/cash and fixed-income alternatives as important portfolio components.
- Toman/rial conventions, local fees, taxes and reporting practices where verified.

### Data localization
- TSETMC, Codal, BRSAPI and other approved sources.
- Source licensing, availability, latency, revisions, completeness and rate limits.
- Point-in-time history and publication timestamps.
- Distinction between observed, calculated, inferred, estimated, user-entered and simulated data.
- Explicit handling of unavailable, stale or conflicting observations.

### Regulatory and trust localization
- Feature-level Iranian legal review for security analysis, rankings, forecasts and personalized recommendations.
- No assumption that a disclaimer alone makes an activity permissible.
- Clear evidence, uncertainty, limitations and conflicts of interest.
- No autonomous trading, custody or discretionary management in the approved initial model.

### Infrastructure and operational localization
- Provider accessibility and sanctions exposure.
- Resilience to upstream outages and internet disruptions.
- Cost in local commercial conditions.
- Support, onboarding and payment realities.
- Data protection and security obligations.

## 5. Domestic competitor analysis workstream

This follows the international benchmark phase and checks local product-market fit, expectations and competitive gaps. It must not be skipped, but should not contaminate the global reference analysis prematurely.

Initial domestic candidate set from desk research:

- Polaris: multi-asset portfolio management, fund intelligence, NAV/holdings/flow analysis, alerts and dashboards.
- Rahavard 365: market data, charts, technical/fundamental analysis, screeners, watchlists and alerts.
- Boors365: technical/fundamental analysis, AI assistant, screening, forecasts/signals and charting.
- Mofid App: broker-led consolidated asset view, fund access, education, advisory and investment services.
- Fundbase: fund and portfolio analysis, subject to further feature verification.

For each local product inspect:
- Actual workflows, not only marketing claims.
- Coverage and data freshness.
- Strengths and usability.
- Trust, calculation transparency and error handling.
- Customer segment and pricing/packaging.
- Integration and switching costs.
- Missing workflows and unresolved user jobs.
- What should be adopted, localized further, differentiated against or rejected.

Domestic products are evidence of local expectations and competition; they are not automatically the target architecture.

## 6. Integrated target capability map

The following is the proposed product-level architecture to validate. It is a capability map, not a prescribed microservice map.

### A. Investor Workspace
The user's central environment:
- Home and financial overview.
- Multiple portfolios and investment accounts.
- Consolidated asset map.
- Watchlists and saved research.
- Tasks, alerts and pending reviews.
- Unified navigation and cross-module context.

### B. Identity, Investor Profile and Preferences
- Account lifecycle and identity.
- User profile and investor context.
- Objectives, horizon, liquidity needs, experience and self-described risk tolerance.
- Preferences, language, timezone and accessibility.
- Consent, privacy controls and data rights.
- Profile completeness by use case.
- User-controlled personalization.

### C. Asset, Account and Transaction Registry
- Asset/instrument master and identifiers.
- User accounts and portfolios.
- Transaction ledger and cash movements.
- Fees, taxes, dividends, distributions and corporate actions.
- Manual entry, import and reconciliation.
- User-defined/non-market assets with explicit valuation method and timestamp.

### D. Portfolio Intelligence
- Holdings, positions, cost basis and valuation.
- Total and period performance.
- Real/nominal/currency-aware returns where defensible.
- Allocation and concentration.
- Look-through exposure and overlap.
- Liquidity and execution constraints.
- Risk, drawdown and scenario analysis.
- Performance attribution and benchmark comparisons.
- Data quality and valuation confidence.

### E. Market and Instrument Intelligence
- Market overview and regime context.
- Instrument pages and histories.
- Technical, fundamental, valuation and liquidity data.
- Corporate actions and disclosures.
- Fund NAV, premium/discount, holdings and flow analysis.
- Macro, inflation, FX, gold and rates context.
- Source provenance, freshness and conflict resolution.

### F. Opportunity Research Workbench
- Screeners and discovery.
- Candidate watchlists and research cases.
- Structured analysis plans.
- Fundamental, technical, quantitative, event and liquidity research.
- Comparisons and historical analogues.
- Thesis, counter-thesis, risks and invalidation conditions.
- Evidence-linked research briefs.
- Internal candidate prioritization, subject to methodology and legal gates.

### G. Monitoring and Alert Centre
- User-defined conditions.
- Material portfolio and instrument changes.
- Market, fund and disclosure events.
- State-transition and multi-condition alerts.
- Alert prioritization, delivery, quiet hours and user controls.
- False-alert feedback and alert history.

### H. Investment Memory and Learning
- User's thesis and decision journal.
- Time-stamped evidence snapshot.
- Alternatives and risk considered.
- User-entered actions and intended horizon.
- Subsequent outcomes and review.
- Similar historical cases.
- Behavioral and process learning, with evidence and user control.

### I. Education and Contextual Guidance
- Explain concepts in the context of a user's question or holdings.
- Glossary and guided workflows.
- Tutorials and interpretation of metrics.
- Clear separation between education, factual analysis and regulated advice.

### J. Subscription, Entitlements and Customer Operations
- Plans, subscriptions, billing and entitlements.
- Usage limits and fair-use controls.
- Customer onboarding and support.
- Feedback, complaints and issue tracking.
- Product analytics, activation, retention and churn.
- Admin tools and controlled support access.

### K. Research and Agent Orchestration
- Research workflow planning.
- Bounded agents with explicit contracts and permissions.
- Deterministic analysis tools.
- Evidence retrieval and provenance.
- Counter-evidence and independent review.
- Sandbox hypothesis and strategy lifecycle.
- Cost, latency, quality and safety evaluation.

## 7. Cross-cutting architecture constraints

These are mandatory across all modules, not separate optional products:

### Data trust and financial correctness
- Canonical instrument identity and versioned data contracts.
- Full provenance and timestamp lineage.
- Deterministic transaction accounting and financial arithmetic.
- Reconciliation and correction history.
- No silent demo or stale-data fallback.
- Reproducible analytics and point-in-time research.

### Safety, security and privacy
- Secure-by-design and least privilege.
- Strong identity and server-side authorization.
- User/tenant data isolation.
- Sensitive-data minimization and user control.
- Encryption, secret management and secure software supply chain.
- Auditability, incident response, backup and recovery.
- AI/agent prompt-injection defenses, tool allow-lists and cross-user memory isolation.
- Security and privacy release gates.

### Scale and resilience
- Target of 1,000 concurrent active users, proven with realistic workload tests.
- Bounded background and agent workloads.
- Graceful degradation and provider failure isolation.
- Rate limits, quotas, back-pressure and observability.
- No production capacity claim without test evidence.

### Product and commercial coherence
- One consistent user identity and navigation.
- Shared domain definitions across modules.
- Clear entitlement boundaries.
- Instrumented user journeys and measurable value.
- Subscription value based on recurring user outcomes, not arbitrary feature fragmentation.

## 8. Integrated user journeys

The architecture must support coherent end-to-end journeys, not isolated feature pages:

1. **Understand my position:** create profile → register assets/accounts → enter/import transactions → verify valuations → view portfolio intelligence.
2. **Investigate an opportunity:** discover candidate → inspect instrument/fund → run analysis → review evidence and counter-evidence → save research case → make user's own decision.
3. **Monitor what matters:** define preferences/watchlist → detect material change → alert → inspect explanation → update research or portfolio context.
4. **Learn from a decision:** preserve thesis and evidence → record user's action → monitor subsequent events → review outcome → improve future process.
5. **Manage subscription and trust:** understand plan/entitlements → manage payment/preferences → control data → request support/export/deletion.

## 9. Product architecture validation gates

Do not freeze the architecture until the following artifacts exist:

- International product teardown reports.
- Capability-level comparison and evidence register.
- Iran localization matrix.
- Domestic competitor teardown reports.
- Consolidated feature disposition register.
- Target customer segments and priority jobs.
- Integrated capability map and module boundaries.
- End-to-end user journeys.
- Core domain concepts and ownership boundaries.
- Cross-cutting quality attributes: security, privacy, scale, resilience, data trust and accessibility.
- MVP/release slices mapped onto the target architecture.
- Explicit non-goals and regulatory boundaries.
- Evidence of customer value and commercial priority.

The architecture is approved when every proposed module has a clear user job, input/output contract, dependency, owner, localization rationale and release priority.

## 10. Development sequencing after architecture approval

The target architecture is integrated; implementation is incremental.

A provisional release sequence to validate:

- Foundation: identity/profile, asset registry, transaction ledger, provenance, security and platform shell.
- Portfolio Intelligence: portfolio view, accounting, performance, allocation, risk and review report.
- Market/Fund Intelligence: verified instrument and fund data, NAV/premium, liquidity and disclosures.
- Monitoring: watchlists, user conditions and material-change alerts.
- Opportunity Research: screeners, evidence-linked research cases and bounded agents.
- Investment Memory: decision journal, historical review and learning.
- Expansion: advanced personalization, more asset classes, professional capabilities and integrations.

The final sequence must reflect the reverse-engineering findings, user evidence, dependencies, risk and economics. Do not interpret this provisional list as authorization to code before product architecture approval.

## 11. Governance and decisions

- Product owner approves product direction, target customer, commercial model, release scope and material risk decisions.
- AI-led execution performs research, teardown, synthesis, architecture proposals, documentation, implementation and tests within the approved scope.
- Legal/regulatory conclusions require qualified Iranian counsel or authorized professionals.
- Security exceptions, new data rights, material vendor commitments and changes to the self-directed boundary require explicit approval.
- Product-specific source of truth: this repository.
- Company-wide governance: the separate Company repository.

## 12. Release candidate and module contracts

[Four domestic investigations](competitive-research/iran-four-teardown.md) change the first experience. Test the guest flow alongside portfolio import for time-constrained Iranian investors holding multiple funds across accounts. Their immediate task is to explain concentration before sharing transaction history. This segment remains a hypothesis.

|Owner and stage|Reads → owns and produces|Local constraint and boundary|
|---|---|---|
|A Workspace P0|Guest weights or authorized account selection → scoped view|Persian labels for whole versus selected assets. Never persist guest input implicitly|
|B Identity P0|Consent and preferences → versioned investor context|Tehran time and display currency. No account required for public examples|
|C Ledger P0|B scope, imported rows and instrument IDs → reconciled positions|Rial/toman and broker mapping. Only C writes real movements|
|D Analytics P0/P1|A or C, E snapshots → exposure paths and coverage, later simulations|Distinguish unknown composition from cash. No model scenario writes to C|
|E Data P0|Published reports and quotes → immutable source versions|Separate effective, published and retrieved times. Preserve corrections and unit type|
|F Research P0/P1|D exposure and E versions → comparisons and saved cases|Comparable fund groups, disclosure intervals and NAV times|
|G Alerts P1|B preferences, E revisions and D effects → trigger and delivery records|One alert per rule, revision and scope with local quiet hours|
|H Journal P0|B scope, D and F snapshots plus user thesis → immutable review|Keep original and revised views separate even when local filings change|
|I Education P0|Metric definition and provenance → Persian worked example|Explain denominator and data gaps in context|
|J Subscription P1|Account and plan → entitlements|Toman billing hypothesis. Preserve safety warnings and history|
|K Research support P1|Authorized E, D and F evidence → sourced explanation|No order or ledger writes. Abstain on missing evidence|

Stage 0 includes A3 guest and E7 revision history. Stage 1 adds D7 scenarios. The remaining stage assignments are governed by the functional catalogue. All joins use stable instrument IDs and versioned snapshots. The guest path uses public data with transient inputs. Importing a scenario into an account requires explicit consent and creates a hypothetical view only. A decision snapshot references the input scope, units, methodology, coverage and source versions. Corrections append linked revisions. For a historical replay exclude records published after the cutoff. Distinguish provider availability from when our system first received the data.

**Approval remains open under section 9.** No commercial validation, data license, signed-in competitor parity, load capacity or regulatory clearance is inferred from this review.

### Current status and next work

2026-12-28 — Four international research documents are available. The [Iranian market comparison](competitive-research/iran-landscape.md) covers 43 domestic products and adjacent services at public-source level. The [Features & Functions catalogue](features-and-functions.md) maps the A–K capabilities to acceptance examples and proposed release priorities.

Next complete the remaining signed-in comparisons using identical test data, verify data rights and coverage, and test the portfolio demo with customers before architecture approval. The technical stack remains open.

## 13. Research limitations

Public product pages establish advertised features, not the quality of internal calculations, actual user satisfaction, hidden workflow behavior or production reliability. Those require legitimate hands-on product testing, documentation, user research and independent evidence. Marketing claims must be labelled as claims until verified.
