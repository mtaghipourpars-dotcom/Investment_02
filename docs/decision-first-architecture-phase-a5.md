# Investment_02 — Phase A.5: Logical Architecture Closure
۳۰ دسامبر ۲۰۲۶ | Design only. Baseline: [architecture](decision-first-system-architecture.md), [Phase A](decision-first-architecture-elaboration.md), commit c2bf630e63934bd6950bee611a361a49ffb5a604. این سند متمم است؛ در تعارض صریح، متمم مقدم است. ۱۲ Context، self-directed investing، عدم اجرای معامله و dashboard subordinate projection حفظ می‌شوند. هیچ کد، UI، vendor یا deployment تغییر نمی‌کند. اعداد fixture فرضی‌اند؛ مجوز منابع، آستانه ریسک، retention و اعتبارسنجی مدل باز هستند.

## 1. Independent baseline review and acceptance
Reviewer agent read exact blob 043c1ec2700f21d5eceb43dd379c1a41b1b33e67 at baseline, read-only. Findings: actual G3 (§3 L46–60), G4 (§4 L62–69), G6 (§6 L82–101), G12 (§7 L103–121) substantive, not headings; all conditional pending refinement. G5 already pins policy epoch; G1 already uses mandate/criteria; G2 already BLOCK wins. New finding: circular risk/explanation/revision hash dependency. 
| Gap | Baseline evidence | A.5 remedy |
|---|---|---|
| G1 | §1 ADR09 | weights, uncertainty and abstention |
| G2 | §2 ADR10 | separate P0, policy coverage |
| G3 | §3 ADR11 | named process states, compensation |
| G4 | §4 ADR12 | verifier, key custody and bounded anchoring |
| G5 | §5 ADR13 | materiality, policy and action linkage race |
| G6 | §6 ADR14 | diagram and boundary-specific STRIDE |
| G12 | §7 ADR15 | version support and release gate |
Each specification requires owner, typed contract/state table, invariants, acceptance scenarios and ADR. Reviewer disposition baseline conditional, not operational PASS; augmented design still needs second independent acceptance. 

## 2. G1 Criteria & uncertainty (ADR16)
C02 owns mandate/preferences, C07 permitted weight ranges/core rules, C06 resolved CriteriaProfileVersion, C11 proposals only. Profile {id,parent,mandateVersion,policyRef,criteria[{definitionVersion,weight,range,anchors,critical,evidencePolicyRef}],approvalRef,effectiveFrom/To,knownAt,hash}. Resolve policy constraints then explicit investor weights then approved defaults; sum=1, nonnegative, within ranges; infeasible/missing -> INVALID_CRITERIA, no silent normalization. Hard constraints never weighted; freeze before comparison. Changed weights new revision; C11 proposal requires G11 governance and investor mandate acceptance if preferences change.
UncertaintyDescriptor {kind EPISTEMIC|ALEATORY|MIXED,bounds,meaning,methodRef,scenarioRef,distributionRef?,calibrationRef?}. Epistemic interval not probability; aleatory only calibrated approved distribution, dependence and horizon explicit; mixed propagate common scenarios across admissible bounds, report both, no independence assumed. Unsupported probability => hypothetical stress only. Robust dominance only across permissible weights and bounds; overlap INDETERMINATE. Critical missing -> INSUFFICIENT_EVIDENCE; baseline NO_ACTION always considered, distinct from explicit no-action chosen/rejected/expired. RequestEvidence {caseRef,missingRefs,reason,dueAt}; retry bounded only with changed evidence; no forced rank. 
Metrics per session/profile/model, unique final case/window: inconclusive_rate=indeterminate/eligible evaluated; insufficient_rate=insufficient/attempted; no_action_rate=explicit no-action/valid completed (separate baseline favored vs human chosen); sensitivity flip rate=unstable/comparisons. Zero denominator unavailable; synthetic separate. C11 investigates threshold set by approved metric policy, never tunes down abstention by bypassing controls.
Acceptance: inadmissible weights reject; overlap remains indeterminate; missing critical abstains; uncalibrated distribution no probability; no-action distinct.

## 3. G2 P0, policy coverage & publication (ADR17)
C07 RootControlVersion independent from RiskPolicyVersion P1–P3. Root invariants auth, scope/consent, evidence rights/quality, mandatory critical audit, no order/custody, no model authority, no overriding hard controls. Ordinary PolicyVersion cannot modify P0. RootControlChange {proposalRef,currentRootRef,diff,justification,impact,threatReview,coverageEvidence,securityApproval,independentRiskApproval,ownerAuthorization,activation,rollbackRef,signatureRefs}. Distinct proposer/approver principals, dual security/risk plus owner authority, C12 separately anchored audit, emergency tighten/disable only. Removing root invariant requires separately approved scope change outside phase. Rollback new epoch, never silence history.
Typed rule table coverage: partitions enum and numeric intervals including endpoints, unknown/missing/invalid and proven N/A. Within level intersection of hard limits and severity BLOCK>UNKNOWN_BLOCKING>WARN>PASS; PASS never cancels BLOCK. Impossible intersection BLOCK, incompatible semantics/units -> INVALID_POLICY or blocking unknown. No arbitrary specificity override. Release: type/units/reference check→coverage/overlap/satisfiability and regression→independent approval→atomic active pointer+scope root/policy epoch and audit. Failed validation keeps prior valid version; no valid policy => block. New policy version invalidates dependent current authority per G5; historical approval retained. No actual numerical thresholds authorized.
Acceptance: conflict, incomplete partition, no policy, invalid root approver, activation after old approval; fail closed.

## 4. G3 durable coordination (ADR18)
Choose durable application state machine + outbox over sync chain/choreography; vendor deferred, workflow owns no domain rule. Instance {id,kind,scope,revision,step,stepVersion,expectedRefs,deadlineAt,attempt,nextAttempt,commandKey,lastError,terminalResult}. CAS+owner-local state/outbox; resume persisted step and receipt; bounded transient retry, nonretryable authorization/risk failures, late version mismatch rejected. 
| Process | Trigger→transitions | Failure/expiry |
|---|---|---|
| DecisionLifecycle C06 | Open→Draft→EvidenceReady→Evaluated→RiskCleared→AwaitingReview→Approved/Rejected | Blocked/InsufficientEvidence/NoAction; Superseded new revision; Expired withdraw review |
| RebalancingFlow C06 | mandate/ledger change→pin cut→hypothetical alternatives/no action→risk→review→planning closed or awaiting external fact | stale supersede; no orders or reverse monetary actions |
| ExternalActionReconciliation C10 | Record→REPORTED/OBSERVED→match C04→MATCHED/DISPUTED/UNRECONCILED | dispute case, no artificial posting; deadline unreconciled; G7/G8 detail pending |
| OutcomeObservation C10 | qualified action/no action→open window→collect→close→OutcomeMeasured | missing evidence insufficient, late corrections new version |
| DecisionExpiry C06 | scheduler/query→earliest dependency deadline→Expired | sync gate now>=deadline even scheduler down |
| Monitoring C09 | event/timer→rule→dedup signal→alert→optional OpenDecision | eventual, retract not erase; no approval |
| Learning C11 | Outcome→Evaluate→Hypothesis→governance | rejected retained, no auto release |
| Assurance C12 | audit intent→verify→checkpoint or alert | independent fail-closed gate |
Consistency: C01/03/04/07 authority mutations strong owner-local + fence; C06/C08 approval strong atomic shared logical boundary incl C07 risk, no remote/LLM; C10 record strong owner-local, association gate same authoritative fence; C04 reconciliation vs C10 match eventual with explicit pending facts; C09/C11/projections eventual with watermark; C12 archive eventual, intent strong. Historical Approved fact separate current validity VALID/SUPERSEDED/EXPIRED/REVOKED/UNKNOWN. Outage before evaluation InsufficientEvidence; after approval expiry or supersede. Crash before commit no advance, after commit redelivery; duplicate differing payload conflict; no history erasure.
Acceptance: duplicated/reordered/late result, crash before/after, missed scheduler, no audit, lost approval reply.

## 5. G4 audit assurance (ADR19)
C12 independent AssuranceVerifier distinct from domain writer/storage admin; distinct KeyCustodian, protected non-exportable signing boundary, dual control generate/rotate. KeyLifecycle {keyId,algorithm,publicVerifyRef,state,notBefore/After,rotationRef,compromiseAt,authorityRefs}. Anchor key transition, retain public keys as lawful; suspected compromise marks UNTRUSTED range and stops signing, no rewrite. Canonical encoding: deterministic UTF-8 field order per version, exact numeric representation and UTC format, explicit null vs omitted, domain separation with length-framed fields; reject ambiguous types; pin canonicalization version. 
AuditIntent atomic with sensitive facts; hash chain per scope/shard, bounded batch, sequence assigned atomically, each segment links prior closing checkpoint. Independent signed manifest includes chainId, first/last seq,count,lastHash,priorAnchor,time,keyId; independent protected archive. Verify on every closed batch, scheduled sweep before approved deadline, startup/restore, key changes, missing heartbeat and incident. IntegrityHealth {scope,verifiedThrough,anchorRef,lastChecked,unanchoredCount,oldestUnanchoredAt,VERIFIED|PENDING_BOUNDED|FAILED|UNKNOWN,reason}. MaxUnanchoredDuration/Records required versioned risk policy; no unlimited pending. Sensitive mutation allowed only durable intent and healthy/bounded state. Failed/unknown/over-bound blocks affected scopes, quarantine projections, independent incident; ambiguity wider fail closed. Recovery from verified archive, reconcile facts/intents, dual-approved recovery evidence. 
RetentionClass {purpose,basis,classification,min/maxRetention,hold,eraseAction,approvalRef}; independent tamper-resistant write-once class and authorized expiry/hold/restore/export; separate private PII, no raw low-entropy hash, minimal lawful commitment and erasure tombstone. Actual legal duration unresolved; if erasure/immutability conflict block ingestion until qualified legal review. G15 sizes shards/batch/verification/backpressure 1000 users; not tested.
Acceptance: missing suffix, gap, corrupt hashes/signatures, compromised key, late anchor, audit outage, lawful erasure/hold, restore. 

## 6. G5 materiality & external observation race (ADR20)
C07 MaterialityPolicyVersion {id,root/policyRef,scope,dependencyKind,metric,unit,aggregation,threshold,comparator,basisCutRef,lookbackWindow,allowedExemption,critical,expiry,approvalRef}. Never exempt P0, consent/auth, root/policy version, source revoke/licence/critical quality, model revocation, deadline. For portfolio/market/mandate: cumulative delta from pinned cut, not per event; exposure, liquidity, concentration, composition and constraints; missing threshold/unknown impact/hard limit crossing invalidates. Prove unrelated dependency disjoint. Nonmaterial exception requires MaterialityAssessment {revisionRef,oldCut,newObservedVector,policyRef,perMetricDelta,reason,validUntil,hash}; no rewriting cut. Gate compares exact current authoritative vector or approved assessment bound to vector, still-valid risk and deadline; new change recheck. Fixture only: permitted hypothetical soft metric delta <=0.5 percentage point; +0.3 then +0.3 exceeds from original -> stale. Actual limits pending.
C10 records historical external fact, not system execution. RecordExternalAction {claimed/observedAt,receivedAt,sourceRef,actor,case/revisionRef?,externalRef,classification,expectedActionRecordVersion,key}. For attesting decision linkage, same short atomic scoped fence at record, not reuse prior query. T10 approved, T11 status pass, T11.5 portfolio changes, T12 observation -> LINK_STALE_OR_UNVERIFIED; fact preserved, independent C04 reconciliation. No backdated approval; use effective/known-at and verified source for historical association; no authority to trade. 
Metrics stale_review_rate=stale/unique review attempts; post_approval_invalidation_rate=invalidated/approved cases; group by dependency/magnitude, investigate high rates, no automatic threshold relaxation. Test cumulative delta, threshold equality, unrelated update, policy change, action/approval race, retry and lag.

## 7. G6 threat boundaries and isolation (ADR21)
```mermaid
flowchart TD
 U[User / channel] -->|B1 identity| API[API perimeter]
 API -->|B2 scope and purpose| D[Owned domain contexts]
 D -->|B3 scoped data access| S[Owner stores and audit intent]
 X[External source] -->|B4 quarantine| E[C03 ingestion ACL]
 E --> D
 D -->|B5 minimized read only| A[AI / tools sandbox]
 D -->|B7 contracts| Q[Event consumers / projections]
 O[Privileged ops / auditor] -->|B6 independent scope| V[C12 assurance / signing]
 S --> V
```
B1 verifies identity/session/MFA sensitive roles; B2 application checks action/resource/tenant/principal/purpose/consent/state; B3 owner APIs and storage row-scope; B4 rights/authenticity/digest quarantine; B5 minimized read context and tool broker; B6 independent identity and dual control; B7 authenticated producer, schema/scope and allowed consumer. STRIDE per boundary; threat→mitigation; each negative test expects rejection, audit, no forbidden side effect.
| Boundary | S spoof | T tamper | R repudiation | I disclosure | D denial | E escalation |
|---|---|---|---|---|---|---|
| B1 | stolen identity→revocation/MFA | forged request→session/input integrity | deny action→request/session audit | token leak→protected channel/no token log | flood→quota | forged role→server identity |
| B2 | fake service→credential | changed revision→CAS | deny approval→actor/revision audit | IDOR→purpose/scope gate | flood→budget | role escalation→PBAC default deny |
| B3 | writer spoof→owner identity | ledger rewrite→append/fence | omitted mutation→atomic audit intent | cross-row read→store scope | hot scope→bounded resource/lock | foreign write→owner boundary |
| B4 | fake feed→registry auth | modified quote→digest/DQ | deny provenance→raw receipt | statement leak→classification | oversized/feed stall→quota/timeout | embedded code→passive parse |
| B5 | model impersonation→allowlist | injection→G21 validation | deny claim→trace | prompt exfil→minimize/egress ACL | loop→budget | write tool→no authority ports |
| B6 | admin spoof→MFA/separate identity | anchor change→immutable archive | disputed export→dual trail | key/log access→purpose scope | verifier overload→isolated capacity | single actor root change→segregation |
| B7 | fake publisher→identity allowlist | altered event→schema/digest/sequence | dropped event→outbox/checkpoint | PII bus leak→classification | poison replay→quarantine/backpressure | projection command→no write port |
Tenant model logical row-scope with app and store enforcement chosen over schema/db per tenant (cost/complexity vs isolation); key/ref/cache/search/export tenant+ownerPrincipal. Membership alone no permission to private dossier. No UI-only/post-query filter. Public evidence separated. Physical store must support equivalent mandatory scope; if not, reject. ConsentGrant {id,principal,tenant,purpose,data/actions,noticeVersion,basisRef,grantedAt,expiresAt,version,state,revokedAt?}; GRANTED→REVOKED/EXPIRED; new grant new version, audit; atomic fence, every queued job/read and in-flight output recheck. Purpose/legal basis separate for mandatory/optional. Authenticated encrypted transit between network boundaries, workload auth on separation, not fictitious mTLS in-process; scoped encryption keys for tenant private payload, backups and exports; distinct signing/root keys, tenant-separated key access and rotation, restore validation. Secrets protected logical vault, scoped short-lived credentials, deny agent/log, audited emergency access. Residual supply chain/insider and actual provider key mechanisms require later validation; no claim legal compliance.

## 8. G9 Source Registry & Evidence Quality (ADR22)
C03 owns source contract, rights and validity. SourceContractVersion {sourceId,version,providerIdentity,authorityType OFFICIAL|LICENSED|USER_PROVIDED|OTHER,datasets/instruments,licenseRef,allowedPurposes,redistribution/export,entitlement,marketSession/calendarRef,fieldSchema,units,currency,timezone,granularity,publicationSchedule,expectedLag,maxAge,coverageRule,qualityRules,authenticityMethod,correctionProtocol,priority,ownerApprovalRef,state,validFrom/To,knownAt}. No real provider/SLA invented. DRAFT→RIGHTS_REVIEW→QUALITY_REVIEW→ACTIVE→SUSPENDED/REVOKED/RETIRED. SourceActivated/SourceSuspended/Revoked, EvidenceAccepted/Corrected/Quarantined. 
ObservationVersion {sourceContractRef,sourceRecordId,canonicalInstrumentRef,metric/unit,rawUnit,conversionRef,value,quality,contentDigest,rawLocator,EffectiveTime,PublishedAt?,KnownAt,RecordedAt,sourceRevision,correctionOf?,classification}; retention subject to rights. Ingest ACL exact IRR/toman conversion, canonical symbol identity, reference/corporate action version, verified calendar/halts/session. Gates rights→schema/units→time/coverage→plausibility/duplicates/correction→quality. States ACCEPTED/PARTIAL/STALE/CONFLICTED/QUARANTINED/REVOKED. Conflict not averaged; approved precedence per metric, unresolved critical UNKNOWN. Duplicate logical key+digest idempotent, differing digest dispute/correction. 
SourceHealth {sourceRef,sessionRef,lastAccepted/expectedAt,lag,coverageNumer/Denom,availability,lastError,freshness,status}. Outage retains historical data with stale label, no synthetic substitution; alternative only approved comparable source and new cut. Revocation/quality invalidation increments scoped validity fence atomically. Lineage source→raw receipt→normalization→observation→claim→revision/approval→outcome. Acceptance: no rights, malformed unit, outage mid-case, correction, missing calendar, conflicts, partial coverage; never claim live good data. Real onboarding pending.

## 9. G10 ExplanationBundle (ADR23)
C06 owns final artifact; C05 claims/C07 risk/C08 review independent. Fix circular hash: AnalyticalRevisionPayload (no risk or explanation hashes) -> analysisHash; RiskAssessment binds analysisHash and cut; ExplanationBundle binds analysisHash and assessmentHash; ReviewPackage hash binds all three and exact revision/expiry/acknowledgements. C08 approval signs/references package, never includes itself in digest. 
Bundle {id,schemaVersion,revisionRef,analysisHash,cutRef,decisionStatus,criteriaRef,modelRefs,alternatives/noAction,intervals,coverage,scenario/sensitivity,claimRefs[{claimId,type FACT|DERIVED|HYPOTHESIS|UNKNOWN,proposition,sourceLocator/version,digest,unit,period,methodRef,supports/challenges,uncertainty}],exclusions,riskAssessmentRef/hash,reasons,unknowns,limitations,validUntil,outputTraceRef,validatorRef,verificationStatus,canonicalHash}. Derived claims trace formula and inputs; hypotheses/contradictions explicit; independent validator verifies scope/rights, known-at cut, unit/period, reproducible formulas, no-action, material risk flags and citation fidelity (manual independent check when semantic validation not mechanically decidable). Material unsupported/ambiguous blocks review, nonmaterial omission marked. Optional narrative from validated facts, discard invalid narrative. Original stored according to rights; deterministic replay of structured computation, no bitwise LLM promise. Current vs historical explanation and erasure limitation explicit. Acceptance: false citation, forged metric, altered bundle, missing adverse evidence, unauthorized source.

## 10. G11 Learning Governance (ADR24)
C11 ModelVersionRecord {modelId,type METHOD|STATISTICAL|LLM_PROMPT|CRITERIA_PROPOSAL,version,hash,training/evaluation receipts & rights,feature/label definitions,horizon,splitRef,baselineRef,validationReport,approvedScopes,limitations,driftPolicy,author,independentValidator,approvalRefs,effectiveFrom/To,status}. DRAFT→OFFLINE_EVALUATION→VALIDATED→SHADOW→APPROVED→ACTIVE→SUSPENDED/RETIRED. Author distinct validator; independent risk/security review and explicit owner approval, no online self-learning or automatic promotion. EvaluationRun pinned datasets and known-at cutoff avoid look-ahead; temporal train/calibration/test split, survivorship/leakage checks, compare no-action and existing model, uncertainty/calibration, stability, costs, privacy/rights, explanation fidelity, abstention and error. Actual vs claimed/unreconciled vs counterfactual outcomes separate, no realized label without evidence. Metrics threshold/sample/denominator approved, no profit guarantees.
PromotionGate {proposal,baseline,metricProtocol,results,privacy/rights,security/riskReview,independentValidation,ownerApproval,scope,rollbackRef}; missing evidence rejects. Shadow cannot influence approval. Active pointer + validity fence atomic. Drift breach suspend affected version, fallback only valid approved method or abstain; rollback new recorded activation of still-approved version. OutcomeMeasured→EvaluationRun→HypothesisEvaluated→ModelChangeProposed→ModelActivated/Suspended; C05/C06 consume approved version only; C07 policy change G2. Test future leak, unconsented dataset, revoked model, unauthorized promotion, drift breach.

## 11. G20 Time semantics (ADR25)
TrustedClock port {instantUTC,clockQuality,uncertainty,sourceStatus}; authoritative server time, not client. EffectiveTime when fact applies; KnownAt first admissible knowledge receipt, immutable; raw received time separately; RecordedAt durable owner commit; PublishedAt source assertion where verified. Cut requires EffectiveTime within target window and KnownAt<=cutoff and version recorded/authorized by cut. Late correction old effective/later knowledge excluded from earlier historical replay; original retained. Aggregate sequence resolves ties, no global time order. TimeRange [start,end), expiry now>=validUntil; uncertainty overlap or unhealthy clock -> critical fail closed. DATE precision preserved not fabricated intraday. CalendarRef versioned {market,timezoneRules,sessionId,open/close intervals,holidays,halts,source,version}; actual Iranian market calendar verified separately. Deadline earliest required dependency expiry; scheduler advisory, sync gate. Test late correction/out-of-order, boundary, time uncertainty, source timezone/date-only, backdated claim.

## 12. G21 AI ACL (ADR26) and G12 contract release (ADR27)
C05 research adapter, C06 usage. Untrusted document not instructions. C03 rights/raw passive parsing/bounded size/isolate active content → classify consent/purpose → minimize context → distinguish instruction/data and sanitize (not sole defense) → tool allowlist read-only scope, egress deny by default, budget/deadline → structured candidates → deterministic independent validator/semantic review → quarantine invalid claims → C05 verified evidence → C06 deterministic evaluation → independent C07 and C08. AgentRequest {scope,caseRef,allowedSourceRefs,allowedReadTools,purpose,model/promptVersion,cutRef,budget,deadline,consentRef}; AgentResult {status VALID_CANDIDATES|REFUSED|INVALID_SCHEMA|UNSUPPORTED_CLAIM|TIMEOUT|UNAVAILABLE|SECURITY_REJECTED,claims,toolTraceRefs,modelRef,inputDigest,outputDigest,limitations}. No unrestricted network, secrets, write order/ledger/policy/identity, approval/final verdict/scope changes. Tool broker authenticates each invocation, model cannot grant new access. Schema allowlists fields/types/size, reject unknown authority-like fields, refs and calculations validated; text not executable. No raw PII prompts by default, rights/retention, in-flight consent recheck; refusal never PASS. Injection quarantine and independent audit; if material missing, insufficient; new cut for valid alternative sources. Tests indirect instruction, tool write, malicious egress, cross-tenant claim, fake citation, unknown JSON, budget, revoked consent.
G12 logical producer-owned versioned contract module/registry, not external vendor. Event immutable facts; full backward/forward compatibility within active major (optional additive with safe absence semantics). Commands strict versioned requests; query additive where consumer safe. Changes to required meaning/unit/scope/enum -> new major with explicit mapping. Support at least old and new major during migration; deprecate only after all known consumers migrated and archive replay proven; duration per release agreed based on consumer dependencies/retention, no fabricated fixed SLA; archived decoder/upcaster retained while lawful historical replay required. Lifecycle DRAFT→VALIDATED→ACTIVE→DEPRECATED→RETIRED live use. ReleaseRecord {contractId,owner,version,consumers,dependencyGraph,compatibilityClass,testEvidence,activation/deprecation dates,replayDecoderRef,approvalRefs}. Producer+consumer approval for breaking change, steward confirms invariants. CI design: schema+invariant fixtures, consumer-driven old/new, golden replay preserving raw/unknown, authorization, duplicate/out-of-order, poison, producer rollback and consumer migration; no release with missing checks. Unsupported major quarantine/alert, critical fail closed. 
| event (proposed) | owner | mandatory fact |
|---|---|---|
| RootControlActivated / RiskPolicyActivated | C07 | old/new ref, epoch, approval, effective/known |
| SourceSuspended / EvidenceCorrected | C03 | source/evidence ref, quality, fence, reason |
| DecisionSuperseded / DecisionExpired | C06 | revision, historical approval ref?, current validity, reason |
| ExternalActionLinkClassified | C10 | action, revision?, classification, observed/known, reconcile ref |
| ModelActivated / ModelSuspended | C11 | version, evaluation/approval, scope fence |
| AuditIntegrityAlert | C12 | scope, verified-through, reason, anchor |
| AgentResultRejected | C05 | job, rejection class, permitted trace, cut |
| ConsentRevoked | C01 | consent ref, scope/purpose, version,time |

## 13. Manual architecture walkthrough (design-time, not runtime)
Synthetic trace against contracts; outcomes are written reasoning, not execution evidence. Historical approval, current decision validity and external fact always separate.
| Scenario | Component × contract × event path | invariant / disposition |
|---|---|---|
| W1 invalidate evidence after R1 approval | C03 G9 RevokeEvidence→EvidenceCorrected/Suspended + atomic fence; C06 G5 authority query mismatch→SUPERSEDED; C08 approval historic; C06 G3 DecisionSuperseded refreshes projection; C12 G4 audit | historical fact preserved, current authority denied before async event; new revision. Coherent on paper |
| W2 portfolio changes before approval | C04 ledger fact + fence; C06 G5 ApproveRevision compares current vector; C07 material/unknown delta→STALE_REVISION; C08 review intent not approval; C06 new evaluation; C12 audit | no stale review; cumulative fixture 0.3+0.3>0.5. Coherent on paper |
| W3 asserted action differs from ledger | C10 G3/G5 RecordExternalAction→REPORTED; C04 reconciliation port compares independent record; C10 ExternalActionLinkClassified DISPUTED/UNRECONCILED; C11 G11 excludes verified realized label; C12 audit | no false posting/outcome. Conditional boundary-level only; G7/G8 match/accounting contract BLOCKED, no full design pass |
| W4 source outage mid-evaluation | C03 G9 SourceHealth/freshness→fence; C06 G1 INSUFFICIENT_EVIDENCE; C07 G2 UNKNOWN_BLOCKING; C06 G3 Expired if due; C09 alerts via G12; C12 audit | no synthetic or stale substitution, sync deadline even scheduler down. Coherent on paper |
| W5 prompt injection | C03 G9 passive quarantine; C05 G21 read-only agent→SECURITY_REJECTED/AgentResultRejected; C06 G10 validator excludes material unsupported; C07 UNKNOWN_BLOCKING; C12 incident | no mutation/egress/approval from text. Coherent on paper |
Extra W6 policy change after approval before action record: C07 epoch6 active, C06 historic v5 + current superseded, C10 stale/unverified link yet observation retained, C04 unchanged until reconcile. W7 missing anchor: C12 health FAILED/UNKNOWN, C06 approval blocked and incident logged; bounded pending only under defined approved limits. W8 late correction: G20 known-at excludes from historical replay; C03 new correction fence, dossier labels original and updated. 
Failure modes traced, no live mock executed. W3 requires further detail. Operational acceptance remains unknown.

## 14. G14 logical metrics and fitness / replay strategy
Decision telemetry from immutable scoped events: §2 and §6 plus Open→final latency excluding user wait separately, source age/lag with precise time/granularity, coverage denominator, audit anchor lag/backlog, blocker/expiry reason, reconciliation discrepancy among known match statuses, projection watermark, consent-denied job rate, model drift per version, queue age and retry. Approved thresholds required, no unsupported target. Dedup by reason/scope/version, escalation critical. No PII in telemetry.
| Fitness | Predicate / strategy | state |
|---|---|---|
| F01 | no core→UI/vendor dependencies; no cross-context direct writes; static graph | specified, CI not active |
| F02 | headless API decision + no order port; dashboard removable | specified |
| F03 | producer/consumer old/new replay, unknown enum no PASS | specified |
| F04 | deterministic pinned inputs/MCDA no-action, policy coverage | specified |
| F05 | approval race linearizable root/policy/consent/portfolio fence | specified |
| F06 | audit intent atomic, tamper/gap/key/restore/retention | specified |
| F07 | B1–B7 threat, scope and adversarial AI tests | specified |
| F08 | coherent dossier cut, cursor isolation and as-of replay | specified |
| F09 | independent model promotion, no auto authority | specified |
| F10 | 1000 concurrent authenticated users including read/write/monitor, outage/worker recovery; G15 workload/latency/throughput thresholds | pending |
G19 simulation design: isolated synthetic market/calendar/time, mandate/account fixtures, no real external action/payment/source, explicit clock, event duplication/reordering and fault injection, fixed versions and captured outcomes; test evidence separate. Actual mock/CI only later when authorized; no claim automated fitness active. Context sequencing dependence for solution acceptance: C01/03/04/12 and C02 evidence/authority before C05/06/07/08; C09/10/11 downstream with explicit contract dependencies; not execution schedule.

## 15. ADR register
| ADR | Alternatives / context | Decision and consequence |
|---|---|---|
|16| implicit/model weights vs governed pinned criteria; interval vs uncalibrated probability | governed profile, epistemic bounds + calibrated scenarios, conservatism/abstention monitor |
|17| ordinary policy vs separate root governance, override vs intersection | separate P0 + role separation, sound restrictive table, validation cost |
|18| sync/choreography vs durable state machine vs external workflow runtime | durable logical state + outbox; runtime tech deferred |
|19| global synchronous chain vs scoped batched independent anchors | scoped chain, bounded lag and independent verifier, G15 sizing |
|20| all changes invalidate vs threshold-only vs versioned cumulative materiality | scoped exact fence plus cumulative materiality, hard invalidation, actual threshold approval |
|21| tenant database/schema vs row scope | row scope defense-in-depth; isolation tests and physical selection pending |
|22| ad hoc feed vs governed registry | typed source rights/quality/lineage, no assumed provider |
|23| narrative vs structured explanation | proof DAG, independent validation, optional narrative |
|24| online self-learning vs independent offline/shadow promotion | governed registry, no auto release, slower safer update |
|25| client/source clock vs trusted bitemporal | trusted server time, reference calendar; clock validation required |
|26| direct AI access vs read-only ACL/validator | minimized broker, refusal, no authority, validation cost |
|27| external schema registry vs versioned contract module | logical producer ownership, compatibility and archival replay; physical selection deferred |
ADR16–27 supplement ADR09–15. All are proposed architecture decisions, not actual policy approvals.

## 16. Gap & readiness register
| Gap | design disposition | remaining gate |
|---|---|---|
| G1 | specified | actual weights/calibration empirical validation |
| G2 | specified | P0 authority/thresholds and coverage tests |
| G3 | specified | feasibility and fault execution |
| G4 | specified conditional | legal/retention, key operations, integrity/capacity |
| G5 | specified | materiality thresholds, database race tests |
| G6 | specified | independent threat workshop/penetration/privacy |
| G7 | pending B2 | action-source/reconciliation contract, W3 conditional |
| G8 | pending B1 logical | accounting double-entry/cost basis/corporate actions |
| G9 | specified | authorized real-time source/market calendar |
| G10 | specified | actual citation fidelity/retention |
| G11 | specified | actual independent model validation |
| G12 | specified | registry/CI contract tests |
| G13 | pending B2 | topology, extraction |
| G14 | partial | logical metrics, operational observability pending |
| G15 | pending B3 | workload, capacity, retention |
| G16 | pending B3 | search/query |
| G17 | pending B3 | notification |
| G18 | pending B3 | reporting |
| G19 | partial | fitness/replay strategy, executable design tests pending |
| G20 | specified | clock/calendar verification |
| G21 | specified | adversarial validation |
12 specified (G1–6, G9–12, G20–21), 7 pending, 2 partial. 5 primary traces: 4 coherent on paper, 1 conditional. 12 new ADRs. Actual independent review baseline only, not re-review of this supplement. Solution Architecture entry gate: independent acceptance of amended contracts and W3 residual explicitly moved to B1/B2, not passed; designs B1 accounting, B2 integration/topology/observability, B3 query/notification/reporting/capacity/test. **NOT Solution Architecture Ready for implementation**: CI inactive, mock tests not executed, external rights/actual policies unresolved, G7/G8 and other solution gaps remain, 1000-user capacity unverified. No operational claims. Dashboard remains subordinate query/read model, no decision authority. 
