# Investment_02 — B1: Financial Truth, Portfolio Accounting & External Action Reconciliation
۳۰ دسامبر ۲۰۲۶ — Architecture design, not operational implementation. Baseline [logical architecture](decision-first-system-architecture.md), [Phase A](decision-first-architecture-elaboration.md), [Phase A.5](decision-first-architecture-phase-a5.md) at ca6857718d05a6b696de56407e3e7df8ec90d8c2. This additive contract governs C04/C10; no trading, custody, payment, vendor selection, app UI or production integration. Dashboard remains subordinate. Actual broker formats, permissions, tax law/rates, source rights, numeric materiality, data retention and runtime feasibility are unverified; design fixtures are synthetic and not market data. 

## B1a — Independent gate and clarification register
Independent read-only review by specialist agent a5_independent_gate of exact A.5 blob 49d8e37ff72aa8be24a748e56fd82049f6d4b492, 179 lines, at baseline. Disposition: **accepted with conditions for B1 design only**; not implementation or production. Evidence §§1–16 and L18–20,24–26,29–41,44–47,50–52,67–77,115,125–135,137–178. G5 atomic fence concrete viability at B2; G4 legal/keys/bounded anchor policy; G9 rights and G11 model/data validation unresolved; G12 optional-only compatibility, unknown required fields/enums critical fail closed. W3 blocked for full design before Reconciliation Authority ADR. Reviewer did not author B1. Independent review of B1 still required.
### ADR inventory — cumulative before B1 = 27, not 12
| ADR | Title | Source |
|---|---|---|
|01| modular deployment | logical |
|02| hybrid synchronous/event integration | logical |
|03| CQRS / subordinate projection | logical |
|04| immutable temporal evidence | logical |
|05| bounded AI and independent risk | logical |
|06| self-directed external action | logical |
|07| audit intent and security | logical |
|08| ownership and consistency | logical |
|09| interval MCDA | A |
|10| typed risk policy | A |
|11| durable orchestration | A |
|12| independent signed audit anchors | A |
|13| optimistic scoped fence | A |
|14| PBAC and store enforcement | A |
|15| semantic registry | A |
|16| governed weights and uncertainty | A.5 |
|17| independent P0 root | A.5 |
|18| durable logical state machine | A.5 |
|19| bounded independent audit verification | A.5 |
|20| cumulative materiality | A.5 |
|21| tenant row-scope defense-in-depth | A.5 |
|22| source rights/quality registry | A.5 |
|23| explanation proof DAG | A.5 |
|24| governed offline/shadow learning | A.5 |
|25| trusted bitemporal clock | A.5 |
|26| AI anti-corruption layer | A.5 |
|27| versioned producer-owned contracts | A.5 |
|28| reconciliation authority | B1a |
|29| immutable double-entry and FIFO basis | B1b |
|30| corporate action evidence and statement import | B1b/c |
|31| reconciliation state machine & idempotent correction | B1c |
8+7+12=27 before B1; four new =31 proposed architecture decisions. ADR28–31 are design decisions proposed for owner acceptance, not financial/legal policy approval.
### Nine residual gaps at entry
| Gap | A.5 status | Accountable domain role | target design |
|---|---|---|---|
| G7 External Action & Reconciliation | open | C10 owner + C04 owner | B1c |
| G8 Portfolio Accounting | open | C04 owner | B1b |
| G13 topology | open | architecture/platform | B2 |
| G14 decision observability | partial | C09/C12 + platform | B2 |
| G15 capacity/retention | open | platform + C12/privacy | B3 |
| G16 search/query | open | query architecture + C01 | B3 |
| G17 notification | open | C09 + C01 | B3 |
| G18 reporting contracts | open | reporting + C04/C12 | B3 |
| G19 test architecture | partial | independent quality/architecture | B3; start design-time fitness now |
### Six questioned A.5 decisions (actual contract, not summary)
| question | logical answer | residual |
|---|---|---|
| G5 materiality | ADR20, cumulative against pinned cut, critical changes never exempt; 0.5 percentage-point fixture only | actual approved thresholds and B2 atomic fences |
| G2 P0 control | ADR17, independent security+risk+owner authorization, proposer excluded, no ordinary policy mutation | actual identities/keys and authority |
| G3 engine | ADR18 durable lightweight application state machine + outbox | vendor runtime intentionally deferred |
| G4 verifier | ADR19 C12 independent verifier every sealed batch/sweep/startup/restore/incident; failed/unknown/over-bound blocks sensitive mutations | cadence and limits require agreed policy/capacity |
| G6 multi-tenancy | ADR21 API/application and storage mandatory tenant+principal row scope, no UI filter | technology + negative tests |
| G1 inconclusive | ADR16 unique case denominator, inconclusive/insufficient/no-action separate; C11 governed review, no relaxed hard controls | actual thresholds/calibration |
Logical closure is not empirical closure. Design-time fitness owner architecture assurance, reviewer independent; start alongside B1, rerun on each design contract change before merge; CI activation needs actual CI capability and approval, runtime fitness after architecture implementation. No invented deadlines.

## ADR-28 — Reconciliation Authority / Financial Truth
Context: mismatched external action vs internal C04 ledger could corrupt advice/accounting. Options A: ledger unconditional truth (may ignore verified external facts); B: external feed unconditional truth (claims, duplicates, forged imports can rewrite balances); C: all conflicts resolved by human (safe but costly, not sufficient without authority rules). Decision: **dual epistemic ownership + controlled human resolution for material discrepancy**. C04 ledger is authoritative *internal posted accounting*, not evidence of actual external holdings when unreconciled. External evidence authoritative only for source-attested observation within verified identity/account/scope/time, not ledger mutation by itself. C10 owns claim/action linkage and matching status. C04 sole posting authority; only validated authorized evidence and domain invariants can create posting/adjustment, append-only. User claim alone never posts; source import may propose posting, validated nonconflicting posting only under explicit owner-approved ingestion authorization and deterministic policy; baseline B1 requires human resolution for unmatched/new financial postings/corrections. Matched already-posted facts don't duplicate. Human resolution cannot override P0/evidence requirements or invent facts. Investor approval of recommendation is NOT posting authorization or trade execution. 
Consequence: disputed ledger remains historically valid as posted, current reconciliation status DISPUTED/PARTIAL; affected valuation/decision critical input UNKNOWN_BLOCKING; no assumed actual balance/return. Actual correction carries evidence, reviewer, reason, before/after, immutable reversal/replacement. Separation of proposer and independent approver for disputed correction; self-declaration alone cannot authorize. C12 audit intent atomic; G5 account fence advances on material posting or reconciliation validity changes. 
Authority matrix:
| artifact | owner | can change actual posted balances? | permitted use |
|---|---|---|---|
| UserReportedAction | C10 | no | claimed observation, research, pending |
| Verified broker statement/observation | C10 evidence reference; C04 import | no directly | evidence for match/proposal, scoped rights |
| Ledger journal | C04 | only owned authorized append | posted accounting and basis |
| Reconciliation resolution | C04 | only through domain command and approval | match or correction, link C10 |
| Portfolio read model | query | no | labeled posted vs verified/as-of |
| C06 decision / C08 review | C06/C08 | no | decision advice only |
| AI | C05/C06 | no | suggest/flag |
Invariant R1: no source/agent/UI/direct context write to ledger. R2: mismatched claim never generates posting. R3: material discrepancy never silently presented as reconciled. R4: no one can approve and execute an economic action through system. R5: verified external evidence may prove internal ledger incomplete, but correction only C04 owned command. Acceptance: W3a claim mismatch no mutation, W3b authenticated evidence discrepancy requires correction authorization, W3c exact duplicate matched no posting, W3d missing rights/identity/approval blocks.

## B1b — G8: Portfolio Accounting model (ADR29 and ADR30)
C04 AccountLedger aggregate scope tenant+principal+broker account (external accountRef token, no credential). AccountOwnership verified and permission/consent. LedgerJournal {journalId,accountRef,version,sourceEvidenceRef,sourceTransactionKey,eventType,effectiveTime,knownAt,recordedAt,reason,priorCorrectionRef?,authorizationRef,idempotencyKey,postings[],lotMovements[],auditIntentRef}. Posting {accountCode,currency,side DEBIT|CREDIT,amountMinor,assetRef?,quantityRef?}; no negative amount, zero omitted, exact IRR integer reference money and typed quantities Decimal/rational precision per instrument rule. For each journal and currency debits=credits; no FX conversion without explicit verified FX close, B1 IRR-only, non-IRR quarantine. No float, no cross-scope or cross-currency balancing. CashAvailable vs settled/receivable/ payable explicit; portfolio value uses verified market price separate from cost. OpeningBalance requires approved source/evidence and balanced OpeningEquity offset, cannot fabricate holdings. Long-only cash portfolio baseline (margin/short/derivative collateral not authorized here; unsupported instruments/actions quarantine, not silently mapped). 
| Logical account | normal balance | function |
|---|---|---|
| CASH_SETTLED | debit | actually settled cash |
| TRADE_RECEIVABLE / TRADE_PAYABLE | debit / credit | unsettled proceeds / liability |
| POSITION_COST (instrument/lot) | debit | historical cost, not market value |
| DIVIDEND_RECEIVABLE | debit | verified recognized entitlement |
| FEES_EXPENSE / TAX_EXPENSE | debit | actual assessed noncapitalized amounts |
| REALIZED_GAIN_LOSS | either | realized gross/net method explicitly defined |
| DIVIDEND_INCOME | credit | recognized dividend entitlement |
| CONTRIBUTED_CAPITAL / OPENING_EQUITY | credit | investor contributions, opening control |
| WITHDRAWAL_EQUITY | debit | withdrawals |
No valuation P&L in base cost journal; market value/unrealized P&L projections only, timestamp/source/version/quality. Fees policy ADR29: directly attributable acquisition charge included in cost, sale charges expensed, explicit report realized gross and net (gain before sale charges vs after sale charges; acquisition charges already in basis). Actual tax charges recorded if source attested; no inferred rates or tax filing/legal conclusions. Reversal exact historical postings rather than recalculating. 
CostLot {lotId,instrumentRef,acquisitionJournalRef,acquiredEffectiveAt,quantityOriginal,quantityRemaining,costOriginalIRR,costRemainingIRR,lotVersion,sourceRef}; FIFO by effective acquisition and stable immutable tiebreaker; transparent deterministic analytic allocation, not assertion statutory Iranian taxation. Partial cost allocation exact rational then deterministic IRR rounding, final disposal absorbs remaining cost, never negative quantity/cost; cost method pinned to account/version (migration via approved new policy and recalculation/replay, no editing historical facts). Fractional securities only when reference permits; remainder separately tracked; unknown corporate entitlement blocks. Sell cannot exceed available owned quantity under baseline; no backdate causing negative later lot unless validated chronological replay and correction workflow. Economic time and known/recorded time separate. 
| Event | balanced journal template (D/C) | lot effect |
|---|---|---|
| Deposit | D CASH / C CONTRIBUTED_CAPITAL | none |
| Withdrawal | D WITHDRAWAL_EQUITY / C CASH | none; insufficient verified cash blocks |
| Purchase trade | D POSITION_COST(price+acq charges) / C TRADE_PAYABLE | create lot; trade date |
| Purchase settlement | D TRADE_PAYABLE / C CASH | no duplicate lot |
| Sale trade | D TRADE_RECEIVABLE(gross) / C POSITION_COST(FIFO cost), C REALIZED_GAIN (positive difference) or D loss for negative | consume lots |
| Sale settlement | D CASH(net), D FEES/TAX(actual noncapitalized charges) / C TRADE_RECEIVABLE(gross) | no duplicate lot |
| Dividend entitlement | D DIVIDEND_RECEIVABLE / C DIVIDEND_INCOME | entitlement captured from approved event |
| Dividend payment | D CASH(net), D TAX_EXPENSE(actual charge if any) / C DIVIDEND_RECEIVABLE(gross) | no quantity change |
| Reversal/correction | exact inverse linked original; corrected transaction new journal | reversible movements, no deleting; replay affected lot history |
PositionQuantity derives from lot movements reconciled with source holdings; cash and journal balances derive from postings. Snapshot {account,ledgerVersion,matchStatus,asOfEffective,knownThrough,postedCash/positions,verifiedExternalBalances?,unsettled,sourceRefs,marketValue?,missingRefs,quality,valuationCut}. Never sum receivable and settled same asset or substitute zero missing market data. G5 fence on accepted posting, correction, material mismatch/dispute or rights revocation; scope exact. C06 uses reconciled valid cut, not lagging dashboard. 
Acceptance invariants A1 journal balanced, A2 lot sums and FIFO conservation, A3 uniqueness source key and tenant/scope, A4 append-only reversal, A5 no unsupported quantity or negative available position, A6 settled/unsettled separation, A7 audit and authorized evidence required, A8 known-at historical replay and current reconciliation quality explicit.

### Corporate action contracts (ADR30)
C03 source/rights registry publishes CorporateActionVersion {actionId,instrumentRef,kind,sourceRef,announcedAt,recordDate,exDate,effectiveDate,paymentDate?,ratio?,cashPerUnit?,currency,eligibilityRule,subscriptionPrice?,rightsWindow?,roundingRule,referenceVersion,knownAt,status}. C04 captures entitled quantity by verified position at approved effective/record cut; no assumption that ex-date or record-date alone establishes entitlement. Pending/unverified or unsupported type quarantines affected status; source revision creates correction, not retroactive overwrite.
| kind | C04 event / accounting | constraint |
|---|---|---|
| Cash dividend | DividendEntitlementRecognized, DividendPaymentRecorded; receivable/income then cash | actual evidence, payment not double count; corrections append |
| Split/reverse split | PositionQuantityAdjusted, preserve total lot cost; rational ratio, residual rounding entitlement | no cash/P&L invented; cash-in-lieu only verified separate posting |
| Bonus/free capital increase | BonusEntitlementRecognized then PositionQuantityAdjusted; allocate existing cost across adjusted quantity per approved method | rights/eligibility and instrument mapping required, no assumed gain |
| Rights issue / paid capital increase | RightsEntitlementRecognized (separate entitlement), RightsSubscriptionRecorded if externally verified, shares received→transfer recognized cost from subscription clearing/receivable to position; rights sold separately if evidence | entitlement no implied subscription; no bank/trade execution; allocation method for tradable rights must be approved or block affected basis |
| Instrument merger/conversion | InstrumentConversionRecorded linked old/new refs and approved conversion/cost allocation | unsupported/ambiguous terms block, no fabricated tax/cash |
| Cancellation/correction | CorporateActionCorrected and C04 reversal/replacement | source version and approval, replay lot effects |
C04 recognizes rights/subscription clearing logical asset only on actual verified cash payment, settlement journal D subscription asset/C CASH then D POSITION_COST/C subscription asset on receipt; refund verified reversal. If entitlement tradable basis allocation not approved distinguish known quantity from unknown basis, block affected realized P&L. C03 supplies adjusted price series for analytics separately, not journal posting. 
Event schema proposals register with G12 below; actual producer/consumer CI not active. 

## B1c — G7 external action, import and reconciliation (ADR31)
No broker integration, account API authorization or actual input format verified. Source options: user declaration (CLAIMED only); authorized statement upload/import (source identity/account verification and independent checks before VERIFIED); future read-only broker API if lawful available (not assumed). No write/execution endpoint. SourceContractVersion C03 evidence/rights for shared sources; C04 private account ownership/import entitlement and ACL; C10 action observation. 
ExternalActionRecord {actionId,tenant/owner/accountRef,sourceRef,sourceClass USER_CLAIM|STATEMENT|READ_ONLY_BROKER,sourceTransactionKey?,instrumentRef,side/type,quantity,price,gross,fees?,tax?,currency,tradeEffectiveAt,settlementEffectiveAt?,knownAt,recordedAt,rawDigest,verificationStatus,case/revisionRef?,linkValidity,version}. Claim vs verified observation vs matched ledger strictly distinct. Source authentication and authorization independent from user's assertion. Case linkage stale/unverified never prevents recording legitimate economic fact or allows backdated approval. E.g. if decision has no approval, action still external independent. Actor authorization C01, C04 scoped access, C12 purpose/audit; no PII/credentials in public event.
StatementImportBatch {batchId,accountRef,sourceContractRef,formatMappingVersion,rawDigest,scope,coverageFrom/To,opening/closingBalances?,currency,receivedAt,knownAt,rows[],rightsRef,reviewRef,status}. Canonical mapping proposal (not actual Iran broker standard): external txn ID or source-proven unique identity, instrument ID, trade/settle dates, type/side, quantity, unit price, gross/net, charges, currency, correction link and statement coverage. Explicit locale conversion Persian/Arabic digits, Jalali date with verified mapping/time precision, decimal and IRR/toman typed conversion (1 toman=10 IRR conventional display; incoming unit must be explicitly identified, do not infer); store IRR. Toman display projection exact conversion with explicit rounding/precision, never change journal. Validate file type/size passive parser, schema, rights/account ownership, row digest, duplicates, opening/activity/closing balance consistency where provided, dates/units/quantity and instrument mapping. Missing source identity/fees/settlement/coverage marked unknown; critical missing quarantined, not fabricated. Source conflicts remain disputed. 
Idempotency: unique scoped source identity (account+source+external transaction ID/correction version), batch raw digest; same key/digest returns same receipt, same key/different digest conflict requiring verified correction. No stable external ID -> fingerprint canonical account/type/instrument/time/quantity/amount and row lineage as *candidate duplicate* only; ambiguity human review, never merge/auto post. Cross-source duplicate matched using verified identifiers or unambiguous exact economic match, never duplicate posting. No reliance on display file name.
### Reconciliation Process Manager (C10)
Trigger on verified import/new observation, C04 journal posted, source correction, manual authorized request, scheduled reconciliation; bounded retries/dedup by scope+evidence+ledger version, deadline from approved policy (not invented). Match verified candidates first source ID and exact account/instrument/type/trade/settle precision, quantities, currency, gross/charges/net as applicable; explicitly distinguish trade vs settlement and certificate/source correction. Compare position/cash snapshot at aligned effective/known cut (no mixing dates); only approved tolerance policy for known rounding/unit differences, hard scope/identity never tolerant, no approved policy -> exact match or unresolved. Ambiguous matches never select nearest automatically. 
| state | transition and owner | operational effect |
|---|---|---|
| REPORTED | C10 receives user claim | no verified outcome, no C04 posting; flag scope quality if credible discrepancy |
| OBSERVED | source verified and entitled | pending deterministic compare |
| MATCHED | exact verified existing C04 posting/version or durable C04 resolution | cross-reference, no duplicate; C04 authoritative match status recorded |
| DISPUTED | differing values/multiple candidates | C04 records ReconciliationCase, advances quality fence, no balances altered |
| UNRECONCILED | missing match/evidence or expiry | no auto-post; request more evidence |
| RESOLUTION_PROPOSED | C04 proposal from verified evidence and reviewer | pending no effect |
| RESOLVED | C04 human-authorized balanced new/reversal journal committed with audit and fence | C10 consumes durable receipt and checks resulting exact match; MATCHED only then |
| REJECTED | insufficient, misattributed or denied | reason, retained claim; no artificial posting |
ReconciliationCase {id,scope,action/sourceRef,ledgerCut/version,comparison[metric,reported,posted,delta,unit],status,reasonCodes,matchCandidates,materialityRef,proposalRef?,resolutionRef?,knownAt,version}. ResolveReconciliation {caseRef,expectedCaseVersion,expectedLedgerVersion,verifiedEvidenceRef,proposedJournal(s)/matchRef,reason,proposer,reviewAuthorizationRef,expectedScope/fences,idempotencyKey}. C04 verifies principal, separate human reviewer authorized scope, not same proposer for disputed correction; exact pinned evidence and current ledger version, valid time/rights; approval bound to proposal hash; no P0 bypass. In short transaction persist journal(s), lot movements, case resolution, mandatory audit intent, outbox, account validity fence; failure no effect. Conflict/stale -> re-evaluate and reapprove. C10 consumes receipt eventual, idempotent and scope checked; no MATCHED without durable version and aligned recheck. If C10 delayed C04 owns current quality, project pending; never view-derived authority. 
Correction must preserve append-only history; report correction reason and source version; reversal of historic acquisition requires plan for all dependent lot dispositions with deterministic chronology/replay and balanced corrections, reject if impossible rather than corrupt history. OutcomeObservation C10/C11 actual outcome only matched/qualified verified data; user-entered estimate separate; historical outcome versions corrected, no false realized labels. 
NFR: no cross-context direct DB writes; atomic C04 within shared modular monolith logical transaction; C10 eventual coordinator and no distributed ACID; B2 prove actual atomic gate. Dossier shows claim/source, match state, mismatch reasons, proposed/approved correction, before/after journal, actor/authority, evidence refs, timestamps and verification cut, no broad PII export.

### G12 event contracts — proposed additions
All have eventId, type, schemaVersion=1.0, producer scope, aggregateRef/version, recordedAt, effectiveTime/knownAt where relevant, correlation/causation, classification, source/audit references as permitted. Registry owner is specified; C10/C06/C09/C11/C12 subscribers only per purpose. 
| event | producer | required domain payload |
|---|---|---|
| StatementImported / StatementQuarantined | C04 | batchRef, sourceRef, scope, coverage, state, reason |
| CorporateActionPublished / Corrected | C03 | actionRef, instrumentRef, type, terms/effective, sourceVersion |
| LedgerJournalPosted / Reversed | C04 | journalRef, accountVersion, sourceTransactionKey, postingDigest, correctionRef? |
| DividendEntitlementRecognized / DividendPaymentRecorded | C04 | journalRef, entitlementRef, source actionRef, gross/net and currency |
| PositionQuantityAdjusted | C04 | lotMovementRef, actionRef, cost/quantity before/after refs |
| RightsEntitlementRecognized / RightsSubscriptionRecorded | C04 | entitlementRef, actionRef, quantity, verified subscriptionRef if actual |
| InstrumentConversionRecorded / CorporateActionCorrected | C04 | old/new refs, allocation/correction refs, effective/known |
| ExternalActionRecorded | C10 | actionRef, sourceClass, verification/claim state, linkValidity |
| ReconciliationDisputed / Resolved | C04 | caseRef, ledgerVersion, status, mismatch/approval/correction refs, fence |
| ExternalActionLinkClassified | C10 | actionRef, reconciliationRef, ledgerVersion?, state, reason |
No raw statements/PII on event channel. Contract identity is producer-qualified (e.g. C03.CorporateActionCorrected and C04.CorporateActionCorrected are different facts). Schema evolution ADR27, old readers cannot interpret unknown control enum as PASS. 

## B1d — W3 re-walk and contract test design
Synthetic walkthrough: ledger posted purchase 10 units at 100 IRR, external claim 12 units (not verified); user cannot post additional 2; C10 REPORTED, C04 dispute quality when relevant, ledger 10; C06 affected input UNKNOWN_BLOCKING; C11 excluded. Later authorized verified statement confirms 12 at same unit price, evidence source and transaction identity checked; C04 proposes separate verified delta 2 units if source shows separate transaction, or exact reversal/new posting if correction of same transaction. Fixture uses separate transaction, human reviewer distinct proposer, C04 balanced D POSITION_COST 200 / C TRADE_PAYABLE 200, no fabricated settlement, ledger 12, fence advances, receipt consumed by C10, match only if aligned external source and ledger match; original claim retained. Exact reimport returns original receipt, no new posting. 
| step | component × contract × event | invariant |
|---|---|---|
| claim | C10 RecordExternalAction (G7)→ExternalActionRecorded REPORTED | R2, quantity unchanged |
| dispute | C04 Compare (G8)→ReconciliationDisputed + quality fence | R3, G5 stale risk denied |
| verified evidence | C04 StatementImported (G9/G12), C10 OBSERVED | rights+scope, no mutation |
| proposal | C04 ResolveReconciliation with expected version and exact evidence hash; C08 recommendation approval not accepted | distinct posting authority |
| authorized resolution | C04 journal+lot+case+audit+fence atomic→LedgerJournalPosted/ReconciliationResolved | A1–A8, no silent overwrite |
| receipt | C10→ExternalActionLinkClassified MATCHED; C11 valid outcome eligible | no realized label for claim/dispute |
| retry | duplicate import/command key same digest | no new posting |
| stale/corrupt attempt | wrong scope, unauthorized approval, version race, unbalanced posting | reject, no mutation |
Design outcome: authority ambiguity resolved and path coherent including resolution; mock evaluation is separate evidence, not actual broker processing. Independent B1 review and owner decision approval still pending. 
Contract tests design: C10→C04 verified vs claim/no-write, exact/ambiguous match, duplicate source and correction; C04→C10 receipt version/fence, event reorder/duplicate; C04→C06 dispute invalidates authority before projection; C12 tamper/intent outage, B1 lot and balance, corporate action ratio and dividend double-count, unknown currency/charges, as-of late effects. 
Design-time fitness artifacts alongside this doc in docs/architecture-fitness/: machine-readable model, Python stdlib design validation (not app runtime), [report generated from actual run](architecture-fitness/b1-fitness-report.json): 28/28 synthetic checks passed, W3 final posted quantity 12, cost 1200 IRR, ledger version 3 and MATCHED; one new journal and one resolution audit record. Rerun using python3 docs/architecture-fitness/check-b1-design.py from repository root. Checks: context ownership, every event has version, evidence/revision required, no order port, journal balance, FIFO conservation, duplicate claim/verified resolution, scope, stale/authorization/rights and W3. Model checks validate declared architecture/fixtures, not actual source dependency graph or production persistence. Runtime/static implementation fitness and CI active status remain pending. 

## B1 gate / ADR recap
ADR28 authority: hybrid scoped A+C; ADR29 journal/FIFO: double-entry vs mutable balance, FIFO vs average/specific (audit/replay tradeoff, deterministic FIFO design, statutory treatment unverified); ADR30 corporate/import: verified versioned events vs price-driven inference/auto import (more review, prevents artificial posting); ADR31 match: deterministic exact then independent resolution vs auto adjust (safe but may increase workload, unresolved explicit). 
G7/G8 specified jointly in design; no operational claims. 14/21 specified including A.5, 5 open G13/G15/G16/G17/G18 and 2 partial G14/G19. Five critical walkthroughs coherent at contract level, W3 mock only if report demonstrates success; no independent B1 acceptance yet. Remaining independent and owner ADR review, G13/G14 B2, G15–G19 B3, actual source/identity/market rights, fiscal/legal rules, concrete atomicity, CI, full mock tests & 1000 concurrent acceptance. B1 never authorizes B2 deployment or runtime implementation. 
