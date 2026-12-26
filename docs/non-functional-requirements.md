# Non-Functional Requirements — Capacity, Identity, Profile & Security

**Status:** Owner-approved product constraints; engineering baselines below are provisional until workload discovery and threat modelling are complete.  
**Date:** 2026-12-26

## 1. Purpose and authority

This document records three non-negotiable product constraints:

1. The system must support **1,000 concurrent users**.
2. Every user must have a complete, useful and maintainable personal profile.
3. **Safety & Security are release-blocking requirements**, not optional hardening work.

These requirements apply to the application, APIs, data stores, background jobs, agent workflows, integrations, operations and release process.

This document does not claim that the current repository or any existing prototype meets these requirements.

## 2. Capacity and performance

### 2.1 Approved capacity requirement

The product must support 1,000 simultaneously active authenticated users without data leakage, unacceptable degradation, loss of writes or uncontrolled queue growth.

"1,000 concurrent users" must not be interpreted as 1,000 open browser tabs alone. Acceptance must be based on concurrent user journeys and measured request/processing load.

### 2.2 Provisional workload model

Until real usage telemetry exists, use this as a planning hypothesis for the first load-test design, not as a final contractual SLA:

- 1,000 authenticated virtual users executing representative journeys.
- A mix of profile reads/updates, portfolio reads, transaction writes, watchlist operations and dashboard refreshes.
- Separate load profiles for ordinary API traffic, database-intensive portfolio calculations, market-data ingestion and agent/research jobs.
- Burst traffic and reconnect/retry behavior must be included.
- Agent and report-generation workloads must be isolated from latency-sensitive interactive requests.

The exact requests-per-second mix, payload sizes, percentile latency objectives, availability target, geographic distribution and test duration must be agreed after the first API and user-journey contracts are defined. Do not invent a passing capacity claim from session count alone.

### 2.3 Required engineering properties

- Stateless application/API instances where practical, allowing horizontal scaling.
- Durable shared persistence; no business-critical in-memory-only state.
- Explicit database connection pooling and bounded concurrency.
- Pagination and bounded result sizes for all collection APIs.
- Caching only where invalidation and user/tenant isolation are defined.
- Background queues for expensive reports, imports, scans and agent workflows.
- Back-pressure, rate limits, timeouts, retries with jitter and idempotency for retryable writes.
- Per-user and global resource quotas for expensive operations.
- Graceful degradation when market-data providers or AI services fail.
- Observability for request rate, latency percentiles, error rate, saturation, queue depth, database load and provider health.

### 2.4 Capacity acceptance

Before public launch, execute and retain reproducible load-test evidence for:

- 1,000 concurrent authenticated user journeys;
- normal, burst and sustained load;
- mixed read/write traffic and realistic data volumes;
- concurrent portfolio calculations and background jobs;
- database saturation and connection-pool behavior;
- cache cold-start and cache failure;
- dependency/provider slowdown and recovery;
- graceful rejection/throttling rather than cascading failure.

The report must include test environment, build/commit, workload model, duration, throughput, latency percentiles, errors, resource use, bottlenecks and remediation. A test of 1,000 idle sessions is insufficient.

## 3. User identity and profile

### 3.1 Product requirement

Every account must have a persistent, user-owned profile that supports the product's workflows. The profile is not merely a registration record.

### 3.2 Profile domains

The profile model should be modular and versioned, with fields grouped by purpose:

- **Account and identity:** stable internal user ID, verified login identifiers, account status, creation/update timestamps.
- **Personalisation preferences:** language, display preferences, timezone, notification channels and quiet hours.
- **Investor context:** experience level, knowledge preferences and self-described investment approach.
- **Objectives and constraints:** investment horizon, goals, liquidity needs, constraints and user-stated risk tolerance.
- **Portfolio relationship:** links to the user's portfolios, accounts, assets and watchlists; financial records should remain in their appropriate domain tables, not be embedded as an unstructured profile blob.
- **Research and monitoring preferences:** selected markets/instruments, alert preferences, topics and frequency.
- **Consent and privacy controls:** terms/privacy versions, optional processing consents, communication preferences and timestamps.
- **Profile completeness:** explicit completion state by feature/use case, not a single misleading percentage.

### 3.3 Data minimisation and user control

"Complete" means sufficient for useful product behaviour, not maximum collection of personal information.

- Collect a field only where its purpose and use are defined.
- Make optional fields clearly optional.
- Explain why sensitive financial/context data is requested.
- Allow users to view and correct their information.
- Define export, deletion, retention and account-closure workflows.
- Do not expose personal financial profile data to other users.
- Do not use profile fields to generate personalised security recommendations until the legal/product gate is cleared.
- Separate identity credentials from investment and portfolio domain data.
- Never store passwords in plaintext or in application-managed reversible form.

## 4. Safety, security and privacy baseline

### 4.1 Security principles

- Secure by design and default; least privilege; deny by default.
- Explicit separation between authentication (who the user is) and authorisation (what they may access).
- Strong tenant/user isolation enforced server-side on every data access path.
- No reliance on client-side checks for data protection.
- Encryption in transit and encryption at rest for production data and backups.
- Centralised secret management; no secrets, tokens or private keys in source control, logs or client bundles.
- Security events and privileged actions must be auditable.
- Security controls must be tested continuously, not only before launch.

### 4.2 Minimum control areas

**Identity and access**
- Secure account lifecycle, email/phone verification as appropriate, session expiry and revocation.
- MFA for administrators and privileged operators; stronger authentication options should be evaluated for customers.
- Role- and resource-based authorisation, with explicit ownership checks.
- Protection against credential stuffing, brute force, session fixation and account enumeration.
- Secure password reset and account recovery.

**Application and API**
- Input validation using schemas; output encoding; CSRF protection where applicable.
- Rate limiting, abuse detection, request-size limits and safe error responses.
- Protection against injection, broken access control, SSRF, insecure deserialisation and common web/API vulnerabilities.
- CORS allow-listing; secure cookie settings; security headers.
- Idempotency and replay protection for sensitive state-changing operations.

**Data**
- Tenant isolation tests for every resource type and API route.
- Classification of identity, contact, financial, behavioural and operational data.
- Data minimisation, retention, deletion and export controls.
- Backups encrypted and access-controlled; restore tests required.
- Logs must not contain passwords, tokens, secrets or unnecessary personal/financial data.

**Infrastructure and software supply chain**
- Separate development, test and production environments and credentials.
- Dependency and container vulnerability scanning.
- Secret scanning, static analysis and automated tests in CI.
- Reproducible builds, protected release process and rollback capability.
- Least-privilege service identities and restricted network access.
- Security monitoring, alerting and documented incident response.

**AI and agent security**
- Treat user input, uploaded documents, market data and retrieved web content as untrusted.
- Defend against prompt injection and indirect prompt injection.
- Tool allow-lists and per-agent permissions; no unrestricted shell, database or network access.
- Enforce user/tenant data scope outside the model; never rely on prompts for authorisation.
- Prevent cross-user retrieval through vector stores, caches, logs and shared agent memory.
- Require structured output validation before any result is used downstream.
- No agent may change account settings, portfolio records, permissions, live scoring or production strategy without the relevant explicit user/owner approval.
- No autonomous order placement, custody or money movement.

### 4.3 Security release gates

A release is blocked if any of the following applies:

- Known unresolved critical or high-severity security vulnerabilities without an explicitly approved, time-bounded exception.
- Unverified user/tenant isolation or a cross-account data access path.
- Secrets or credentials exposed in code, build artifacts, logs or client-side bundles.
- Missing backup/restore evidence for production data.
- No audit trail for privileged actions or security-relevant events.
- No incident detection, escalation and containment procedure.
- No review of the threat model for new high-risk features or integrations.

Before paid public release, complete an independent security review and penetration test proportionate to the exposed surface and data sensitivity. Record findings, owners, remediation and retest evidence.

## 5. Architecture implications

The requirements imply the following architectural boundaries, without prematurely selecting a cloud vendor or forcing microservices:

- A persistent relational system of record for users, profiles, portfolios, transactions, permissions and audit references.
- A clearly separated market-data ingestion and normalisation boundary.
- Deterministic financial calculation services separated from LLM/agent interpretation.
- Background job processing for expensive or long-running work.
- Centralised identity and server-enforced authorisation.
- Explicit tenant ownership on all user-scoped records.
- Central observability, audit logging, backup and recovery.
- Versioned APIs and domain contracts to allow horizontal scaling and later service extraction.

A modular monolith with separately scalable workers is a candidate starting point; it is a recommendation to validate, not an approved final architecture. Avoid premature microservices unless measured scale, isolation or team ownership justifies them.

## 6. Verification matrix

| Requirement | Evidence required | Release gate |
|---|---|---|
| 1,000 concurrent users | Reproducible load test with realistic journeys and workload | Before public launch |
| Durable user/profile data | Persistence, migration, backup and restore tests | Before customer data |
| Profile completeness and control | Field-purpose map, view/edit/export/delete tests | Before customer demo using real data |
| Tenant isolation | Automated negative tests across all user-scoped resources | Before any external user access |
| Authentication and authorisation | Threat model and end-to-end tests | Before any external user access |
| Agent isolation | Tool-permission and cross-tenant retrieval tests | Before agent features are exposed |
| Security posture | SAST, dependency/secret scans, independent review and penetration test | Before paid public launch |
| Operational resilience | Monitoring, incident response, rollback and restore drills | Before public launch |

## 7. Open engineering decisions

The following must be resolved through architecture and workload evidence, not guesswork:

1. Identity provider and account-recovery design.
2. Relational database and hosting choice.
3. Whether and where a cache/queue is required.
4. Initial deployment topology and autoscaling limits.
5. Exact SLOs and realistic requests-per-second workload for the 1,000-user target.
6. Data residency, provider contracts and applicable privacy/security obligations.
7. Threat model and security testing scope for the first demo and public release.

## 8. Decision rule

Capacity and security are architecture constraints from the first implementation. They are not reasons to build an oversized distributed system on day one. Start with the simplest architecture that can be measured, secured, tested and horizontally scaled; prove the 1,000-user requirement with load tests before making a production claim.
