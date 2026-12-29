'use strict';
// J1 commercial offer hypotheses. No payment, authentication, server authorization or external calls.
const OFFER_VERSION='IR-2026-12-28-candidate-01';
const OFFERS={
 free:{name:'پایه',monthly:0,portfolios:1,alerts:3,briefs:0,details:['یک سبد و نمای جامع پایه','مقایسه ساده صندوق‌ها و آموزش','هشدار کیفیت داده و خروجی اطلاعات خود']},
 plus:{name:'پلاس',monthly:390000,portfolios:3,alerts:15,briefs:10,details:['تحلیل یکپارچه چند سبد و اثر افشا','سناریوی ریسک، بازده و گزارش پیشرفته','پایش مستمر و مرور تصمیم‌ها']},
 pro:{name:'حرفه‌ای',monthly:890000,portfolios:10,alerts:60,briefs:40,details:['همه امکانات پلاس','تحقیق عمیق، بازپخش و ژورنال اهرمی','سهمیه بیشتر پژوهش و پایش']}
};
const REPORT={name:'گزارش تشخیصی یک‌باره',price:149000};
const PROTECTED=['history','export','quality','security','basic'];
function commercialInitial(){return {plan:'free',status:'free',cycle:'month',selectedCycle:'month',pending:null,events:[],trialUsed:false,report:false,interest:false,econ:{plus:700,pro:300,free:4000,annual:0,plusCost:110000,proCost:230000,freeCost:10000,fixed:100000000,acq:30000000,reports:0,reportCost:50000}}}
function priceOf(id,cycle){if(!Object.hasOwn(OFFERS,id)||!['month','year'].includes(cycle))return null;return OFFERS[id].monthly*(cycle==='year'?10:1)}
function activePlan(c){return ['active','trial','cancelled'].includes(c.status)?c.plan:'free'}
function effective(c){return OFFERS[activePlan(c)]}
function canUse(c,feature){if(PROTECTED.includes(feature))return true;let id=activePlan(c);if(feature==='advanced')return id==='plus'||id==='pro';if(feature==='research')return id==='plus'||id==='pro';if(feature==='deep')return id==='pro';if(feature==='report')return c.report||id!=='free';return false}
function beginOffer(c,id,cycle){if(!Object.hasOwn(OFFERS,id)||id==='free'||priceOf(id,cycle)===null||c.pending)return false;c.pending={id,cycle,amount:priceOf(id,cycle),offer:OFFER_VERSION};c.events.push('در انتظار تأیید پرداخت نمونه');return true}
function verifyMock(c){if(!c.pending)return false;const p=c.pending;c.plan=p.id;c.cycle=p.cycle;c.status='active';c.pending=null;c.events.push('فعال‌سازی آزمایشی '+OFFERS[c.plan].name);return true}
function failMock(c){if(!c.pending)return false;c.pending=null;c.events.push('پرداخت نمونه ناموفق؛ دسترسی قبلی بدون تغییر');return true}
function startTrial(c){if(c.trialUsed||c.status!=='free'||c.pending)return false;c.trialUsed=true;c.plan='plus';c.cycle='month';c.status='trial';c.events.push('شروع آزمایشی ۷ روزه پلاس');return true}
function cancelMock(c){if(!['active','trial'].includes(c.status)||c.pending)return false;c.status='cancelled';c.events.push('لغو تمدید؛ دسترسی تا پایان دوره');return true}
function expireMock(c){if(!['active','trial','cancelled'].includes(c.status)||c.pending)return false;c.status='expired';c.events.push('اتمام دوره؛ تاریخچه و خروجی محفوظ');return true}
function buyReportMock(c){if(c.report)return false;c.report=true;c.events.push('گزارش یک‌باره نمونه؛ مستقل از اشتراک');return true}
function economics(e){
 const vals=Object.values(e);if(!vals.every(v=>Number.isFinite(v)&&v>=0)||e.annual>100)return null;
 const annualFactor=1-e.annual/100/6,paid=e.plus+e.pro,monthly=(e.plus*OFFERS.plus.monthly+e.pro*OFFERS.pro.monthly)*annualFactor;
 const recurringCost=e.plus*e.plusCost+e.pro*e.proCost+e.free*e.freeCost,oneOff=e.reports*REPORT.price,oneOffCost=e.reports*e.reportCost;
 const gross=monthly+oneOff,contribution=gross-recurringCost-oneOffCost,net=contribution-e.fixed-e.acq,arppu=paid?monthly/paid:null;
 const unit=paid?(monthly-e.plus*e.plusCost-e.pro*e.proCost)/paid:null,breakEven=unit>0?Math.ceil(Math.max(0,e.fixed+e.acq+e.free*e.freeCost-(oneOff-oneOffCost))/unit):null;
 return {paid,monthly,oneOff,gross,recurringCost,oneOffCost,contribution,net,arppu,breakEven,margin:gross?contribution/gross*100:null,target:arppu>0?Math.ceil(1e9/arppu):null}
}
function toman(n){return f(n)+' تومان'}
function commercialStatus(c){return ({free:'پایه رایگان',active:'فعال (آزمایشی)',trial:'دوره آزمایشی ۷ روزه',cancelled:'لغو تمدید، فعال تا پایان دوره',expired:'منقضی؛ دسترسی پایه'})[c.status]}
function offerCard(id){
 const c=s.commercial,p=OFFERS[id],annual=c.selectedCycle==='year',current=activePlan(c)===id,amount=priceOf(id,c.selectedCycle);
 return '<article class="card plan-card '+(id==='plus'?'plan-highlight':'')+'">'+row('<h2>'+p.name+'</h2>',current?chip('طرح فعلی'):'')+'<div class="plan-price">'+(id==='free'?'رایگان':f(amount)+' <span class="unit">تومان</span>')+'</div><small>'+(id==='free'?'بدون پرداخت':annual?'برای ۱۲ ماه · معادل '+toman(amount/12)+' در ماه':'دوره یک‌ماهه')+'</small>'+(annual&&id!=='free'?'<small class="pos">معادل دو ماه تخفیف نسبت به پرداخت ماهانه</small>':'')+'<div class="line"></div><ul class="plan-list">'+p.details.map(t=>'<li>'+t+'</li>').join('')+'</ul><div class="plan-limits">'+row('تعداد سبد',f(p.portfolios))+row('قواعد پایش فعال',f(p.alerts))+row('اعتبار پژوهش ماهانه',f(p.briefs))+'</div>'+(id==='free'?btn('مشاهده امکانات پایه',"go('home')",'outline'):btn(current?'پیش‌نمایش تمدید':'آزمایش انتخاب طرح',"chooseOffer('"+id+"')"))+'</article>'
}
function offerContext(feature,description){const c=s.commercial,allowed=canUse(c,feature);return '<div class="offer-context">'+chip(allowed?'در طرح مؤثر':'پیش‌نمایش قابلیت پولی')+'<span>'+description+' · '+(allowed?'در طرح نمایشی شما در دسترس است.':'برای استفاده عملیاتی در طرح پولی پیشنهاد شده است.')+'</span>'+btn('مشاهده طرح‌ها',"go('commercial')",'text')+'</div>'}
function commercialPage(){
 const c=s.commercial,p=effective(c),x=economics(c.econ);
 const controls= (c.status==='free'&&!c.trialUsed&&!c.pending?btn('آزمایش ۷ روز پلاس','trialUI()','outline'):'')+(['active','trial'].includes(c.status)&&!c.pending?btn('لغو تمدید نمونه','cancelUI()','outline'):'')+(['active','trial','cancelled'].includes(c.status)&&!c.pending?btn('شبیه‌سازی پایان دوره','expireUI()','outline'):'')+btn('خروجی یادداشت‌ها','exportNotes()','outline');
 return page('طرح‌ها و خدمات','قیمت‌ها فرضیه آزمایش بازار هستند؛ هیچ پرداخت واقعی، خرید یا صورتحساب ایجاد نمی‌شود.',
 '<div class="commercial-hero card"><div><div class="muted">اشتراک فعلی در محیط نمایشی</div><h2>'+p.name+' · '+commercialStatus(c)+'</h2><p>همیشه مالک داده و تصمیم خود هستید. بعد از پایان دوره، اطلاعات و هشدارهای ایمنی شما باقی می‌مانند.</p></div><div class="actions">'+controls+'</div></div>'+
 (c.pending?note('درخواست در انتظار تأیید: '+OFFERS[c.pending.id].name+' · '+toman(c.pending.amount)+' — طرح فعلی تغییر نکرده است. '+btn('تأیید پرداخت ساختگی','mockSuccess()')+' '+btn('شبیه‌سازی ناموفق','mockFailure()','outline'),true):'')+
 '<div class="row pricing-heading" style="justify-content:space-between"><h2>طرح مناسب نیاز شما</h2><div class="seg">'+btn('ماهانه',"s.commercial.selectedCycle='month';render()",c.selectedCycle==='month'?'selected':'')+btn('سالانه',"s.commercial.selectedCycle='year';render()",c.selectedCycle==='year'?'selected':'')+'</div></div>'+
 grid(['free','plus','pro'].map(offerCard).join(''),'cols3')+
 card('مقایسه خدمات و دسترسی',table(['قابلیت','پایه','پلاس','حرفه‌ای'],[
 ['سلامت پایه، کیفیت داده، امنیت و خروجی شخصی','فعال','فعال','فعال'],['پروفایل، دفتر تصمیم و مرور سوابق','فعال','فعال','فعال'],['تحلیل چندسبد، مالکیت غیرمستقیم، اثر افشا','نمونه','کاملِ هدف','کاملِ هدف'],['مقایسه و سناریو پیشرفته، مرور تصمیم','محدود','کاملِ هدف','کاملِ هدف'],['تحقیق مستند','نمونه','سهمیه محدود','سهمیه بیشتر'],['بازپخش و پژوهش عمیق','نمونه','نمونه','کاملِ هدف'],['حد سبد / هشدار / اعتبار پژوهش','۱ / ۳ / ۰','۳ / ۱۵ / ۱۰','۱۰ / ۶۰ / ۴۰']])+note('سقف‌ها فرضیه قابل تغییر هستند. در دموی بصری همه مسیرها برای بررسی بازند؛ کنترل‌های این صفحه فقط تصمیم entitlement را شبیه‌سازی می‌کنند. هشدار کیفیت، امنیت، تاریخچه و خروجی شخصی هیچ‌وقت پشت پرداخت نیستند.'),'J1')+
 '<div class="commercial-gap"></div>'+grid(card('گزارش تشخیصی یک‌باره', '<div class="metric">'+toman(REPORT.price)+'</div><p>برای کاربری که هنوز نیاز مستمر ندارد: گزارش نمونه سلامت سبد، تمرکز مستقیم و غیرمستقیم، و محدودیت داده.</p>'+note('پرداخت موردی، بدون تمدید. گزارش‌های پایه و خروجی داده خود کاربر رایگان باقی می‌مانند. مبلغ صرفاً فرضیه است.')+btn(canUse(c,'report')?'مشاهده گزارش نمونه':'شبیه‌سازی خرید گزارش','reportUI()')+(c.report?chip('فعال در همین نشست'):canUse(c,'report')?chip('در طرح شما'):'' ) ,'D1 · D3 · J1')+card('راهکار سازمانی و حرفه‌ای','<p>مجوز استفاده برای تیم تحقیق، آموزش مالی یا توزیع سازمانی؛ تعرفه و ظرفیت پس از بررسی نیاز.</p><div class="tagrow">'+chip('B2B')+chip('B2B2C')+'</div><p class="muted">قرارداد سالانه، هزینه راه‌اندازی و پشتیبانی، یا قیمت هر کاربر مجاز. دسترسی به داده مشتری نیازمند رضایت و کنترل مستقل است.</p>'+btn(c.interest?'علاقه‌مندی نمونه ثبت شده':'ثبت علاقه‌مندی نمایشی','interestUI()','outline')+note('فاز بعد؛ درخواست ارسال نمی‌شود و هیچ اطلاعات تماس جمع نمی‌شود.'),'J1'),'cols2')+
 grid(card('چرخه دسترسی آزمایشی',table(['خدمت','وضعیت فعلی'],[['کیفیت داده و امنیت پایه','همیشه مجاز'],['تاریخچه و خروجی','همیشه مجاز'],['تحلیل پیشرفته',canUse(c,'advanced')?'مجاز':'نیازمند پلاس'],['تحقیق مستند',canUse(c,'research')?'مجاز':'نیازمند پلاس'],['پژوهش عمیق',canUse(c,'deep')?'مجاز':'نیازمند حرفه‌ای'],['گزارش یک‌باره',canUse(c,'report')?'مجاز':'قابل انتخاب']])+note('این جدول رفتار پیشنهادی J1 را نشان می‌دهد، نه کنترل امنیتی سمت سرور.'),'J1 · B1')+card('تاریخچه اشتراک نمونه',c.events.length?c.events.map(t=>'<div class="item">'+esc(t)+'</div>').join(''):'<div class="empty">هنوز رویدادی ثبت نشده است.</div>','J1'),'cols2')+
 card('آزمایش اقتصاد محصول · ویژه مالک', '<p class="muted">محاسبه سناریوی درآمد و مازاد عملیاتی ماهانه، نه پیش‌بینی فروش. تعداد کاربران پولی با کاربران هم‌زمان اشتباه نشود.</p><details class="economics" open><summary>فرضیات قابل تغییر به تومان</summary><div class="econ-inputs">'+[
 ['plus','مشترک پلاس'],['pro','مشترک حرفه‌ای'],['free','کاربر رایگان'],['annual','سهم مشترکان سالانه (%)'],['plusCost','هزینه متغیر پلاس / کاربر'],['proCost','هزینه متغیر حرفه‌ای / کاربر'],['freeCost','هزینه رایگان / کاربر'],['fixed','هزینه ثابت ماهانه'],['acq','هزینه جذب ماهانه'],['reports','گزارش یک‌باره / ماه'],['reportCost','هزینه هر گزارش']
 ].map(([k,t])=>'<label>'+t+'<input type="number" min="0" '+(k==='annual'?'max="100"':'')+' value="'+c.econ[k]+'" onchange="setEcon(\''+k+'\',this.valueAsNumber)"></label>').join('')+'</div></details>'+
 (x?grid(kpi('درآمد اشتراک ماهانه معادل',toman(x.monthly),'درآمد تکرارشونده؛ تخفیف سالانه سرشکن')+kpi('درآمد گزارش موردی',toman(x.oneOff),'غیرتکرارشونده')+kpi('مازاد عملیاتی فرضی',toman(x.net),'پس از هزینه‌های فرضی؛ قبل از مالیات')+kpi('حاشیه مشارکت',x.margin===null?'نامعلوم':pct(x.margin),'قبل از هزینه ثابت و جذب'),'cols4')+
 table(['سنجه','مقدار'],[['درآمد کل ماهانه',toman(x.gross)],['هزینه متغیر کاربران و گزارش',toman(x.recurringCost+x.oneOffCost)],['درآمد متوسط مشترک پولی',x.arppu===null?'نامعلوم':toman(x.arppu)],['مشترک لازم برای سربه‌سر با همین ترکیب و هزینه‌ها',x.breakEven===null?'نامعلوم':f(x.breakEven)],['مشترک لازم برای یک میلیارد تومان درآمد اشتراک ماهانه',x.target===null?'نامعلوم':f(x.target)] ]):note('فرضیات باید نامنفی و سهم سالانه بین صفر و صد باشد.',true))+
 note('درآمد سازمانی در پایه مدل لحاظ نشده؛ قیمت‌ها، هزینه تأمین داده، زیرساخت، مدل زبانی، پشتیبانی، جذب و نرخ تمدید باید با قرارداد و آزمون مشتری واقعی جایگزین شوند. مالیات، بازپرداخت و ریزش هنوز مدل نشده‌اند.',true),'J1'),btn('بازگشت به پروفایل',"go('profile')",'outline'))
}
function chooseOffer(id){const c=s.commercial;if(c.pending){toast('ابتدا درخواست در انتظار را تعیین تکلیف کنید');return}const cycle=c.selectedCycle,amount=priceOf(id,cycle);modal('پیش‌نمایش انتخاب طرح',note(OFFERS[id].name+' · '+toman(amount)+' · '+(cycle==='year'?'۱۲ ماه':'یک ماه'))+'<p>این انتخاب صرفاً آزمایش جریان کار است؛ پول، شماره کارت یا اطلاعات پرداخت دریافت نمی‌شود.</p>'+btn('ایجاد درخواست آزمایشی',"pendingUI('"+id+"','"+cycle+"')"))}
function pendingUI(id,cycle){if(beginOffer(s.commercial,id,cycle)){go('commercial');toast('در انتظار تأیید نمونه؛ دسترسی قبلی حفظ شد')}}
function mockSuccess(){if(verifyMock(s.commercial)){render();toast('پرداخت ساختگی تأیید شد؛ طرح نمایشی فعال شد')}}
function mockFailure(){if(failMock(s.commercial)){render();toast('ناموفق؛ دسترسی قبلی حفظ شد')}}
function trialUI(){if(startTrial(s.commercial)){render();toast('دوره آزمایشی پلاس آغاز شد')}}
function cancelUI(){if(cancelMock(s.commercial)){render();toast('تمدید نمونه لغو شد؛ دسترسی تا پایان دوره حفظ است')}}
function expireUI(){if(expireMock(s.commercial)){render();toast('دوره منقضی شد؛ تاریخچه و خروجی محفوظ هستند')}}
function interestUI(){s.commercial.interest=true;render();toast('علاقه‌مندی فقط در همین نشست ثبت شد؛ هیچ پیامی ارسال نشد')}
function reportUI(){const c=s.commercial;if(!canUse(c,'report')){modal('پیش‌نمایش خرید گزارش',note(toman(REPORT.price)+' · بدون تمدید')+'<p>هیچ پرداخت واقعی انجام نمی‌شود.</p>'+btn('تأیید ساختگی گزارش','confirmReport()'));return}showReport()}
function confirmReport(){if(buyReportMock(s.commercial)){render();showReport()}}
function showReport(){modal('گزارش تشخیصی نمونه',note('محدوده: '+scopeName()+' · ارزش آخرین نمونه: '+f(total())+' میلیون تومان · مواجهه سهم الف: '+(exposure()===null?'نامعلوم':pct(exposure()))+' · نسخه '+(s.revision?'اصلاحی':'اولیه'))+'<p>این گزارش از وضعیت جاری دمو ساخته شده است، نه از اطلاعات واقعی بازار. شامل توصیه معامله نیست.</p>'+btn('مشاهده مسیر تحلیل',"go('risk')",'outline'))}
function setEcon(k,v){if(!Object.hasOwn(s.commercial.econ,k)||!Number.isFinite(v)||v<0||(k==='annual'&&v>100)){toast('عدد معتبر وارد کنید');render();return}s.commercial.econ[k]=v;render()}

