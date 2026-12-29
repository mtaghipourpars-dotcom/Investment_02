"""Build auditable product traceability from existing canonical specs, not a feature count proxy."""
import json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
cat=json.loads((ROOT/'v1/ui/catalog.js').read_text().split('window.CAPABILITIES=',1)[1].split(';\n',1)[0])
case=json.loads((ROOT/'qa/acceptance/capability-cases-v1.json').read_text())['capabilities']
golden=json.loads((ROOT/'qa/acceptance/golden-v1.json').read_text())['cases']
# Each mapping deliberately separates inspiration from product requirements and proof.
# Competitor findings are not a claim that the specific Iran requirements exist in those products.
rows={
'A1':('Sharesight; IR06/07/26/31/35','Consolidation without duplication','Deduplicate distinct Iranian brokerage accounts; private watchlists','scope/account/holdings','owner-scope','base; multiple scopes Plus/Pro'),
'A2':('Sharesight; IR09/10/17/24/33/36','Explain daily movement','Tehran cutoff, closed symbols, explicit unknown prices','valuation/observation/flows','owner-scope','base; enhanced attribution Plus'),
'A3':('Morningstar; IR11','Low-friction discovery','Iranian funds; distinguish whole weights and disclosed slice','temporary weights/fund disclosure','guest no persistence','free'),
'B1':('IR09; owner requirement','Personal context and history','Persian inputs; self-declared goals and explicit consent; never suitability score','profile version/consent','private fields, audit, access controls','free'),
'C1':('Sharesight; IR02/34/35','Reduce data entry and reconcile','Iran brokerage exports, Persian numerals, explicit rial/toman','batch/row hash/ledger','untrusted file, owner, size bounds','base; larger import Plus/Pro'),
'C2':('IR02/43','Reduce manual input','Persian OCR and uncertain rows; delete source image','staged drafts/confidence','consent; no direct ledger write','conditional paid OCR'),
'C3':('Sharesight; IR04/08/34','Accounting truth','Manual Iranian trade/cash records, transfer, distributions and fees','ledger events/position/cash','append-only scoped; no execution','free'),
'C4':('Sharesight; IR05/06/07/36','Avoid identification/units errors','Symbol aliases, gold fund vs physical, integer IRR','instrument map/unit/version','validated units; source rights','free'),
'D1':('Sharesight; IR01/03/05','Understand concentration','IRR valuation; missing/stale quote not zero','positions/prices/denominator','authorized read; quality never paywalled','free basic; diagnostics Plus'),
'D2':('Sharesight; IR02/04','Separate return from contributions','Local fees and dividends; explicit method; avoid inflated return','cash flows/lot basis/prices','immutable method and evidence','free basic; advanced Plus'),
'D3':('Morningstar; IR11/16','See hidden ownership','Iranian fund disclosure lag, partial coverage and leverage','holdings versions/weights','no false complete data; licensed inputs','Plus'),
'D4':('Sharesight; IR13','Understand purchasing power','Same-period IR inflation, FX, gold benchmarks','return/index versions','no mismatched periods','Plus'),
'D5':('IR29','Understand exit constraints','Price limits, suspension, queue and spreads; no guaranteed exit','market depth/status','freshness and limitations','Pro'),
'D6':('IR37/38/39/40/41','Explore hedges','Iranian option multiplier/expiry and scenario costs','option chain/contracts','hypothetical; no order','conditional Pro'),
'D7':('Morningstar; IR03/11','Compare hypothetical risk','Iran fund scenarios never alter real ledger','scenario/coverage','isolated from actual portfolio','Plus'),
'E1':('IR10; benchmark provenance','Trust data','Source rights, effective/published/received date in Tehran; unknown fail closed','source observation/version','license and integrity, no synthetic fallback','free'),
'E2':('Morningstar; IR12/16','Compare market vs intrinsic fund value','ETF market price vs appropriate NAV times/share classes','fund NAV/price/AUM','quality gate; source rights','base/Plus'),
'E3':('Seeking Alpha; IR08/14/18/20/21','Inspect financial evidence','Codal report/line/revision/scale','versioned filing facts','source rights, no fabricated claims','Plus/Pro'),
'E4':('IR14/15/26/27/28/29','Read trading environment','TSE/IFB queue, breadth, real/legal flows, closing vs last','market observations','freshness, explicit denominator','base/Pro'),
'E5':('TradingView; IR22/31/32','Explore price history','Iranian sessions, corporate actions and adjustment','candles/events/adjustment','rights; no invented candles','base/Pro'),
'E6':('Owner hypothesis','Understand leveraged fund changes','Track disclosures for موج/اهرم etc.; weight change is not trade','dated disclosed quantities/weights','no inferred actual execution','Pro'),
'E7':('IR01/02/11; reference methodology','Reproduce data known at decision time','Keep Iranian corrected filings and as-of/known-at separately','source versions/time','immutable history','free'),
'F1':('Morningstar; IR11/12/13','Choose comparable funds','Iran fund classes, period/fees/liquidity and overlap','fund snapshots/metrics','quality disclosure and no personal trade direction','base/Plus'),
'F2':('TradingView; IR11/15/16/19/22/27','Discover user-defined matches','Local filters and three-state unknown','rule version/observations','validated predicates, scoped persistence','base/Pro quota'),
'F3':('Seeking Alpha; IR23/24/25','Reduce duplicated narratives','Persian news, distinguish independent sources','claim/source cluster','untrusted text, no unlicensed content','conditional Pro'),
'F4':('TradingView; IR30/37','Test hypotheses without hindsight','As-known time, queues, suspended symbols, costs','historical facts/rule version','no lookahead; no simulated execution as certainty','conditional Pro'),
'G1':('TradingView; IR02/40/43','Reduce constant screen watching','Tehran time, consented channels, stale silence','rules/transition/delivery','consent/dedupe/rate limit','base/Plus/Pro quota'),
'G2':('IR20/21; Seeking Alpha','Connect disclosures to holdings','Codal revision impact through direct and fund paths','revision/exposure/decision','tenant scope and dedupe','Plus'),
'H1':('Seeking Alpha; IR39/42','Preserve rationale, counterevidence','Persian thesis, no-action, immutable profile/evidence version','decision/evidence/profile','owner only; consent; immutable','free'),
'H2':('IR43','Learn from outcomes','Horizon/calendar, denominator/sample and missing prices','decision review/outcome','owner scope; no behavioral promise','Plus'),
'I1':('IR17/33','Explain metrics in context','Persian example, units and limitations','metric definition/version','same calculation as displayed','free'),
'J1':('Sharesight; Morningstar; IR01/26/42','Sustainable subscription','Toman displayed, exact IRR checkout, no custody','plan/order/receipt/entitlement','server verified PSP; replay guard','free access; paid optional'),
'K1':('Seeking Alpha; IR03/18/23','Explain evidence and counterarguments','Persian grounded analysis, abstention and citations','calculation/filing/evidence','no execution tools; prompt injection control','conditional Pro quota')
}
# Prior local implementations are deliberately scoped; final acceptance is still NOT ACCEPTED.
partial={'B1':'v1/data/local-data.mjs; v1/qa/http-integration.test.mjs','H1':'v1/data/local-data.mjs; v1/qa/http-integration.test.mjs','J1':'v1/data/local-data.mjs; v1/qa/http-integration.test.mjs; platform/payment/ (candidate)','A1':'v1/data/portfolio-domain.mjs; v1/data/portfolio.test.mjs','C3':'v1/data/portfolio-domain.mjs; v1/data/portfolio.test.mjs','C4':'v1/data/portfolio-domain.mjs; v1/data/portfolio.test.mjs','D1':'v1/data/portfolio-domain.mjs; v1/data/portfolio.test.mjs','D2':'v1/data/portfolio-domain.mjs; v1/data/portfolio.test.mjs'}
partial['C1']='v1/data/portfolio-domain.mjs; v1/data/portfolio.test.mjs (manual entry only; CSV not implemented)'
partial.update({i:'v1/research/http.mjs; v1/research/research.test.mjs; v1/ui/research-panel.js' for i in ['A3','D3','D7','E1','E2','E7','F1','F2']})
modules={'A':'workspace','B':'profile/identity','C':'ledger/import','D':'deterministic portfolio analytics','E':'market data/source versions','F':'research','G':'monitoring','H':'decision memory','I':'metric explanations','J':'billing/entitlement','K':'grounded AI'}
market_ids={i:[] for i in rows}
for line in (ROOT/'docs/recovery-market-localization.md').read_text().splitlines():
 if re.match(r'^\|L\d{2} ',line):
  cells=line.split('|'); rule=cells[1].split()[0]
  for i in cells[-2].split():
   if i in market_ids:market_ids[i].append(rule)

assert len(cat)==len(case)==len(rows)==33 and set(rows)=={x['id'] for x in cat}=={x['id'] for x in case}
items=[]
for c,s in zip(cat,case):
 i=c['id'];assert i==s['id'] and c['deps']==s['dependencies']
 src,value,loc,data,security,revenue=rows[i]
 tests=[{k:t[k] for k in ('id','input','expected')}|{'productAcceptance':'NOT_ACCEPTED'} for t in s['tests']]
 ids={t['id'] for t in tests}; oracle=[g['id'] for g in golden if ids.intersection(g['links'])]
 evidence=partial.get(i,'v1/ui/catalog.js (routing only)')
 items.append(dict(id=i,name=c['name'],priority=c['priority'],sourceProduct=src,sourceEvidence=['docs/features-and-functions.md','docs/global-benchmark-and-validation.md','docs/competitive-research/iran-landscape.md','docs/recovery-market-localization.md'],selectionRationale=value,customerValue=value,iranLocalization=loc,businessLogic=c['fn'],data=data,dependencies=c['deps'],security=security,revenue=revenue,spec=s['spec'],acceptance=c['accept'],tests=tests,referenceOracle=oracle,implementationEvidence=evidence,status='PARTIAL_LOCAL_SYNTHETIC' if i in partial else ('REFERENCE_ONLY' if oracle else 'SPECIFIED_UI_ONLY'),finalAcceptance='NOT_ACCEPTED'))
# Explicit fields required by the directive, with unknowns recording blockers, not fabricated facts.
for row in items:
 i=row['id']; module=modules[i[0]]; impl=row['implementationEvidence']; local=i in partial
 row.update(featureId=i,parentCapabilityId=i,featureName=row['name'],functionalDescription=row['businessLogic'],customerSegment='Iranian self-directed retail investor; commercial segment hypothesis',customerProblem=row['customerValue'],evidenceVerificationDate='2026-12-29 (repo trace reviewed; historical provider findings are not current validation)',competitiveDifferentiation='Hypothesis: integrated evidence-to-decision workflow; distinctiveness NOT VALIDATED',releaseAssignment='Target V1.0; priority tier retained; no scope acceptance',applicableMarketRules=market_ids[i],businessLogicSpecification=row['spec'],financialFormulaReferences=['reference-model/README.md',row['spec']] if i[0] in 'CDEF' else [],dataRequirements=row['data'],dataSource='Synthetic fixtures/local inputs only where implemented; production source unverified',dataLicensingStatus='BLOCKED for external market data; user-entered records not a license to redistribute',dataFreshnessRequirements='Source timestamps, version/coverage and stale state; actual source SLA unverified' if i[0] in 'DEFGK' else 'Version/time of user record; actual SLA unverified',inputSpecification=[t['input'] for t in row['tests']],outputSpecification=[t['expected'] for t in row['tests']],userWorkflow=row['businessLogic'],architectureComponent=module,integrationContracts=[{'dependencyId':d,'contract':'see WHAT/HOW/PROOF capability spec and architecture; operational integration acceptance open'} for d in row['dependencies']],revenueContribution=row['revenue'],entitlementRequirements=row['revenue']+'; safety/quality/export independent of plan',securityRequirements=row['security'],privacyRequirements='Own-scope, data minimization, purpose/consent, no cross-user disclosure; retention review open',performanceRequirements='Representative 1000 concurrent authenticated users; provisional p95 <=500ms p99 <=1500ms, no lost writes; no feature-specific SLA accepted',implementationOwner='C01/C02 plus A04/C03 for market/financial rules' if i[0] not in 'BJK' else {'B':'C05/B03','J':'D02/C01','K':'B04/C04'}[i[0]],reviewer='Independent E01/E02/E03/E04 as applicable; product acceptance open',codeReferences=impl.split('; '),testCaseIds=[t['id'] for t in row['tests']],testExecutionEvidence=([impl,'v1/qa/recovery-independent.test.mjs','v1/evidence/recovery-summary.json'] if local else ['qa/acceptance/golden-v1.json (reference only)'] if row['referenceOracle'] else []),knownLimitations=({'A3':'Authenticated hypothetical scenario only; true guest flow remains prototype','C1':'Manual entry only; CSV/XLSX and reconciliation remain open','J1':'Separate synthetic payment reference; no V1 integration or real PSP','D3':'Synthetic target look-through only, not complete real portfolio exposure','F2':'Synthetic stateless thresholds; no durable watchlist/rules'}.get(i,'Partial local synthetic scope only; production and mandatory end-to-end acceptance open')) if local else 'Specified/reference/UI only; no operational proof',openDefects=['REC-B02']+(['REC-B01'] if i[0] in 'DEFGK' else [])+(['REC-B03'] if i=='B1' else [])+(['REC-B04'] if i=='J1' else []),lastVerificationDate='2026-12-29')
result={'baseline':'2f560006bd98c6ceded9eac198c236b56f307c3a','policy':'No visual, unit, fixture or reference check grants product acceptance. Every test stays NOT_ACCEPTED until representative independent product verification.','count':len(items),'acceptanceScenarios':sum(len(x['tests']) for x in items),'capabilities':items}
(ROOT/'docs/master-product-traceability.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
lines=['# Master Product Traceability Matrix — Recovery 1','',f"33 capabilities; {result['acceptanceScenarios']} acceptance scenarios. All remain NOT_ACCEPTED for operational release. Full machine-readable [matrix](master-product-traceability.json) includes individual inputs, expected outcomes, source links, data, security, revenue and dependencies.",'','| ID | source | selected value | Iran adaptation | implementation status | tests |','|---|---|---|---|---|---:|']
for r in items: lines.append(f"| [{r['id']}]({r['spec'].removeprefix('docs/')}) {r['name']} | {r['sourceProduct']} | {r['customerValue']} | {r['iranLocalization']} | {r['status']} | {len(r['tests'])} |")
(ROOT/'docs/master-product-traceability.md').write_text('\n'.join(lines)+'\n')
print(f"{len(items)} capability rows, {result['acceptanceScenarios']} specified scenarios, {sum(len(x['dependencies']) for x in items)} dependency references; 0 product accepted")
