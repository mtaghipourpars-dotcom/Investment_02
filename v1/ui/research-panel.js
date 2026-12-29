// Actual authenticated HTTP research; always synthetic. DOM textContent only; no external data.
(()=>{
 const view=document.getElementById('view');if(!view)return;
 function mount(){if(typeof s==='undefined'||s.page!=='research'||view.querySelector('#server-research-panel'))return;
 const panel=document.createElement('section');panel.id='server-research-panel';panel.className='card';
 const h=document.createElement('h2');h.textContent='تحلیل صندوق در سرور · داده ثابت آزمایشی';panel.append(h);
 const hint=document.createElement('p');hint.textContent='در این آزمایش، نسخه اولیه و اصلاحی، حباب NAV، پوشش ترکیب و نتیجه غربال از API محاسبه می‌شوند؛ هیچ مقدار زنده نیست.';panel.append(hint);
 const controls=document.createElement('div');controls.className='formgrid';panel.append(controls);
 function field(label,options){const l=document.createElement('label');l.textContent=label;const select=document.createElement('select');for(const [v,t] of options){const o=document.createElement('option');o.value=v;o.textContent=t;select.append(o)}l.append(select);controls.append(l);return select;}
 const cutoff=field('نسخه قابل مشاهده',[['2026-12-02T10:00:00Z','پیش از اصلاحیه'],['2026-12-04T10:00:00Z','پس از اصلاحیه']]);
 const weights=field('وزن الف و ب',[['3000,2000','۳۰٪ و ۲۰٪ (۵۰٪ تخصیص نیافته)'],['5000,5000','۵۰٪ و ۵۰٪'],['10000,0','۱۰۰٪ صندوق الف']]);
 const min=field('حداقل بازده تاریخی',[['500','۵٪'],['800','۸٪'],['1000','۱۰٪']]);
 const btn=document.createElement('button');btn.className='primary';btn.type='button';btn.textContent='محاسبه با سرور';panel.append(btn);
 const result=document.createElement('div');result.setAttribute('role','status');panel.append(result);
 function line(text){const p=document.createElement('p');p.textContent=text;result.append(p)}
 const pct=x=>x===null?'نامعلوم':new Intl.NumberFormat('fa-IR',{maximumFractionDigits:2}).format(x)+'٪';
 btn.addEventListener('click',async()=>{btn.disabled=true;for(const c of [cutoff,weights,min])c.disabled=true;result.replaceChildren();line('در حال محاسبه…');try{
 const a=await opsApi('research/funds?'+new URLSearchParams({knownAt:cutoff.value}));const [wa,wb]=weights.value.split(',').map(Number);
 const b=await opsApi('research/scenario',{asOf:a.asOf,knownAt:a.knownAt,weights:[{id:'F-A',weightBps:wa},{id:'F-B',weightBps:wb}],minReturnBps:Number(min.value),maxDrawdownBps:1000});
 if(!panel.isConnected)return;result.replaceChildren();for(const f of a.funds){const state=b.screening.find(x=>x.id===f.id)?.state;line(f.label+' — نسخه '+f.version+' | حباب '+pct(f.premiumPct)+' | غربال: '+({MATCH:'مطابق',NO_MATCH:'نامطابق',UNKNOWN:'نامعلوم'}[state]||'نامعلوم'));}
 line('زمان مؤثر (تهران): '+new Date(a.asOf).toLocaleString('fa-IR',{timeZone:'Asia/Tehran'})+' · زمان قابل مشاهده: '+new Date(a.knownAt).toLocaleString('fa-IR',{timeZone:'Asia/Tehran'}));
 line('وزن نسبی از بخش تخصیص‌یافته: '+b.coverage.relativeWeights.map(w=>w.id+' '+pct(w.pct)).join(' · '));
 line('تخصیص نیافته: '+pct(b.coverage.unallocatedBps/100)+' · ترکیب نامعلوم: '+pct(b.coverage.unknownCompositionBps/100)+' · مواجهه شناخته‌شده با سهم نمونه: '+pct(b.coverage.knownTargetExposureBps/100));
 line('مقایسه: '+(b.comparison.status==='COMPARABLE_SYNTHETIC'?'هم‌گروه و هم‌دوره':'ترکیب گروه یا داده ناقص')+'؛ نتیجه فرضی ذخیره نشده است.');
 }catch{if(panel.isConnected){result.replaceChildren();line('محاسبه انجام نشد. نشست یا ورودی را بررسی کنید.')}}finally{btn.disabled=false;for(const c of [cutoff,weights,min])c.disabled=false}});
 view.prepend(panel);
 }
 new MutationObserver(mount).observe(view,{childList:true});mount();
})();
