# Product Roadmap — Investment_02

**Date:** 2026-12-25  
**Approach:** Demo-first, evidence-gated, self-directed investing

## Guiding rule

Do not start by building the entire investment platform. Build the smallest coherent experience that solves a recurring problem, demonstrate it to real Iranian investors, test willingness to pay, then expand. Each stage has an evidence gate.

## Stage 0 — Product and regulatory framing
**Goal:** remove ambiguity before feature development.

Deliverables:
- Product charter and self-directed boundaries.
- Customer segment hypotheses.
- Competitor benchmark.
- Feature-level legal issue list and qualified Iranian regulatory review.
- Data inventory and source rights/availability assessment.
- Product promise and demo script.

Exit gate:
- One initial customer segment and one primary job selected.
- Legal boundary for the proposed demo understood.
- No critical data dependency assumed without evidence.

## Stage 1 — Portfolio Intelligence demo (recommended first)
**Goal:** show a useful whole-portfolio view for an Iranian individual investor.

Deliverables:
- User-entered portfolio.
- Mixed assets: shares, funds, gold, FX/cash and fixed income.
- Valuation and data provenance.
- Allocation, concentration and basic risk diagnostics.
- Nominal return; real/currency-aware views only with defensible data.
- Portfolio review report.
- Basic watchlist and alerts.
- Minimal decision journal.

Exit gate:
- At least 12–20 relevant target-user interviews.
- Observe at least 8 users completing a real portfolio task in demo.
- Identify repeated use case and top three pain points.
- Test a concrete paid offer; stated willingness alone is insufficient.
- Data quality and calculation checks pass for the supported instruments.
- Legal review clears the exact public feature set.

## Stage 2 — Opportunity Research Workbench
**Goal:** help users investigate and compare potential investments without taking control away from them.

Deliverables:
- Narrow instrument universe selected by evidence.
- Screener and comparison workspace.
- Research briefs with source links, timestamp, thesis and counter-thesis.
- Fundamental/technical/fund/liquidity metrics only where data is verified.
- Historical analogues and investment memory.
- Explainable alerts for material changes.

Exit gate:
- Demonstrated repeat use.
- Research outputs traceable to source data.
- Backtests, where used, pass point-in-time, cost, liquidity and execution checks.
- Regulatory approval for any ranked or action-oriented outputs.

## Stage 3 — Personalization and deeper intelligence
**Goal:** adapt information and monitoring to user context while respecting the self-directed model.

Potential deliverables:
- Goal/horizon-aware portfolio diagnostics.
- Risk scenario analysis.
- Cross-asset exposure and macro sensitivity.
- Custom research workflows.
- Behavioral pattern reviews.
- More advanced fund intelligence and historical memory.

Exit gate:
- Clear incremental retention or conversion improvement.
- Personalization legally cleared and demonstrably useful.

## Stage 4 — Ecosystem and partnerships
Potential options, not commitments:
- Licensed advisory/financial-institution partnership for regulated recommendations.
- Broker data integrations where permitted.
- Professional tools for analysts and financial educators.
- B2B2C distribution.

Do not add order execution, custody or discretionary management merely because a partner offers an API. Such a change would require a new strategic and legal decision.

## Workstream ownership

- Product direction, target segment, commercial model and major risk decisions: product owner.
- Research, requirements, architecture, development, QA, documentation and implementation proposals: AI-led execution within approved scope.
- Legal interpretation and regulated activities: qualified professionals/authorized institutions; AI research is not legal clearance.
- Marketing and sales validation: part of product work from the first demo, not a later phase.

## First 30-day execution sequence (indicative, not a commitment)
1. Audit available product/repository assets and identify reusable code versus demo-only behavior.
2. Draft the Portfolio Intelligence demo workflow and sample data contract.
3. Create a small instrument/data-source matrix for a narrow initial universe.
4. Build a clickable demo with explicit sample/demo labels.
5. Prepare interview tasks and a paid-offer test.
6. Run interviews/demos and capture objections.
7. Decide whether to proceed, narrow, reposition or stop based on evidence.

## Release gates
No public launch until:
- Data provenance and stale-data handling work.
- Authentication and user data privacy are reviewed.
- Calculations are tested and independently reconciled.
- Demo/static values cannot masquerade as real values.
- Legal scope and customer-facing language are reviewed.
- Support, incident and rollback procedures exist.