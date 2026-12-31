"""Strict actual browser journey over the new server, not a TestClient substitute."""
import os,socket,subprocess,sys,tempfile,time,unittest
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright,expect
class BackendBrowser(unittest.TestCase):
    def test_account_dossier_reopen_and_erase(self):
        chrome=os.environ.get('CHROMIUM_PATH')
        if not chrome: self.fail('CHROMIUM_PATH required; real browser not executed')
        with tempfile.TemporaryDirectory() as d,socket.socket() as sock:
            sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
            base=f'http://127.0.0.1:{port}';p=subprocess.Popen([sys.executable,'-m','backend.api','--port',str(port),'--data-dir',d])
            try:
                for _ in range(100):
                    try:
                        if httpx.get(base+'/api/backend/health',timeout=.5,trust_env=False).status_code==200:break
                    except httpx.HTTPError:time.sleep(.1)
                else:self.fail('backend unavailable')
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(executable_path=chrome,args=['--no-sandbox'])
                    context=browser.new_context(viewport={'width':390,'height':844});page=context.new_page();errors=[]
                    page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto(base);expect(page.locator('#home-total')).to_have_text('۲۲۸٬۰۰۰٬۰۰۰')
                    page.evaluate("location.hash='investor'")
                    expect(page.locator('[data-view=investor]')).to_be_visible()
                    page.locator('#fit-load-example').click();page.locator('#server-dossier > summary').click()
                    page.locator('#server-alias').fill('demo-browser');page.locator('#server-pass').fill('browser-test-secret-123')
                    page.locator('#server-consent').check();page.locator('#server-auth button[value=register]').click()
                    expect(page.locator('#server-active')).to_be_visible()
                    expect(page.locator('#server-status')).to_have_text('نشست آزمایشی فعال است.')
                    page.evaluate("location.hash='assets'");page.locator('#ledger-toggle').click()
                    expect(page.locator('#total')).to_have_text('۲۲۸٬۰۰۰٬۰۰۰')
                    page.evaluate("location.hash='investor'");page.locator('#fit-load-example').click()
                    page.locator('#server-save-consent').check();page.locator('#server-save').click()
                    expect(page.locator('#server-status')).to_have_text('نسخه جدید در پرونده سرور ثبت شد.',timeout=20000)
                    expect(page.locator('#server-record')).to_contain_text('۲۲۸٬۰۰۰٬۰۰۰')
                    if os.environ.get('INVESTMENT02_BROWSER_EVIDENCE'):
                        page.screenshot(path=str(Path(os.environ['INVESTMENT02_BROWSER_EVIDENCE'])/'backend-dossier-mobile.png'),full_page=False)
                    page.locator('#server-logout').click();expect(page.locator('#server-signin')).to_be_visible()
                    context.close();context=browser.new_context();page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                    page.goto(base);page.evaluate("location.hash='investor'");page.locator('#server-dossier > summary').click()
                    page.locator('#server-alias').fill('demo-browser');page.locator('#server-pass').fill('browser-test-secret-123')
                    page.locator('#server-consent').check();page.locator('#server-auth button[value=login]').click()
                    expect(page.locator('#server-record')).to_contain_text('۲۲۸٬۰۰۰٬۰۰۰')
                    page.on('dialog',lambda dialog:dialog.accept());page.locator('#server-erase').click()
                    expect(page.locator('#server-status')).to_have_text('حساب آزمایشی حذف شد.')
                    self.assertEqual(errors,[]);context.close();browser.close()
            finally:p.terminate();p.wait(timeout=10)
if __name__=='__main__':unittest.main()
