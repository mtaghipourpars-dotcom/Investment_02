"""Actual Chrome integrated workflow, never a DOM mock."""
import os,socket,subprocess,sys,tempfile,time,unittest
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright,expect
class LedgerBrowser(unittest.TestCase):
    def test_instrument_purchase_sale_vault_reopen_and_fit(self):
        chrome=os.environ.get("CHROMIUM_PATH")
        if not chrome:self.fail("CHROMIUM_PATH required")
        with tempfile.TemporaryDirectory() as d,socket.socket() as sock:
            sock.bind(("127.0.0.1",0));port=sock.getsockname()[1];sock.close()
            base=f"http://127.0.0.1:{port}";p=subprocess.Popen([sys.executable,"-m","backend.api","--port",str(port),"--data-dir",d])
            try:
                for _ in range(100):
                    try:
                        if httpx.get(base+"/api/backend/health",timeout=.5,trust_env=False).status_code==200:break
                    except httpx.HTTPError:time.sleep(.1)
                else:self.fail("backend unavailable")
                with sync_playwright() as pw:
                    b=pw.chromium.launch(executable_path=chrome,args=["--no-sandbox"])
                    errors=[]
                    def session(register=False):
                        context=b.new_context(viewport={"width":390,"height":844});page=context.new_page()
                        page.on("pageerror",lambda e:errors.append(str(e)))
                        page.goto(base);page.evaluate("location.hash='investor'");page.locator("#server-dossier > summary").click()
                        page.locator("#server-alias").fill("demo-ledger-browser");page.locator("#server-pass").fill("ledger-browser-secret-123");page.locator("#server-consent").check()
                        page.locator("#server-auth button[value="+("register" if register else "login")+"]").click()
                        expect(page.locator("#server-status")).to_have_text("نشست آزمایشی فعال است.",timeout=20000)
                        page.evaluate("location.hash='assets'");expect(page.locator("#ledger-panel")).to_be_visible()
                        return context,page
                    ctx,page=session(True)
                    page.locator("#ledger-kind").select_option("BUY");page.locator("#ledger-search").fill("آفتاب");page.locator("#ledger-instrument").select_option("stock-a")
                    page.locator("#ledger-qty").fill("۱۰۰۰");page.locator("#ledger-price").fill("۲۰۰۰");page.locator("#ledger-fee").fill("۱۰۰۰");page.locator("#ledger-consent").check()
                    page.locator("#ledger-submit").click();expect(page.locator("#ledger-status")).to_contain_text("نسخه دفتر: ۱")
                    expect(page.locator("#total")).to_have_text("۲٬۷۵۰٬۰۰۰")
                    expect(page.locator("#ledger-positions")).to_contain_text("آفتاب")
                    page.locator("#ledger-search").fill("باران");page.locator("#ledger-instrument").select_option("stock-b")
                    page.locator("#ledger-qty").fill("۱۰۰۰");page.locator("#ledger-price").fill("۳۰۰۰");page.locator("#ledger-fee").fill("۰");page.locator("#ledger-submit").click()
                    expect(page.locator("#ledger-status")).to_contain_text("نسخه دفتر: ۲");expect(page.locator("#total")).to_have_text("۶٬۸۷۰٬۰۰۰")
                    page.locator("#ledger-kind").select_option("SELL");page.locator("#ledger-search").fill("آفتاب");page.locator("#ledger-instrument").select_option("stock-a")
                    page.locator("#ledger-qty").fill("۴۰۰");page.locator("#ledger-price").fill("۲۶۰۰");page.locator("#ledger-fee").fill("۴۰۰");page.locator("#ledger-submit").click()
                    expect(page.locator("#ledger-status")).to_contain_text("نسخه دفتر: ۳");expect(page.locator("#total")).to_have_text("۵٬۷۷۰٬۰۰۰")
                    expect(page.locator("#ledger-positions")).to_contain_text("۲۳۹٬۲۰۰")
                    page.evaluate("location.hash='home'");expect(page.locator("#home-total")).to_have_text("۵٬۷۷۰٬۰۰۰")
                    page.evaluate("location.hash='investor'");page.locator("#fit-load-example").click();page.locator("#server-save-consent").check()
                    page.locator("#server-save").click();expect(page.locator("#server-status")).to_have_text("نسخه جدید در پرونده سرور ثبت شد.",timeout=20000)
                    expect(page.locator("#server-record")).to_contain_text("مبنای ارزیابی: نسخه دفتر ۳")
                    page.locator("#server-logout").click();expect(page.locator("#server-signin")).to_be_visible();ctx.close()
                    ctx,page=session(False);expect(page.locator("#total")).to_have_text("۵٬۷۷۰٬۰۰۰");expect(page.locator("#ledger-status")).to_contain_text("نسخه دفتر: ۳")
                    page.locator("#ledger-version").evaluate("el=>el.closest('details').open=true");page.locator("#ledger-version").select_option("1")
                    expect(page.locator("#ledger-version-view")).to_contain_text("۲٬۷۵۰٬۰۰۰")
                    if os.environ.get("INVESTMENT02_BROWSER_EVIDENCE"):page.screenshot(path=str(Path(os.environ["INVESTMENT02_BROWSER_EVIDENCE"])/"ledger-mobile.png"),full_page=True)
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    page.evaluate("location.hash='investor'");page.on("dialog",lambda x:x.accept());page.locator("#server-erase").click();expect(page.locator("#server-status")).to_have_text("حساب آزمایشی حذف شد.")
                    self.assertEqual(errors,[]);ctx.close();b.close()
            finally:p.terminate();p.wait(timeout=10)
