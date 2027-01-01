import hashlib,json,tempfile,unittest
from pathlib import Path
from fastapi.testclient import TestClient
from .customer_experience import amount,preview,project_commands,presets,transition
from .api import create_app
P={'tolerance':'','fomo':'','capacity':''}
def payload(preset='bank',commands=None):return {'preset':preset,'commands':commands or [],'profile':P,'synthetic_consent':True}
class Experience(unittest.TestCase):
 def test_trace_and_obligation_first(self):
  d=preview(payload());t=d['trace_tokens'];self.assertEqual(t['known_free_irr']['value'],500000000);self.assertEqual(t['known_free_irr']['display'],'۵۰٬۰۰۰٬۰۰۰ تومان')
  self.assertEqual([x['kind'] for x in d['groups']],['OBLIGATION','EMERGENCY_RESERVE','GOAL','FREE'])
  for k,v in t.items():self.assertTrue(v['reason'] and v['source'] and v['display'])
 def test_locked_not_zero_exposure(self):
  d=preview(payload('locked'))['trace_tokens'];self.assertGreater(d['known_locked_irr']['value'],0);self.assertGreater(d['equity_exposure_bps']['value'],0);self.assertEqual(d['free_equity_exposure_bps']['value'],0)
 def test_persian_and_invalid(self):
  self.assertEqual(amount('۲٫۵'),'2.5');self.assertEqual(amount('١٬٥٠٠',money=True),15000)
  for raw in ('1e6','-5','٠','10,00','NaN'):
   with self.assertRaises(ValueError):amount(raw)
 def test_preview_is_stateless_and_unknown(self):
  c={'kind':'OPEN','instrument':'gold','quantity':'۲٫۵','owned':'YES','free':'UNKNOWN'}
  a=preview(payload('bank',[c]));b=preview(payload())
  self.assertEqual(len(a['cards']),len(b['cards'])+1);self.assertEqual(a['trace_tokens']['card.1.free']['value'],None)
 def test_reservation_overspend(self):
  e=presets('bank');r=project_commands(e);p=r['positions'][0]['position_id']
  c={'kind':'RESERVE','position':p,'target_kind':'GOAL','unit':'IRR','required':'60000000','amount':'60000000','due':'2026-04-01','months':'3','expense':'0'}
  with self.assertRaises(ValueError):transition(e,c)
 def test_api_gate_and_copy_lock(self):
  with tempfile.TemporaryDirectory() as d,TestClient(create_app(d),base_url='http://127.0.0.1:8765') as c:
   url='/api/backend/experience/preview';h={'Origin':'http://127.0.0.1:8765'}
   self.assertEqual(c.post(url,json=payload(),headers=h).status_code,200)
   self.assertEqual(c.post(url,json=payload()|{'synthetic_consent':False},headers=h).status_code,400)
   self.assertEqual(c.get('/api/backend/ledger/experience').status_code,401)
   self.assertEqual(c.get('/experience').status_code,200)
   self.assertEqual(c.get('/favicon.ico').status_code,204)
  root=Path(__file__).parents[1];m=json.loads((root/'web/copy-lock.json').read_text());self.assertIn(m['status'],('DRAFT','APPROVED_G08'));self.assertEqual(m['sha256'],hashlib.sha256((root/'web/copy.fa.json').read_bytes()).hexdigest())

  self.assertIn(json.dumps(json.loads((root/"web/copy.fa.json").read_text())["text"]["unlock"],ensure_ascii=False),(root/"web/copy-unlock.mjs").read_text())

 def test_card_override_and_clear(self):
  e=presets('gold');r=project_commands(e);gold=next(p for p in r['positions'] if p['instrument_id']=='gold');usd=next(p for p in r['positions'] if p['instrument_id']=='usd')
  e,r2=transition(e,{'kind':'ESTIMATE','position':gold['position_id'],'price':'10000000'})
  self.assertEqual(next(p for p in r2['positions'] if p['position_id']==usd['position_id'])['value_irr'],usd['value_irr'])
  e,r3=transition(e,{'kind':'CLEAR_ESTIMATE','position':gold['position_id']});self.assertEqual(next(p for p in r3['positions'] if p['position_id']==gold['position_id'])['value_irr'],gold['value_irr'])
