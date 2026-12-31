import json,sys
sys.path.insert(0, __import__('os').getcwd())
from backend.investment_ledger import normalize,replay
from backend.instrument_master import CATALOG,search
from backend.ledger_valuation import project
from backend.test_ledger import event,seq
from facade import CUT,PRIOR
from fractions import Fraction
print('fixture CUT',CUT,'PRIOR',PRIOR)
cases=[]
def run(id,desc,f):
 try: r=f();cases.append((id,'PASS' if r else 'FAIL',desc,str(r)))
 except Exception as e:cases.append((id,'FAIL',desc,str(e)))
def reject(f):
 try:f();return False
 except ValueError:return True
def two_property():
 p=project(seq(event('OPEN','property','physical',quantity='1',cost_irr=100000,estimate_irr=120000),event('OPEN','property','physical',quantity='1',cost_irr=200000,estimate_irr=250000,day='2025-12-01')))
 return len(p['positions'])==2
def public_never_manual():
 rec=project(seq(event(),event('ESTIMATE',amount_irr=55555)),'MANUAL')['positions'][0]
 default=project(seq(event()),'FRESH')['positions'][0]
 return rec['quote']['source_id']=='PRIVATE_MANUAL' and rec['value_irr']==55555000 and default['value_irr']==27500000
def duplicate_account():
 r=project(seq(event('OPEN','deposit','bank',quantity='1000000'),event('OPEN','deposit','bank',quantity='2000000',day='2025-12-01')));return len(r['positions'])==2
def empty_position():
 p=project(seq(event('BUY'),event('SELL',quantity='1000',day='2025-12-02')))['positions'][0]
 return p['quantity']=='0' and p['value_irr']==0 and p['cost_irr']==0 and p['realized_irr']==586000 and p['economic_gain_irr']==586000
def rights_entitlement_required():
 return reject(lambda:project(seq(event('RIGHTS_SUBSCRIPTION',key='stock-a',quantity='20'))))
def reject_crypto_in_broker():
 return reject(lambda:normalize(event('OPEN','usdt','broker',quantity='10')))
def reject_stock_in_crypto_wallet():
 return reject(lambda:normalize(event('OPEN','stock-a','wallet',quantity='10')))
def unknown_expense_no_position():
 return reject(lambda:project(seq(event('EXPENSE'))))
def property_split_and_revalue():
 r=project(seq(event('OPEN','property','physical',quantity='1',cost_irr=100000,estimate_irr=120000),event('BUY','property','physical',quantity='1',price_irr=200000,fee_irr=0,day='2025-12-01')))
 p=r['positions'][0]
 return p['value_irr'] is None and p['quantity']=='2'
def incomplete_unknown_total_and_pnl():
 p=project(seq(event('OPEN','property','physical',quantity='1'),event('OPEN','cash','cash',quantity='1000000')))
 return p['summary']['portfolio']['total_value_known_irr']==1000000 and p['summary']['portfolio']['holding_coverage']['valued']==1 and p['summary']['performance']['economic_gain_irr'] is None
def invalidated_period():
 p=project(seq(event('BUY'),event('CONTRIBUTION','cash','cash',amount_irr=100000,day='2025-12-02')))['summary']['performance']
 return p.get('time_weighted_return_bps') is None and p['time_weighted_return'] is None and p['flow_adjusted_change_irr']==4125000
def historic_date_known():
 p=project(seq(event()))['positions'][0]
 return p['lots'][0]['acquired_date']=='2025-11-01' and p['as_of']!='2025-11-01'
def exact_dividend_gain():
 p=project(seq(event('BUY'),event('INCOME',amount_irr=30000,destination='external'),event('EXPENSE',amount_irr=4000)))['positions'][0]
 return p['economic_gain_irr']==p['unrealized_irr']+26000
def price_input_bounded():
 return reject(lambda:normalize(event('BUY',quantity='0'))) and reject(lambda:normalize(event('BUY',quantity='1.2'))) and reject(lambda:normalize(event('BUY',price_irr=True))) and reject(lambda:normalize(event('BUY',fee_irr=-1)))
def arbitrary_future_date():
 return reject(lambda:normalize(event(day='2027-01-01')))
def cash_flow_basis():
 p=project(seq(event('CONTRIBUTION','cash','cash',amount_irr=10000000),event('BUY',funding='cash'),event('SELL',destination='cash',day='2025-12-02')));return len(p['cash_flows'])==1 and next(x for x in p['positions'] if x['instrument_id']=='cash')['quantity']=='9026000'
def lookahead_block():
 p=project(seq(event('BUY',day='2026-01-01')))['summary']['performance']; return p['start_irr'] is None and p['time_weighted_return'] is None

for c in [
('A23-01','Two distinct properties with independent cost/estimate',two_property),
('A23-02','Two independent term deposits/contract identities',duplicate_account),
('A23-03','Personal rate changes isolated from fixture price',public_never_manual),
('A23-04','Fully sold position retains realized P&L',empty_position),
('A23-05','Rights subscription requires verified entitlement',rights_entitlement_required),
('A23-06','USDT blocked from brokerage-compatible model till explicit custody support',reject_crypto_in_broker),
('A23-07','Equity blocked from crypto wallet by default',reject_stock_in_crypto_wallet),
('A23-08','Expense on absent position rejected',unknown_expense_no_position),
('A23-09','Quantity change invalidates full property estimate',property_split_and_revalue),
('A23-10','One unknown valuation clearly excludes from total/gain',incomplete_unknown_total_and_pnl),
('A23-11','External flows block TWR without intermediate marks',invalidated_period),
('A23-12','Acquisition and current valuation as-of distinct',historic_date_known),
('A23-13','Income and expenses contribute to economic P&L',exact_dividend_gain),
('A23-14','Invalid precision rejected',price_input_bounded),
('A23-15','Future date rejected (fixture only)',arbitrary_future_date),
('A23-16','Internal cash settlement not double-counted as external flow',cash_flow_basis),
('A23-17','Purchase after prior mark cannot appear historically',lookahead_block),
]:run(*c)
print(json.dumps(cases,indent=2))
print('PASSED',sum(c[1]=='PASS' for c in cases),'FAILED',sum(c[1]=='FAIL' for c in cases),'TOTAL',len(cases))
