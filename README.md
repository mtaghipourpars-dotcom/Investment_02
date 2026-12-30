# Investment_02 — Lightweight Personal Investment System

**Active product direction (2026-12-30, owner-approved):** A simple visual personal investment system for Iranian individuals with low-to-medium financial literacy: quick multi-asset entry, portfolio value and USD/18k-gold comparisons, descriptive market snapshot/temperature, concentration/liquidity and alerts. No trade execution, custody, personalized buy/sell signals or obligatory detailed transaction accounting.

**Active source of truth for MVP scope and architecture:** [Lean MVP Reset — product baseline, logical design and next evidence gate](docs/lean-mvp-product-architecture.md). This supersedes conflicting legacy product scope and decision-first architecture for MVP; previous documents and releases remain historical reference. Phase B2/B3 advanced design is paused. Existing executable release is not the reset MVP. No production acceptance.

## Product promise
Help people understand what they own, how asset value changes in familiar benchmarks, what is happening in markets, where concentration/liquidity risks exist, and what changes deserve attention. Show factual data and limitations; no investment instruction.

## Source of truth
This repository is the canonical home for all product-specific decisions, requirements, research, plans, designs, technical work and operating procedures for Investment_02. From 2026-12-25 onward, new product changes belong here.

The separate Company repository is for company-wide governance, cross-product decisions and collaboration rules. The previous Investment repository is a historical/technical reference and initial code-review baseline; it is not the active product source of truth unless a specific migration is approved and documented here.

## Start here
- **Current approved direction — Lean MVP Reset**: [active scope, architecture, 33-capability disposition, validation gate](docs/lean-mvp-product-architecture.md). Next: data qualification and customer comprehension, not advanced Phase B2. The following releases are historical executable evidence, not the reset MVP.
- **Historical executable 1.2.0-data.1 — Public Evidence & Personal Investment Dossier**: [architecture and evidence](docs/data-and-investment-dossier.md) · [runbook](v1/README.md). Four directly retrieved World Bank annual datasets (44 observations including two explicit missing), immutable data versions, historical real-return calculation and per-user dossier with versioned plan, profile diffs, owner-scoped event history and session lifecycle. Exchange feed unavailable; all portfolio quotations remain synthetic; no production readiness.
- **Prior 1.1.0-studio.1 — Investment Decision Studio (local development release)**: [runbook](v1/README.md) · [customer journeys and 33-capability coverage](docs/product-experience-acceptance.md) · [increment evidence and architecture](docs/product-studio-release.md). Persian RTL decision-first workspace, integrated calculation engine and durable watch/rule/journal workflow. Synthetic data only; no production/customer acceptance claim.
- **Recovery increment 1 — functional development build, not V1.0 Operational Release**: [program audit and gates](docs/recovery-program.md) · [master traceability](docs/master-product-traceability.md) · [market/localization](docs/recovery-market-localization.md) · [current runbook](v1/README.md). Historical RC below remains evidence, not current production status.
- [Investment_02 V1.0.0-rc.1 — first runnable local candidate](v1/README.md) · [release and evidence register](docs/v1-release-register.md) — local fixture identity, durable SQLite, 33 visual capability routes; 93 Node checks + 30 scoped UI/commercial assertions pass; 1,000 paced local journeys pass integrity and provisional latency, 3 burst tests fail latency. No public release or production acceptance.
- [Production Data & Identity Platform — Increment 1](platform/README.md) · [team, backlog and evidence gates](docs/production-platform-delivery.md) — 50 local checks pass; PostgreSQL runtime and production acceptance BLOCKED; V4 unchanged.
- [Operational readiness increment — capacity, profile, audit, payments, security](docs/operational-readiness.md) — implementation and evidence gates; production not accepted.
- [Monetization model and unit economics — candidate](docs/monetization-model.md) · [Interactive plans and subscription demo](https://sarang-investment02-workspace-v4.partedheron16.chatgpt.site) — synthetic, no billing.
- [Integrated visual demo V4](https://sarang-investment02-workspace-v4.partedheron16.chatgpt.site) · [source and verification](prototype-v4/README.md) — 33 capability routes, synthetic shared session state; V3 preserved.
- [Prior product charter (historical; MVP scope superseded by Lean MVP Reset)](docs/product-charter.md)
- [Integrated demo v3](https://sarang-invest-02-demo.partedheron16.chatgpt.site) · [33 capabilities, references and rationale](docs/demo-coverage.md)
- [Executable Functional Reference Model — Slice 1](reference-model/README.md) — synthetic executable behavior, 27 scoped checks passed.
- [WHAT / HOW / PROOF — all 33 capability specifications](docs/capability-specs/README.md) — candidate functional baseline, dependency matrix, 113 capability tests, 8 integrated scenarios and synthetic reference checks.
- [Capability-to-architecture playbook](docs/capability-to-architecture-playbook.md) — proposed evidence-gated execution method.
- [Comprehensive product audit & reproducible QA baseline](docs/product-audit-v3.md) — 33 IDs reviewed, 20 VM cases (19 pass, 1 fail), product gate open.
- [UX architecture](docs/ux-architecture.md) · [Interactive prototype source](prototype/index.html)
- [Four Iranian competitor workflows and regression cases](docs/competitive-research/iran-four-teardown.md)
- [Features & Functions — acceptance criteria](docs/features-and-functions.md)
- [Iranian competitive landscape](docs/competitive-research/iran-landscape.md)
- [Integrated product architecture blueprint](docs/integrated-product-architecture.md)
- [Global benchmark and validation](docs/global-benchmark-and-validation.md)
- [Iranian product model](docs/iran-market-product-model.md)
- [Opportunity research track](docs/opportunity-research-track.md)
- [Agent architecture](docs/agent-architecture.md)
- [Agent operating pilot — Portfolio Intelligence](docs/agent-operating-pilot.md)
- [Preliminary asset audit — Portfolio Intelligence](docs/asset-audit.md)
- [Non-functional requirements — capacity, profile and security](docs/non-functional-requirements.md)
- [Product roadmap](docs/roadmap.md)
- [Decision log](docs/decision-log.md)
- [Prior discussion archive and evidence register](docs/prior-discussions-and-evidence.md)

## Operating rules
Active MVP scope is governed by the Lean MVP Reset; legacy research/decision rules below apply only to deferred capabilities and do not authorize their MVP implementation.
1. Preserve the self-directed model: ideas, research and decision support from the product; investment decisions and execution by the user.
2. Agents may discover hypotheses and run sandbox research/backtests, but cannot place orders or autonomously promote a new live strategy.
3. Do not promise returns, certainty, or guaranteed buy/sell timing.
4. Label every data point and analysis with source, timestamp, delay, quality and limitations.
5. Distinguish observed facts, calculated metrics, model estimates, hypotheses and editorial opinions.
6. No personalized security recommendations, explicit buy/sell/hold calls, or order execution until Iranian legal/regulatory scope has been reviewed and the required authorization/partner model is established.
7. Validate willingness to pay with a focused demo before building a broad platform.
8. Record every durable decision and convert completed recurring processes into reusable playbooks.
9. Keep company-level governance in Company; keep all Investment_02 product work here.
10. Treat 1,000 concurrent users, useful user profiles and Safety & Security as foundational product requirements; see the non-functional requirements document.
11. Finalize integrated product architecture before selecting and locking detailed technical architecture or starting major implementation.

## Status
Strategic direction: lightweight personal investing for users with low/medium financial literacy. Lean scope and logical architecture reset recorded; detailed calculation, source rights/quality, target-user usability, legal, security and 1,000 concurrent-user acceptance remain unverified. Historical research, prototypes, code and ADRs remain preserved.
