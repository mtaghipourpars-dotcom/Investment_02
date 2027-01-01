"""Actual loopback HTTP and real Chromium, isolated temporary synthetic store."""
import json, os, subprocess, sys, tempfile, time, unittest, socket
from pathlib import Path
import httpx
from serve import page, owner_style, candidate_app, TASK
from services import create_account, install_roles
from backend.store import Store

class Candidate(unittest.TestCase):
    def test_reference_and_http_browser(self):
        with tempfile.TemporaryDirectory() as d:
            st=Store(d)
            try:
                install_roles(st)
                create_account(st,"demo-admin","admin-test-only-123","ADMIN")
            finally:st.close()
            # Fixed origin is intentional; do not use or stop someone else's server.
            with socket.socket() as sock:
                sock.settimeout(.5)
                self.assertNotEqual(sock.connect_ex(("127.0.0.1",8765)),0,"Candidate port already has a listener")
            proc=subprocess.Popen([sys.executable,str(Path(__file__).with_name("serve.py")),"--data-dir",d])
            base="http://127.0.0.1:8765"
            try:
                with httpx.Client(base_url=base,headers={"Origin":base},trust_env=False) as c:
                    for _ in range(100):
                        self.assertIsNone(proc.poll())
                        try:
                            if c.get("/api/backend/health").status_code==200:break
                        except httpx.HTTPError:pass
                        time.sleep(.1)
                    else:self.fail("candidate did not start")
                    root=c.get("/")
                    self.assertIn("پورتال CRM",root.text)
                    self.assertIn("frame-ancestors 'none'",root.headers["Content-Security-Policy"])
                    self.assertNotIn("<script>",root.text)
                    self.assertEqual(c.get("/",headers={"Host":"wrong"}).status_code,403)
                    self.assertEqual(c.get("/studio/ui-reference/index.html").status_code,404)
                    self.assertEqual(c.get("/api/backend/studio/users").status_code,401)
                    def auth(alias,pw):return {"Authorization":"Bearer "+c.post("/api/backend/login",json={"alias":alias,"password":pw}).json()["token"]}
                    admin=auth("demo-admin","admin-test-only-123")
                    self.assertEqual(c.get("/api/backend/studio/role",headers=admin).json()["role"],"ADMIN")
                    self.assertEqual(c.post("/api/backend/studio/users",headers=admin,json={"alias":"demo-normal","password":"normal-test-only-123","role":"NORMAL","synthetic_consent":True}).status_code,200)
                    self.assertEqual(c.post("/api/backend/studio/users",headers=admin,json={"alias":"demo-pro","password":"professional-test-123","role":"PROFESSIONAL","synthetic_consent":True}).status_code,200)
                    normal=auth("demo-normal","normal-test-only-123")
                    pro=auth("demo-pro","professional-test-123")
                    self.assertEqual(c.get("/api/backend/studio/users",headers=normal).status_code,403)
                    self.assertEqual(c.get("/api/backend/studio/users",headers=pro).status_code,403)
                    payload={"initial":100,"monthly":5,"years":3,"rates":[20,25,25,30],"pattern":0,"inflation":30}
                    self.assertEqual(c.post("/api/backend/outlook",json=payload,headers=normal).status_code,403)
                    self.assertEqual(c.post("/api/backend/outlook",json=payload,headers=pro).status_code,200)
                    self.assertEqual(c.post("/api/backend/studio/roles",headers=admin,json={"alias":"demo-admin","role":"NORMAL"}).status_code,409)
                    self.assertEqual(c.post("/api/backend/studio/roles",headers=admin,json={"alias":"demo-pro","role":"NORMAL"}).status_code,200)
                    self.assertEqual(c.post("/api/backend/outlook",json=payload,headers=pro).status_code,403)
                    self.assertEqual(c.post("/api/backend/studio/roles",headers=admin,json={"alias":"demo-pro","role":"PROFESSIONAL"}).status_code,200)
                    # No production gates opened.
                    profile={"horizon":"","obligations":None,"access":"","goalUnit":"","goalAmount":None,"debt":None,"capacity":None,"tolerance":"","knowledge":"","behavior":"","income":""}
                    fitbody={"entries":None,"state":"FRESH","profile":profile,"metadata":{},"synthetic_consent":True}
                    fit=c.post("/api/backend/studio/fit",json=fitbody)
                    self.assertEqual(fit.status_code,200,fit.text)
                    self.assertIn("consumptiveRestricted",fit.json()["fit"])
                    self.assertIsNone(fit.json()["fit"]["ownedKnownDisplay"])
                    self.assertIsNone(fit.json()["fit"]["investableDisplay"])
                    self.assertEqual(fit.json()["personal_allocation"],"BLOCKED_BY_GATE")
                    self.assertEqual(c.post("/api/backend/studio/fit",json={**fitbody,"synthetic_consent":False}).status_code,400)
                    ledgerbody={"ledger_revision":0,"state":"FRESH","profile":profile,"metadata":{},"synthetic_consent":True}
                    self.assertEqual(c.post("/api/backend/studio/fit",json=ledgerbody).status_code,401)
                    lf=c.post("/api/backend/studio/fit",json=ledgerbody,headers=normal)
                    self.assertEqual(lf.status_code,200,lf.text)
                    self.assertEqual(c.post("/api/backend/studio/fit",json={**ledgerbody,"ledger_revision":49},headers=normal).status_code,409)
                    self.assertFalse(c.get("/api/backend/health").json()["live_data"])
                    self.assertEqual(c.get("/api/backend/health").json()["personal_allocation"],"BLOCKED_BY_GATE")
                if os.getenv("SARANG_CANDIDATE_HTTP_ONLY")=="1":
                    print("HTTP integration PASS; Chrome explicitly not run in this invocation.")
                    return
                from playwright.sync_api import sync_playwright,expect
                with sync_playwright() as pw:
                    chrome=os.getenv("CHROMIUM_PATH")
                    if not chrome:self.fail("CHROMIUM_PATH is required")
                    browser=pw.chromium.launch(executable_path=chrome,args=["--no-sandbox"])
                    errors=[];blocked=[];bad=[]
                    ctx=browser.new_context(viewport={"width":1280,"height":900})
                    p=ctx.new_page()
                    p.on("pageerror",lambda e: errors.append(str(e)))
                    p.on("console",lambda m: errors.append(m.text) if m.type=="error" else None)
                    p.on("request",lambda r: blocked.append(r.url) if not r.url.startswith(base) else None)
                    p.on("response",lambda r: bad.append((r.status,r.url)) if r.status>=400 else None)
                    p.goto(base)
                    expect(p.locator("#home-total")).not_to_have_text("—")
                    expect(p.locator("#fit-home-summary")).not_to_contain_text("در حال بررسی",timeout=15000)
                    expect(p.locator("#fit-home-summary")).not_to_contain_text("اطلاعات کافی برای بررسی تناسب در دسترس نیست.")
                    expect(p.locator('[data-tab="archetypes"]')).to_be_hidden()
                    expect(p.locator('a[href="https://crm.sarang3s.com/portal"]')).to_be_visible()
                    self.assertEqual(p.locator("html").get_attribute("data-theme"),"light")
                    p.locator("#themeToggleBtn").click();self.assertEqual(p.locator("html").get_attribute("data-theme"),"dark")
                    p.reload();self.assertEqual(p.locator("html").get_attribute("data-theme"),"dark")
                    self.assertEqual(p.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim().toUpperCase()"),"#0A101F")
                    p.locator("#themeToggleBtn").click()
                    evidence=os.getenv("INVESTMENT02_BROWSER_EVIDENCE")
                    def screenshot(name):
                        if evidence:p.screenshot(path=str(Path(evidence)/f"studio-{name}.png"),full_page=True,animations="disabled")
                    for width in [320,390,1280,1440]:
                        p.set_viewport_size({"width":width,"height":900})
                        for route in ["home","assets","market","fit","quality","investor"]:
                            p.evaluate("(r)=>location.hash=r",route)
                            expect(p.locator(f'[data-view="{route}"]')).to_be_visible()
                            self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"),(width,route))
                            screenshot(f"{width}-{route}-light")
                        p.locator("#themeToggleBtn").click()
                        screenshot(f"{width}-investor-dark")
                        p.locator("#themeToggleBtn").click()
                    p.evaluate("location.hash='home'")
                    p.locator("#headerAddAssetBtn").click()
                    expect(p.locator("#addAssetModal")).to_be_visible();expect(p.locator("#entry")).to_be_visible();screenshot("asset-modal")
                    p.locator("#clear-entries").click();expect(p.locator("#entry-status")).to_contain_text("خالی")
                    p.locator("#asset").select_option("gold");p.locator("#amount").fill("۲٫۵")
                    p.locator("#quick-form button[type=submit]").click()
                    expect(p.locator("#entry-status")).to_contain_text("ثبت شد")
                    p.locator('[data-close-dialog="addAssetModal"]').click()
                    p.locator("#headerEditProfileBtn").click()
                    expect(p.locator("#profileDrawer")).to_be_visible();screenshot("profile-drawer")
                    p.locator("#fit-load-example").click()
                    p.locator('[data-close-dialog="profileDrawer"]').click()
                    p.evaluate("location.hash='fit'")
                    expect(p.locator("#fit-lead")).not_to_contain_text("در حال بررسی",timeout=15000)
                    expect(p.locator("#fit-lead")).not_to_contain_text("ابتدا داده نمونه لازم است")
                    p.locator("#headerVaultBtn").click()
                    expect(p.locator("#vault")).to_be_visible()
                    p.locator("#studio-profile-link").click()
                    p.locator("#server-dossier > summary").click()
                    p.locator("#server-alias").fill("demo-pro");p.locator("#server-pass").fill("professional-test-123");p.locator("#server-consent").check()
                    p.locator('#server-auth button[value="login"]').click()
                    expect(p.locator("#server-status")).to_have_text("نشست آزمایشی فعال است.",timeout=20000)
                    expect(p.locator('[data-tab="archetypes"]')).to_be_visible()
                    p.locator('[data-tab="archetypes"]').click()
                    p.locator('#outlook-form button[type="submit"]').click()
                    expect(p.locator("#out-results .mini-stat")).to_have_count(3,timeout=15000);screenshot("outlook-professional")
                    p.locator('[data-tab="portfolio"]').click()
                    p.locator("#ledger-kind").select_option("BUY");p.locator("#ledger-search").fill("آفتاب");p.locator("#ledger-instrument").select_option("stock-a")
                    p.locator("#ledger-qty").fill("۱۰۰۰");p.locator("#ledger-price").fill("۲۰۰۰");p.locator("#ledger-fee").fill("۱۰۰۰");p.locator("#ledger-consent").check();p.locator("#ledger-submit").click()
                    expect(p.locator("#ledger-status")).to_contain_text("نسخه دفتر: ۱")
                    expect(p.locator("#total")).to_have_text("۲٬۷۵۰٬۰۰۰")
                    p.locator("#studio-profile-link").click();p.locator("#server-logout").click()
                    expect(p.locator('[data-tab="archetypes"]')).to_be_hidden()
                    self.assertEqual(errors,[]);self.assertEqual(blocked,[]);self.assertEqual(bad,[])
                    ctx.close();browser.close()
            finally:
                proc.terminate();proc.wait(timeout=10)
if __name__=="__main__":unittest.main()
