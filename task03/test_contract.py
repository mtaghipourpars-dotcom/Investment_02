import base64,copy,json,unittest
from datetime import datetime, timezone
from pathlib import Path
from contracts.canonical import *
from contracts.adapter import FixtureAdapter,ReceiptLedger
from contracts.nerkhara_replay import NerkhAraResearchReplay,RIGHTS_REF
from contracts.schema import schema
HERE=Path(__file__).parent
T="2026-01-02T10:00:00Z"
def asset(cl,code,unit,coin=None):
    return {"asset_id":"IR:"+code,"asset_class":cl,"unit":unit,"instrument_code":code,"market_id":"IR","coin_type":coin}
GOLD=asset("GOLD_18K","GOLD18K","GRAM_18K")
COIN=asset("GOLD_COIN","EMAMI","COIN","EMAMI")
USD=asset("FOREIGN_CURRENCY","USD","USD")
ETF=asset("ETF","FUND_TEST","FUND_UNIT")
EQ=asset("EQUITY","TEST_SHARE","SHARE")
FUND=asset("OPEN_END_FUND","TEST_REDEEM","FUND_UNIT")
def quote(a=GOLD,pt="MARKET_MID",raw="1000",currency="TOMAN"):
    r={"asset_id":a["asset_id"],"raw_value":raw,"raw_currency":currency,"effective_at":T,"received_at":T,"known_at":T,"price_type":pt,"revision":"fixture-r1","session":"OPEN"}
    f=FixtureAdapter({a["asset_id"]:r})
    return f.normalize(f.fetch(a["asset_id"],T),a,T)
def holding(a=GOLD,amount="2.5",manual=None,pt="MARKET_MID"):
    return {"schema_version":VERSION,"holding_id":"hold-1","owner_scope":"fixture-owner","asset":a,"quantity":amount,"manual_value_irr":manual,
      "valuation_price_type":pt,"liquidity":None,"as_of":T,"revision":1,"mode":"SYNTHETIC"}
def envelope():
    return {"schema_version":VERSION,"kind":"INVESTMENT02_ENCRYPTED_VAULT","cipher":"AES-256-GCM","kdf":"PBKDF2-SHA256","kdf_iterations":600000,
            "salt_b64":base64.b64encode(b"a"*16).decode(),"nonce_b64":base64.b64encode(b"b"*12).decode(),
            "ciphertext_b64":base64.b64encode(b"c"*32).decode(),"created_at":T}
class ContractTests(unittest.TestCase):
    def test_exact_toman(self):
        self.assertEqual(normalize_irr("25229102.5","TOMAN"),252291025)
        self.assertEqual(normalize_irr("100.0","IRR"),100)
    def test_no_fractional_irr_or_float(self):
        for x,curr in [("1.01","TOMAN"),("1.2","IRR"),(2.5,"IRR"),("2","USD"),("-1","IRR"),("NaN","IRR")]:
            with self.subTest(x=x,curr=curr),self.assertRaises(ValueError):normalize_irr(x,curr)
    def test_half_even_exact(self):
        self.assertEqual([value_irr(q,1) for q in ["0.5","1.5","2.5","3.5"]],[0,2,2,4])
        self.assertEqual(value_irr("0.000001",1_000_001),1)
    def test_safe_boundary(self):
        self.assertEqual(total_irr([MAX_INT-1,1]),MAX_INT)
        for f in [lambda:total_irr([MAX_INT,1]),lambda:normalize_irr(str(MAX_INT),"TOMAN"),lambda:value_irr("2",MAX_INT),lambda:integer(True)]:
            with self.assertRaises(ValueError):f()
    def test_quantity_format(self):
        for x in ("1.00","01","1e3","-1",1.5):
            with self.assertRaises(ValueError):qty(x)
    def test_asset_categories(self):
        for a in (GOLD,COIN,USD,ETF,EQ,FUND,asset("CASH","CASH","IRR"),asset("BANK_DEPOSIT","DEPOSIT","IRR"),asset("USDT","USDT","USDT"),asset("PROPERTY","HOME","ITEM"),asset("VEHICLE","CAR","ITEM"),asset("FOREIGN_CURRENCY","EUR","EUR")):
            self.assertEqual(validate_asset(a),a)
    def test_wrong_unit_and_coin(self):
        for a in ({**COIN,"coin_type":None},{**GOLD,"unit":"COIN"},{**USD,"instrument_code":"USDT"},{**GOLD,"asset_id":"provider-symbol"}):
            with self.assertRaises(ValueError):validate_asset(a)
    def test_identity_registry(self):
        r=AssetRegistry();self.assertTrue(r.register(GOLD));self.assertFalse(r.register(GOLD))
        with self.assertRaises(ValueError):r.register({**GOLD,"asset_class":"EQUITY","unit":"SHARE"})
        with self.assertRaises(ValueError):r.resolve("unknown")
        with self.assertRaises(ValueError):validate_asset({**COIN,"coin_type":"HALF"})
    def test_wave1_value(self):
        self.assertEqual(value_holding(holding(),quote()),25000)
        self.assertEqual(value_holding(holding(asset("BANK_DEPOSIT","DEPOSIT","IRR"),None,10_000_000,"MANUAL_ESTIMATE")),10_000_000)
        self.assertEqual(value_holding(holding(asset("PROPERTY","HOME","ITEM"),None,1_000_000_000,"MANUAL_ESTIMATE")),1_000_000_000)
    def test_wave2_prices(self):
        q=quote(ETF,"NAV","120000","IRR")
        self.assertEqual(value_holding(holding(ETF,"100",None,"NAV"),q),12_000_000)
        self.assertEqual(value_holding(holding(FUND,"15",None,"FUND_REDEMPTION"),quote(FUND,"FUND_REDEMPTION","123000","IRR")),1_845_000)
        self.assertEqual(value_holding(holding(EQ,"50",None,"MARKET_CLOSE"),quote(EQ,"MARKET_CLOSE","2000","IRR")),100_000)
        self.assertIsNone(value_holding(holding(ETF,"100",None,"MARKET_CLOSE"),q))
    def test_no_nav_equity_and_no_open_end_market(self):
        for a,pt in [(EQ,"NAV"),(ETF,"FUND_REDEMPTION"),(FUND,"MARKET_MID"),(GOLD,"OFFICIAL")]:
            with self.assertRaises(ValueError):quote(a,pt)
    def test_comparability(self):
        self.assertFalse(comparable(quote(ETF,"NAV"),quote(ETF,"MARKET_CLOSE")))
        self.assertFalse(comparable(quote(USD,"FREE_MARKET"),quote(USD,"OFFICIAL")))
        self.assertFalse(comparable(quote(USD,"FREE_MARKET"),quote(asset("USDT","USDT","USDT"))))
        self.assertTrue(comparable(quote(),quote(raw="1100")))
    def test_time_and_future(self):
        o=quote()
        for k,v in [("received_at","2026-01-02T09:00:00Z"),("known_at","2026-01-02T11:00:00Z"),("effective_at","2026-01-02T10:00:00+03:30"),("effective_at","2026-02-31T10:00:00Z")]:
            with self.assertRaises(ValueError):validate_observation({**o,k:v})
    def test_holiday_not_fresh_override(self):
        o=quote()
        with self.assertRaises(ValueError):validate_observation({**o,"market_session":"HOLIDAY","evaluated_at":"2026-01-03T10:00:00Z"})
        s=validate_observation({**o,"market_session":"HOLIDAY","evaluated_at":"2026-01-03T10:00:00Z","freshness_status":"STALE","quality_reason":"AGE_LIMIT"})
        self.assertFalse(permitted_sandbox(s,"fixture"))
    def test_unknown_not_zero(self):
        o=quote()
        missing={**o,"value":None,"freshness_status":"MISSING","quality_reason":"NO_QUOTE"}
        validate_observation(missing)
        self.assertIsNone(value_holding(holding(),missing))
        with self.assertRaises(ValueError):validate_observation({**missing,"value":0})
    def test_anomaly_fail_closed(self):
        o=quote()
        with self.assertRaises(ValueError):validate_observation({**o,"is_anomaly":True,"quality_reason":"DIVERGENCE"})
        a={**o,"is_anomaly":True,"quality_reason":"DIVERGENCE","freshness_status":"DISAGREEMENT"}
        self.assertIsNone(value_holding(holding(),a))
    def test_mode_rights_scope(self):
        o=quote()
        with self.assertRaises(ValueError):validate_observation({**o,"mode":"AUTHORIZED_MARKET","delivery":"REALTIME"})
        a={**o,"mode":"AUTHORIZED_MARKET","delivery":"REALTIME","rights_reference":"self-asserted"}
        validate_observation(a)
        self.assertFalse(permitted_sandbox(a,"production"))
        self.assertFalse(permitted_sandbox(a,"fixture"))
        h={**o,"mode":"HISTORICAL_RESEARCH","delivery":"DELAYED","rights_reference":"research-ref"}
        self.assertFalse(permitted_sandbox(h,"research"))
        self.assertTrue(permitted_sandbox(h,"research",{"FIXTURE":{"research-ref"}}))
    def test_manual_scopes(self):
        o=quote()
        m={**o,"mode":"USER_ESTIMATE","price_type":"MANUAL_ESTIMATE","delivery":"MANUAL","owner_scope":"owner","freshness_status":"NOT_APPLICABLE","max_age_seconds":None}
        validate_observation(m)
        self.assertFalse(permitted_sandbox(m,"fixture"))
        with self.assertRaises(ValueError):validate_observation({**m,"owner_scope":None})
        with self.assertRaises(ValueError):value_holding({**holding(),"mode":"USER_ESTIMATE"},o)
    def test_double_count_and_unknown_liquidity(self):
        h=holding()
        with self.assertRaises(ValueError):validate_holding({**h,"manual_value_irr":100})
        self.assertIsNone(validate_holding(h)["liquidity"])
        with self.assertRaises(ValueError):validate_holding({**h,"liquidity":{"basis_points":10000,"horizon_days":0,"method":"guess","source_reference":"x"}})
        self.assertEqual(validate_holding({**h,"liquidity":{"basis_points":2500,"horizon_days":7,"method":"fixture","source_reference":"test"}})["liquidity"]["basis_points"],2500)
    def test_port_typed_failure(self):
        f=FixtureAdapter({})
        self.assertEqual(f.read(GOLD,T)["status"],"NO_RECEIPT")
        self.assertIsNone(f.read(GOLD,T)["observation"])
        bad=FixtureAdapter({GOLD["asset_id"]:{"raw_value":"wrong"}})
        self.assertEqual(bad.read(GOLD,T)["status"],"INVALID_RECEIPT")
        self.assertEqual(f.read({**GOLD,"unit":"COIN"},T)["status"],"INVALID_REQUEST")
    def test_source_revision_idempotency(self):
        l=ReceiptLedger();o=quote()
        self.assertTrue(l.append(o));self.assertFalse(l.append(o))
        with self.assertRaises(ValueError):l.append({**o,"value":o["value"]+1})
    def test_field_and_version_strict(self):
        for o in ({**quote(),"schema_version":"2.0.0"},{**quote(),"extra":"x"},{**quote(),"currency":"TOMAN"}):
            with self.assertRaises(ValueError):validate_observation(o)
    def test_backup_envelope_structure_only(self):
        e=envelope();self.assertEqual(validate_vault_envelope(e),e)
        for change in ({"schema_version":"0.1.0"},{"kdf_iterations":1},{"nonce_b64":"aaaa"},{"cipher":"AES-CBC"},{"ciphertext_b64":"/="},{"password":"secret"}):
            with self.assertRaises(ValueError):validate_vault_envelope({**e,**change})
    def test_version_dispatch_no_guess(self):
        source=holding();moved=migrate_record(source)
        self.assertEqual(source,moved);self.assertIsNot(source,moved)
        moved["asset"]["market_id"]="XX";self.assertEqual(source["asset"]["market_id"],"IR")
        with self.assertRaises(ValueError):migrate_record({**source,"schema_version":"0.9.0"})
        with self.assertRaises(ValueError):migrate_record(source,"2.0.0")
        self.assertEqual(parse_versioned_json(stable_json(source)),source)
        with self.assertRaises(ValueError):parse_versioned_json(b'{"schema_version":"1.0.0","schema_version":"2.0.0"}')
        with self.assertRaises(ValueError):parse_versioned_json(stable_json(source),10)
    def test_frozen_schema(self):
        disk=json.loads((HERE/"contracts/canonical-v1.schema.json").read_text())
        self.assertEqual(disk,schema())
        from jsonschema import Draft202012Validator
        Draft202012Validator.check_schema(disk);v=Draft202012Validator(disk)
        for x in (quote(),quote(ETF,"NAV"),holding(),holding(FUND,"5",None,"FUND_REDEMPTION"),envelope()):
            self.assertTrue(v.is_valid(x),list(v.iter_errors(x)))
        self.assertFalse(v.is_valid({**quote(),"schema_version":"2.0.0"}))
        self.assertFalse(v.is_valid({**quote(),"value":"1000"}))
    def test_real_dated_research_replay(self):
        report=json.loads((HERE.parent/"task02/research-evidence/initial-capture.json").read_text())
        a=NerkhAraResearchReplay(report)
        cut="2026-12-30T13:50:00Z"
        for x in [GOLD,COIN,USD]:
            r=a.fetch(x["asset_id"],cut);o=a.normalize(r,x,cut)
            self.assertEqual(o["mode"],"HISTORICAL_RESEARCH");self.assertEqual(o["value"],int(Decimal(r["normalized"]["price_irr"])))
            self.assertFalse(permitted_sandbox(o,"fixture"))
            self.assertTrue(permitted_sandbox(o,"research",{"NERKHARA":{RIGHTS_REF}}))
            self.assertFalse(permitted_sandbox(o,"production"))
            with self.assertRaises(ValueError):a.normalize({**r,"sha256":"0"*64},x,cut)
            with self.assertRaises(ValueError):a.normalize(r,x,"2026-12-01T10:00:00Z")
if __name__=="__main__":unittest.main()
