'use strict';
let ops={tab:'profile',status:'idle',profile:null,options:null,history:null,cursors:[{}],pageIndex:0,error:'',busy:false};
const opsLabels={goal:'هدف',horizon:'افق',liquidity:'نیاز نقدینگی',experience:'تجربه',risk:'تحمل ریسک خوداظهاری',market:'بازار مورد علاقه',unit:'واحد نمایش',language:'زبان',timezone:'منطقه زمانی',notification:'کانال اعلان',quietHours:'ساعات سکوت',researchConsent:'رضایت پژوهش',activityConsent:'رضایت ثبت بازدید'};
const opsNames={preserve:'حفظ قدرت خرید',growth:'رشد',income:'درآمد',learn:'یادگیری',unspecified:'تعیین نشده',lt1:'کمتر از یک سال','1to3':'یک تا سه سال',gt3:'بیشتر از سه سال',low:'کم',mid:'متوسط',high:'زیاد',beginner:'مبتدی',intermediate:'متوسط',advanced:'حرفه‌ای',mixed:'ترکیبی',funds:'صندوق‌ها',equity:'سهام',gold:'طلا',fixed:'درآمد ثابت',IRR:'ریال',TOMAN:'تومان',fa:'فارسی',en:'انگلیسی',internal:'درون برنامه',none:'هیچ',review:'بررسی مجدد','no-action':'عدم اقدام',initial:'اولیه',corrected:'اصلاحی',pending:'در انتظار',verified:'تأیید آزمایشی',failed:'ناموفق',success:'موفق',mismatch:'مغایرت',cancel:'انصراف',month:'ماهانه',year:'سالانه',once:'تک‌خرید'};
const opsName=v=>esc(opsNames[v]??v);
const opsDate=v=>v?esc(new Date(v).toLocaleString('fa-IR',{timeZone:'Asia/Tehran'})):'—';
const opsId=()=>crypto.randomUUID();
async function opsApi(path,body){const actor=typeof localActor!=='undefined'?localActor:null;if(!actor)throw Error('UNAUTHENTICATED');const headers={'X-Expected-Principal':actor.principalId,'X-Expected-Tenant':actor.tenantId,...(body?{'Content-Type':'application/json'}:{})};const r=await fetch('/api/ops/'+path,{method:body?'POST':'GET',credentials:'same-origin',cache:'no-store',headers,...(body?{body:JSON.stringify(body)}:{})});let a;try{a=await r.json()}catch{throw Error('API_UNAVAILABLE')}if(localActor!==actor)throw Error('SESSION_CHANGED');if(r.status===401||a.code==='SESSION_CHANGED'){if(typeof localLock==='function')localLock('نشست تغییر کرده یا منقضی شده است. دوباره وارد شوید.');throw Error('SESSION_CHANGED')}if(!r.ok||!a.ok)throw Error(a.code||'API_UNAVAILABLE');return a}
function opsRender(){if(s.page==='operations')render()}
function opsHistoryPath(){const q=new URLSearchParams(ops.cursors[ops.pageIndex]);return 'history'+(q.size?'?'+q:'')}
function syncSessionProfile(){if(!ops.profile)return;const v=ops.profile.values;s.profile={...s.profile,goal:opsNames[v.goal]??v.goal,horizon:({'lt1':'کمتر از یک سال','1to3':'۱ تا ۳ سال','gt3':'بیش از ۳ سال'})[v.horizon]??'تعیین نشده',cash:opsNames[v.liquidity],experience:opsNames[v.experience],consent:v.researchConsent,version:ops.profile.version}}
async function opsRefresh(){if(ops.busy)return;ops.busy=true;ops.status=ops.profile?'ready':'loading';ops.error='';opsRender();try{const a=await opsApi('me');ops.profile=a.profile;ops.options=a.options;ops.history=await opsApi(opsHistoryPath());syncSessionProfile();ops.status='ready'}catch(e){ops.status='error';ops.error=e.message}finally{ops.busy=false;opsRender()}}
async function opsAction(path,body){if(ops.busy)return;ops.busy=true;ops.error='';opsRender();try{const a=await opsApi(path,body);if(a.profile)ops.profile=a.profile;ops.cursors=[{}];ops.pageIndex=0;ops.history=await opsApi('history');syncSessionProfile();toast('نتیجه از سرور دریافت شد')}catch(e){ops.error=e.message}finally{ops.busy=false;opsRender()}}
function opsTab(t){ops.tab=t;opsRender();if(ops.status==='idle')opsRefresh()}
function opsSelect(k,values,v){return '<label>'+opsLabels[k]+'<select name="'+k+'">'+values.map(x=>'<option value="'+esc(x)+'" '+(x===v?'selected':'')+'>'+opsName(x)+'</option>').join('')+'</select></label>'}
function opsSave(){const d=new FormData($('opsForm')),v={};for(const k of Object.keys(ops.options))v[k]=typeof ops.options[k][0]==='boolean'?d.has(k):d.get(k);opsAction('profile',{values:v,expectedVersion:ops.profile.version,requestId:opsId()})}
function opsRecordView(pg){if(ops.profile?.values.activityConsent)opsApi('activity',{page:pg,requestId:opsId()}).catch(()=>{})}
function opsOrder(){const d=$('opsOffer').value.split(':');opsAction('order',{sku:d[0],cycle:d[1],requestId:opsId()})}
function opsVerify(id,scenario){opsAction('order/'+id+'/verify',{scenario})}
function opsDecision(){opsAction('decision',{choice:$('opsChoice').value,sourceVersion:$('opsSource').value,requestId:opsId()})}
function opsMove(n){if(ops.busy)return;if(n<0){if(ops.pageIndex===0)return;ops.pageIndex--}else{const next=ops.history?.next;if(!next||!Object.values(next).some(x=>x!==null))return;ops.cursors=ops.cursors.slice(0,ops.pageIndex+1);ops.cursors.push(Object.fromEntries(Object.entries(next).map(([k,v])=>[k,v??'end'])));ops.pageIndex++}opsRefresh()}
function opsExport(){const u=URL.createObjectURL(new Blob([JSON.stringify(ops.history,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='investment-02-history-page.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
function opsPage(){
 const tabs='<div class="seg">'+[['profile','پروفایل پایدار'],['history','سوابق و فعالیت'],['payments','پرداخت آزمایشی'],['proof','ظرفیت و امنیت']].map(([k,t])=>btn(t,"opsTab('"+k+"')",ops.tab===k?'primary':'outline')).join('')+'</div>';
 let body='';
 if(ops.tab==='proof'){body=grid(kpi('کاربران فعال آزمون محلی','۱٬۰۰۰','هر ۱٬۰۰۰ مسیر کامل شد')+kpi('درخواست‌های سنجش‌شده','۶٬۲۰۰','در هر آزمون؛ بدون خطای HTTP')+kpi('پذیرش نهایی','مسدود','جهش هم‌زمان هنوز کند است'),'cols3')+card('شواهد کارایی نسخه ۱',table(['آزمون','p95 (ms)','p99 (ms)','خطا','پذیرش محدوده نمونه'],[['جهش اولیه','۴٬۰۵۵','۵٬۴۴۰','۰','رد'],['جهش مجدد','۴٬۰۸۵','۵٬۱۴۳','۰','رد'],['جهش اتصال آماده','۳٬۱۸۰','۴٬۱۴۳','۰','رد'],['کاربران با فاصله زمانی','۴٫۵۹','۱۲٫۲۰','۰','موفق محلی']])+note('آزمون فاصله‌دار ۱٬۰۰۰ مسیر فعال داشت و حداکثر ۲۷ درخواست هم‌زمان در پرواز؛ آزمون کوتاه و مصنوعی، نه ظرفیت محیط عملیاتی. معیار ۵۰۰/۱۵۰۰ میلی‌ثانیه در سه آزمون جهش پاس نشده است.',true))+card('کنترل‌های عملیاتی',table(['کنترل','وضعیت'],[['هویت و جداسازی داده','نشست ساختگی + آزمون محلی'],['ثبت نسخه و سوابق','SQLite فایل‌محور؛ ماندگاری آزموده‌شده'],['درگاه و رسید','شبیه‌ساز؛ بدون پول واقعی'],['PostgreSQL، IdP واقعی، تست نفوذ و ظرفیت تولید','دروازه پذیرش باز']])+note('هیچ داده واقعی، اطلاعات کارت بانکی و رمز وارد نکنید.'))}
 else if(ops.status!=='ready'){body=card('اتصال به سرویس',note(ops.status==='error'?'اتصال پایدار تأیید نشد: '+esc(ops.error)+'؛ هیچ اطلاعاتی به‌عنوان ذخیره‌شده نمایش داده نمی‌شود.':'در حال بررسی اتصال و هویت…',true)+btn('تلاش مجدد','opsRefresh()'))}
 else if(ops.tab==='profile'){let p=ops.profile;body=grid(card('شناخت سرمایه‌گذار','<form id="opsForm"><div class="formgrid">'+Object.entries(ops.options).filter(([k,a])=>typeof a[0]!=='boolean').map(([k,a])=>opsSelect(k,a,p.values[k])).join('')+'</div>'+['researchConsent','activityConsent'].map(k=>'<label class="row"><input type="checkbox" name="'+k+'" '+(p.values[k]?'checked':'')+'>'+opsLabels[k]+' (اختیاری)</label>').join('')+'</form>'+btn('ذخیره نسخه جدید','opsSave()')+note('نسخه فعلی: '+f(p.version)+' · '+opsDate(p.createdAt)+'؛ مقادیر ساختگی و خوداظهاری، نه تعیین صلاحیت سرمایه‌گذاری.'),'B1')+card('شناسه و حریم خصوصی',chip('هویت ساختگی با نشست محلی')+note('شناسه داخلی مستعار؛ اطلاعات شناسنامه‌ای، بانکی، رمز و کد ملی دریافت نمی‌شوند.')+note('رضایت بازدید جدا از ثبت ضروری تغییر پروفایل، تصمیم و پرداخت است. تاریخچه نسخه‌ای حفظ می‌شود.')+btn('سوابق','opsTab(\'history\')'),'B1'),'cols2')}
 else if(ops.tab==='history'){const h=ops.history;body=grid(card('ثبت تصمیم پایدار','<label>تصمیم<select id="opsChoice"><option value="review">بررسی مجدد</option><option value="no-action">عدم اقدام</option></select></label><label>نسخه شواهد<select id="opsSource"><option value="initial">اولیه</option><option value="corrected">اصلاحی</option></select></label>'+btn('ثبت با نسخه پروفایل','opsDecision()')+note('مواجهه فرضی سمت سرور محاسبه و با نسخه پروفایل تثبیت می‌شود.'),'H1')+card('نسخه‌های پروفایل',table(['نسخه','زمان تهران','مقادیر'],h.profiles.map(p=>[f(p.version),opsDate(p.createdAt),'<details><summary>جزئیات</summary>'+Object.entries(p.values).map(([k,v])=>'<div>'+esc(opsLabels[k])+': '+(typeof v==='boolean'?(v?'بله':'خیر'):opsName(v))+'</div>').join('')+'</details>'])),'B1'),'cols2')+card('تصمیم‌های ثبت‌شده',table(['زمان','نسخه پروفایل','تصمیم','شواهد','مواجهه'],h.decisions.map(d=>[opsDate(d.created_at),f(d.profile_version),opsName(d.choice),opsName(d.source_version),pct(d.exposure_bp/100)])),'H1')+card('تاریخچه رضایت',table(['زمان تهران','نسخه پروفایل','هدف','رضایت','نسخه اطلاعیه'],(h.consents||[]).map(c=>[opsDate(c.createdAt),f(c.profileVersion),esc(c.purpose),c.granted?'بله':'خیر',esc(c.noticeVersion)])),'B1')+card('لاگ فعالیت و حسابرسی',table(['زمان تهران','رویداد','نتیجه','هدف','شناسه رهگیری'],h.events.map(e=>[opsDate(e.ts),esc(e.action),opsName(e.outcome),esc(e.target),esc(e.correlation)]))+row(btn('صفحه قبل','opsMove(-20)','outline')+btn('صفحه بعد','opsMove(20)','outline'),btn('خروجی JSON صفحه جاری','opsExport()'))+note('هر دسته حداکثر ۲۰ رکورد در صفحه؛ صفحه '+f(ops.pageIndex+1)+'.'),'Audit')}
 else if(ops.tab==='payments'){body=card('فاکتور خدمات نرم‌افزاری','<label>خدمت<select id="opsOffer"><option value="plus:month">Plus ماهانه — ۳۹۰٬۰۰۰ تومان</option><option value="plus:year">Plus سالانه — ۳٬۹۰۰٬۰۰۰ تومان</option><option value="pro:month">Pro ماهانه — ۸۹۰٬۰۰۰ تومان</option><option value="pro:year">Pro سالانه — ۸٬۹۰۰٬۰۰۰ تومان</option><option value="report:once">گزارش — ۱۴۹٬۰۰۰ تومان</option></select></label>'+btn('ایجاد سفارش آزمایشی','opsOrder()')+note('قیمت فرضی از سرور؛ بدون انتقال به بانک، دریافت پول، نگهداری سرمایه یا فعال‌سازی اشتراک واقعی.',true),'J1')+card('تاریخچه سفارش و تطبیق',table(['خدمت','ریال / تومان','وضعیت','رسید / آزمون'],ops.history.orders.map(o=>[esc(o.sku)+' / '+opsName(o.cycle),f(o.amountIRR)+' ریال / '+f(o.amountToman)+' تومان',opsName(o.status),o.status==='pending'?[['success','تأیید'],['mismatch','مغایرت'],['cancel','انصراف']].map(([k,t])=>btn(t,"opsVerify('"+esc(o.id)+"','"+k+"')",'outline')).join(' '):esc(o.receiptRef||'—')]))+note('تأیید مجدد وضعیت نهایی را تغییر نمی‌دهد. مغایرت به بررسی ارجاع می‌شود.'),'J1')}
 return page('عملیات، حساب و امنیت','پروفایل نسخه‌ای، سوابق، پرداخت و شواهد عملیاتی یکپارچه',tabs+(ops.busy?note('در حال ارتباط با سرویس…'):'')+(ops.error&&ops.status==='ready'?note('عملیات ناموفق: '+esc(ops.error)+'؛ در صورت تعارض ابتدا بازیابی کنید.',true):'')+body,btn('بازیابی از سرور','opsRefresh()','outline'))
}


// Durable portfolio ledger: independent from the historical V4 visual illustration.
let ledger={data:null,source:'initial',busy:false,error:'',before:null};
function ledgerReset(){ledger={data:null,source:'initial',busy:false,error:'',before:null}}
const ledgerLabels={deposit:'واریز فرضی',withdraw:'برداشت فرضی',transfer:'انتقال داخلی',buy:'ثبت خرید فرضی',sell:'ثبت فروش فرضی'};
function ledgerRial(n){return n===null?'نامعلوم':f(n)+' ریال ('+f(n/10)+' تومان)'}
function ledgerRender(){if(s.page==='portfolio')render()}
async function ledgerRefresh(before=null){
 const state=ledger;if(state.busy||!localActor)return;
 state.busy=true;state.error='';ledgerRender();
 try{
  const path='portfolio/ledger?sourceVersion='+encodeURIComponent(state.source)+(before?'&before='+before:'');
  state.data=await opsApi(path);state.before=before;
 }catch(e){state.data=null;state.error=e.message}
 finally{state.busy=false;if(ledger===state)ledgerRender()}
}
function ledgerSource(v){if(ledger.busy)return;ledger.source=v;ledger.data=null;ledgerRefresh()}
function ledgerKind(v){
 const trade=['buy','sell'].includes(v),transfer=v==='transfer';
 $('ledgerTrade').hidden=!trade;$('ledgerCash').hidden=trade;$('ledgerTarget').hidden=!transfer;
}
async function ledgerSubmit(){
 const state=ledger;if(state.busy||!state.data||!localActor)return;
 const kind=$('ledgerKind').value;
 const value=id=>{const x=$(id).value;return /^[0-9]+$/.test(x)?Number(x):NaN};
 const body={requestId:opsId(),expectedVersion:state.data.version,kind,account:$('ledgerAccount').value};
 if(['buy','sell'].includes(kind))Object.assign(body,{symbol:$('ledgerSymbol').value,quantity:value('ledgerQuantity'),unitPriceIRR:value('ledgerPrice'),feeIRR:value('ledgerFee')});
 else{body.amountIRR=value('ledgerAmount');if(kind==='transfer')body.targetAccount=$('ledgerTo').value}
 if(Object.values(body).some(v=>typeof v==='number'&&!Number.isSafeInteger(v))){state.error='مقادیر عدد صحیح معتبر لازم است.';ledgerRender();return}
 state.busy=true;state.error='';ledgerRender();
 try{
  await opsApi('portfolio/ledger',body);
  state.data=await opsApi('portfolio/ledger?sourceVersion='+encodeURIComponent(state.source));state.before=null;
  if(ledger===state)toast('رویداد ساختگی در دفتر ذخیره شد؛ معامله یا انتقال واقعی نیست.')
 }catch(e){state.data=null;state.error=e.message}
 finally{state.busy=false;if(ledger===state)ledgerRender()}
}
function ledgerPanel(){
 const d=ledger.data,t=d?.total,p=t?.positions;
 let content=note('دفتر مستقل پایدار؛ فقط اعداد و نمادهای آزمایشی. قیمت ثابت منبع مصنوعی، نه بازار زنده. واریز و خرید صرفاً ثبت دفتر است؛ هیچ پول یا سفارشی ارسال نمی‌شود.',true);
 if(ledger.error)content+=note('عملیات انجام نشد: '+esc(ledger.error)+'؛ ابتدا بازیابی کنید.',true);
 if(!d)return card('دفتر عملیاتی دارایی',content+btn(ledger.busy?'در حال بازیابی…':'بارگیری دفتر','ledgerRefresh()'),'C1 · C3 · C4 · D1 · D2');
 const source='<label>نسخه قیمت نمونه<select onchange="ledgerSource(this.value)">'+[['initial','اولیه'],['corrected','اصلاحیه'],['stale','داده کهنه؛ عدم ارزیابی']].map(([v,n])=>'<option value="'+v+'" '+(ledger.source===v?'selected':'')+'>'+n+'</option>').join('')+'</select></label>';
 const box=grid(kpi('مانده نقد',ledgerRial(t.cashIRR),'دو حساب نمونه')+kpi('خالص ارزش',ledgerRial(t.navIRR),'منبع آزمایشی')+kpi('سود از شروع دفتر',ledgerRial(t.profitIRR),'ارزش خالص منهای جریان خارجی')+kpi('تمرکز بزرگ‌ترین نماد',t.largestPositionBP===null?'نامعلوم':pct(t.largestPositionBP/100),'سهم ارزش از کل دارایی، شامل نقد'),'cols4');
 const form='<div class="formgrid"><label>حساب<select id="ledgerAccount"><option>A</option><option>B</option></select></label><label>نوع رویداد<select id="ledgerKind" onchange="ledgerKind(this.value)">'+Object.entries(ledgerLabels).map(([v,n])=>'<option value="'+v+'">'+n+'</option>').join('')+'</select></label><div id="ledgerCash"><label>مبلغ ریال<input id="ledgerAmount" type="number" step="1" min="1" value="1000000"></label></div><div id="ledgerTarget" hidden><label>حساب مقصد<select id="ledgerTo"><option>B</option><option>A</option></select></label></div><div id="ledgerTrade" hidden><label>نماد<select id="ledgerSymbol"><option>EQ-DEMO</option><option>GOLD-DEMO</option><option>FIXED-DEMO</option></select></label><label>تعداد<input id="ledgerQuantity" type="number" min="1" step="1" value="10"></label><label>قیمت معامله ریال<input id="ledgerPrice" type="number" min="1" step="1" value="10000"></label><label>کارمزد ریال<input id="ledgerFee" type="number" min="0" step="1" value="1000"></label></div></div>';
 content+=source+note('نسخه دفتر: '+f(d.version)+' / ۵۰۰ · وضعیت قیمت: '+esc(d.source.quality)+' · زمان ثابت: '+opsDate(d.source.asOf))+box+
 table(['حساب','نقد','ارزش کل','جریان خارجی','خالص انتقال داخلی','سود/زیان'],d.accounts.map(a=>[a.id,ledgerRial(a.cashIRR),ledgerRial(a.navIRR),ledgerRial(a.netExternalIRR),ledgerRial(a.netTransfersIRR),ledgerRial(a.profitIRR)]))+
 table(['دارایی','تعداد','بهای FIFO باقیمانده','قیمت نمونه','ارزش','وزن','سود تحقق‌نیافته'],p.map(x=>[esc(x.name),f(x.quantity),ledgerRial(x.costIRR),ledgerRial(x.quoteIRR),ledgerRial(x.valueIRR),x.weightBP===null?'نامعلوم':pct(x.weightBP/100),ledgerRial(x.unrealizedIRR)]))+
 note('سود تحقق‌یافته کل: '+ledgerRial(t.realizedIRR)+' · سود تحقق‌نیافته کل: '+ledgerRial(t.unrealizedIRR)+' · بازده زمان‌وزن / پول‌وزن و داده واقعی در این گام پیاده نشده‌اند.')+
 (ledger.busy?note('در حال ارتباط با سرور…'):form+btn('ذخیره رویداد ساختگی','ledgerSubmit()')+' '+btn('بازیابی دفتر','ledgerRefresh()','outline'))+
 table(['ردیف','نوع','حساب','جزئیات','زمان تهران','رهگیری'],d.events.map(e=>[f(e.seq),ledgerLabels[e.kind],esc(e.account),e.symbol?esc(e.symbol)+' × '+f(e.quantity)+' / '+ledgerRial(e.unitPriceIRR)+' / کارمزد '+ledgerRial(e.feeIRR):ledgerRial(e.amountIRR)+(e.targetAccount?' ← '+esc(e.targetAccount):''),opsDate(e.createdAt),esc(e.correlation)]))+
 (ledger.before?btn('جدیدترین رویدادها','ledgerRefresh()','outline'):'')+(d.nextBefore?btn('رویدادهای قدیمی‌تر','ledgerRefresh('+d.nextBefore+')','outline'):'');
 return card('دفتر عملیاتی دارایی',content,'C1 · C3 · C4 · D1 · D2');
}
