// Navigation and projections only. All monetary values originate in the existing facade.
const $=id=>document.getElementById(id);
const routes={home:'تصویر روشن سرمایه',market:'بازارها',investor:'شناخت من و پرونده',assets:'دارایی‌های من',fit:'تناسب سرمایه',outlook:'چشم‌انداز سرمایه',quality:'اعتماد به داده‌ها'};
function route(name){
  if(!Object.hasOwn(routes,name))name='home';
  for(const el of document.querySelectorAll('[data-view]'))el.hidden=el.dataset.view!==name;
  for(const el of document.querySelectorAll('.side-nav [data-route]')){if(el.dataset.route===name&&el.id!=='dossier-link')el.setAttribute('aria-current','page');else el.removeAttribute('aria-current')}
  $('page-label').textContent=routes[name];window.scrollTo(0,0);
}
function openEntry(){if(!$("ledger-panel").hidden&&!$("ledger-workspace").hidden){$("ledger-kind").focus();$("ledger-panel").scrollIntoView({block:"start"});}else{$("entry").hidden=false;$("asset").focus()}}
function go(name){if(location.hash!=='#'+name)location.hash=name;route(name)}
for(const a of document.querySelectorAll('[data-route]'))a.addEventListener('click',e=>{e.preventDefault();go(a.dataset.route)});
window.addEventListener('hashchange',()=>route(location.hash.slice(1)));route(location.hash.slice(1));
$('start').addEventListener('click',()=>{go('assets');openEntry()});
$('assets-add').addEventListener('click',()=>openEntry());
$('hide-entry').addEventListener('click',()=>{$('assets-add').focus()});
for(const id of ['open-dossier-save','fit-dossier-save'])$(id).addEventListener('click',()=>{go('investor');const d=(!$('ledger-panel').hidden&&!$('ledger-workspace').hidden)?$('server-dossier'):$('dossier');d.open=true;requestAnimationFrame(()=>d.scrollIntoView({block:'start'}))});
const fmt=new Intl.NumberFormat('fa-IR',{maximumFractionDigits:1});
function text(id,value){$(id).textContent=value}
function element(tag,parent,value,cls){const el=document.createElement(tag);if(value!==undefined)el.textContent=value;if(cls)el.className=cls;parent.append(el);return el}
let summary=null;
const palette=['#94d7bd','#f2c76c','#a9ccff','#cbb4f5','#d4e9b1','#efafc0'];
function project(data){
  summary=data;const p=data.portfolio,perf=data.performance;
  text('home-total',$('total').textContent);text('home-coverage',$('coverage').textContent);text('home-info',$('wealth-info').textContent);
  text('home-performance',$('performance-value').textContent);
  text('home-assets',$('coverage').textContent);
  const gold=data.market.items?.find(i=>i.asset_type==='gold');
  const status={FRESH:'تازه',STALE:'با تأخیر',CLOSED:'بازار بسته',ANOMALY:'ناهماهنگی نرخ',MISSING:'ناموجود',MANUAL:'ثبت دستی'};
  text('home-market',gold?'طلای ۱۸ عیار · '+(status[gold.status]||'نامعلوم'):'نرخ معتبر در دسترس نیست');
  const legend=$('home-legend');legend.replaceChildren();
  const chart=$('home-chart'),ctx=chart.getContext('2d');ctx.clearRect(0,0,300,300);chart.hidden=true;
  const alloc=p.asset_allocation||[];
  if(p.allocation_available&&alloc.length&&alloc.every(a=>Number.isInteger(a.share?.tenths))&&alloc.reduce((sum,a)=>sum+a.share.tenths,0)===1000){
    let start=-Math.PI/2;
    for(const [index,a] of alloc.entries()){
      const color=palette[index%palette.length],end=start+Math.PI*2*a.share.tenths/1000;
      if(a.share.tenths){ctx.beginPath();ctx.arc(150,150,112,start,end);ctx.strokeStyle=color;ctx.lineWidth=32;ctx.stroke()}
      start=end;
      if(index<4){const row=element('div',legend,undefined,'legend-item');const dot=element('i',row);dot.className='legend-color-'+index%palette.length;element('span',row,p.holdings?.find(h=>h.asset_id===a.asset_id)?.label||'دارایی');element('b',row,a.share.label_fa||fmt.format(a.share.tenths/10)+'٪')}
    }
    if(alloc.length>4)element('small',legend,'جزئیات در دارایی‌های من');
    chart.hidden=false;
  }else element('small',legend,'ترکیب ارزش معلوم هنوز قابل نمایش نیست.');
  const comparison=$('home-comparison');comparison.replaceChildren();
  if(perf.status==='SAMPLE'&&Number.isSafeInteger(perf.start_irr)&&Number.isSafeInteger(perf.end_irr)&&Math.max(perf.start_irr,perf.end_irr)>0){
    const src=$('value-comparison').querySelectorAll('.comparison-observation');
    for(const n of src){const row=element('div',comparison,undefined,'mini-observation');element('div',row,n.querySelector('span').textContent);element('span',row,n.querySelector('strong').textContent);const bar=element('progress',row);bar.max=n.querySelector('progress').max;bar.value=n.querySelector('progress').value;bar.setAttribute('aria-label',n.querySelector('span').textContent)}
  }else element('small',comparison,'برای مقایسه، دو ثبت معتبر لازم است.');
}
document.addEventListener('sarang-summary',e=>project(e.detail));
document.addEventListener('sarang-summary-error',()=>{summary=null;for(const id of ['home-total','home-coverage','home-info','home-performance','home-market','home-assets'])text(id,'نامعلوم');$('home-chart').hidden=true;$('home-legend').replaceChildren();$('home-comparison').replaceChildren()});
const observe=new MutationObserver(()=>{text('home-profile',$('dossier-content').hidden?'پرونده نمونه قفل یا ایجاد نشده':'پرونده نمونه باز است')});observe.observe($('dossier-content'),{attributes:true,attributeFilter:['hidden']});
