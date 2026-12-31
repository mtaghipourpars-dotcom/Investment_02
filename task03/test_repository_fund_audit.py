import hashlib, json, tempfile, unittest
from pathlib import Path
from acceptance.repository_fund_audit import audit, audit_daily, audit_snapshot, verify_blob, HEADER
def row(day,first='100',high='110',low='90',close='105',prev='100',volume='20'):
    return '| '+' | '.join(['DEMO',day,first,high,low,close,'2000',volume,'2','D',prev,'105'])+' |'
def daily(*rows):
    return '| '+' | '.join(HEADER)+' |\n| '+' | '.join(['---']*12)+' |\n'+'\n'.join(rows)
def entry(raw):
    return {"path":"Data/demo.md","kind":"DAILY_EXPORT","size":len(raw),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
class RepositoryFundAudit(unittest.TestCase):
    def test_previous_close_not_execution_open(self):
        r=audit_daily(daily(row('20260102',prev='105'),row('20260101')))
        self.assertEqual(r['prior_close_equals_open'],1)
        self.assertEqual(r['identity_status'],'LABEL_ONLY')
        self.assertEqual(r['price_unit'],'UNKNOWN')
        self.assertEqual(r['adjustment_method'],'UNKNOWN')
    def test_anomaly_duplicate_fractional_count_invalid_date(self):
        r=audit_daily(daily(row('20260101',first='120'),row('20260101'),
                            row('20260230'),row('20260102',volume='0.1')))
        self.assertEqual(r['parsed'],2)
        self.assertEqual(r['duplicate_dates'],1)
        self.assertEqual(len(r['invalid_lines']),2)
        self.assertEqual(r['anomalies'][0]['reason'],'FIRST_OR_CLOSE_OUTSIDE_HIGH_LOW')
    def test_scientific_snapshot_not_exact(self):
        header=['نماد','نام','تعداد']+['field']*12
        body=['X','name','2','5','3.45E+12','100','0']+['1']*8
        grid=lambda r:'| '+' | '.join(r)+' |'
        r=audit_snapshot('\n'.join([grid(['دیده بان بازار : 1405/08/09']+['']*14),grid(header),grid(['---']*15),grid(body)]))
        self.assertEqual(r['zero_first'],1);self.assertEqual(r['scientific_notation_value_rows'],1)
        self.assertEqual(r['capture_time'],'UNKNOWN')
    def test_digest_and_schema_rejection(self):
        raw=daily(row('20260101')).encode();e=entry(raw)
        self.assertEqual(verify_blob(raw,e),hashlib.sha256(raw).hexdigest())
        with self.assertRaises(ValueError):verify_blob(raw[:-1]+b'!',e)
        with self.assertRaises(ValueError):audit_daily('bad')
    def test_no_canonical_or_live_result_even_when_valid(self):
        raw=daily(row('20260101')).encode();e=entry(raw)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'Data').mkdir();(p/e['path']).write_bytes(raw)
            m={'repository':'synthetic','commit':'synthetic','tree':'synthetic','files':[e]}
            r=audit(p,m);self.assertFalse(r['customer_eligible']);self.assertFalse(r['live_eligible'])
            self.assertFalse(r['canonical_observation_emitted'])
            self.assertEqual(r['rights_status'],'UNVERIFIED')
            with self.assertRaises(ValueError):audit(p,{**m,'files':[dict(e,path='../../demo.md')]})
    def test_checked_in_receipt_is_consistent(self):
        root=Path(__file__).parent/'acceptance'
        r=json.loads((root/'repository-fund-audit.json').read_text())
        m=json.loads((root/'repository-fund-manifest.json').read_text())
        self.assertEqual(r['commit'],m['commit']);self.assertEqual(len(r['files']),18)
        self.assertEqual({x['path']:x['git_blob_sha'] for x in r['files']},{x['path']:x['git_blob_sha'] for x in m['files']})
        self.assertEqual(sum(x['rows'] for x in r['files'] if x['kind']=='DAILY_EXPORT'),10227)
        self.assertEqual(sum(x['rows'] for x in r['files'] if x['kind']=='SNAPSHOT'),22869)
        self.assertFalse(r['customer_eligible'])
