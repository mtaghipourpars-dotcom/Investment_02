"""Display-only allocation; no mutation of valuation amounts."""
from fractions import Fraction
from contracts.canonical import integer, total_irr, qty

def shares(values):
    """Known values only, None means not valued. Allocation in 0.1 percentage units."""
    if type(values) is not dict or any(type(k) is not str or not k for k in values):raise ValueError("stable asset IDs required")
    known={k:integer(v) for k,v in values.items() if v is not None}
    total=total_irr(known.values())
    if not total:return {"known_total":total,"coverage":(len(known),len(values)),"shares":None,"empty_label":"هنوز ارزش قابل محاسبه برای نمودار وجود ندارد"}
    q={k:Fraction(v*1000,total) for k,v in known.items()}
    rounded={k:int(r) for k,r in q.items()}
    remaining=1000-sum(rounded.values())
    order=sorted(q,key=lambda k:(-(q[k]-rounded[k]),-known[k],k))
    for k in order[:remaining]:rounded[k]+=1
    return {"known_total":total,"coverage":(len(known),len(values)),
            "shares":{k:{"tenths":rounded[k],"below_0_1":0<q[k]<1,"label_fa":"کمتر از ۰٫۱٪" if 0<q[k]<1 else None} for k in sorted(known)}}
def equivalent(amount_irr,reference_irr,scale=1_000_000):
    """Exact ratio in scaled integer units; None if unknown/zero reference."""
    integer(amount_irr)
    if reference_irr is None or reference_irr==0:return None
    integer(reference_irr,1);integer(scale,1)
    n,r=divmod(amount_irr*scale,reference_irr)
    return integer(n+int(2*r>reference_irr or (2*r==reference_irr and n%2==1)))
def gold_fine_grams(weight,unit,fineness_permille):
    """No implicit conversion of local mithqal: use explicit verified standard separately."""
    if unit!="GRAM":raise ValueError("unapproved weight unit")
    integer(fineness_permille,1,1000)
    return qty(weight)*fineness_permille/1000
