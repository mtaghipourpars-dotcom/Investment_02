import {showLedger,showTraining,clearLedger} from './app.mjs';
import {clearDraft} from './fit-ui.mjs';
const $=id=>document.getElementById(id);
const fmt=new Intl.NumberFormat('fa-IR',{maximumFractionDigits:6});
const kinds={OPEN:'دارایی موجود',BUY:'خرید',SELL:'فروش',CONTRIBUTION:'واریز',WITHDRAWAL:'برداشت',INCOME:'سود دریافتی',EXPENSE:'هزینه',TRANSFER:'انتقال',ESTIMATE:'برآورد',SPLIT:'رویداد شرکتی',RIGHTS_SUBSCRIPTION:'خرید حق تقدم',VOID:'ابطال ثبت'};
let api=null,snapshot=null,catalog=[],accounts=[],actions=[],active=false,busy=false,pending=null,generation=0;
const el=(tag,parent,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;parent.append(n);return n};
const say=s=>$('ledger-status').textContent=s;
const normalize=s=>s.trim().replace(/[۰-۹]/g,c=>String(c.charCodeAt(0)-0x6f0)).replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)-0x660)).replace(/٫/g,'.').replace(/٬/g,'');
function quantity(s){const x=normalize(s);if(!/^\d{1,15}(?:\.\d{1,12})?$/.test(x))throw Error('مقدار نامعتبر است.');const [a,b='']=x.split('.'),tail=b.replace(/0+$/,'');return String(BigInt(a))+(tail?'.'+tail:'')}
function irr(s,optional=false){const x=normalize(s);if(optional&&!x)return null;if(!/^\d{1,15}(?:\.\d)?$/.test(x))throw Error('مبلغ تومان معتبر نیست؛ حداکثر یک رقم اعشار.');const [a,b='0']=x.split('.'),n=BigInt(a)*10n+BigInt(b);if(n>BigInt(Number.MAX_SAFE_INTEGER))throw Error('مبلغ بیش از محدوده است.');return Number(n)}
function money(n){if(!Number.isSafeInteger(n))return 'نامعلوم';const a=BigInt(Math.abs(n));return (n<0?'−':'')+fmt.format(a/10n)+(a%10n?'٫'+fmt.format(a%10n):'')+' تومان'}
function number(n){return n==null?'نامعلوم':fmt.format(Number(n))}
function displayDate(s){if(!s)return '';try{return new Intl.DateTimeFormat('fa-IR',{calendar:'persian',timeZone:'Asia/Tehran',dateStyle:'medium'}).format(new Date(s.length===10?s+'T12:00:00Z':s))}catch{return ''}}
function options(id,rows,empty=null){const s=$(id),current=s.value;s.replaceChildren();if(empty!==null){const o=el('option',s,empty);o.value=''}for(const [v,label] of rows){const o=el('option',s,label);o.value=v}if([...s.options].some(o=>o.value===current))s.value=current}
const item=()=>catalog.find(i=>i.instrument_id===$('ledger-instrument').value);
function choices(){
 const q=normalize($('ledger-search').value).toLowerCase().replace(/ي/g,'ی').replace(/ك/g,'ک');
 options('ledger-instrument',catalog.filter(i=>!q||(i.label+' '+i.instrument_id+' '+i.asset.instrument_code).toLowerCase().includes(q)).map(i=>[i.instrument_id,i.label+' · '+i.asset.instrument_code]),'ابزار را انتخاب کنید');
}
const hide=(id,yes)=>$(id).hidden=yes;
function fields(resetAccount=false){
 const kind=$('ledger-kind').value,cash=['CONTRIBUTION','WITHDRAWAL'].includes(kind),voided=kind==='VOID';
 if(cash){$('ledger-search').value='';choices();$('ledger-instrument').value='cash'}
 const i=item(),deposit=['BANK_DEPOSIT','CASH'].includes(i?.asset_class),isMoney=i?.unit==='IRR';
 if(resetAccount&&i)$('ledger-account').value=i.account;
 if(cash)$('ledger-account').value='cash';
 hide('ledger-instrument-fields',cash||voided);
 hide('ledger-qty-field',!['OPEN','BUY','SELL','TRANSFER','RIGHTS_SUBSCRIPTION'].includes(kind));
 $('ledger-qty-label').textContent=isMoney?'مبلغ / مانده به تومان':'تعداد یا مقدار ('+({SHARE:'سهم',FUND_UNIT:'واحد صندوق',GRAM_18K:'گرم',COIN:'عدد',USD:'دلار',EUR:'یورو',USDT:'تتر',ITEM:'عدد'}[i?.unit]??'واحد')+')';
 const trade=['BUY','SELL','RIGHTS_SUBSCRIPTION'].includes(kind);
 hide('ledger-price-field',!trade||deposit);hide('ledger-fee-field',!trade);
 hide('ledger-cost-field',kind!=='OPEN'||deposit);hide('ledger-estimate-field',kind!=='OPEN'||!['PROPERTY','VEHICLE'].includes(i?.asset_class));
 hide('ledger-amount-field',!['CONTRIBUTION','WITHDRAWAL','INCOME','EXPENSE','ESTIMATE'].includes(kind));
 $('ledger-amount-label').textContent=kind==='ESTIMATE'&&!i?.manual?'نرخ دستی هر واحد (تومان)':'مبلغ کل (تومان)';
 hide('ledger-flow-field',!trade&&!['INCOME','EXPENSE'].includes(kind));
 $('ledger-flow-label').textContent=['SELL','INCOME'].includes(kind)?'مقصد وجه':'منبع تأمین وجه';
 hide('ledger-transfer-field',kind!=='TRANSFER');hide('ledger-action-field',kind!=='SPLIT');hide('ledger-void-field',!voided);
 options('ledger-action',actions.filter(a=>a.instrument_id===i?.instrument_id).map(a=>[a.action_id,'تغییر تعداد نمونه '+a.numerator+' به '+a.denominator]),'انتخاب رویداد');
 if(kind==='SPLIT'&&actions.some(a=>a.instrument_id===i?.instrument_id)){$('ledger-date').value=actions.find(a=>a.instrument_id===i.instrument_id).effective_date}
}
function event(){
 const k=$('ledger-kind').value,i=item(),a=$('ledger-account').value;
 if(k==='VOID')return {kind:k,instrument_id:null,account:null,effective_date:$('ledger-date').value,target_seq:Number($('ledger-void').value)};
 if(!i)throw Error('ابزار مالی دقیق را انتخاب کنید.');
 const e={kind:k,instrument_id:i.instrument_id,account:a,effective_date:$('ledger-date').value};
 if(['OPEN','BUY','SELL','TRANSFER','RIGHTS_SUBSCRIPTION'].includes(k))e.quantity=i.unit==='IRR'?String(irr($('ledger-qty').value)):quantity($('ledger-qty').value);
 if(k==='OPEN'){e.cost_irr=$('ledger-cost-field').hidden?null:irr($('ledger-cost').value,true);e.estimate_irr=$('ledger-estimate-field').hidden?null:irr($('ledger-estimate').value,true)}
 if(['BUY','SELL','RIGHTS_SUBSCRIPTION'].includes(k)){e.price_irr=i.unit==='IRR'?1:irr($('ledger-price').value);e.fee_irr=irr($('ledger-fee').value,true);e[k==='SELL'?'destination':'funding']=$('ledger-flow').value}
 if(['INCOME','EXPENSE','CONTRIBUTION','WITHDRAWAL','ESTIMATE'].includes(k))e.amount_irr=irr($('ledger-amount').value);
 if(k==='INCOME'||k==='EXPENSE')e[k==='INCOME'?'destination':'funding']=$('ledger-flow').value;
 if(k==='TRANSFER')e.to_account=$('ledger-transfer').value;
 if(k==='SPLIT')e.action_id=$('ledger-action').value;
 return e;
}
function stat(parent,label,value){const d=el('div',parent,undefined,'mini-stat');el('small',d,label);el('strong',d,value)}
function render(r){
 snapshot=r;showLedger(r.summary);const totals=$('ledger-totals');totals.replaceChildren();
 const p=r.summary.performance;stat(totals,'ارزش معلوم سرمایه',money(r.summary.portfolio.total_value_known_irr));stat(totals,'بهای تملک معلومِ مانده',money(p.known_cost_irr));stat(totals,'سود / زیان فروش',money(p.realized_irr));stat(totals,'سود / زیان دارایی باقی‌مانده',money(p.unrealized_irr));stat(totals,'درآمد ثبت‌شده',money(p.income_irr));stat(totals,'تغییر ارزش پس از کسر جریان خارجی',money(p.flow_adjusted_change_irr));if(p.time_weighted_return_bps!=null)stat(totals,'بازده دوره نمونه بدون جریان خارجی',number(p.time_weighted_return_bps/100)+'٪');
 const root=$('ledger-positions');root.replaceChildren();
 for(const h of r.positions){const box=el('article',root,undefined,'ledger-position');el('strong',box,h.label);el('small',box,h.account_label+' · '+(h.quantity==='0'?'موقعیت بسته':h.gain_quality==='ESTIMATE'?'ارزش تخمینی / نرخ قدیمی':h.gain_quality==='UNKNOWN'?'اطلاعات کامل نیست':'نرخ یا مانده نمونه'));
 const dl=el('dl',box);
 function row(k,v){el('dt',dl,k);el('dd',dl,v)}
 row('مقدار',h.unit==='IRR'?money(Number(h.quantity)):number(h.quantity));row('ارزش روز',money(h.value_irr));row('بهای تملک باقی‌مانده',money(h.cost_irr));row('سود فروش',money(h.realized_irr));row('سود دارایی مانده',money(h.unrealized_irr));row('بازده نسبت به بهای تملک',h.unrealized_return_bps==null?'نامعلوم':number(h.unrealized_return_bps/100)+'٪');if(h.quote)row('نرخ هر واحد',money(h.quote.value));if(h.market_price_change_bps!=null)row('تغییر نرخ بازار نمونه',number(h.market_price_change_bps/100)+'٪');
 if(h.as_of)el('small',box,'زمان ارزش‌گذاری: '+displayDate(h.as_of));if(h.corporate_action_pending)el('small',box,'رویداد شرکتی در انتظار ثبت است؛ بازده مسدود.');
 const detail=el('details',box);el('summary',detail,'سوابق تملک باقی‌مانده');const list=el('ul',detail,undefined,'detail-list');for(const l of h.lots)el('li',list,displayDate(l.acquired_date)+' · '+number(l.quantity)+' · '+money(l.cost_irr));
 }
 if(!r.positions.length)el('p',root,'هنوز دارایی ثبت نشده است.','caption');
 const ev=$('ledger-events');ev.replaceChildren();const voids=new Set(r.events.filter(e=>e.kind==='VOID').map(e=>e.target_seq));
 for(const e of [...r.events].reverse()){
 const li=el('li',ev);const name=catalog.find(i=>i.instrument_id===e.instrument_id)?.label??'پرونده';
 el('strong',li,'#'+number(e.seq)+' · '+kinds[e.kind]+' · '+name+(voids.has(e.seq)?' (ابطال‌شده)':''));
 el('small',li,[displayDate(e.effective_date),e.quantity!=null?'مقدار: '+number(e.quantity):null,e.price_irr!=null?'قیمت واحد: '+money(e.price_irr):null,Object.hasOwn(e,'fee_irr')?'کارمزد: '+money(e.fee_irr):null,e.amount_irr!=null?money(e.amount_irr):null,e.kind==='VOID'?'ثبت '+number(e.target_seq):null].filter(Boolean).join(' · '));
 }
 options('ledger-void',r.events.filter(e=>e.kind!=='VOID'&&!voids.has(e.seq)).map(e=>[String(e.seq),'#'+number(e.seq)+' '+kinds[e.kind]+' '+(catalog.find(i=>i.instrument_id===e.instrument_id)?.label??'')]),'انتخاب ثبت');
 options('ledger-version',[...r.dossier_versions].reverse().map(v=>[String(v.revision),'نسخه '+number(v.revision)+' · '+money(v.known_value_irr)]),'انتخاب نسخه');$('ledger-version-view').replaceChildren();$('ledger-version').value='';
 say('نسخه دفتر: '+number(r.revision)+' · داده‌های نمونه تا '+displayDate(r.effective_date)+'؛ بازده واقعی بازار ادعا نمی‌شود.');
}
async function refresh(){$("ledger-trace-rows").replaceChildren();
 const g=generation,st=$('data-state').value;const [r,m]=await Promise.all([api('ledger?state='+encodeURIComponent(st)),api('instrument-quotes?state='+encodeURIComponent(st))]);if(g!==generation||!active)return;
 render(r);$('ledger-market-details').hidden=false;const root=$('ledger-market-quotes');root.replaceChildren();for(const q of m.quotes){const row=el('div',root,undefined,'ledger-position');el('strong',row,q.label);el('span',row,money(q.rate_irr));el('small',row,[q.basis,displayDate(q.as_of),q.warning].filter(Boolean).join(' · '))}
}

async function operation(fn){if(busy||!active)return;busy=true;$('ledger-submit').disabled=true;$('ledger-reload').disabled=true;$('ledger-toggle').disabled=true;$('data-state').disabled=true;try{await fn()}catch(e){if(e.message==='AUTH_REQUIRED'){document.dispatchEvent(new Event('sarang-ledger-auth-expired'));return}say(({REVISION_CONFLICT:'پرونده در نشست دیگری تغییر کرده؛ بروزرسانی کنید.',LEDGER_EVENT_REJECTED:'ثبت با موجودی، هزینه یا ترتیب رویدادها سازگار نیست؛ تغییری اعمال نشد.',INVALID_LEDGER_EVENT:'اطلاعات رویداد کامل یا معتبر نیست.',LEDGER_INTEGRITY_FAILURE:'یکپارچگی پرونده تأیید نشد.'})[e.message]??e.message??'عملیات انجام نشد.')}finally{busy=false;$('ledger-submit').disabled=false;$('ledger-reload').disabled=false;$('ledger-toggle').disabled=false;$('data-state').disabled=false}}
export async function connectLedger(call){api=call;generation++;const g=generation;const c=await api('instruments');if(g!==generation)return;catalog=c.instruments;accounts=c.accounts;actions=c.actions;options('ledger-account',accounts.map(a=>[a.id,a.label]));options('ledger-transfer',accounts.map(a=>[a.id,a.label]));choices();fields();$('ledger-access').hidden=true;$('ledger-panel').hidden=false;$('ledger-workspace').hidden=false;$('ledger-toggle').textContent='نمونه آموزشی جداگانه';active=true;clearDraft();await refresh();const legacy=await api('ledger/legacy-preview');if(g!==generation)return;$('ledger-legacy').hidden=!legacy.entries.length;const l=$('ledger-legacy-rows');l.replaceChildren();for(const e of legacy.entries)el('li',l,e.asset_type+' · '+number(e.amount)+' · '+(e.status==='UNRESOLVED_LEGACY_ASSET'?'نماد نامشخص':'تأیید افتتاحیه لازم است'))}
export function disconnectLedger(){generation++;$('ledger-trace-rows').replaceChildren();$('ledger-trace').open=false;active=false;snapshot=null;pending=null;api=null;$('ledger-panel').hidden=true;$('ledger-market-details').hidden=true;$('ledger-market-quotes').replaceChildren();$('ledger-legacy-rows').replaceChildren();$('ledger-alert-notices').replaceChildren();$('ledger-alert-threshold').value='';$('ledger-access').hidden=false;$('ledger-positions').replaceChildren();$('ledger-events').replaceChildren();$('ledger-version-view').replaceChildren();$('ledger-totals').replaceChildren();$('ledger-void').replaceChildren();$('ledger-version').replaceChildren();$('ledger-form').reset();clearDraft();clearLedger()}
export function ledgerContext(){return active&&snapshot?{revision:snapshot.revision,state:snapshot.summary.state}:null}
$('ledger-signin-link').addEventListener('click',()=>{location.hash='investor';$('server-dossier').open=true;$('server-alias').focus()});
$('ledger-instrument').addEventListener('change',()=>fields(true));$('ledger-search').addEventListener('input',()=>{choices();fields(true)});$('ledger-kind').addEventListener('change',()=>fields(true));
$('ledger-form').addEventListener('submit',e=>{e.preventDefault();operation(async()=>{if(!snapshot||!$('ledger-consent').checked)throw Error('ابتدا پرونده و رضایت ثبت را بررسی کنید.');const input=event(),v=JSON.stringify([snapshot.revision,input]);if(!pending||pending.v!==v)pending={v,id:crypto.randomUUID()};await api('ledger/events',{expected_revision:snapshot.revision,request_id:pending.id,event:input,synthetic_consent:true});pending=null;await refresh();for(const id of ['ledger-qty','ledger-price','ledger-fee','ledger-cost','ledger-estimate','ledger-amount'])$(id).value='';say($('ledger-status').textContent+' · ثبت موفق')})});
$('ledger-reload').addEventListener('click',()=>operation(refresh));$('data-state').addEventListener('change',()=>{if(active)operation(refresh)});
$('ledger-version').addEventListener('change',()=>operation(async()=>{if(!$('ledger-version').value)return;const v=await api('ledger/versions/'+$('ledger-version').value),r=v.record.mark,root=$('ledger-version-view');root.replaceChildren();el('li',root,'نسخه '+number(r.revision)+' · ارزش ثبت‌شده: '+money(r.summary.portfolio.total_value_known_irr));for(const h of r.positions)el('li',root,h.label+' · '+money(h.value_irr)+' · بهای تملک: '+money(h.cost_irr))}));
$('ledger-toggle').addEventListener('click',async()=>{if(busy)return;if(active){active=false;generation++;snapshot=null;pending=null;$('ledger-workspace').hidden=true;$('ledger-market-details').hidden=true;$('ledger-toggle').textContent='بازگشت به دفتر واقعیِ نمونه';$('dossier').hidden=false;clearDraft();await showTraining();say('حالت آموزشی جدا؛ سوابق دفتر تغییر نمی‌کنند.')}else if(api){$('ledger-workspace').hidden=false;$('ledger-toggle').textContent='نمونه آموزشی جداگانه';active=true;$('dossier').hidden=true;clearDraft();await operation(refresh)}});

$('ledger-alert-add').addEventListener('click',()=>operation(async()=>{if(!item())throw Error('ابزار دقیق را در فرم انتخاب کنید.');await api('rules',{instrument:item().instrument_id,direction:$('ledger-alert-direction').value,threshold:irr($('ledger-alert-threshold').value)});say('یادآور نمونه ابزار ثبت شد.')}));
$('ledger-alert-monitor').addEventListener('click',()=>operation(async()=>{const r=await api('monitor',{});const root=$('ledger-alert-notices');root.replaceChildren();if(!r.notices.length)el('li',root,'عبور تازه‌ای ثبت نشد.');else for(const n of r.notices)el('li',root,'رویداد نمونه '+displayDate(n.cut))}));

$("ledger-trace-refresh").addEventListener("click",()=>operation(async()=>{if(!active||!snapshot)return;const g=generation;const v=await api("ledger/experience?state="+encodeURIComponent(snapshot.summary.state));if(g!==generation)return;const root=$("ledger-trace-rows");root.replaceChildren();for(const [k,label] of [["known_owned_irr","مالکانه معلوم"],["known_free_irr","آزاد معلوم"],["known_locked_irr","قفل‌شده معلوم"]]){const t=v.trace_tokens[k];el("li",root,label+" · "+t.display+" — "+t.reason+" · "+t.as_of)}}));
