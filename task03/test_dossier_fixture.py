import json,unittest
from pathlib import Path
from facade import evaluate,sample_entries,expanded_entries
from web_server import STATIC
class DossierFixture(unittest.TestCase):
    def test_all_pinned_snapshots_match_facade(self):
        s=Path(__file__).with_name('vault').joinpath('dossier-fixtures.mjs').read_text()
        fixtures=json.loads(s.split('export const snapshots=',1)[1].strip().rstrip(';'))
        self.assertEqual(len(fixtures),12)
        for key,entries in [('basic',sample_entries()),('expanded',expanded_entries())]:
            for state in ('FRESH','STALE','CLOSED','ANOMALY','MISSING','MANUAL'):
                with self.subTest(key=key,state=state):
                    p=evaluate(entries,state)['portfolio'];byid={h['holding_id']:h for h in p['holdings']}
                    expected={'as_of':p['as_of'],'total':str(p['total_value_known_irr']),'holdings':[{**e,'value_irr':None if byid[e['id']]['value_irr'] is None else str(byid[e['id']]['value_irr']),'status':byid[e['id']]['status'],'as_of':byid[e['id']]['as_of']} for e in entries]}
                    self.assertEqual(fixtures[key+':'+state],expected)
    def test_modules_are_allowlisted_with_javascript_type(self):
        for name in ('/vault/dossier.mjs','/vault/dossier-fixtures.mjs','/web/dossier-ui.mjs'):
            self.assertEqual(STATIC[name][1],'text/javascript')

    def test_dossier_ui_no_plaintext_storage_or_network(self):
        root=Path(__file__).parent
        js=(root/'web/dossier-ui.mjs').read_text()
        self.assertIn('import "./dossier-ui.mjs"',(root/'web/app.mjs').read_text())
        for forbidden in ('.innerHTML','localStorage','sessionStorage','console.','fetch(','eval('):
            self.assertNotIn(forbidden,js)
