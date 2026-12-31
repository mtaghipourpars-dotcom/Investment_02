import unittest
from facade import evaluate, _market_quality
class MarketOverview(unittest.TestCase):
    def test_exact_counts_all_states(self):
        for state in ('FRESH','CLOSED','STALE','ANOMALY','MISSING','MANUAL'):
            with self.subTest(state=state):
                rows=evaluate(state=state)['market']['quality_overview']
                self.assertEqual(len(rows),3)
                for r in rows:
                    self.assertEqual(r['total'],sum(r[k] for k in ('current','closed','delayed','unavailable')))
                    self.assertFalse(r['public_eligible'])
                if state in ('ANOMALY','MISSING','MANUAL'):self.assertTrue(all(r['unavailable']==r['total'] for r in rows))
    def test_eur_missing_even_when_fresh(self):
        fx=evaluate()['market']['quality_overview'][1];self.assertEqual(fx['current'],2);self.assertEqual(fx['unavailable'],1)
    def test_digital_open_and_fund_redemption_missing_closed(self):
        _,fx,securities=evaluate(state='CLOSED')['market']['quality_overview'];self.assertEqual(fx['current'],1);self.assertEqual(fx['closed'],1);self.assertEqual(securities['unavailable'],2)
    def test_no_portfolio_dependence(self):self.assertEqual(evaluate([])['market']['quality_overview'],evaluate()['market']['quality_overview'])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):_market_quality([{'asset_type':'gold'},{'asset_type':'gold'}])
    def test_unknown_not_zero(self):self.assertEqual(_market_quality([{'asset_type':'gold','rate_irr':0,'status':'FRESH','as_of':'x'}])[0]['unavailable'],1)
