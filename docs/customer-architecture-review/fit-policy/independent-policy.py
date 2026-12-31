from backend.research_solver import solve, research, Scenario, FIXTURES
import json
def record(id,name,kind,fn):
    try:
        v=fn()
        print(json.dumps(dict(id=id,name=name,kind=kind,status='PASS',observed=v)))
    except Exception as e:
        print(json.dumps(dict(id=id,name=name,kind=kind,status='GAP/FAIL',observed=str(e))))
def cap():
    r=solve(FIXTURES['ordinary'])
    assert sum(r['weights'])==10000 and r['weights'][3]<=3000 and r['weights'][0]>=3000
    return r
def missing():
    r=solve(None);assert r['state']=='NO_RESULT_MISSING_DATA' and r['weights'] is None;return r
def nochange():
    r=solve(FIXTURES['no-change']);assert r['state']=='NO_CHANGE_DOMINANT' and tuple(r['weights'])==FIXTURES['no-change'].current;return r
def policy_gate():
    r=research('ordinary'); assert r['live_state']=='BLOCKED_BY_GATE';return r['live_state']
def false_infeasible():
    s=Scenario((3332,6668,0,0),(0,0,0,0),(0,0,10000,10000),3333,1,1000,0)
    r=solve(s);candidate=(3333,6667,0,0)
    turnover=sum(abs(a-b) for a,b in zip(s.current,candidate))//2
    assert sum(candidate)==10000 and candidate[0]>=s.minimum_fixed and turnover*s.fee<=s.budget*10000
    assert r['state']!='INFEASIBLE', f"grid returned INFEASIBLE; explicitly feasible weight {candidate}: turnover={turnover}, cost={turnover*s.fee}, budget={s.budget*10000}; require GRID_NO_SOLUTION or exact proof"
    return r
def invalid():
    s=Scenario((10000,0,0,0),(0,0,0,0),(0,0,0,0),1000,10,100,0,3333)
    try: solve(s)
    except ValueError: return 'invalid grid rejected'
    raise AssertionError('invalid grid accepted')
for id,name,kind,fn in [('P01','Weights and hard bounds','current',cap),('P02','Missing data no weights','current',missing),('P03','No change remains valid','current',nochange),('P04','No live output','current',policy_gate),('P05','Discretization must not claim global infeasible','future',false_infeasible),('P06','Invalid grid validation','current',invalid)]:
    record(id,name,kind,fn)
