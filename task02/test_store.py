import os,tempfile,unittest
from store import DossierStore,Denied,Conflict
class StoreTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.path=os.path.join(self.t.name,"local.sqlite");self.s=DossierStore(self.path)
        self.a=self.s.create_fixture_principal();self.b=self.s.create_fixture_principal()
    def tearDown(self):self.t.cleanup()
    def test_scoped_history(self):
        self.s.save(self.a,"profile",{"mode":"SYNTHETIC","horizon":"long"},0,"one")
        self.assertEqual(self.s.history(self.b,"profile"),[])
        self.assertEqual(self.s.audit_history(self.b),[])
        self.assertEqual(len(self.s.history(self.a,"profile")),1)
    def test_versions_persist(self):
        self.s.save(self.a,"holdings",{"mode":"SYNTHETIC","entries":[{"value":"1"}]},0,"one")
        self.s.save(self.a,"holdings",{"mode":"SYNTHETIC","entries":[{"value":"2"}]},1,"two")
        self.assertEqual([x["version"] for x in DossierStore(self.path).history(self.a,"holdings")],[1,2])
    def test_duplicate(self):
        data={"mode":"SYNTHETIC"}
        self.assertEqual(self.s.save(self.a,"alerts",data,0,"one"),self.s.save(self.a,"alerts",data,0,"one"))
        self.assertEqual(len(self.s.audit_history(self.a)),1)
        with self.assertRaises(Conflict):self.s.save(self.a,"alerts",{"mode":"SYNTHETIC","rules":[]},0,"one")
    def test_stale(self):
        self.s.save(self.a,"profile",{"mode":"SYNTHETIC"},0,"one")
        with self.assertRaises(Conflict):self.s.save(self.a,"profile",{"mode":"SYNTHETIC"},0,"two")
        self.assertEqual(len(self.s.audit_history(self.a)),1)
    def test_deny_and_revoke(self):
        with self.assertRaises(Denied):self.s.history("invalid","profile")
        self.s.revoke(self.a)
        with self.assertRaises(Denied):self.s.save(self.a,"alerts",{"mode":"SYNTHETIC"},0,"one")
        self.assertEqual(self.s.history(self.b,"alerts"),[])
    def test_no_real_mode(self):
        with self.assertRaises(ValueError):self.s.save(self.a,"profile",{"mode":"REAL"},0,"one")
    def test_unexpected_fields(self):
        with self.assertRaises(ValueError):self.s.save(self.a,"profile",{"mode":"SYNTHETIC","national_id":"placeholder"},0,"key")
    def test_key_scope(self):
        self.assertEqual(self.s.save(self.a,"profile",{"mode":"SYNTHETIC"},0,"same"),1)
        self.assertEqual(self.s.save(self.b,"profile",{"mode":"SYNTHETIC"},0,"same"),1)
    def test_local_permissions(self):
        self.assertEqual(os.stat(self.path).st_mode & 0o077,0)
if __name__=="__main__":unittest.main()
