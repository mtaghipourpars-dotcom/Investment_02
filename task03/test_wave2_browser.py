"""Two additional actual-browser checks, separately gated from the original 15."""
import unittest
import test_customer_ui as original
@unittest.skipUnless(original.sync_playwright,"Playwright unavailable; two Wave2 cases not executed")
class Wave2Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:original.CustomerBrowserTests.setUpClass.__func__(cls)
        except unittest.SkipTest as e:raise unittest.SkipTest("Wave2: real Chromium unavailable; two cases not executed") from e
    tearDownClass=original.CustomerBrowserTests.__dict__["tearDownClass"]
    setUp=original.CustomerBrowserTests.setUp
    tearDown=original.CustomerBrowserTests.tearDown
    screenshot_pair=original.CustomerBrowserTests.screenshot_pair
    def test_all_assets_and_fund_value(self):
        e=original.expect
        self.page.locator("#start").click();self.page.locator("#load-expanded").click()
        e(self.page.locator("#coverage")).to_contain_text("۲۱ از ۲۱")
        e(self.page.locator("#entry-list li")).to_have_count(21)
        e(self.page.locator("#performance-value")).to_have_text("داده کافی نیست")
        self.page.locator("#extended-market").locator("..").locator("summary").click()
        e(self.page.locator("#extended-market")).to_contain_text("ارزش خالص دارایی هر واحد")
        self.assertEqual(self.errors,[])
        self.screenshot_pair("wave2-all-assets")
    def test_closed_open_end_unavailable_and_mobile(self):
        e=original.expect
        self.page.locator("#start").click();self.page.locator("#load-expanded").click()
        e(self.page.locator("#coverage")).to_contain_text("۲۱ از ۲۱")
        self.page.locator("#data-state").select_option("CLOSED")
        e(self.page.locator("#coverage")).to_contain_text("۱۹ از ۲۱")
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertEqual(self.errors,[])
        self.screenshot_pair("wave2-closed")
