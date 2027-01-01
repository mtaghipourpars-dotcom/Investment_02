"""Customer-experience acceptance: synthetic data only, actual Chrome required."""
import os, unittest, json
from pathlib import Path
import test_customer_ui as original
from test_browser_vault import BrowserVaultTests
from test_dossier_browser import DossierBrowser
e=original.expect
class ExperienceTests(unittest.TestCase):
    setUpClass=classmethod(original.CustomerBrowserTests.setUpClass.__func__)
    tearDownClass=original.CustomerBrowserTests.__dict__["tearDownClass"]
    setUp=original.CustomerBrowserTests.setUp
    tearDown=original.CustomerBrowserTests.tearDown
    def go(self,name):
        self.page.locator(f'.side-nav a[data-route="{name}"]').first.click()
        e(self.page.locator(f'[data-view="{name}"]')).to_be_visible()
    def shot(self,name,w=1440,h=960):
        p=self.page;p.set_viewport_size({"width":w,"height":h})
        p.evaluate("document.fonts.ready")
        self.assertTrue(p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(name,w))
        p.screenshot(path=str(Path(os.environ["INVESTMENT02_BROWSER_EVIDENCE"])/f"{name}-{w}.png"),full_page=False)
    def test_home_and_architecture_navigation(self):
        p=self.page
        e(p.locator("#home-total")).to_have_text("۲۲۸٬۰۰۰٬۰۰۰")
        e(p.locator("#home-chart")).to_be_visible()
        self.assertEqual(p.locator(".pillar-grid .pillar").count(),3)
        self.assertEqual(p.locator('[data-view]:not([hidden])').count(),1)
        self.shot("home-light");self.shot("home-light",390,844);self.assertTrue(p.evaluate("document.querySelector('.pillar-grid').getBoundingClientRect().top<document.querySelector('.movement-card').getBoundingClientRect().top"));self.shot("home-light",320,740)
        p.set_viewport_size({"width":1440,"height":960})
        for name in ("market","investor","assets","fit","quality"):
            self.go(name);self.shot(name)
        e(p.locator("#data-state")).to_be_visible()
        self.assertEqual(self.errors,[])
        self.assertTrue(all(x.startswith(self.base) for x in self.requests))
    def test_fast_entry_and_live_home_projection(self):
        p=self.page;p.locator("#start").click()
        e(p.locator("#entry")).to_be_visible()
        p.locator("#clear-entries").click();e(p.locator("#total")).to_have_text("نامعلوم")
        for asset,amount in [("deposit","۱۰۰۰۰۰۰"),("gold","۲"),("usd","۱۰")]:
            p.locator("#asset").select_option(asset);p.locator("#amount").fill(amount)
            p.locator('#quick-form button[type=submit]').click();e(p.locator("#entry-status")).to_contain_text("دارایی نمونه ثبت شد")
        e(p.locator("#total")).to_have_text("۳۸٬۲۰۰٬۰۰۰")
        self.go("home");e(p.locator("#home-total")).to_have_text("۳۸٬۲۰۰٬۰۰۰")
        self.assertEqual(self.errors,[])
    def test_six_states_and_21_assets(self):
        p=self.page;p.locator("#start").click()
        self.assertEqual(p.locator("#asset option").count(),5)
        p.locator("#advanced-assets-toggle").click();self.assertEqual(p.locator("#asset option").count(),21)
        p.locator("#fixture-tools summary").click();p.locator("#load-expanded").click()
        e(p.locator("#coverage")).to_contain_text("۲۱ از ۲۱")
        for state in ("STALE","CLOSED","ANOMALY","MISSING","MANUAL","FRESH"):
            self.page.set_viewport_size({"width":1440,"height":960});self.go("quality")
            with p.expect_response(lambda r:r.url.endswith('/api/summary')) as r:p.locator("#data-state").select_option(state)
            self.assertTrue(r.value.ok)
            e(p.locator("#questions")).to_have_attribute("aria-busy","false")
            if state=="CLOSED":e(p.locator("#coverage")).to_contain_text("۱۹ از ۲۱")
        self.go("market");p.locator("#extended-market").locator("..").locator("summary").click()
        e(p.locator("#extended-market")).to_contain_text("مقایسه با ارزش خالص دارایی هنوز برای نمایش تأیید نشده است")
        history=p.locator(".history-detail").first; e(history.locator(".history-coverage")).to_be_hidden();history.locator("summary").click();e(history.locator(".history-coverage")).to_be_visible()
        self.assertEqual(self.errors,[])
    def test_theme_mobile_and_no_fake_fit(self):
        p=self.page;e(p.locator("#theme-select")).to_have_value("light")
        p.locator("#theme-select").select_option("dark");self.shot("home-dark");self.shot("home-dark",390,844)
        p.reload();e(p.locator("#theme-select")).to_have_value("dark")
        self.go("fit");e(p.locator(".fit-status")).to_have_text("ترکیب هدف شخصی غیرفعال")
        self.shot("fit-dark",390,844)
        self.assertEqual(self.errors,[])
    def test_failed_refresh_never_displays_old_amount(self):
        p=self.page;self.page.set_viewport_size({"width":1440,"height":960});self.go("quality");p.route("**/api/summary",lambda r:r.fulfill(status=500,body="{}"))
        p.locator("#data-state").select_option("MISSING");e(p.locator("#request-error")).to_be_visible()
        self.assertEqual(p.locator("#home-total").text_content(),"نامعلوم")
        self.assertTrue(p.locator("#home-chart").evaluate("(x)=>x.hidden"))
        p.unroute("**/api/summary");p.locator("#data-state").select_option("CLOSED");e(p.locator("#request-error")).to_be_hidden();e(p.locator("#home-total")).to_have_text("۲۲۸٬۰۰۰٬۰۰۰")
    def test_integrated_fit_example_and_gate(self):
        p=self.page;self.go("investor")
        p.locator("#fit-load-example").click();e(p.locator("#fp-status")).to_contain_text("بارگذاری شد")
        self.go("fit");e(p.locator("#liq-result")).to_contain_text("کسری")
        # 228m known owned, 270m declared obligations: nothing unreserved
        # can fund the separate 500m goal. The old 45.6% was gross double-counting.
        self.assertEqual(max(0,228_000_000-150_000_000-120_000_000),0)
        e(p.locator("#goal-result")).to_have_text("۰٪")
        e(p.locator("#goal-info")).to_contain_text("پس از تعهدات")
        e(p.locator(".fit-status")).to_contain_text("غیرفعال")
        e(p.locator("#stress-result")).to_contain_text("کاهش فرضی")
        self.shot("integrated-fit");self.shot("integrated-fit",390,844)
        p.set_viewport_size({"width":1440,"height":960});self.go("quality")
        p.locator("#data-state").select_option("MISSING")
        e(p.locator("#stress-result")).to_have_text("اطلاعات کافی نیست")
        e(p.locator("#goal-result")).to_have_text("نامعلوم")
        self.assertEqual(self.errors,[])
    def test_outlook_independent_scenarios(self):
        p=self.page;self.go("fit");p.locator('[data-view="fit"] a[data-route="outlook"]').first.click();e(p.locator('[data-view="outlook"]')).to_be_visible();e(p.locator("#out-results .mini-stat")).to_have_count(3)
        before=p.locator("#out-results").inner_text()
        p.locator("#out-monthly").fill("۱۰")
        p.locator("#outlook-form button[type=submit]").click()
        self.assertNotEqual(before,p.locator("#out-results").inner_text())
        p.locator("#out-real").select_option("real")
        self.shot("outlook");self.shot("outlook",320,740)
        p.locator("#out-start").fill("1e3")
        p.locator("#outlook-form button[type=submit]").click()
        e(p.locator("#out-error")).to_contain_text("معتبر نیست");e(p.locator("#out-chart")).to_be_hidden()
        self.assertEqual(self.errors,[])
    def test_unclassified_and_no_persistence(self):
        p=self.page;self.go("assets")
        e(p.locator("#owned-summary")).to_contain_text("طبقه‌بندی نامعلوم")
        self.go("fit");e(p.locator("#goal-result")).to_have_text("نامعلوم")
        self.go("investor");p.locator("#fit-load-example").click()
        p.reload();self.go("fit");e(p.locator("#goal-result")).to_have_text("نامعلوم")
        self.assertEqual(self.errors,[])
    def test_dossier_and_profile(self):
        p=self.page;self.go("investor");p.locator("#dossier summary").first.click()
        p.locator("#dossier-pass").fill("synthetic-experience-test-pass");p.locator("#dossier-unlock").click();e(p.locator("#dossier-open")).to_be_visible()
        p.locator("#dossier-create").click();e(p.locator("#dossier-content")).to_be_visible();p.locator("#dossier-legacy > summary").click()
        p.locator("#dossier-horizon").select_option("long");p.locator("#dossier-profile").click();e(p.locator("#dossier-status")).to_contain_text("ثبت شد")
        p.locator("#dossier-basic").click();e(p.locator("#dossier-portfolio")).to_contain_text("۲۲۸٬۰۰۰٬۰۰۰")
        p.locator("#dossier-lock").click();e(p.locator("#dossier-content")).to_be_hidden()
        p.reload();p.locator("#dossier summary").first.click();p.locator("#dossier-pass").fill("synthetic-experience-test-pass");p.locator("#dossier-unlock").click();e(p.locator("#dossier-horizon")).to_have_value("long")
        self.assertEqual(self.errors,[])
    def test_market_coverage_not_live_or_signal(self):
        p=self.page;self.go("market")
        e(p.locator(".market-quality-tile")).to_have_count(3)
        e(p.locator(".market-quality-tile").nth(1)).to_contain_text("۲ از ۳")
        self.shot("market-coverage",390,844)
        p.set_viewport_size({"width":1440,"height":960});self.go("quality")
        p.locator("#data-state").select_option("MISSING");e(p.locator("#questions")).to_have_attribute("aria-busy","false")
        self.go("market");e(p.locator(".market-quality-tile").nth(1)).to_contain_text("۰ از ۳")
        self.assertEqual(self.errors,[])
    def test_shared_ownership_and_versioned_assessment(self):
        p=self.page;self.go("investor");p.locator("#fit-load-example").click()
        e(p.locator("#profile-axes")).to_contain_text("۲۲٪")
        self.go("assets");p.locator("#meta-rows").locator("..").locator("summary").click()
        row=p.locator("#meta-rows .meta-row").nth(1)
        row.locator("input").nth(0).fill("۵۰");row.locator("button").click()
        e(p.locator("#owned-summary")).to_contain_text("۱۹۲٬۰۰۰٬۰۰۰")
        self.go("investor");p.locator("#dossier > summary").click();p.locator("#dossier-pass").fill("synthetic-assessment-test-pass");p.locator("#dossier-unlock").click();e(p.locator("#dossier-open")).to_be_visible()
        p.locator("#dossier-create").click();e(p.locator("#dossier-content")).to_be_visible()
        p.locator("#dossier-assessment-save").click();e(p.locator("#dossier-status")).to_contain_text("نامعتبر")
        p.locator("#dossier-assessment-consent").check();p.locator("#dossier-assessment-save").click();e(p.locator("#dossier-assessment-status")).to_contain_text("یک نسخه فعال")
        p.locator("#dossier-assessment-details > summary").click();e(p.locator("#dossier-assessment-rows")).to_contain_text("۱۹۲٬۰۰۰٬۰۰۰")
        p.locator("#dossier-assessment-consent").check();p.locator("#dossier-assessment-save").click();e(p.locator("#dossier-assessment-version option")).to_have_count(2)
        p.locator("#dossier-assessment-clear").click();e(p.locator("#dossier-assessment-status")).to_contain_text("ثبت نشده")
        e(p.locator("#dossier-assessment-version option")).to_have_count(2)
        p.locator("#dossier-lock").click();e(p.locator("#dossier-assessment-rows li")).to_have_count(0);e(p.locator("#profile-axes")).to_contain_text("هنوز مشخص نیست")
        self.assertEqual(self.errors,[])
    def test_assessment_encrypted_export_restore_in_clean_context(self):
        p=self.page;self.go("investor");p.locator("#fit-load-example").click();p.locator("#dossier > summary").click()
        pw="synthetic-assessment-backup-pass";p.locator("#dossier-pass").fill(pw);p.locator("#dossier-unlock").click();e(p.locator("#dossier-open")).to_be_visible()
        p.locator("#dossier-create").click();e(p.locator("#dossier-content")).to_be_visible();p.locator("#dossier-assessment-consent").check();p.locator("#dossier-assessment-save").click();e(p.locator("#dossier-assessment-status")).to_contain_text("یک نسخه فعال")
        with p.expect_download() as download:p.locator("#dossier-export").click()
        path=Path(download.value.path());self.assertNotIn(b'goalAmount',path.read_bytes());self.assertNotIn(b'ASSESSMENT_SET',path.read_bytes())
        with self.browser.new_context(viewport={"width":390,"height":844}) as clean:
            q=clean.new_page();q.goto(self.base);q.locator('.side-nav a[data-route="investor"]').first.click();q.locator("#dossier > summary").click();q.locator("#dossier-pass").fill(pw);q.locator("#dossier-unlock").click();e(q.locator("#dossier-open")).to_be_visible()
            q.locator("#dossier-open details").first.locator("summary").click();q.locator("#dossier-file").set_input_files(str(path));q.locator("#dossier-backup-pass").fill(pw);q.locator("#dossier-restore").click();e(q.locator("#dossier-assessment-status")).to_contain_text("یک نسخه فعال")
            q.locator("#dossier-assessment-details > summary").click();e(q.locator("#dossier-assessment-rows")).to_contain_text("۲۲۸٬۰۰۰٬۰۰۰");e(q.locator("#dossier-assessment-rows")).to_contain_text("ظرفیت افت (٪): ۲۲")
            self.assertEqual(q.evaluate("localStorage.length"),0)
        p.locator("#dossier-assessment-details > summary").click();p.locator("#dossier-assessment-status").scroll_into_view_if_needed();self.shot("assessment-versioned",390,844);self.assertEqual(self.errors,[])
class ExperienceDossierTests(DossierBrowser):
    # Run original backup and audit tests with only the new navigation adapter.
    def open_dossier(self,page):
        page.locator('.side-nav a[data-route="investor"]').first.click()
        if not page.locator('#dossier').evaluate('(x)=>x.open'):page.locator("#dossier > summary").click()
        page.locator("#dossier-pass").fill("synthetic-dossier-browser-pass")
        page.locator("#dossier-unlock").click()
        original.expect(page.locator("#dossier-open")).to_be_visible()
if __name__=="__main__":
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in (ExperienceTests,ExperienceDossierTests,BrowserVaultTests))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    out=Path(os.environ['INVESTMENT02_BROWSER_EVIDENCE'])
    (out/'experience-result.json').write_text(json.dumps({'commit':os.environ.get('GITHUB_SHA'),'run':os.environ.get('GITHUB_RUN_ID'),'defined':24,'executed':result.testsRun,'failed':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),'pass':result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped)},indent=2))
    raise SystemExit(0 if result.wasSuccessful() and not result.skipped and result.testsRun==24 else 1)
