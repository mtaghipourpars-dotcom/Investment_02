import {createDossierVault,replay,command} from '../vault/dossier.mjs';
const v=createDossierVault(),$=id=>document.getElementById('dossier-'+id);
const labels={usd:'دلار',gold:'طلا',coin:'سکه',CREATE:'ساخت پرونده',RESTORE:'بازیابی پشتیبان',PROFILE_SET:'ثبت مشخصات',PORTFOLIO_SET:'ثبت تصویر سرمایه',RULE_SET:'ثبت یادآور',RULE_REMOVE:'حذف یادآور',OBSERVE:'مشاهده نرخ نمونه',short:'کوتاه',medium:'متوسط',long:'بلند',beginner:'کم',intermediate:'متوسط',low:'کم',high:'زیاد',ABOVE:'به بالا',BELOW:'به پایین',FRESH:'تازه',STALE:'با تأخیر',CLOSED:'بازار بسته',ANOMALY:'ناهماهنگ',MISSING:'ناموجود',MANUAL:'دستی',RECORDED:'ثبت‌شده',below:'پایین',above:'بالا'};
Object.assign(labels,{deposit:'سپرده',cash:'وجه نقد',eur:'یورو',usdt:'تتر',property:'ملک',vehicle:'خودرو',deposit_short:'سپرده کوتاه‌مدت',deposit_long:'سپرده بلندمدت',coin_bahar:'سکه بهار آزادی',coin_half:'نیم‌سکه',coin_quarter:'ربع‌سکه',equity_sample:'سهام نمونه',etf_fixed:'صندوق درآمد ثابت',etf_gold:'صندوق طلا',etf_equity:'صندوق سهامی',etf_leveraged:'صندوق اهرمی',fund_fixed:'صندوق صدور و ابطال درآمد ثابت',fund_mixed:'صندوق مختلط'});
const nf=new Intl.NumberFormat('fa-IR'),money=x=>x===null?'نامعلوم':nf.format(BigInt(x)/10n)+' تومان';
const date=x=>new Date(x).toLocaleString('fa-IR',{timeZone:'Asia/Tehran'});
let rev=0,model=null,busy=false,opened=false;
function msg(t){$('status').textContent=t}
function list(id,rows){const el=$(id);el.replaceChildren(...rows.map(t=>{const li=document.createElement('li');li.textContent=t;return li}))}
function clear(){model=null;opened=false;rev=0;$('open').hidden=true;$('content').hidden=true;for(const id of ['holdings','alerts','history'])list(id,[]);for(const id of ['portfolio','rule-label'])$(id).textContent='';for(const id of ['horizon','knowledge','liquidity','asset','direction'])$(id).selectedIndex=0;for(const id of ['pass','backup-pass','file'])$(id).value='';}
const errors={Locked:'پرونده قفل است.',Conflict:'تغییر هم‌زمان یا پرونده غیرخالی؛ دوباره قفل و باز کنید.',AuthenticationFailed:'رمز یا فایل معتبر نیست.',InvalidPassphrase:'رمز آزمایشی حداقل ۱۲ نویسه باشد.',CorruptedPayload:'فایل یا حافظه خراب است.',UnsupportedFutureVersion:'این فایل به نسخه جدیدتر برنامه نیاز دارد.',QuotaExceeded:'فضا کافی نیست؛ پشتیبان بگیرید.',StorageEvicted:'حافظه مرورگر پاک شده؛ پشتیبان را بازیابی کنید.',InvalidInput:'ورودی نامعتبر یا سقف ۱۰۰ رویداد پر شده است.'};
function check(r){if(!r.ok)throw r;return r.value}
function render(){
  $('open').hidden=!opened;$('content').hidden=!model;$('create').hidden=!!model;$('export').disabled=!model;$('restore').disabled=!!model;$('delete').disabled=!model;
  if(!model)return;
  const m=replay(model);
  if(m.profile)for(const k of ['horizon','knowledge','liquidity'])$(k).value=m.profile[k];
  $('portfolio').textContent=m.portfolio?money(m.portfolio.snapshot.total)+' (ارزش معلوم)':'هنوز تصویری ثبت نشده';
  list('holdings',m.portfolio?.snapshot.holdings.map(h=>(labels[h.asset_type]||h.asset_type)+' — '+money(h.value_irr)+' — '+(labels[h.status]||h.status))||[]);
  $('rule-label').textContent=m.rule?labels[m.rule.asset]+' — عبور '+labels[m.rule.direction]+' از '+money(m.rule.threshold):'یادآوری تنظیم نشده است.';
  for(const id of ['below','above','stale','unrule'])$(id).disabled=!m.rule;
  list('alerts',m.alerts.slice().reverse().map(a=>date(a.time)+' — عبور نرخ فرضی '+labels[a.asset]+' '+labels[a.direction]+' — '+money(a.value)));
  list('history',m.events.slice().reverse().map(e=>{
    const d=e.data;let detail='';
    if(e.type==='PROFILE_SET'){const h=m.history.find(x=>x.seq===e.seq);const fields={horizon:'افق زمانی',knowledge:'آشنایی مالی',liquidity:'نیاز به نقدینگی'};detail=Object.entries(d).map(([k,x])=>fields[k]+': '+(h?.before?'قبلی '+labels[h.before[k]]+'، جدید ':'')+labels[x]).join('؛ ');}
    if(e.type==='PORTFOLIO_SET')detail=money(d.snapshot.total)+'؛ '+nf.format(d.snapshot.holdings.length)+' دارایی — '+date(d.snapshot.as_of)+' — '+d.snapshot.holdings.map(h=>(labels[h.asset_type]||h.asset_type)+': '+money(h.value_irr)+' ('+(labels[h.status]||h.status)+')').join('؛ ');
    if(e.type==='RULE_SET')detail=labels[d.asset]+' '+labels[d.direction];
    if(e.type==='OBSERVE')detail=labels[d.asset]+' '+labels[d.state]+' '+labels[d.scenario];
    return nf.format(e.seq)+' — '+date(e.time)+' — '+labels[e.type]+(detail?' — '+detail:'');
  }));
}
async function refresh(){const r=check(await v.read());rev=r.revision;model=r.snapshot;render()}
async function run(fn){if(busy)return;busy=true;try{await fn()}catch(e){if(['Locked','StorageEvicted','CorruptedPayload','Conflict','AuthenticationFailed'].includes(e.code)&&opened){await v.lock();clear()}msg(errors[e.code]||'عملیات انجام نشد.')}finally{busy=false}}
function bind(id,fn){$(id).addEventListener('click',()=>run(fn))}
async function write(type,data={}){check(await v.write(command(type,data),rev));await refresh();msg('تغییر در پرونده رمزدار ثبت شد.')}
bind('unlock',async()=>{const pass=$('pass').value;$('pass').value='';check(await v.unlock(pass));opened=true;await refresh();msg('پرونده باز است.')});
bind('lock',async()=>{check(await v.lock());clear();msg('پرونده قفل است.')});
bind('create',()=>write('CREATE'));
bind('profile',()=>write('PROFILE_SET',Object.fromEntries(['horizon','knowledge','liquidity'].map(k=>[k,$(k).value]))));
for(const k of ['basic','expanded'])bind(k,()=>write('PORTFOLIO_SET',{scenario:k+':'+document.getElementById('data-state').value}));
bind('rule',()=>write('RULE_SET',{asset:$('asset').value,direction:$('direction').value}));
bind('unrule',()=>write('RULE_REMOVE'));
for(const k of ['below','above','stale'])bind(k,()=>write('OBSERVE',{asset:replay(model).rule.asset,state:k==='stale'?'STALE':'FRESH',scenario:k==='above'?'above':'below'}));
bind('export',async()=>{const b=check(await v.exportEncrypted()),url=URL.createObjectURL(new Blob([b],{type:'application/octet-stream'}));const a=document.createElement('a');a.href=url;a.download='sarang-dossier.sarang';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);msg('فایل رمزدار را در جای امن نگه دارید.')});
bind('restore',async()=>{const f=$('file').files[0],pass=$('backup-pass').value;$('backup-pass').value='';$('file').value='';if(!f||f.size>1000000)throw {code:'InvalidInput'};check(await v.restoreEncrypted(new Uint8Array(await f.arrayBuffer()),pass,rev));await refresh();msg('پرونده بازیابی شد.')});
bind('persist',async()=>{const r=check(await v.requestPersistence());msg(r.persisted?'درخواست حفظ حافظه پذیرفته شد؛ پشتیبان همچنان ضروری است.':'مرورگر تضمین حفظ حافظه نداد؛ پشتیبان بگیرید.')});
bind('delete',async()=>{if(!confirm('تمام سابقه این پرونده حذف شود؟ بدون پشتیبان قابل بازیابی نیست.'))return;check(await v.remove(rev));clear();msg('پرونده حذف شد.')});
clear();
