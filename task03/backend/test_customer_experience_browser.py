"""Real Chrome; no mocking of the financial API."""
import os,socket,subprocess,sys,tempfile,time,unittest
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright,expect
class CustomerBrowser(unittest.TestCase):
 def test_customer_workflow_and_provenance(self):self._run()
 def test_offline_package_study(self):self._run(lab=True)
 def test_offline_mirror_only_study(self):self._run(lab=True,mirror_only=True)
 def _run(self,lab=False,mirror_only=False):
  chrome=os.environ.get('CHROMIUM_PATH');self.assertTrue(chrome,'CHROMIUM_PATH required')
  with tempfile.TemporaryDirectory() as d,socket.socket() as sock:
   sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close();base=f'http://127.0.0.1:{port}'
   if lab:
    import zipfile
    from pack_offline_lab import pack
    archive=Path(d)/'study.zip';pack(archive,os.environ.get('GITHUB_SHA','test'))
    target=Path(d)/'lab'
    with zipfile.ZipFile(archive) as z:z.extractall(target)
    args=[sys.executable,'-X','utf8','-S','offline_lab.py','--port',str(port)]
    if mirror_only:args.append('--mirror-only')
    p=subprocess.Popen(args,cwd=target,env={**os.environ,'PYTHONPATH':''})
   else:p=subprocess.Popen([sys.executable,'-m','backend.api','--port',str(port),'--data-dir',d])
   try:
    for _ in range(120):
     try:
      if httpx.get(base+'/api/backend/health',timeout=.5,trust_env=False).status_code==200:break
     except httpx.HTTPError:time.sleep(.1)
    else:self.fail('backend unavailable')
    with sync_playwright() as pw:
     b=pw.chromium.launch(executable_path=chrome,args=['--no-sandbox']);ctx=b.new_context(viewport={'width':320,'height':780},accept_downloads=True);page=ctx.new_page();errors=[];foreign=[];http_errors=[]
     page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda e:errors.append(e.text) if e.type=='error' else None);page.on('request',lambda r:foreign.append(r.url) if not r.url.startswith(base) else None)
     if lab:page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base+'/') else route.abort())
     page.on('response',lambda r:http_errors.append(f'{r.status} {r.url}') if r.status>=400 else None)
     page.goto(base+'/experience?study=1');expect(page.locator('#boundary')).to_contain_text('فرضی')
     with page.expect_response(lambda r:r.url.endswith('/preview') and r.status==200) as resp:page.locator('[data-preset=bank]').click()
     data=resp.value.json();
     if lab:expect(page.locator('#full-app-link')).to_be_hidden()
     if mirror_only:expect(page.locator('#compass-section')).to_be_hidden()
     else:expect(page.locator('#compass-section')).to_be_visible()
     expect(page.locator('#hero-free')).to_have_text('۵۰٬۰۰۰٬۰۰۰ تومان')
     for loc in page.locator('[data-trace]').all():
      ref=loc.get_attribute('data-trace');self.assertEqual(loc.text_content(),data['trace_tokens'][ref]['display'])
     page.locator('#hero-free button').click();expect(page.locator('#why-number')).to_have_text(data['trace_tokens']['known_free_irr']['display']);page.locator('#close-why').click()
     self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
     page.locator('#study-consent').check();page.locator('#study-start').click()
     def add():
      page.locator('#add-card').click();page.locator('[name=instrument]').select_option('gold');page.locator('[name=quantity]').fill('۲٫۵');page.locator('[name=owned]').select_option('YES');page.locator('#command button[type=submit]').click();expect(page.locator('#draft')).to_be_visible()
     add();page.locator('#discard').click();expect(page.locator('#cards article')).to_have_count(1)
     add();page.locator('#apply').click();expect(page.locator('#cards article')).to_have_count(2);page.locator('#study-end').click();page.locator('#study-answer').select_option('no')
     with page.expect_download() as down:page.locator('#study-export').click()
     import json
     result=json.loads(Path(down.value.path()).read_text());self.assertTrue(result['completed']);self.assertTrue(result['synthetic_only']);self.assertNotIn('commands',result)
     page.locator('#theme').click();expect(page.locator('html')).to_have_attribute('data-theme','dark');self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
     if os.environ.get('INVESTMENT02_BROWSER_EVIDENCE') and not lab:
      target=Path(os.environ['INVESTMENT02_BROWSER_EVIDENCE']);page.screenshot(path=str(target/'wave2-dark-mobile.png'),full_page=True);page.locator('#theme').click();page.screenshot(path=str(target/'wave2-light-mobile.png'),full_page=True);page.set_viewport_size({'width':1280,'height':900});page.screenshot(path=str(target/'wave2-light-desktop.png'),full_page=True)
     if lab:
      page.reload();expect(page.locator('#boundary')).to_contain_text('فرضی');expect(page.locator('#intro')).to_be_visible();expect(page.locator('#experience')).to_be_hidden()
      self.assertEqual(page.evaluate('localStorage.length'),0)
      self.assertEqual(page.evaluate('sessionStorage.length'),0)
     self.assertEqual(http_errors,[]);self.assertEqual(errors,[]);self.assertEqual(foreign,[]);ctx.close();b.close()
   finally:p.terminate();p.wait(timeout=10)
