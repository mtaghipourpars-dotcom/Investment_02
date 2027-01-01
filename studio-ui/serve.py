"""Same-origin synthetic UI candidate; never serves the prototype or changes financial engines."""
from pathlib import Path
import argparse
import hashlib
import re
import sys
from fastapi.responses import Response
from fastapi.routing import APIRoute

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "task03"
SOURCE = ROOT / "studio/ui-reference/index.html"
REFERENCE_SHA = "08d2666a9d9a8c9aa70497048e6ed1b8c2ac9e843f6607efed45eb095025f54e"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK))
from backend.api import create_app
from services import install, create_account, install_roles

def exact_replace(value, old, new):
    if value.count(old) != 1:
        raise ValueError(f"UI source drift: {old[:80]}")
    return value.replace(old, new, 1)

def reference():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != REFERENCE_SHA:
        raise ValueError("Owner visual reference changed; review required")
    return raw.decode("utf-8")

def owner_style():
    """Only tokens and header/layout styles, no prototype scripts or network dependencies."""
    css = reference().split("<style>", 1)[1].split("</style>", 1)[0]
    tokens = css[css.index(":root {"):css.index("    *, *::before")]
    header = css[css.index("    /* Layout Container */"):css.index("    /* Architect-only visibility */")]
    return (tokens.replace('html[data-theme="dark"]',':root[data-theme="dark"]') + header + "\n" + (HERE / "layout.css").read_text(encoding="utf-8")).encode()

def page():
    source = reference()
    base = (TASK / "web/index.html").read_text(encoding="utf-8")
    header = source[source.index('<header class="app-header">'):source.index("<!-- Perspective & Presets Bar -->")]
    header = exact_replace(header, 'href="#overview" class="brand"', 'href="#home" data-route="home" class="brand"')
    header = exact_replace(header, 'rel="noopener"', 'rel="noopener noreferrer"')
    header = header.replace('class="btn btn-secondary arch-only"', 'class="btn btn-secondary"')
    header = exact_replace(header,'<nav class="nav-tabs" role="tablist"','<nav class="nav-tabs side-nav"')
    routes = {"overview":"home","portfolio":"assets","markets":"market","archetypes":"outlook","fit":"fit","vault":"quality"}
    for tab, route in routes.items():
        pattern = rf'<button type="button" class="nav-tab(?: active)?" data-tab="{tab}" role="tab">([^<]+)</button>'
        header, count = re.subn(pattern, rf'<a href="#{route}" class="nav-tab" data-tab="{tab}" data-route="{route}">\1</a>', header)
        if count != 1:
            raise ValueError(f"Missing owner tab {tab}")
    header = exact_replace(header, 'الگوی منطبق: —', 'نسخه تمرینی · نرخ‌های فرضی')
    header = exact_replace(header, 'data-tab="archetypes" data-route="outlook"', 'data-tab="archetypes" data-route="outlook" hidden')
    header = exact_replace(header, '</nav>', '</nav><a id="customer-experience-link" class="btn btn-secondary" href="/experience" hidden>آینه امروز و پاکت‌های پول</a>')
    header = exact_replace(header, '<svg class="icon" id="themeIcon" viewBox="0 0 24 24"></svg>', '<svg class="icon" id="themeIcon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M19 5l-1.5 1.5m-11 11L5 19"/></svg>')
    controls = """<div class="controls-bar"><div class="container controls-inner"><div class="studio-context"><span id="page-label">تصویر روشن سرمایه</span><span id="studio-role">نمونه بدون ورود</span><button class="btn btn-secondary" id="studio-profile-link" type="button">شناخت من و پرونده</button></div><div class="studio-context"><label for="theme-select">ظاهر</label><select id="theme-select"><option value="light">روشن</option><option value="dark">تیره</option></select><a class="btn btn-secondary" id="dossier-link" href="#investor" data-route="investor">پرونده نمونه</a></div></div></div>"""
    begin = base.index('<aside class="sidebar"')
    end = base.index('<main id="overview">')
    base = base[:begin] + header + controls + '<div class="workspace studio-workspace">' + base[end:]
    base = exact_replace(base, '</head>', '<meta name="description" content="سارنگ — تصویر روشن سرمایه"><link rel="icon" href="/studio-ui/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/studio-ui/owner.css"><script type="module" src="/studio-ui/bindings.mjs"></script></head>')
    base = exact_replace(base, '<html lang="fa" dir="rtl">', '<html lang="fa" dir="rtl" data-theme="light">')
    base = exact_replace(base, '<div class="pillar-grid">', '<div class="pillar-grid pillar-strip">')
    admin = """<section id="studio-admin" class="panel" hidden><h2>مدیریت کاربران و نقش‌ها (فقط نمونه)</h2><p class="caption">مدیریت نقش مجوز مشاهده پرونده خصوصی دیگران نیست.</p><form id="studio-admin-form" autocomplete="off"><div class="fit-form-grid"><div class="field"><label for="studio-user-alias">نام مستعار demo-</label><input id="studio-user-alias" required maxlength="53"></div><div class="field"><label for="studio-user-password">رمز مستقل نمونه</label><input id="studio-user-password" type="password" minlength="12" maxlength="128" required autocomplete="new-password"></div><div class="field"><label for="studio-user-role">نقش</label><select id="studio-user-role"><option value="NORMAL">عادی</option><option value="PROFESSIONAL">حرفه‌ای</option><option value="ADMIN">مدیر</option></select></div></div><label><input type="checkbox" id="studio-user-consent" required>فقط حساب فرضی</label><button class="primary">ایجاد حساب</button></form><button type="button" class="outline" id="studio-users-refresh">خواندن کاربران</button><ul id="studio-users" class="detail-list"></ul><p id="studio-admin-status" role="status"></p></section>"""
    base = exact_replace(base, '<div class="view" data-view="investor" hidden>', '<div class="view" data-view="investor" hidden>'+admin)
    # Match the reference overview order: four connected pillars, wealth + fit, then performance and markets.
    home_start=base.index('<div class="view" data-view="home">')
    home_end=base.index('<div class="view" data-view="market"')
    home=base[home_start:home_end]
    hero_start=home.index('<div class="hero-grid">')
    movement_start=home.index('<article class="movement-card">')
    movement_end=home.index('</article></div>',movement_start)+len('</article>')
    pillar_start=home.index('<div class="section-title">',movement_end)
    fit_start=home.index('<article class="fit-preview">',pillar_start)
    fit_end=home.index('</article>',fit_start)+len('</article>')
    wealth=home[hero_start+len('<div class="hero-grid">'):movement_start]
    movement=home[movement_start:movement_end]
    pillars=home[pillar_start:fit_start].rstrip()
    if not pillars.endswith('</div>'):raise ValueError("Pillar source changed")
    fit_pillar='<a class="pillar fit-pillar" href="#fit" data-route="fit"><span class="pillar-icon icon-fit" aria-hidden="true"></span><h3>موتور تناسب</h3><p>هماهنگی شرایط و دارایی‌ها</p><span class="pillar-action">بررسی تناسب ←</span></a>'
    pillars=pillars[:-len('</div>')]+fit_pillar+'</div>'
    fit=home[fit_start:fit_end]
    fit=exact_replace(fit,'</p></div><a class="outline"', '</p><div id="studio-home-fit" class="studio-fit-chips"></div></div><a class="outline"')
    wealth=exact_replace(wealth,'<p class="hero-note" id="home-info"></p>', '<p class="hero-note" id="home-info"></p><div id="studio-home-wealth" class="studio-fit-chips"></div>')
    home=home[:hero_start]+pillars+'<div class="hero-grid">'+wealth+fit+'</div>'+movement+'<section class="panel studio-market-preview"><h2>خلاصه بازار</h2><div id="studio-market-preview" class="ovp-markets-grid"></div><a class="text-link" href="#market" data-route="market">مشاهده بازارها ←</a></section>'+home[fit_end:]
    base=base[:home_start]+home+base[home_end:]
    # Real semantic dialogs use the canonical controls, moved rather than duplicated.
    dialogs="""<dialog id="profileDrawer" class="studio-dialog studio-drawer" aria-labelledby="profile-drawer-title"><header><h2 id="profile-drawer-title">ویرایش شرایط سرمایه‌گذار</h2><button class="outline" data-close-dialog="profileDrawer" type="button">بستن</button></header><div id="profile-drawer-content"></div></dialog><dialog id="addAssetModal" class="studio-dialog" aria-labelledby="asset-modal-title"><header><h2 id="asset-modal-title">ثبت دارایی</h2><button class="outline" data-close-dialog="addAssetModal" type="button">بستن</button></header><div id="asset-modal-content"></div></dialog>"""
    base=exact_replace(base,'</body>',dialogs+'</body>')
    # Preserve the canonical IDs, forms, and output elements. The existing controllers own them.
    base = exact_replace(base, '<footer>سارنگ · محیط ارزیابی با داده‌های فرضی</footer>', '<footer class="app-footer">سارنگ · محیط ارزیابی با داده‌های فرضی · بدون توصیه خرید یا فروش</footer>')
    return base.encode()

def backend_controller():
    s = (TASK / "web/backend-ui.mjs").read_text(encoding="utf-8")
    s = "import {beginSession,endSession} from '/studio-ui/session.mjs';\n" + s
    s = exact_replace(s, "function clear(){disconnectLedger();", "function clear(){endSession();disconnectLedger();")
    s = exact_replace(s, "token=d.token;", "token=d.token;await beginSession(call);")
    return s.encode()

def fit_controller():
    s = (TASK / "web/fit-ui.mjs").read_text(encoding="utf-8")
    s = "import {fitRequest,outlookRequest} from '/studio-ui/session.mjs';\nimport {backendEntries} from './app.mjs';\nimport {ledgerContext} from './ledger-ui.mjs';\n" + s
    s = exact_replace(s, "import {evaluateFit,fixtureMetadata,integerInput,tomanInput,referencePatterns,outlook}", "import {fixtureMetadata,integerInput,tomanInput,referencePatterns}")
    s = exact_replace(s, "function render(){\n const f=evaluateFit(summary,metadata,profile);", """let fitGeneration=0;
async function render(){
 const g=++fitGeneration;let f={};
 // The existing controller commits the new sample immediately after dispatching its event.
 await Promise.resolve();
 if(g!==fitGeneration)return;
 if(summary){
   text('fit-home-summary','در حال بررسی از هسته…');text('fit-lead','در حال بررسی از هسته…');
   for(const id of ['owned-summary','fit-exposure','liq-steps','fit-gaps','studio-home-wealth','studio-home-fit'])reset(id);
   for(const id of ['liq-result','stress-result','fit-quality','goal-result'])text(id,'در حال بررسی');
   for(const id of ['liq-info','stress-info','fit-quality-info','goal-info'])text(id,'');
   $('goal-progress').hidden=true;
   try{const lc=ledgerContext(), inputs=lc?{ledger_revision:lc.revision,state:lc.state}:backendEntries();
     const result=await fitRequest({...inputs,metadata,profile,synthetic_consent:true},Boolean(lc));
     if(g!==fitGeneration)return;f=result.fit;
   }catch{if(g!==fitGeneration)return;}
 }""")
    # JSON bigint values are exact decimal strings; only formatting converts back to BigInt.
    s = exact_replace(s, "const own=reset('owned-summary')", """const hw=reset('studio-home-wealth'),hf=reset('studio-home-fit');
 if(f.buckets){
   for(const [label,v] of [['دارایی مالکانه معلوم',f.ownedKnownDisplay],['قابل سرمایه‌گذاری معلوم',f.investableDisplay],['خالص ثروت',f.netWorth]]){const box=el('div',hw,undefined,'mini-stat');el('small',box,label);el('strong',box,money(v))}
   for(const [label,v] of [['وضعیت تعهدات',f.liquid.state==='GAP'||f.liquid.state==='OBSERVED_GAP'?'کسری برآوردی':f.liquid.state==='COVERED'?'پوشش در نمونه کامل است':'نیازمند بررسی'],['افت فرضی',f.stress.loss===undefined?'نامعلوم':money(f.stress.loss)],['پوشش داده',n(f.knownCount)+' از '+n(f.totalCount)]]){const box=el('div',hf,undefined,'mini-stat');el('small',box,label);el('strong',box,v)}
 }
 const own=reset('owned-summary')""")
    s = exact_replace(s, "const a=v<0n?-v:v;", "v=BigInt(v);const a=v<0n?-v:v;")
    s = exact_replace(s, "f.buckets.consumptive+f.buckets.restricted", "f.consumptiveRestricted")
    s = exact_replace(s, "['دارایی شخصی معلوم',f.ownedKnown],['قابل سرمایه‌گذاری معلوم',f.buckets.investable]", "['دارایی شخصی معلوم',f.ownedKnownDisplay],['قابل سرمایه‌گذاری معلوم',f.investableDisplay]")
    s = exact_replace(s, "if(f.buckets.investable===0n)", "if(f.buckets.investable==='0')")
    s = exact_replace(s, "const pct=Number(v*10000n/f.buckets.investable)/100;", "const pct=f.exposurePercent[k];")
    s = exact_replace(s, "function drawOutlook(){", "let outlookGeneration=0;async function drawOutlook(){const g=++outlookGeneration;")
    s = exact_replace(s, "const r=outlook({initial,monthly,years,rates,weights:referencePatterns[Number(val('out-pattern'))],inflation}),unit=val('out-real');", "const response=await outlookRequest({initial,monthly,years,rates,pattern:Number(val('out-pattern')),inflation});if(g!==outlookGeneration)return;const r=response.result,unit=val('out-real');")
    s = exact_replace(s, "}catch{text('out-error','ورودی مثال معتبر نیست.');canvas.hidden=true}", "}catch{if(g!==outlookGeneration)return;text('out-error','این مثال نیازمند ورود حرفه‌ای یا مدیر و ورودی معتبر است.');canvas.hidden=true}")
    s = exact_replace(s, "drawOutlook();render();", "render();")
    return s.encode()

def candidate_app(data_dir, port=8765):
    app = create_app(data_dir, port)
    install(app)
    resources = {
        "/": (page(), "text/html"),
        "/web/index.html": (page(), "text/html"),
        "/web/backend-ui.mjs": (backend_controller(), "text/javascript"),
        "/web/fit-ui.mjs": (fit_controller(), "text/javascript"),
        "/studio-ui/session.mjs": ((HERE / "session.mjs").read_bytes(), "text/javascript"),
        "/studio-ui/owner.css": (owner_style(), "text/css"),
        "/studio-ui/bindings.mjs": ((HERE / "bindings.mjs").read_bytes(), "text/javascript"),
        "/studio-ui/favicon.svg": ((HERE / "favicon.svg").read_bytes(), "image/svg+xml"),
    }
    # Insert before the existing catch-all. All inherited middleware, API and gates remain in force.
    for path, (content, media) in resources.items():
        def endpoint_factory(body, mime):
            def endpoint():
                return Response(body, media_type=mime)
            return endpoint
        app.router.routes.insert(0, APIRoute(path, endpoint_factory(content, media), methods=["GET", "HEAD"], include_in_schema=False))
    return app

if __name__ == "__main__":
    import uvicorn
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=str(Path.home()/".sarang-studio-ui-synthetic"))
    parser.add_argument("--bootstrap-admin", metavar="DEMO_ALIAS", help="Create first synthetic admin; prompts for password without echo")
    args = parser.parse_args()
    if args.bootstrap_admin:
        import getpass
        from backend.store import Store
        store=Store(args.data_dir)
        try:
            install_roles(store)
            password=getpass.getpass("Synthetic admin password (12+ characters): ")
            print(create_account(store,args.bootstrap_admin,password,"ADMIN"))
        finally:store.close()
        sys.exit(0)
    uvicorn.run(candidate_app(args.data_dir), host="127.0.0.1", port=8765, access_log=False, log_level="warning")
