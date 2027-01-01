"""V07 internal, non-personal, synthetic test oracle. No route to live allocation.
Fixed invented linear four-class scenario; NOT a validated portfolio optimizer.
All amounts/ratios in basis points, objectives in bp^2. No float arithmetic.
"""
from itertools import product
from dataclasses import dataclass

@dataclass(frozen=True)
class Scenario:
    current:tuple
    returns:tuple
    losses:tuple
    minimum_fixed:int
    budget:int
    fee:int
    max_equity:int
    step:int=500

FIXTURES={
 'ordinary':Scenario((7000,1500,1500,0),(500,850,650,950),(0,2000,1500,1800),3000,1200,100,3000),
 'no-change':Scenario((10000,0,0,0),(500,300,200,100),(0,2000,1500,1800),1000,1500,100,3000),
 'infeasible':Scenario((10000,0,0,0),(500,300,200,100),(100,2000,1500,1800),10000,0,100,0),
}
def check_feasibility(minimums, maximums, losses, budget, current=None, fee=0):
    """Exact integer basis-point simplex with separable convex turnover cost; SPEC_ONLY."""
    lo,hi,cost=map(tuple,(minimums,maximums,losses))
    cur=tuple(current) if current is not None else (10000,0,0,0)
    if any(len(x)!=4 for x in (lo,hi,cost,cur)) or any(type(x) is not int or not 0<=x<=10000 for x in (*lo,*hi,*cost,*cur,budget,fee)) or sum(cur)!=10000:raise ValueError("invalid feasibility bounds")
    def check(l,h):
        if any(a>b for a,b in zip(l,h)):return None,{"code":"BOUNDS_CONFLICT"}
        if sum(l)>10000:return None,{"code":"MINIMUM_SUM","minimum_bps":sum(l),"excess_bps":sum(l)-10000}
        if sum(h)<10000:return None,{"code":"MAXIMUM_SUM","maximum_bps":sum(h),"shortfall_bps":10000-sum(h)}
        w=list(l);remaining=10000-sum(w);segments=[]
        for i in range(4):
            split=max(l[i],min(h[i],cur[i]))
            segments.extend([(2*cost[i]-fee,i,split-l[i]),(2*cost[i]+fee,i,h[i]-split)])
        for _,i,n in sorted(segments):
            n=min(n,remaining);w[i]+=n;remaining-=n
        minimum=sum(2*a*b+fee*abs(a-c) for a,b,c in zip(w,cost,cur))
        if minimum>2*budget*10000:return None,{"code":"LOSS_BUDGET","minimum_loss_cost_bp2_twice":minimum,"budget_bp2_twice":2*budget*10000}
        return w,None
    w,why=check(lo,hi)
    if w is None:return {"mode":"SPEC_ONLY","state":"INFEASIBLE","witness":why,"intervals":None}
    intervals=[]
    for i in range(4):
        a,b=lo[i],w[i]
        while a<b:
            m=(a+b)//2;h=list(hi);h[i]=m
            if check(lo,h)[0] is not None:b=m
            else:a=m+1
        lower=a;a,b=w[i],hi[i]
        while a<b:
            m=(a+b+1)//2;l=list(lo);l[i]=m
            if check(l,hi)[0] is not None:a=m
            else:b=m-1
        intervals.append([lower,a])
    return {"mode":"SPEC_ONLY","state":"FEASIBLE","witness":None,"intervals":intervals}

def solve(s):
    if s is None:return {'state':'NO_RESULT_MISSING_DATA','weights':None}
    if not isinstance(s,Scenario) or any(type(x) is not int for x in (*s.current,*s.returns,*s.losses,s.minimum_fixed,s.budget,s.fee,s.max_equity,s.step)) or len(s.current)!=4 or len(s.returns)!=4 or len(s.losses)!=4 or sum(s.current)!=10000 or any(not 0<=x<=10000 for x in (*s.current,*s.losses,s.minimum_fixed,s.budget,s.fee,s.max_equity)) or not 100<=s.step<=10000 or 10000%s.step:raise ValueError('invalid synthetic inputs')
    def assess(w):
        loss=sum(a*b for a,b in zip(w,s.losses));turnover=sum(abs(a-b) for a,b in zip(w,s.current))//2
        # Both hypothetical loss and cost must fit budget; fixed assets illustrative liquidity only.
        cost=turnover*s.fee
        if w[0]<s.minimum_fixed or w[3]>s.max_equity or loss+cost>s.budget*10000:return None
        return (sum(a*b for a,b in zip(w,s.returns))-cost, -loss-cost, -turnover)
    best=None;count=0
    base=assess(s.current)
    if base is not None:best=(base,s.current);count=1
    grid=range(0,10001,s.step)
    for a,b,c in product(grid,repeat=3):
        d=10000-a-b-c
        if d<0:continue
        w=(a,b,c,d);score=assess(w)
        if score is None:continue
        count+=w!=s.current
        if best is None or score>best[0] or score==best[0] and w<best[1] and best[1]!=s.current:best=(score,w)
    if best is None:
        proof=check_feasibility((s.minimum_fixed,0,0,0),(10000,10000,10000,s.max_equity),s.losses,s.budget,s.current,s.fee)
        return {'state':'INFEASIBLE' if proof['state']=='INFEASIBLE' else 'GRID_NO_SOLUTION','weights':None,'candidate_count':count,'feasibility':proof}
    if base is not None and best[0][0]<=base[0]:return {'state':'NO_CHANGE_DOMINANT','weights':list(s.current),'candidate_count':count}
    return {'state':'SYNTHETIC_SCENARIO_RESULT','weights':list(best[1]),'objective_bp2':best[0][0],'candidate_count':count}

def research(name):
    if name not in FIXTURES:raise ValueError('unknown fixture')
    return {'mode':'SYNTHETIC_RESEARCH_NOT_RECOMMENDATION','case':name,'result':solve(FIXTURES[name]),'live_state':'BLOCKED_BY_GATE','limitations':['invented returns and losses','no empirically validated covariance or non-linear/fund/settlement model','no personal profile','no execution']}
