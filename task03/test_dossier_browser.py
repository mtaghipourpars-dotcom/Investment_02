"""Actual Chromium tests; skipped is not passed."""
import unittest
import test_customer_ui as original
@unittest.skipUnless(original.sync_playwright,"Playwright unavailable")
class DossierBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:original.CustomerBrowserTests.setUpClass.__func__(cls)
        except unittest.SkipTest as e:raise unittest.SkipTest("Dossier: real Chromium unavailable; two cases not executed") from e
    tearDownClass=original.CustomerBrowserTests.__dict__["tearDownClass"]
    setUp=original.CustomerBrowserTests.setUp
    tearDown=original.CustomerBrowserTests.tearDown
    screenshot_pair=original.CustomerBrowserTests.screenshot_pair
    def open_dossier(self,page):
        page.locator("#dossier > summary").click()
        page.locator("#dossier-pass").fill("synthetic-dossier-browser-pass")
        page.locator("#dossier-unlock").click()
        original.expect(page.locator("#dossier-open")).to_be_visible()
    def test_profile_portfolio_alert_reload(self):
        e=original.expect;p=self.page;self.open_dossier(p)
        p.locator("#dossier-create").click();e(p.locator("#dossier-content")).to_be_visible();p.locator("#dossier-legacy > summary").click()
        p.locator("#dossier-horizon").select_option("long");p.locator("#dossier-profile").click()
        e(p.locator("#dossier-status")).to_contain_text("ثبت شد")
        p.locator("#dossier-basic").click();e(p.locator("#dossier-portfolio")).to_contain_text("۲۲۸٬۰۰۰٬۰۰۰")
        p.locator("#dossier-rule").click();e(p.locator("#dossier-rule-label")).to_contain_text("دلار")
        p.locator("#dossier-below").click();e(p.locator("#dossier-history li")).to_have_count(5)
        p.locator("#dossier-above").click();e(p.locator("#dossier-alerts li")).to_have_count(1)
        p.locator("#dossier-lock").click();e(p.locator("#dossier-history li")).to_have_count(0)
        p.reload();self.open_dossier(p);e(p.locator("#dossier-alerts li")).to_have_count(1)
        e(p.locator("#dossier-horizon")).to_have_value("long")
        self.assertEqual(self.errors,[]);self.screenshot_pair("dossier")
    def test_backup_in_fresh_context(self):
        e=original.expect;p=self.page;self.open_dossier(p)
        p.locator("#dossier-create").click();e(p.locator("#dossier-content")).to_be_visible();p.locator("#dossier-legacy > summary").click()
        p.locator("#dossier-basic").click();e(p.locator("#dossier-portfolio")).to_contain_text("۲۲۸٬۰۰۰٬۰۰۰")
        p.locator("#theme-select").select_option("dark")
        # The theme must not write an encrypted record, or enter an export.
        record_js="""async()=>{const db=await new Promise((res,rej)=>{const r=indexedDB.open('investment-02-synthetic-dossier-v1',1);r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)});try{return await new Promise((res,rej)=>{const q=db.transaction('encrypted-fixtures','readonly').objectStore('encrypted-fixtures').get('vault');q.onsuccess=()=>{const x=q.result;res({revision:x.revision,epoch:x.epoch,bytes:Array.from(x.bytes)})};q.onerror=()=>rej(q.error)})}finally{db.close()}}"""
        before=p.evaluate(record_js)
        p.locator("#theme-select").select_option("light");p.locator("#theme-select").select_option("dark")
        self.assertEqual(p.evaluate(record_js),before)
        self.assertEqual(p.evaluate("Object.entries(localStorage)"),[["sarang.theme.v1","dark"]])
        with p.expect_download() as download:p.locator("#dossier-export").click()
        p.locator("#dossier-lock").click();e(p.locator("#dossier-open")).to_be_hidden()
        e(p.locator("#theme-select")).to_have_value("dark")
        p.locator("#dossier-pass").fill("synthetic-dossier-browser-pass")
        p.locator("#dossier-unlock").click();e(p.locator("#dossier-content")).to_be_visible()
        p.locator("#dossier-open details").first.locator("summary").click()
        p.once("dialog",lambda d:d.accept())
        p.locator("#dossier-delete").click();e(p.locator("#dossier-status")).to_contain_text("حذف شد")
        e(p.locator("#theme-select")).to_have_value("dark")
        with self.browser.new_context() as clean:
            q=clean.new_page();q.goto(self.base);self.open_dossier(q)
            q.locator("#dossier-open details").first.locator("summary").click()
            q.locator("#dossier-file").set_input_files(str(download.value.path()))
            q.locator("#dossier-backup-pass").fill("synthetic-dossier-browser-pass")
            q.locator("#dossier-restore").click()
            e(q.locator("#dossier-portfolio")).to_contain_text("۲۲۸٬۰۰۰٬۰۰۰")
            e(q.locator("#dossier-history li")).to_have_count(3)
            e(q.locator("#theme-select")).to_have_value("light")
            self.assertEqual(q.evaluate("localStorage.length"),0)
