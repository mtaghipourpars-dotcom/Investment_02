# Agent Architecture — Investment_02

**Date:** 2026-12-25  
**Product boundary:** Self-directed investing  
**Architecture style:** Hybrid deterministic core + bounded agent orchestration

## 1. Purpose

Agents discover and investigate research opportunities, coordinate analytical tools, challenge weak hypotheses and explain evidence. They do not own customer capital, decide the customer's action, submit orders or silently change production strategies.

The agent system is not a collection of chatbots that call APIs indiscriminately. It is a controlled research workflow with explicit task contracts, typed outputs, tool permissions, state transitions, budgets, provenance and evaluation.

## 2. Separation of concerns

### Deterministic software owns
- Market-data ingestion, normalization, storage and point-in-time retrieval.
- Data-quality rules and freshness checks.
- Indicator/statistical calculations and feature generation.
- Backtest simulation, costs and execution constraints.
- Approved scoring/ranking formulas and portfolio arithmetic.
- Alert threshold evaluation and state persistence.
- Authentication, authorization, audit and delivery.

### Agents own
- Choosing which approved analyses to run for a research question.
- Decomposing a broad market scan into bounded research tasks.
- Identifying missing or conflicting evidence and requesting additional analysis.
- Generating falsifiable research hypotheses and candidate analytical methods.
- Interpreting tool results, counterarguments and limitations.
- Producing concise, evidence-linked research briefs.
- Reviewing previous research outcomes and proposing improvements.

LLMs must not invent missing market data, perform authoritative financial arithmetic in prose, or treat unverified model output as fact.

## 3. Logical agent roles

| Agent | Inputs | Responsibilities | Output |
|---|---|---|---|
| Orchestrator | User scope, system policy, market state | Creates and supervises a bounded workflow | Research task graph |
| Market Context | Market aggregates, calendar, events | Describes regime and material market context | Context snapshot |
| Data Steward | Data lineage, freshness, quality checks | Determines whether evidence is fit for use | Quality verdict |
| Universe Scout | Approved instrument universe and filters | Finds candidates without asserting a trade | Candidate set |
| Opportunity Scout | Candidate set, market context | Proposes patterns and research questions | Hypotheses |
| Analysis Planner | Hypothesis, available tools | Selects analytical tests and dependencies | Analysis plan |
| Quant Researcher | Typed engine outputs | Interprets calculated evidence and robustness | Research findings |
| Strategy Lab | Research hypothesis and sandbox | Proposes/test new methods in isolation | Versioned research candidate |
| Backtest Reviewer | Backtest artifacts and assumptions | Challenges leakage, costs and execution realism | Validation report |
| Risk Challenger | Findings, instrument constraints | Searches for failure modes and counter-evidence | Risk review |
| Ranking Service/Agent | Approved feature vector and scoring version | Applies approved scoring; explains factors | Ranked research queue |
| Research Editor | Validated findings and risk review | Creates readable, balanced opportunity brief | Research brief |
| Alert Agent | State changes and user preferences | Decides whether a meaningful notification is warranted | Alert proposal |
| Learning Reviewer | Time-stamped thesis and later outcomes | Reviews calibration, misses and false positives | Evaluation findings |

These are logical responsibilities. Early implementations may combine roles; separation should follow clear contracts, not an arbitrary number of deployed agents.

## 4. Standard research workflow

1. Scheduler or user starts a scan within an approved universe and time window.
2. Orchestrator obtains a market-context snapshot.
3. Data Steward checks source, freshness, completeness, corporate-action handling and instrument identity.
4. If critical data checks fail, workflow stops or marks the candidate non-publishable.
5. Universe Scout screens candidates using deterministic filters.
6. Opportunity Scout proposes candidate hypotheses and records why each merits research.
7. Analysis Planner selects approved analysis tools based on hypothesis and available evidence.
8. Deterministic engines calculate features, statistics and scenarios.
9. Quant Researcher interprets the returned values; Risk Challenger actively searches for disconfirming evidence.
10. Backtest Reviewer is invoked when historical performance is claimed or a new strategy is proposed.
11. Approved ranking logic prioritizes the research queue; scores are not represented as probability of profit unless independently calibrated as such.
12. Research Editor creates the opportunity brief with evidence, counter-thesis, uncertainty and invalidation conditions.
13. Governance policy checks legal/product wording and publication permissions.
14. Delivery sends a user-controlled research notification; no order is placed.
15. Learning Reviewer compares the preserved time-stamped thesis with subsequent outcomes.

## 5. Agent contract

Every agent task must define:
- task_id and correlation_id;
- objective and bounded scope;
- permitted tools and data domains;
- input schema and provenance;
- output schema and evidence references;
- deadline, token/tool budget and retry policy;
- stop conditions and escalation conditions;
- model/prompt/tool versions;
- confidence/uncertainty representation;
- audit record.

Agents should return structured results, not only free-form prose. A result without provenance is not publishable evidence.

## 6. Opportunity object

Minimum conceptual fields:
- opportunity_id, instrument_id, market, created_at;
- data_snapshot_id, latest_observation_at, freshness_state;
- hypothesis_id, strategy_version and analysis_run_ids;
- horizon and opportunity_state;
- evidence_for, evidence_against and unresolved_questions;
- calculated_metrics and scoring_version;
- base/upside/downside scenarios;
- liquidity/execution constraints and key risks;
- invalidation_conditions and expiry;
- confidence calibration reference and limitations;
- publication/legal status;
- complete state-transition history.

Suggested states: New → Researching → Watching → Setup forming → Research candidate → Published research brief → Trigger condition observed → Invalidated/Expired/Reviewed. A state called “Published research brief” must not imply a buy/sell instruction.

## 7. Dynamic hypothesis and strategy lifecycle

Agents may create new research ideas, indicators, feature transformations or strategy hypotheses in a sandbox. They may not deploy them directly.

Lifecycle:
1. Discovery: explain the anomaly or research gap.
2. Hypothesis: define falsifiable statement and expected mechanism.
3. Specification: define universe, time horizon, features, labels and success/failure criteria.
4. Implementation: create isolated, version-controlled code/configuration.
5. Unit/property tests: validate calculations and edge cases.
6. Data-leakage review: point-in-time joins, survivorship, corporate actions and publication times.
7. Backtest: include costs, spread, queue/limit/halts and realistic fill assumptions.
8. Robustness: walk-forward, out-of-sample, regime splits, parameter sensitivity and benchmark comparison.
9. Independent challenge: Risk Challenger and Backtest Reviewer document weaknesses.
10. Human gate: product owner approves whether the candidate can enter a controlled evaluation.
11. Shadow/paper evaluation: observe without order execution.
12. Release: versioned promotion only after agreed gates; rollback remains possible.

## 8. Authority and safety matrix

| Action | Agent permission |
|---|---|
| Read approved market and portfolio data | Allowed by role and access policy |
| Run approved deterministic analysis | Allowed |
| Suggest new research hypothesis | Allowed |
| Generate code/config in isolated sandbox | Allowed with resource/security limits |
| Run backtest and simulation | Allowed in isolated environment |
| Change live scoring weights or active strategy | Requires explicit approval and versioned release |
| Change user portfolio or risk settings | Not allowed without user action |
| Send broker order or move money | Prohibited |
| Present unsupported certainty or guarantee | Prohibited |
| Publish personalized action-oriented security advice | Blocked pending written legal clearance and authorized operating model |

## 9. Iran market requirements

The workflow must explicitly account for:
- session calendar and timezone, initially around the previously discussed 08:45–12:30 session but never hard-coded as an eternal constant;
- price limits, queues, halts/reopenings, liquidity, spreads and possible non-executable theoretical prices;
- stale or delayed source feeds;
- instrument identity changes and corporate actions;
- point-in-time publication of fund holdings and disclosures;
- source licensing and rate limits.

The reported earlier research universe (Mowj, Ahrom, Ayar, Alton and Etemad) and local historical database (~2.5GB) are evidence to audit, not automatically production-approved scope.

## 10. Evaluation

Evaluate agents and the full workflow on:
- factuality and citation/provenance completeness;
- data-quality rejection accuracy;
- candidate precision and coverage;
- counter-evidence quality;
- hypothesis novelty and falsifiability;
- backtest leakage detection;
- stability across market regimes;
- calibration and confidence reliability;
- false alert rate and alert latency;
- cost, latency, retries and failure recovery;
- human review effort and user usefulness.

Use replayable historical snapshots and a fixed benchmark set. Keep a record of false positives, missed opportunities and analysis failures, not only successful examples.

## 11. Implementation sequence

1. Establish typed domain objects and deterministic data/analysis contracts.
2. Implement one bounded workflow: Data Steward → Universe Scout → Analysis Planner → deterministic engines → Risk Challenger → Research Editor.
3. Add replay and evaluation before adding more agents.
4. Add Strategy Lab only after backtest and point-in-time validation are reliable.
5. Add notifications only after false-alert controls and user preferences work.
6. Expand agent roles only when measured quality or maintainability improves.

## 12. Non-goals

No autonomous trading, custody, discretionary portfolio management, unreviewed strategy deployment, LLM-based authoritative calculations, or claims that a ranking score is a guaranteed return forecast.
