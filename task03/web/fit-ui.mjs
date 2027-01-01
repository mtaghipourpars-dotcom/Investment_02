import {evaluateFit,fixtureMetadata,integerInput,tomanInput,referencePatterns,outlook} from './fit-model.mjs';
import {emptyProfile,validateProfile,captureAssessment,personalLimit,profileDimensions} from './assessment-model.mjs';
const $=id=>document.getElementById(id);
const fmt=new Intl.NumberFormat('fa-IR',{maximumFractionDigits:2});
const n=v=>fmt.format(v);
const money=v=>{if(v===null||v===undefined)return 'نامعلوم';const a=v<0n?-v:v;return (v<0n?'−':'')+fmt.format(a/10n)+(a%10n?'٫'+fmt.format(a%10n):'')+' تومان'};
const el=(tag,parent,value,cls)=>{const a=document.createElement(tag);if(value!==undefined)a.textContent=value;if(cls)a.className=cls;parent.append(a);return a};
const text=(id,value)=>$(id).textContent=value;
const reset=id=>{$(id).replaceChildren();return $(id)};
let summary=null,metadata=Object.create(null),profile=emptyProfile(),revision=0;
const val=id=>$(id).value;
const groupTitles={fixed:'نقد و درآمد ثابت',gold:'طلا و سکه',fx:'ارز',equity:'سهام',other:'سایر / نامشخص'};
function render(){
 const f=evaluateFit(summary,metadata,profile);
 const own=reset('owned-summary'),ex=reset('fit-exposure'),steps=reset('liq-steps'),gaps=reset('fit-gaps');text('fit-readiness','داده کافی در دسترس نیست.');
 if(!f.buckets){for(const id of ['liq-result','stress-result','fit-quality','goal-result'])text(id,'نامعلوم');for(const id of ['liq-info','stress-info','fit-quality-info','goal-info'])text(id,'');$('goal-progress').hidden=true;text('fit-lead','برای ارزیابی توصیفی، ابتدا داده نمونه لازم است.');text('fit-home-summary','اطلاعات کافی برای بررسی تناسب در دسترس نیست.');return}
 for(const [label,v] of [['دارایی شخصی معلوم',f.ownedKnown],['قابل سرمایه‌گذاری معلوم',f.buckets.investable],['مصرفی و مقید',f.buckets.consumptive+f.buckets.restricted],['طبقه‌بندی نامعلوم',f.buckets.unclassified],['امانی / خارج از ثروت',f.buckets.excluded],['خالص ثروت',f.netWorth]]){const box=el('div',own,undefined,'mini-stat');el('small',box,label);el('strong',box,money(v))}
 const statuses={UNKNOWN:'تعهدات نامعلوم',NOT_APPLICABLE:'تعهد ثبت‌شده‌ای نیست',GAP:'کسری برآوردی',OBSERVED_GAP:'کسری نسبت به وجه معلوم',COVERED:'پوشش در نمونه کامل است',PARTIAL:'پوشش هنوز کامل تأیید نشده'};
 text('liq-result',statuses[f.liquid.state]);
 text('liq-info',f.liquid.first===null||f.liquid.first===undefined?'فقط عوایدی که تا موعد مشخص در دسترس‌اند لحاظ می‌شوند.':'اولین موعد کسری: ماه '+n(f.liquid.first)+'؛ منابع نامعلوم ممکن است نتیجه را تغییر دهند.');
 for(const s of f.liquid.steps){const row=el('div',steps,undefined,'timeline-row');el('strong',row,'ماه '+n(s.month)+' · '+money(s.gap)+' کسری نسبت به وجه معلوم');const bar=el('progress',row);bar.max=100;bar.value=s.coverage??0;bar.setAttribute('aria-label','پوشش تعهد تا ماه '+n(s.month));el('small',row,'تعهد تجمعی: '+money(s.need)+' | وجه معلوم: '+money(s.available))}
 text('stress-result',f.stress.loss===undefined?'اطلاعات کافی نیست':money(f.stress.loss)+' کاهش فرضی');
 text('stress-info',f.stress.reason+(f.stress.lossPct===undefined?'':' ('+n(f.stress.lossPct)+'٪). '+(f.stress.state==='GAP'?'بیشتر از ظرفیت مالی ثبت‌شده.':f.stress.state==='WITHIN_SCENARIO'?'در این مثال از ظرفیت ثبت‌شده بیشتر نیست.':'ظرفیت مالی ثبت نشده است.')+' اثر فرضی جهش ۳۰٪ دلار بر موجودی ریالی: '+money(f.stress.rialLag)+' کاهش معادل دلاری، بیان‌شده به ارزش پایه تومان.'));
 if(f.buckets.investable===0n)el('p',ex,'ترکیب معلوم قابل نمایش نیست.','caption');else for(const [k,v] of Object.entries(f.exposure)){const row=el('div',ex,undefined,'exposure-row');const pct=Number(v*10000n/f.buckets.investable)/100;el('span',row,groupTitles[k]+' · '+n(pct)+'٪');const b=el('progress',row);b.max=100;b.value=pct;b.setAttribute('aria-label',groupTitles[k]);}
 text('fit-quality',n(f.knownCount)+' از '+n(f.totalCount)+' دارایی ارزش معلوم دارد');
 text('fit-quality-info',(f.qualityOK?'وضعیت نرخ نمونه قابل استفاده برای پژوهش.':'وضعیت نرخ برای نتیجه کامل کافی نیست.')+' سهم برآوردی/با تأخیر از ارزش معلوم: '+(f.uncertainShare===null?'نامعلوم':n(f.uncertainShare)+'٪')+'؛ دسترسی بورسی: '+(profile.access||'نامعلوم')+(f.unknownInvestable?'؛ مالکیت، محدودیت یا قیمت برخی دارایی‌ها هنوز نامعلوم است.':''));
 $('goal-progress').hidden=!f.goal;text('goal-result',f.goal?n(f.goal.percent)+'٪':'نامعلوم');
 if(f.goal){$('goal-progress').value=Math.min(100,f.goal.percent);text('goal-info',(f.goal.basis==='AFTER_DECLARED_OBLIGATIONS_AND_KNOWN_RESERVATIONS'?'ارزش معادل قابل تخصیص پس از تعهدات و مبالغ کنارگذاشته‌شده: ':'ارزش معادل قابل تخصیص پیش از تعهدات نامعلوم: ')+n(f.goal.equivalent)+' از هدف '+n(f.goal.target)+' '+({toman:'تومان',usd:'دلار',gold:'گرم طلا'}[f.goal.unit]));}else text('goal-info','هدف، مالکیت و نرخ معتبر نمونه باید مشخص باشند.');
 const lead=f.liquid.state==='GAP'||f.liquid.state==='OBSERVED_GAP'?statuses[f.liquid.state]+'؛ جزئیات موعد را ببینید.':f.stress.state==='GAP'?'کاهش ارزش در مثال از ظرفیت مالی ثبت‌شده بیشتر است.':f.unknownInvestable?'ابتدا طبقه‌بندی دارایی‌ها را کامل کنید.':'چهار محور را جداگانه بررسی کنید؛ امتیاز کلی یا پیشنهاد شخصی نداریم.';
 text('fit-lead',lead);text('fit-home-summary',lead);
 const labels={OWNERSHIP_OR_SCOPE:'سهم مالکیت و محدودیت دارایی',MARKET_QUALITY:'نرخ معتبر در همه دارایی‌های قابل تخصیص',CAPACITY:'توان تحمل افت از نظر مالی',DEBT:'مانده بدهی',OBLIGATIONS:'موعد پرداخت‌ها',GOAL:'مقدار و واحد هدف',HORIZON:'افق زمانی',ACCESS:'دسترسی به ابزار سرمایه‌گذاری'};
 text('fit-readiness',f.readiness.gaps.length?'برخی ورودی‌ها هنوز نامشخص‌اند. تکمیل جزئیات اختیاری است.':'ورودی‌های پایه این نمونه مشخص‌اند؛ ترکیب هدف شخصی همچنان مجاز نیست.');
 for(const g of f.readiness.gaps)el('li',gaps,labels[g]||g);
 el('li',gaps,'فعال‌سازی ترکیب هدف نیازمند پذیرش داده، روش، حقوق و امنیت مستقل است.');
}
function options(parent,caption,values,current,valueChange){const wrap=el('label',parent,caption,'meta-field'),s=el('select',wrap);for(const [v,label] of values){const o=el('option',s,label);o.value=v;}s.value=current??'';s.addEventListener('change',()=>valueChange(s.value));return s}
function renderMeta(){
 const root=reset('meta-rows');if(!summary)return;
 for(const h of summary.portfolio.holdings){
  const m=Object.hasOwn(metadata,h.holding_id)?metadata[h.holding_id]:(metadata[h.holding_id]={});
  const row=el('div',root,undefined,'meta-row');el('strong',row,h.label+' · '+(h.value_irr===null?'نامعلوم':money(BigInt(h.value_irr))));
  const fields=el('div',row,undefined,'fit-form-grid');
  const update=(k,v)=>{m[k]=v;if(k==='ownership'){m.shareBp=10000;m.proceeds=null;m.availableMonth=null;renderMeta()}render()};
  options(fields,'مالکیت',[['','نامعلوم'],['owned','تمام یا بخشی متعلق به من'],['fiduciary','امانی / متعلق به غیر']],m.ownership,v=>update('ownership',v));
  options(fields,'هدف دارایی',[['','نامعلوم'],['investable','قابل سرمایه‌گذاری'],['consumptive','مصرفی'],['restricted','اختصاص‌یافته به تعهد']],m.purpose,v=>update('purpose',v));
  options(fields,'محدودیت',[['','نامعلوم'],['free','بدون محدودیت اعلام‌شده'],['restricted','در رهن / مقید']],m.restriction,v=>update('restriction',v));
  const shareLabel=el('label',fields,'سهم من از مبلغ ثبت‌شده (٪)','meta-field'),share=el('input',shareLabel);share.inputMode='numeric';share.maxLength=3;share.value=String((m.shareBp??10000)/100);share.disabled=m.ownership!=='owned';
  const monthLabel=el('label',fields,'ماه دسترسی به خالص وجه','meta-field'),month=el('input',monthLabel);month.inputMode='numeric';month.maxLength=3;month.value=m.availableMonth??'';
  const proceedsLabel=el('label',fields,'خالص دریافتی فرضی (تومان)','meta-field'),proceeds=el('input',proceedsLabel);proceeds.inputMode='numeric';proceeds.maxLength=16;proceeds.value=m.proceeds==null?'':String(m.proceeds/10);
  const save=el('button',fields,'ثبت سهم و فرض دسترسی','outline');save.type='button';const error=el('small',row,undefined,'caption');
  save.addEventListener('click',()=>{try{const mo=integerInput(month.value,120),pr=tomanInput(proceeds.value),pct=integerInput(share.value,100);if(pct===null||pct===0||m.ownership!=='owned'&&pct!==100)throw Error();const bp=pct*100,limit=personalLimit(h,{...m,shareBp:bp});if((mo===null)!==(pr===null)||pr!==null&&(limit===null||pr>limit))throw Error();m.shareBp=bp;m.availableMonth=mo;m.proceeds=pr;error.textContent='فرض دسترسی ثبت شد.';render()}catch{error.textContent='سهم ۱ تا ۱۰۰٪ و مبلغ کمتر یا مساوی سهم معلوم شما لازم است.'}});
 }
}
document.addEventListener('sarang-summary',e=>{
 const prior=summary?.portfolio?.holdings??[];summary=e.detail;
 // Drop metadata if a holding ID is removed or its instrument/quantity/value has changed.
 for(const id of Object.keys(metadata)){const before=prior.find(x=>x.holding_id===id),after=summary.portfolio.holdings.find(x=>x.holding_id===id);if(!after||before&&(before.asset_type!==after.asset_type||before.instrument_id!==after.instrument_id))delete metadata[id];else if(before&&(before.quantity!==after.quantity||before.value_irr!==after.value_irr)){if(after.instrument_id){metadata[id].proceeds=null;metadata[id].availableMonth=null}else delete metadata[id]}}
 renderMeta();render()
});
document.addEventListener('sarang-summary-error',()=>{summary=null;metadata=Object.create(null);renderMeta();render()});
$('asset-assume-example').addEventListener('click',()=>{if(summary){metadata=fixtureMetadata(summary.portfolio.holdings);renderMeta();render()}});
$('fp-ob').addEventListener('change',()=>{$('fp-ob-fields').hidden=val('fp-ob')!=='has'});
function readProfile(){
 const o=val('fp-ob');let obligations=o==='none'?[]:null;
 if(o==='has'){obligations=[];for(const i of [1,2]){const a=tomanInput(val('fp-o'+i)),m=integerInput(val('fp-m'+i),120);if(a===null&&m===null&&i===2)continue;if(a===null||m===null||a===0)throw Error();obligations.push({amount:a,month:m})}}
 const p={horizon:val('fp-horizon'),obligations,access:val('fp-access'),goalUnit:val('fp-unit'),goalAmount:integerInput(val('fp-goal')),debt:tomanInput(val('fp-debt')),capacity:integerInput(val('fp-capacity'),100),tolerance:val('fp-tolerance'),knowledge:val('fp-knowledge'),behavior:val('fp-behavior'),income:val('fp-income')};
 if((p.goalUnit==='')!==(p.goalAmount===null)||p.goalAmount===0)throw Error();return validateProfile(p)
}
$('fit-profile-form').addEventListener('submit',e=>{e.preventDefault();try{profile=readProfile();revision++;text('fp-status','شرایط فرضی ثبت شد · بازبینی '+n(revision));render();renderProfileAxes()}catch{text('fp-status','مقدار یا واحد نامعتبر است؛ نتیجه قبلی حفظ شد.')}});
$('fit-profile-form').addEventListener('reset',()=>{profile=emptyProfile();revision++;text('fp-status','پاسخ‌های موقت پاک شدند.');$('fp-ob-fields').hidden=true;render();renderProfileAxes()});
$('fit-load-example').addEventListener('click',()=>{
 for(const [id,value] of Object.entries({'fp-horizon':'medium','fp-ob':'has','fp-access':'ندارم','fp-o1':'۱۵۰۰۰۰۰۰۰','fp-m1':'۳','fp-o2':'۱۲۰۰۰۰۰۰۰','fp-m2':'۶','fp-unit':'toman','fp-goal':'۵۰۰۰۰۰۰۰۰','fp-capacity':'۲۲','fp-debt':'۰','fp-tolerance':'به شرایط و دلیل افت بستگی دارد','fp-knowledge':'مفاهیم پایه را می‌دانم','fp-behavior':'هفتگی یا ماهانه','fp-income':'تا حدی پایدار'}))$(id).value=value;
 $('fp-ob-fields').hidden=false;profile=readProfile();revision++;if(summary){metadata=fixtureMetadata(summary.portfolio.holdings);renderMeta()}text('fp-status','شرایط و طبقه‌بندی فرضی نمونه بارگذاری شد.');render();renderProfileAxes();
});
function renderProfileAxes(){
 const d=profileDimensions(profile),root=reset('profile-axes');
 const fields=[['توان تحمل افت',d.capacity==='UNKNOWN'?'هنوز مشخص نیست':n(Number(d.capacity))+'٪'],['واکنش به افت',d.tolerance],['آشنایی مالی',d.knowledge],['عادت بررسی سرمایه',d.behavior],['دسترسی بورس',d.access]];
 for(const [label,value] of fields){const box=el('div',root,undefined,'mini-stat');el('small',box,label);el('strong',box,value==='UNKNOWN'?'هنوز مشخص نیست':value)}
}
export function captureDraft(){if(JSON.stringify(readProfile())!==JSON.stringify(profile))throw Error("submit profile before saving");return captureAssessment(summary,metadata,profile)}
export function clearDraft(){profile=emptyProfile();metadata=Object.create(null);$('fit-profile-form').reset();renderMeta();render();renderProfileAxes()}
renderProfileAxes();
const colors=['#3978bb','#c79a39','#22978b','#8174ba'];
const patterns=reset('patterns');referencePatterns.forEach((weights,i)=>{
 const row=el('div',patterns,undefined,'pattern-row'),title=el('strong',row,'الگوی '+n(i+1));
 const chart=el('canvas',row);chart.width=600;chart.height=30;chart.setAttribute('role','img');chart.setAttribute('aria-label',weights.map((w,j)=>Object.values(groupTitles)[j]+' '+n(w)+'٪').join('، '));
 const c=chart.getContext('2d');let left=0;weights.forEach((w,j)=>{if(!w)return;c.fillStyle=colors[j];c.fillRect(left,0,w*6,30);if(w>=10){c.fillStyle='#fff';c.font='bold 14px sans-serif';c.textAlign='center';c.fillText(n(w)+'٪',left+w*3,20)}left+=w*6});
 const b=el('button',row,'بررسی مثال','outline');b.type='button';b.addEventListener('click',()=>{$('out-pattern').value=String(i);drawOutlook()});
});
function drawOutlook(){
 const out=reset('out-results'),canvas=$('out-chart'),ctx=canvas.getContext('2d');ctx.clearRect(0,0,canvas.width,canvas.height);text('out-contrib','');text('out-error','');
 try{const initial=integerInput(val('out-start'),1000000),monthly=integerInput(val('out-monthly'),1000000),years=integerInput(val('out-years'),10),inflation=integerInput(val('out-inf'),100);
 if([initial,monthly,years,inflation].includes(null))throw Error();
 const rates=['fixed','gold','fx','equity'].map(k=>{const s=val('out-'+k);if(!s.trim())throw Error();return Number(s)});
 const r=outlook({initial,monthly,years,rates,weights:referencePatterns[Number(val('out-pattern'))],inflation}),unit=val('out-real');
 const titles=['پایین‌تر','پایه','بالاتر'],lineColors=['#71849c','#168576','#ba9140'];
 r.paths.forEach((p,i)=>{const b=el('div',out,undefined,'mini-stat');el('small',b,titles[i]+' · نرخ '+n(p.annual)+'٪');el('strong',b,n(p.points.at(-1)[unit])+' میلیون تومان')});
 text('out-contrib','جمع آورده اسمی: '+n(r.contributed)+' میلیون تومان. در حالت قدرت خرید امروز، تمام جریان‌های آینده با تورم فرضی تنزیل شده‌اند.');
 const max=Math.max(1,...r.paths.flatMap(p=>p.points.map(q=>q[unit]))),W=canvas.width,H=canvas.height,pad=45;
 ctx.font='15px sans-serif';ctx.fillStyle='#71849c';ctx.strokeStyle='#a1acae';
 for(let i=0;i<=4;i++){const y=H-pad-(H-2*pad)*i/4;ctx.beginPath();ctx.moveTo(pad,y);ctx.lineTo(W-pad,y);ctx.stroke();ctx.fillText(n(max*i/4),4,y-5)}
 for(let i=0;i<=years;i++){const x=pad+(W-2*pad)*i/years;ctx.fillText(n(i),x,H-12)}
 r.paths.forEach((p,i)=>{ctx.beginPath();ctx.strokeStyle=lineColors[i];ctx.lineWidth=4;p.points.forEach((q,j)=>{const x=pad+(W-2*pad)*j/years,y=H-pad-(H-2*pad)*q[unit]/max;j?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.stroke()});
 canvas.hidden=false;
 }catch{text('out-error','ورودی مثال معتبر نیست.');canvas.hidden=true}
}
$('outlook-form').addEventListener('submit',e=>{e.preventDefault();drawOutlook()});$('out-real').addEventListener('change',drawOutlook);
drawOutlook();render();

export function restoreLedgerProfile(a){
 if(!a||!summary)return;
 try{
  profile=validateProfile(structuredClone(a.profile));metadata=Object.create(null);
  const fields={'fp-horizon':profile.horizon,'fp-access':profile.access,'fp-unit':profile.goalUnit,'fp-goal':profile.goalAmount??'','fp-debt':profile.debt===null?'':String(profile.debt/10),'fp-capacity':profile.capacity??'','fp-tolerance':profile.tolerance,'fp-knowledge':profile.knowledge,'fp-behavior':profile.behavior,'fp-income':profile.income,'fp-ob':profile.obligations===null?'':profile.obligations.length?'has':'none'};
  for(let i=1;i<=2;i++){const o=profile.obligations?.[i-1];fields['fp-o'+i]=o?String(o.amount/10):'';fields['fp-m'+i]=o?String(o.month):''}
  for(const [id,value] of Object.entries(fields))$(id).value=String(value);
  $('fp-ob-fields').hidden=fields['fp-ob']!=='has';
  for(const {id,...m} of a.metadata??[]){const current=summary.portfolio.holdings.find(h=>h.holding_id===id),old=a.summary?.portfolio?.holdings?.find(h=>h.holding_id===id);if(!current||!old||current.asset_type!==old.asset_type)continue;
   if(current.quantity!==old.quantity||current.value_irr!==old.value_irr){m.proceeds=null;m.availableMonth=null}
   metadata[id]=m;
  }
  revision++;text('fp-status','پروفایل ثبت‌شده پرونده بازیابی شد؛ فرض‌های نقدشوندگی تغییرکرده نیازمند بررسی مجدد هستند.');renderMeta();render();renderProfileAxes();
 }catch{clearDraft()}
}
