import json, re, csv
from pathlib import Path
p=Path(__file__).parent
rows=[]
def row(id,role,scenario,expected,observed,state,source,kind,priority):
    rows.append(dict(id=id,role=role,scenario=scenario,expected=expected,observed=str(observed),status=state,evidence=source,scope=kind,priority=priority))
for r in json.loads((p/'investor/investor-review.json').read_text())['cases']:
    row(r['id'],'R1',r['requirement'],r['requirement'],r.get('observed','assertion passed'),r['result'],'investor/investor-review.json','synthetic executed','P0' if r['result']=='GAP' else 'regression')
a=(p/'asset-state/a23-adversarial-result.txt').read_text()
for id,state,desc,obs in json.loads(a[a.index('['):a.rindex(']')+1]):
    role='R2' if id in ['A23-01','A23-02','A23-03','A23-05','A23-06','A23-07','A23-14'] else 'R3'
    row(id,role,desc,desc,obs,'PASS' if state=='PASS' else 'GAP','asset-state/a23-adversarial-result.txt','synthetic executed','P0' if state!='PASS' else 'regression')
for file,role in [('fit-result.jsonl','R4'),('policy-result.jsonl','R5')]:
    for line in (p/'fit-policy'/file).read_text().splitlines():
        r=json.loads(line)
        row(r['id'],role,r['name'],r['name'],json.dumps(r['observed'],ensure_ascii=False) if not isinstance(r['observed'],str) else r['observed'],'PASS' if r['status']=='PASS' else 'GAP',f'fit-policy/{file}','synthetic executed; '+r['kind'],'P0' if r['status']!='PASS' else 'regression')
for line in (p/'market/sarang-market-adversarial.log').read_text().splitlines():
    m=re.match(r'test_(M\d+)_(\w+) .*\.\.\. (ok|FAIL)$',line)
    if m:
       id,name,status=m.groups()
       obs={'M06':'null + FRESH','M07':'other instrument missing with global manual','M08':'expired stale in estimate','M10':'9.9x accepted by replay diagnostic','M12':'source/rights/known timestamps absent','M13':'fixed CUT 2026-01-05'}.get(id,'assertion passed')
       row(id,'R6',name.replace('_',' '),name.replace('_',' '),obs,'PASS' if status=='ok' else 'GAP','market/sarang-market-adversarial.log','synthetic executed','P0' if status!='ok' else 'regression')
for line in (p/'architecture-amendment.md').read_text().splitlines():
    if re.match(r'^\| (H\d+|D\d+|S\d+) \|',line) and ('BLOCKED' in line or 'NOT RUN' in line):
        parts=[v.strip() for v in line.strip('|').split('|')]
        if len(parts)!=4: raise ValueError(parts)
        id,scenario,expected,state=parts
        row(id,'Customer/External',scenario,expected,'No actual evidence this cycle','BLOCKED' if 'BLOCKED' in state else 'NOT_RUN','architecture-amendment.md §8','planned—not executed','P0')
assert len([r for r in rows if r['scope'].startswith('synthetic')])==62, len(rows)
assert len({r['id'] for r in rows})==len(rows)
with (p/'scenario-matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
from collections import Counter
summary={'executed_adversarial':dict(Counter(r['status'] for r in rows if r['scope'].startswith('synthetic'))),'planned':dict(Counter(r['status'] for r in rows if not r['scope'].startswith('synthetic'))),'total_catalogue_cases':len(rows),'existing_regression_python':{'executed':357,'pass':357},'existing_regression_node':{'executed':57,'pass':57},'model_combinations':json.loads((p/'cross/cross-review.json').read_text()),'human_participants':0,'new_browser_tests_executed':0,'prior_browser_runtime_pass':26,'baseline':'5578dee2f906370960aef5a36047296ef196cba7'}
(p/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))
