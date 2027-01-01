"""Synthetic-only technical UI checks. Actual Chromium cases skip when binary unavailable."""
import os
import json
import shutil
import subprocess
import re
from html.parser import HTMLParser
from pathlib import Path
import threading
import unittest
from web_server import make_server
try:
    from playwright.sync_api import sync_playwright,expect
except ImportError:
    sync_playwright=None

@unittest.skipUnless(sync_playwright,"actual Playwright required; five cases not executed")
class CustomerBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        explicit=os.environ.get("INVESTMENT02_CHROMIUM") or os.environ.get("CHROMIUM_PATH")
        cache=Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or Path.home()/".cache/ms-playwright")
        paths=[explicit] if explicit else [*map(str,cache.glob("chromium-*/chrome-linux64/chrome")),*map(str,cache.glob("chromium-*/chrome-linux/chrome")),*map(str,cache.glob("chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")),shutil.which("chromium"),shutil.which("google-chrome")]
        # The executable's --version subprocess can time out on hosted runners
        # while Playwright launches the same browser successfully. The actual
        # launch is the authoritative acceptance check, never a skipped pass.
        candidates=[candidate for candidate in paths if candidate and Path(candidate).is_file() and os.access(candidate,os.X_OK)]
        if not candidates:raise unittest.SkipTest("BLOCKED: Chromium binary unavailable; customer cases not executed")
        cls.p=sync_playwright().start()
        errors=[]
        for path in candidates:
            try:
                cls.browser=cls.p.chromium.launch(executable_path=path,args=["--no-sandbox"])
                break
            except Exception as exc:errors.append(str(exc).splitlines()[0])
        else:
            cls.p.stop();raise unittest.SkipTest("BLOCKED: Chromium could not launch: "+"; ".join(errors))
        cls.server=make_server(0);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start();cls.base=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.browser.close();cls.p.stop();cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=3)
    def setUp(self):
        self.context=self.browser.new_context(viewport={"width":390,"height":844},locale="fa-IR")
        self.page=self.context.new_page();self.page.set_default_timeout(12000);self.errors=[];self.requests=[]
        self.page.on("pageerror",lambda e:self.errors.append(str(e)));self.page.on("request",lambda r:self.requests.append(r.url));self.page.goto(self.base)
        expect(self.page.locator("#questions")).to_have_attribute("aria-busy","false");expect(self.page.locator("#request-error")).to_be_hidden();self.assertNotEqual(self.page.locator("#total").inner_text(),"—")
    def tearDown(self):self.context.close()
    def screenshot_pair(self, name):
        # Actual rendered browser frames of the synthetic fixture only.
        out=os.environ.get("INVESTMENT02_BROWSER_EVIDENCE")
        if not out:return
        for layout,width,height in (("mobile",390,844),("desktop",1280,900)):
            self.page.set_viewport_size({"width":width,"height":height})
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            self.page.screenshot(path=str(Path(out)/f"synthetic-{name}-{layout}.png"),full_page=True)
        self.page.set_viewport_size({"width":390,"height":844})
    def test_mobile_four_questions_and_local_only(self):
        self.assertEqual(self.page.locator("html").get_attribute("dir"),"rtl")
        expect(self.page.locator("#total")).to_have_text("۲۲۸٬۰۰۰٬۰۰۰")
        self.assertEqual(self.page.locator("#questions article h2").count(),4)
        expect(self.page.locator("#allocation-chart")).to_be_visible()
        expect(self.page.locator("#value-comparison progress")).to_have_count(2)
        self.assertTrue(self.page.evaluate("getComputedStyle(document.body).backgroundColor === 'rgb(245, 247, 250)'"))
        self.page.locator("#dossier-link").click();expect(self.page.locator("#dossier")).to_have_attribute("open","")
        self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertTrue(all(u.startswith(self.base) for u in self.requests));self.assertEqual(self.errors,[])
        expect(self.page.locator(".history-coverage").first).to_contain_text("۷۶ روز دارای نرخ نمونه از ۷۶ روز مورد انتظار در ۹۰ روز گذشته")
        expect(self.page.locator("#market-title + p")).to_contain_text("به معنی ارزانی، گرانی یا توصیه معامله نیست")
        self.screenshot_pair("four-questions")
    def test_theme_switch_preserves_values_and_preferences(self):
        p=self.page;theme=p.locator("#theme-select")
        expect(theme).to_have_value("light")
        self.assertEqual(p.locator("html").get_attribute("data-theme"),"light")
        self.assertEqual(p.evaluate("localStorage.length"),0)
        total=p.locator("#total").inner_text()
        before=p.locator("#allocation-chart").evaluate("(c)=>c.toDataURL()")
        n=len(self.requests)
        p.locator("#start").click();p.locator("#asset").select_option("gold");p.locator("#amount").fill("۲")
        theme.select_option("dark")
        expect(theme).to_have_value("dark")
        self.assertEqual(p.locator("html").get_attribute("data-theme"),"dark")
        self.assertEqual(p.evaluate("getComputedStyle(document.body).backgroundColor"),"rgb(11, 14, 20)")
        self.assertEqual(p.locator("#total").inner_text(),total)
        expect(p.locator("#amount")).to_have_value("۲")
        self.assertNotEqual(p.locator("#allocation-chart").evaluate("(c)=>c.toDataURL()"),before)
        self.assertEqual(len(self.requests),n)
        self.assertEqual(p.evaluate("Object.entries(localStorage)"),[["sarang.theme.v1","dark"]])
        p.locator("#hide-entry").click();self.screenshot_pair("theme-dark")
        p.reload();expect(theme).to_have_value("dark")
        expect(p.locator("#questions")).to_have_attribute("aria-busy","false")
        expect(p.locator("#total")).to_have_text(total)
        theme.select_option("light");self.screenshot_pair("theme-light")
        self.assertEqual(p.evaluate("getComputedStyle(document.body).backgroundColor"),"rgb(245, 247, 250)")
        for mode in ("light","dark"):
            theme.select_option(mode)
            for width in (320,390,1280):
                p.set_viewport_size({"width":width,"height":844})
                self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertTrue(all(u.startswith(self.base) for u in self.requests));self.assertEqual(self.errors,[])
    def test_theme_invalid_and_blocked_storage_fallback(self):
        p=self.page;p.evaluate("localStorage.setItem('sarang.theme.v1','invalid')")
        p.reload();expect(p.locator("#theme-select")).to_have_value("light")
        p.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new DOMException('blocked','SecurityError')}})")
        p.reload();expect(p.locator("#theme-select")).to_have_value("light")
        p.locator("#theme-select").select_option("dark")
        self.assertEqual(p.locator("html").get_attribute("data-theme"),"dark")
        expect(p.locator("#questions")).to_have_attribute("aria-busy","false")
        expect(p.locator("#total")).to_have_text("۲۲۸٬۰۰۰٬۰۰۰")
        self.assertEqual(self.errors,[])
    def test_theme_audit_dark_system_contrast_and_320_visual(self):
        p=self.page
        p.emulate_media(color_scheme="dark")
        p.reload();expect(p.locator("#theme-select")).to_have_value("light")
        self.assertTrue(p.evaluate("matchMedia('(prefers-color-scheme: dark)').matches"))
        expect(p.locator("#questions")).to_have_attribute("aria-busy","false")
        p.set_viewport_size({"width":320,"height":740})
        # Text pair audit from the actual computed theme tokens. This is a
        # representative contrast audit, not a WCAG conformance certification.
        pairs=[("ink","surface"),("muted","surface"),("muted","bg"),("ink","field"),
               ("muted","field"),("warning","warn-bg"),("accent-dark","surface"),
               ("coverage-ink","coverage-bg"),("ruler-ink","ruler-bg"),
               ("ruler-active-ink","ruler-active"),("error-ink","error-bg"),
               ("ink","rate-bg"),("ink","state-bg"),("vault-title","surface"),
               ("wealth-number","wealth-start"),("wealth-number","wealth-end"),
               ("muted","wealth-start"),("muted","wealth-end"),
               ("white","accent")]
        def luminance(hexstr):
            h=hexstr.lstrip("#");h="".join(c*2 for c in h) if len(h)==3 else h
            f=[int(h[i:i+2],16)/255 for i in (0,2,4)]
            f=[x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in f]
            return sum(x*y for x,y in zip(f,(0.2126,0.7152,0.0722)))
        audit={}
        out=os.environ.get("INVESTMENT02_BROWSER_EVIDENCE")
        for mode in ("light","dark"):
            p.locator("#theme-select").select_option(mode)
            self.assertEqual(p.locator("html").get_attribute("dir"),"rtl")
            self.assertEqual(p.evaluate("getComputedStyle(document.querySelector('#theme-select')).colorScheme"),mode)
            layout=p.evaluate("""() => {const nodes=['.brand','.main-nav','.header-tools'].map(s=>document.querySelector(s).getBoundingClientRect());const inside=nodes.every(r=>r.left>=-1&&r.right<=innerWidth+1);const noOverlap=nodes.every((a,i)=>nodes.slice(i+1).every(b=>a.right<=b.left+1||b.right<=a.left+1||a.bottom<=b.top+1||b.bottom<=a.top+1));return {inside,noOverlap,width:document.documentElement.scrollWidth,viewport:innerWidth}}""")
            self.assertTrue(layout["inside"] and layout["noOverlap"] and layout["width"]<=layout["viewport"],layout)
            colors=p.evaluate("(names)=>Object.fromEntries(names.map(n=>[n,n==='white'?'#ffffff':getComputedStyle(document.documentElement).getPropertyValue('--'+n).trim()]))",sorted(set(x for pair in pairs for x in pair)))
            scores={f"{a}/{b}":round((max(luminance(colors[a]),luminance(colors[b]))+.05)/(min(luminance(colors[a]),luminance(colors[b]))+.05),3) for a,b in pairs}
            audit[mode]={"ratios":scores,"layout":layout,"select_color_scheme":mode}
            p.evaluate("window.scrollTo(0,0)")
            if out:p.screenshot(path=str(Path(out)/f"synthetic-theme-{mode}-320.png"),full_page=False)
        if out:(Path(out)/"theme-audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
        self.assertTrue(all(v>=4.5 for mode in audit.values() for v in mode["ratios"].values()),audit)
        self.assertEqual(self.errors,[])
    def test_theme_audit_delayed_module_first_paint_observation(self):
        # Diagnostic, not a no-FOUC certification: deliberately hold the
        # same-origin preference module while CSS and HTML may paint.
        p=self.page;p.locator("#theme-select").select_option("dark")
        held=[]
        p.route("**/web/theme.mjs",lambda route:held.append(route))
        p.reload(wait_until="commit")
        p.wait_for_function("document.body && getComputedStyle(document.body).backgroundColor==='rgb(245, 247, 250)'")
        p.wait_for_timeout(700)
        self.assertEqual(len(held),1)
        observed=p.evaluate("""()=>({theme:document.documentElement.dataset.theme||null,body:getComputedStyle(document.body).backgroundColor,paints:performance.getEntriesByType('paint').map(x=>({name:x.name,startTime:x.startTime}))})""")
        out=os.environ.get("INVESTMENT02_BROWSER_EVIDENCE")
        if out:p.screenshot(path=str(Path(out)/"synthetic-theme-delayed-module-before.png"))
        held[0].continue_()
        expect(p.locator("#theme-select")).to_have_value("dark")
        expect(p.locator("#questions")).to_have_attribute("aria-busy","false")
        observed["after"]=p.evaluate("getComputedStyle(document.body).backgroundColor")
        observed["scope"]="deliberately delayed module; not normal timing benchmark"
        if out:
            p.screenshot(path=str(Path(out)/"synthetic-theme-delayed-module-after.png"))
            (Path(out)/"theme-first-paint-observation.json").write_text(json.dumps(observed,indent=2),encoding="utf-8")
        self.assertEqual(observed["after"],"rgb(11, 14, 20)")
        self.assertEqual(self.errors,[])
    def test_actual_quick_entry_clear_create_delete(self):
        self.page.locator("#start").click();self.page.locator("#clear-entries").click();expect(self.page.locator("#entry-status")).to_contain_text("سبد خالی");expect(self.page.locator("#total")).to_have_text("نامعلوم");expect(self.page.locator("#allocation-chart")).to_be_hidden();expect(self.page.locator("#value-comparison")).to_be_hidden()
        for asset,amount in [("deposit","۱۰۰۰۰۰۰"),("gold","۲"),("usd","۱۰")]:
            with self.subTest(asset=asset):
                self.page.locator("#asset").select_option(asset);self.page.locator("#amount").fill(amount)
                with self.page.expect_response(lambda r:r.url.endswith("/api/summary")) as pending:self.page.locator("#quick-form button[type=submit]").click()
                self.assertTrue(pending.value.ok);expect(self.page.locator("#entry-status")).to_contain_text("دارایی نمونه ثبت شد")
        expect(self.page.locator("#coverage")).to_contain_text("۳ از ۳");expect(self.page.locator("#total")).to_have_text("۳۸٬۲۰۰٬۰۰۰");self.assertEqual(self.page.locator("#entry-list li").count(),3)
        expect(self.page.locator("#performance-value")).to_have_text("داده کافی نیست");self.page.get_by_role("button",name="حذف دلار",exact=True).click();expect(self.page.locator("#coverage")).to_contain_text("۲ از ۲");self.assertEqual(self.errors,[])
    def test_six_states_with_distinct_copy_and_server_refresh(self):
        phrases={"FRESH":"نرخ نمونه","STALE":"آخرین نرخ معتبر","CLOSED":"تأخیر فنی نیست","ANOMALY":"نرخ مشکوک","MISSING":"نامعلوم است نه صفر","MANUAL":"پرونده نمونه"}
        for state,phrase in phrases.items():
            with self.subTest(state=state):
                if state!="FRESH":
                    with self.page.expect_response(lambda r:r.url.endswith("/api/summary")) as pending:self.page.locator("#data-state").select_option(state)
                    self.assertTrue(pending.value.ok);expect(self.page.locator("#questions")).to_have_attribute("aria-busy","false")
                expect(self.page.locator("#data-explanation")).to_contain_text(phrase);expect(self.page.locator("#request-error")).to_be_hidden()
                if state in ("FRESH","CLOSED"):
                    self.assertEqual(self.page.locator(".historical-ruler").count(),3)
                    self.assertEqual(self.page.locator(".history-coverage").count(),3)
                else:
                    self.assertEqual(self.page.locator(".historical-ruler").count(),0)
                    self.assertEqual(self.page.locator(".history-coverage").count(),0)
                    expect(self.page.locator(".history-label").first).to_contain_text("موقعیت تاریخی قابل نمایش نیست")
                self.screenshot_pair(state.lower())
        # Exercise genuine domain-engine coverage rejection as a synthetic UI response,
        # not a seventh market state or a claim that the fixture is real history.
        from facade import evaluate,_rate_case,_history,CUT
        from four_questions import historical_ruler
        from market_calendar import load_calendar
        c=load_calendar();current=_rate_case("gold","1","FRESH",CUT,c)["current"]
        partial=historical_ruler(current,_history("gold",current,c)[:1],c,"physical_gold",CUT,"FRESH")
        self.assertIsNone(partial["position"]);self.assertEqual(partial["sample_count"],1)
        payload=evaluate(state="FRESH");payload["market"]["items"][0].update(partial)
        self.page.route("**/api/summary",lambda route:route.fulfill(json=payload))
        with self.page.expect_response(lambda r:r.url.endswith("/api/summary")):
            self.page.locator("#data-state").select_option("FRESH")
        expect(self.page.locator("#questions")).to_have_attribute("aria-busy","false")
        gold=self.page.locator(".market-item").first
        expect(gold.locator(".history-label")).to_have_text("اطلاعات کافی برای مقایسه تاریخی در دسترس نیست.")
        expect(gold.locator(".history-coverage")).to_contain_text("۱ روز دارای نرخ نمونه از ۷۶ روز مورد انتظار")
        self.assertEqual(gold.locator(".historical-ruler").count(),0)
        self.screenshot_pair("partial-history-fixture")
        self.assertEqual(self.errors,[])
    def test_fractional_coin_rejected_without_request(self):
        self.page.locator("#start").click();self.page.locator("#asset").select_option("coin");self.page.locator("#amount").fill("۰٫۵");n=sum(r.endswith("/api/summary") for r in self.requests);self.page.locator("#quick-form button[type=submit]").click();expect(self.page.locator("#entry-status")).to_contain_text("عدد صحیح");self.assertEqual(sum(r.endswith("/api/summary") for r in self.requests),n)
    def test_failed_calculation_never_shows_old_total_as_new(self):
        self.page.locator("#start").click();self.page.route("**/api/summary",lambda route:route.fulfill(status=503,body="unavailable"));self.page.locator("#clear-entries").click();expect(self.page.locator("#request-error")).to_be_visible();expect(self.page.locator("#questions")).not_to_be_visible();self.assertEqual(self.errors,[])

class UiSourceTests(unittest.TestCase):
    """Static technical checks, NOT actual browser or human cases."""
    def setUp(self):
        root=Path(__file__).parent/"web";self.html=(root/"index.html").read_text();self.js=(root/"app.mjs").read_text()
    def test_dom_references_unique(self):
        ids=re.findall(r' id="([^"]+)"',self.html);self.assertEqual(len(ids),len(set(ids)));self.assertTrue(set(re.findall(r'\$\("([a-z0-9-]+)"\)',self.js)).issubset(ids))
    def test_local_style_script_and_safe_dom(self):
        class Parser(HTMLParser):
            def __init__(self):super().__init__();self.tags=[]
            def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
        p=Parser();p.feed(self.html);self.assertTrue(all(not any(k.startswith("on") or k=="style" for k in attrs) for _,attrs in p.tags));self.assertEqual([a.get("src") for t,a in p.tags if t=="script"],["/web/app.mjs"]);self.assertEqual([a.get("href") for t,a in p.tags if t=="link"],["/web/styles.css"])
        for forbidden in (".innerHTML","localStorage","sessionStorage","console.","eval("):self.assertNotIn(forbidden,self.js)
        self.assertEqual(set(re.findall(r'fetch\("([^"]+)"',self.js)),{"/api/sample","/api/summary"})
    def test_visual_standard_navigation_and_no_extra_engine(self):
        self.assertIn('aria-label="بخش‌های اصلی"',self.html)
        for target in ('wealth-title','performance-title','market-title','risk-title','dossier'):
            self.assertIn('href="#'+target+'"',self.html)
        self.assertIn('id="allocation-chart"',self.html)
        self.assertIn('id="value-comparison"',self.html)
        self.assertIn('p.asset_allocation,p.allocation_available',self.js)
        self.assertIn('perf.start_irr,perf.end_irr',self.js)
        self.assertIn('canvas.hidden=true',self.js)
        css=(Path(__file__).parent/'web/styles.css').read_text()
        self.assertIn('--bg:#0b0e14',css)
        self.assertNotIn('@import',css)
        self.assertNotIn('url(',css)
    def test_six_fixture_states_nine_entry_options(self):
        for state in ("FRESH","STALE","CLOSED","ANOMALY","MISSING","MANUAL"):
            self.assertIn(f'<option value="{state}">',self.html);self.assertIn(state+":",self.js)
        for asset in ("cash","deposit","gold","coin","usd","eur","usdt","property","vehicle"):self.assertIn(f'<option value="{asset}">',self.html)
        self.assertIn("محیط تمرینی",self.html);self.assertIn("نه نرخ روز بازار",self.html);self.assertIn("مبلغ‌های ثبت سریع ذخیره نمی‌شوند",self.html)
    def test_mutation_observed_revision_not_latest(self):
        self.assertIn("observedRevision=q.value.revision",self.js);self.assertIn("if(r.ok)observedRevision=r.value",self.js);self.assertNotIn("v.status()",self.js);self.assertEqual(self.js.count("expectedRevision()"),4)  # 1 declaration, 3 mutations
    @unittest.skipUnless(shutil.which("node"),"Node required for syntax check")
    def test_module_syntax(self):subprocess.run(["node","--check",str(Path(__file__).parent/"web/app.mjs")],check=True)
if __name__=="__main__":unittest.main(verbosity=2)
