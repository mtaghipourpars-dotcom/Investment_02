import "./dossier-ui.mjs";
import "./theme.mjs";
import "./experience.mjs";
import "./fit-ui.mjs";
// Presentation adapter only. All valuation and classification comes from the facade.
// This sandbox contains invented fixture data; no personal records may be entered.
const $=id=>document.getElementById(id);
const fmt=new Intl.NumberFormat("fa-IR",{maximumFractionDigits:6});
const money=new Intl.NumberFormat("fa-IR",{maximumFractionDigits:0});
const dateFmt=new Intl.DateTimeFormat("fa-IR",{calendar:"persian",timeZone:"Asia/Tehran",dateStyle:"medium",timeStyle:"short"});
const assetNames={deposit:"سپرده بانکی",gold:"طلای ۱۸ عیار",usd:"دلار",coin:"سکه امامی",cash:"وجه نقد",eur:"یورو",usdt:"تتر",property:"ملک",vehicle:"خودرو"};
const classNames={BANK_DEPOSIT:assetNames.deposit,GOLD_18K:assetNames.gold,GOLD_COIN:"سکه",FOREIGN_CURRENCY:"ارز خارجی",CASH:assetNames.cash,PROPERTY:assetNames.property,VEHICLE:assetNames.vehicle,USDT:assetNames.usdt};
const units={deposit:"تومان",gold:"گرم",usd:"دلار",coin:"عدد سکه",cash:"تومان",eur:"یورو",usdt:"تتر",property:"تومان",vehicle:"تومان"};
Object.assign(assetNames,{deposit_short:"سپرده کوتاه‌مدت",deposit_long:"سپرده بلندمدت",coin_bahar:"سکه بهار آزادی",coin_half:"نیم‌سکه",coin_quarter:"ربع‌سکه",equity_sample:"سهام نمونه",etf_fixed:"صندوق بورسی درآمد ثابت",etf_gold:"صندوق بورسی طلا",etf_equity:"صندوق بورسی سهامی",etf_leveraged:"صندوق بورسی اهرمی",fund_fixed:"صندوق صدور و ابطال درآمد ثابت",fund_mixed:"صندوق صدور و ابطال مختلط"});
Object.assign(classNames,{EQUITY:"سهام",ETF:"صندوق بورسی",OPEN_END_FUND:"صندوق صدور و ابطال"});
Object.assign(units,{deposit_short:"تومان",deposit_long:"تومان",coin_bahar:"عدد سکه",coin_half:"عدد سکه",coin_quarter:"عدد سکه",equity_sample:"سهم",etf_fixed:"واحد صندوق",etf_gold:"واحد صندوق",etf_equity:"واحد صندوق",etf_leveraged:"واحد صندوق",fund_fixed:"واحد صندوق",fund_mixed:"واحد صندوق"});
const integerTypes=new Set(["coin","coin_bahar","coin_half","coin_quarter","equity_sample"]);
const manualTypes=new Set(["cash","deposit","property","vehicle","deposit_short","deposit_long"]);
const stateText={FRESH:["تازه","نرخ نمونه در محدوده زمان معتبر است؛ زمان نرخ را می‌بینید."],STALE:["با تأخیر","داده جدید در موعد نرسیده است. آخرین نرخ معتبر به‌عنوان برآورد، نه ارزش قطعی امروز، استفاده می‌شود."],CLOSED:["بازار بسته","بازار طبق جلسه فرضی بسته است؛ نرخ پایان جلسه اخیر، نه نرخ لحظه‌ای، نمایش داده می‌شود. بسته بودن، تأخیر فنی نیست."],ANOMALY:["ناهماهنگی نرخ","نرخ مشکوک کنار گذاشته می‌شود. فقط آخرین نرخ معتبر در صورت وجود، به‌صورت برآورد استفاده می‌شود؛ خط‌کش بازار معلق است."],MISSING:["ناموجود","نرخ معتبر در دسترس نیست؛ ارزش نامعلوم است نه صفر. آن دارایی در فهرست باقی می‌ماند اما در جمع ارزش معلوم وارد نمی‌شود."],MANUAL:["ثبت دستی","این نرخ یا تخمین تنها برای پرونده نمونه شماست، وارد نرخ عمومی بازار نمی‌شود؛ مقایسه با بازار واقعی نیست."]};
const irrToToman=amount=>{
  if(!Number.isSafeInteger(amount))return "نامعلوم";
  const n=BigInt(Math.abs(amount)),whole=n/10n,remainder=n%10n;
  return (amount<0?"−":"")+money.format(whole)+(remainder?"٫"+money.format(remainder):"");
};
const showDate=value=>{try{return value?dateFmt.format(new Date(value)):""}catch{return ""}};
const txt=(id,value)=>{$(id).textContent=value??""};
const add=(tag,parent,value,cls)=>{const n=document.createElement(tag);if(value!==undefined&&value!==null)n.textContent=String(value);if(cls)n.className=cls;parent.append(n);return n};
const clear=id=>{$(id).replaceChildren();return $(id)};
function percentage(tenths){return Number.isInteger(tenths)?fmt.format(tenths/10)+"٪":"نامعلوم"}
function bar(parent,label,tenths,detail,paletteIndex=null){
  const row=add("div",parent,null,"bar-row");if(paletteIndex!==null)row.classList.add("asset-color-"+(paletteIndex%6));add("span",row,label);add("span",row,detail??percentage(tenths),"value");
  if(Number.isInteger(tenths)&&tenths>=0&&tenths<=1000){const el=add("progress",row);el.max=1000;el.value=tenths;el.setAttribute("aria-label",label+"، "+(detail??percentage(tenths)));}
}
// Charts are projections of server-calculated values, never price/prediction engines.
const chartColors=["#76a5ff","#48cbb7","#e6b064","#b7a1f3","#7dbddd","#d49cc5"];
function renderAllocationChart(allocations,available){
  const canvas=$("allocation-chart");canvas.hidden=true;
  if(!available||!Array.isArray(allocations)||!allocations.length)return;
  const weights=allocations.map(a=>a.share?.tenths);
  if(weights.some(x=>!Number.isInteger(x)||x<0||x>1000)||weights.reduce((a,b)=>a+b,0)!==1000)return;
  const ctx=canvas.getContext("2d");if(!ctx)return;
  const colors=typeof getComputedStyle==="function"?chartColors.map((fallback,i)=>getComputedStyle(document.documentElement).getPropertyValue("--color-"+i).trim()||fallback):chartColors;
  ctx.clearRect(0,0,300,300);let start=-Math.PI/2;
  weights.forEach((weight,i)=>{if(!weight)return;const end=start+Math.PI*2*weight/1000;ctx.beginPath();ctx.arc(150,150,112,start,end);ctx.strokeStyle=colors[i%colors.length];ctx.lineWidth=37;ctx.stroke();start=end;});
  canvas.setAttribute("aria-label","سهم دارایی‌های دارای ارزش معلوم؛ شرح دقیق در فهرست کنار نمودار");
  canvas.hidden=false;
}
function renderValueComparison(perf){
  const parent=clear("value-comparison");parent.hidden=true;
  const values=[perf.start_irr,perf.end_irr];
  if(perf.status!=="SAMPLE"||values.some(x=>!Number.isSafeInteger(x)||x<0)||Math.max(...values)===0)return;
  const maximum=Math.max(...values);
  add("p",parent,"ارزش ثبت‌شده در دو زمان (نه روند روزانه)","caption");
  for(const [i,label] of ["ثبت قبلی","ثبت اخیر"].entries()){
    const row=add("div",parent,null,"comparison-observation");add("span",row,label);add("strong",row,irrToToman(values[i])+" تومان");
    const meter=add("progress",row);meter.max=maximum;meter.value=values[i];meter.setAttribute("aria-label",label+"، "+irrToToman(values[i])+" تومان");
  }
  parent.hidden=false;
}
let ledgerActive=false;
let entries=[],sampleEntries=[],expandedEntries=[],sampleMode=true,state="FRESH",busy=false,sequence=0;
function normalizeDigits(value){return value.trim().replace(/[۰-۹]/g,c=>String(c.charCodeAt(0)-0x6f0)).replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)-0x660)).replace(/٫/g,".").replace(/٬/g,"");}
function toggleAdvancedAssets(){
  const select=$("asset"),toggle=$("advanced-assets-toggle"),open=toggle.getAttribute("aria-expanded")==="true";
  if(open){
    if(select.selectedOptions[0]?.closest("optgroup")){select.value="deposit";$("amount").value="";}
    for(const group of select.querySelectorAll("optgroup"))group.remove();
  }else select.append($("advanced-assets").content.cloneNode(true));
  toggle.setAttribute("aria-expanded",String(!open));toggle.textContent=open?"سایر دارایی‌ها":"نمایش فقط دارایی‌های اصلی";updateAmount();
}
function updateAmount(){const type=$("asset").value;txt("amount-label",manualTypes.has(type)?"مبلغ به تومان":"مقدار به "+units[type]);$("amount").placeholder=manualTypes.has(type)?"مثلاً ۱۰۰۰۰۰۰":integerTypes.has(type)?"مثلاً ۱":"مثلاً ۲";}
function amountInput(type,input){
  if(!Object.hasOwn(assetNames,type))throw new Error("نوع دارایی نامعتبر است.");
  const v=normalizeDigits(input);
  if(manualTypes.has(type)){
    if(!/^\d{1,15}$/.test(v))throw new Error("مبلغ تومان باید عدد صحیح باشد.");
    const n=BigInt(v)*10n;if(n===0n||n>BigInt(Number.MAX_SAFE_INTEGER))throw new Error("مبلغ خارج از محدوده نمونه است.");return String(n);
  }
  if(!/^\d{1,12}(?:\.\d{1,6})?$/.test(v))throw new Error("مقدار مثبت و حداکثر شش رقم اعشار وارد کنید.");
  if(Number(v)<=0||(integerTypes.has(type)&&v.includes(".")))throw new Error(integerTypes.has(type)?"تعداد باید عدد صحیح مثبت باشد.":"مقدار باید مثبت باشد.");
  // Normalize leading/trailing zeroes without floating-point multiplication.
  const [whole,fraction=""]=v.split(".");const tail=fraction.replace(/0+$/,"");return String(BigInt(whole))+(tail?"."+tail:"");
}
function renderEntries(){
  const parent=clear("entry-list");
  for(const item of entries){
    const row=add("li",parent),label=assetNames[item.asset_type]??"دارایی نمونه";
    const value=manualTypes.has(item.asset_type)?irrToToman(Number(item.amount)):fmt.format(Number(item.amount));
    add("span",row,label+" — "+value+" "+units[item.asset_type]);
    const del=add("button",row,"حذف","quiet");del.type="button";del.setAttribute("aria-label","حذف "+label);del.disabled=busy;
    del.addEventListener("click",()=>change(entries.filter(e=>e.id!==item.id),false,state,"دارایی نمونه حذف شد."));
  }
  if(!entries.length)add("li",parent,"سبد خالی است؛ دارایی فرضی اضافه کنید.");
}
let lastAllocation=null;
document.addEventListener("sarang-theme-change",()=>{if(lastAllocation)renderAllocationChart(...lastAllocation)});
function renderSummary(data){
  if(data.mode!=="SYNTHETIC_FIXTURES_ONLY"||!data.portfolio||!data.performance||!data.market||!data.risk)throw new Error("unexpected response");
  const {portfolio:p,performance:perf,market,risk}=data;
  txt("total",irrToToman(p.total_value_known_irr));
  const cov=p.holding_coverage??{};txt("coverage",Number.isInteger(cov.valued)&&Number.isInteger(cov.total)?fmt.format(cov.valued)+" از "+fmt.format(cov.total)+" دارایی دارای ارزش معلوم":"پوشش نامعلوم");
  txt("wealth-info",[p.coverage_warning,p.estimate_warning,showDate(p.as_of)?"زمان محاسبه نمونه: "+showDate(p.as_of):null].filter(Boolean).join("؛ "));
  const groups=clear("allocation");for(const [index,a] of (p.asset_allocation??[]).entries()){const h=p.holdings?.find(v=>v.asset_id===a.asset_id),label=h?.label??assetNames[h?.asset_type]??classNames[h?.asset_class]??"دارایی نمونه";bar(groups,label,a.share?.tenths,a.share?.label_fa??percentage(a.share?.tenths),index);}
  if(!p.allocation_available){groups.replaceChildren();add("p",groups,p.allocation_empty_label??"سهم دارایی‌ها هنوز مشخص نیست.","muted")}
  lastAllocation=[p.asset_allocation,p.allocation_available];
  renderAllocationChart(...lastAllocation);
  const details=clear("holding-details");for(const item of p.holdings??[]){const li=add("li",details);add("strong",li,(item.label??assetNames[item.asset_type]??classNames[item.asset_class]??"دارایی نمونه")+" — "+irrToToman(item.value_irr)+(Number.isSafeInteger(item.value_irr)?" تومان":""));add("small",li,[item.status_label,item.warning,item.state_exception,showDate(item.as_of)].filter(Boolean).join("؛ "));}
  if(!details.children.length)add("li",details,"دارایی وارد نشده.");
  txt("performance-value",perf.status==="LEDGER"?(Number.isSafeInteger(perf.economic_gain_irr)?irrToToman(perf.economic_gain_irr)+" تومان سود / زیان ثبت‌شده":"سود / زیان کامل نامعلوم"):Number.isSafeInteger(perf.value_change_irr)?irrToToman(perf.value_change_irr)+" تومان تغییر ارزش":"داده کافی نیست");
  txt("performance-label",perf.label);txt("performance-period",perf.start_at&&perf.end_at?"از "+showDate(perf.start_at)+" تا "+showDate(perf.end_at):"");
  renderValueComparison(perf);
  const comps=clear("comparators");for(const c of perf.comparators??[]){const row=add("div",comps,null,"comparison-row");add("strong",row,c.label??assetNames[c.asset_type]??"معیار");const value=Number.isSafeInteger(c.delta_units_scaled)&&Number.isSafeInteger(c.scale)&&c.scale>0?fmt.format(c.delta_units_scaled/c.scale)+(c.asset_type==="gold"?" گرم":" دلار")+" تغییر معادل":"نامعلوم";add("span",row,perf.status==="LEDGER"&&Number.isSafeInteger(c.current_units_scaled)?fmt.format(c.current_units_scaled/c.scale)+(c.asset_type==="gold"?" گرم":" دلار")+" معادل ارزش فعلی":value);}
  const overview=clear("market-quality-overview");const marketTitles={precious:"طلا و سکه",fx:"ارز و تتر",securities:"بورس و صندوق‌ها"};
  for(const g of market.quality_overview??[]){const tile=add("div",overview,null,"market-quality-tile");add("strong",tile,marketTitles[g.group]);add("b",tile,fmt.format(g.current+g.closed)+" از "+fmt.format(g.total)+" نرخ نمونه");add("small",tile,fmt.format(g.current)+" تازه · "+fmt.format(g.closed)+" بازار بسته · "+fmt.format(g.delayed)+" با تأخیر · "+fmt.format(g.unavailable)+" ناموجود");}
  txt("market-label",market.label);const items=clear("market-items");for(const i of market.items??[]){const row=add("div",items,null,"market-item");add("strong",row,i.label??assetNames[i.asset_type]??"بازار نمونه");add("div",row,Number.isSafeInteger(i.rate_irr)?irrToToman(i.rate_irr)+" تومان / "+(i.asset_type==="gold"?"گرم":i.asset_type==="coin"?"سکه":"واحد"):"نرخ نامعلوم");const hasHistoryCoverage=Number.isSafeInteger(i.expected_days)&&i.expected_days>0&&Number.isSafeInteger(i.sample_count)&&i.sample_count>=0&&i.sample_count<=i.expected_days;
    const validPosition=hasHistoryCoverage&&["LOWER","MIDDLE","UPPER"].includes(i.position);
    const historyLabel=validPosition?({LOWER:"قیمت در بخش پایینی دامنه ۹۰روزه نمونه است.",MIDDLE:"قیمت در بخش میانی دامنه ۹۰روزه نمونه است.",UPPER:"قیمت در بخش بالایی دامنه ۹۰روزه نمونه است."}[i.position]):hasHistoryCoverage?"اطلاعات کافی برای مقایسه تاریخی در دسترس نیست.":"موقعیت تاریخی قابل نمایش نیست.";
    add("span",row,historyLabel,"history-label");
    if(validPosition){
      const ruler=add("div",row,null,"historical-ruler");ruler.setAttribute("role","img");ruler.setAttribute("aria-label",historyLabel);
      for(const [key,label] of [["LOWER","بخش پایین"],["MIDDLE","بخش میانی"],["UPPER","بخش بالا"]])add("span",ruler,(i.position===key?"● ":"")+label,i.position===key?"ruler-active":"ruler-part");
    }
    if(hasHistoryCoverage){
      const detail=add("details",row,null,"history-detail");add("summary",detail,"پوشش داده تاریخی");add("small",detail,"بر اساس "+fmt.format(i.sample_count)+" روز دارای نرخ نمونه از "+fmt.format(i.expected_days)+" روز مورد انتظار در ۹۰ روز گذشته.","history-coverage");
    }
    const status=add("small",row,[stateText[i.status]?.[0],i.status_label,showDate(i.as_of)].filter(Boolean).join("؛ "),"rate-status");if(Object.hasOwn(stateText,i.status))status.classList.add("rate-"+i.status.toLowerCase());}
  if(!items.children.length)add("p",items,"موقعیت تاریخی قابل نمایش نیست.","muted");
  const extended=clear("extended-market");
  for(const i of market.extended_items??[]){const node=add("div",extended,null,"market-item");add("strong",node,i.label);add("div",node,Number.isSafeInteger(i.rate_irr)?irrToToman(i.rate_irr)+" تومان":"نرخ نامعلوم");add("small",node,[stateText[i.status]?.[0],i.price_type==="FUND_REDEMPTION"?"مبنای ارزش: نرخ ابطال":i.price_type==="MARKET_CLOSE"?"قیمت پایان جلسه": "نرخ نمونه",showDate(i.as_of)].filter(Boolean).join("؛ "));if(i.position)add("small",node,i.position_label);if(i.note)add("small",node,i.note);if(i.nav_status==="RESEARCH_ONLY")add("small",node,"مقایسه با ارزش خالص دارایی هنوز برای نمایش تأیید نشده است.");}
  const liquidityDetails=clear("liquidity-details");for(const i of risk.liquidity_details??[]){const li=add("li",liquidityDetails);add("strong",li,i.label);add("small",li,i.explanation);}

  txt("risk-label",[risk.label,risk.assumption_label].filter(Boolean).join("؛ "));
  for(const [id,rows] of [["concentration",risk.concentration],["liquidity",risk.liquidity]]){const node=clear(id);for(const item of rows??[])bar(node,item.label??classNames[item.asset_class]??"نامعلوم",item.share_tenths,item.share_label??undefined);if(!node.children.length)add("p",node,"برای محاسبه، اطلاعات کافی نیست.","muted");}
  document.dispatchEvent(new CustomEvent('sarang-summary',{detail:data}));
}
function updateStateExplanation(){const a=stateText[state];txt("data-explanation",a[0]+" — "+a[1]);$("data-state").value=state}
function setBusy(next){busy=next;$("questions").setAttribute("aria-busy",String(next));for(const id of ["clear-entries","load-sample","load-expanded","advanced-assets-toggle","data-state","asset","amount"])$(id).disabled=next;$("quick-form").querySelector("button[type=submit]").disabled=next;for(const b of $("entry-list").querySelectorAll("button"))b.disabled=next;}
async function change(next,isSample,nextState,message){
  if(busy||ledgerActive)return false;setBusy(true);
  try{const response=await fetch("/api/summary",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({entries:isSample?null:next,state:nextState}),cache:"no-store"});if(!response.ok)throw new Error("failed");const payload=await response.json();if(ledgerActive)return false;renderSummary(payload);entries=next.map(x=>({...x}));sampleMode=isSample;state=nextState;$("request-error").hidden=true;$("questions").classList.remove("unavailable");renderEntries();updateStateExplanation();if(message)txt("entry-status",message);return true;}
  catch{clear("market-quality-overview");document.dispatchEvent(new Event("sarang-summary-error"));$("request-error").hidden=false;$("questions").classList.add("unavailable");updateStateExplanation();txt("entry-status","ثبت یا محاسبه انجام نشد؛ تغییری اعمال نشد.");return false;}
  finally{setBusy(false)}
}
$("quick-form").addEventListener("submit",async e=>{e.preventDefault();if(busy)return;try{const type=$("asset").value,amount=amountInput(type,$("amount").value);let id;do{id="entry-"+(++sequence)}while(entries.some(x=>x.id===id));if(await change([...entries,{id,asset_type:type,amount}],false,state,"دارایی نمونه ثبت شد؛ خلاصه سرمایه به‌روز شد."))$("amount").value="";}catch(e){txt("entry-status",e.message)}});
$("start").addEventListener("click",()=>{if(!ledgerActive){$("entry").hidden=false;$("asset").focus()}});$("hide-entry").addEventListener("click",()=>{$("entry").hidden=true;$("assets-add").focus()});$("advanced-assets-toggle").addEventListener("click",toggleAdvancedAssets);$("asset").addEventListener("change",()=>{$("amount").value="";updateAmount()});
$("data-state").addEventListener("change",()=>{const next=$("data-state").value;if(Object.hasOwn(stateText,next))change(entries,sampleMode,next)});
$("load-sample").addEventListener("click",()=>change(sampleEntries,true,state,"سبد نمونه بازگردانده شد."));$("load-expanded").addEventListener("click",()=>change(expandedEntries,false,state,"نمونه کامل دارایی‌ها بارگذاری شد؛ اعداد فرضی هستند."));
$("clear-entries").addEventListener("click",()=>change([],false,state,"سبد خالی آماده ثبت دارایی فرضی است."));
for(const [heading,description] of Object.values(stateText)){add("dt",$("state-guide"),heading);add("dd",$("state-guide"),description)}updateAmount();updateStateExplanation();
async function initialize(){setBusy(true);try{const response=await fetch("/api/sample",{cache:"no-store"});if(!response.ok)throw new Error("sample unavailable");const data=await response.json();if(data.mode!=="SYNTHETIC_FIXTURES_ONLY"||!Array.isArray(data.entries))throw new Error("not synthetic");sampleEntries=data.entries;expandedEntries=Array.isArray(data.expanded_entries)?data.expanded_entries:[];setBusy(false);await change(sampleEntries,true,state);}catch{setBusy(false);await change([],false,state,"سبد نمونه در دسترس نیست.");}}
$("dossier-link").addEventListener("click",()=>{$("dossier").open=true});
initialize();
// Vault proof is deliberately separate: ONLY a fixed synthetic identifier persists.
// Expected revision is the one read by this tab (not the latest, unseen status).
const errorLabels={Locked:"ابتدا گاوصندوق آزمایشی را باز کنید.",InvalidPassphrase:"طول رمز آزمایشی معتبر نیست.",CorruptedPayload:"فایل معتبر نیست یا آسیب دیده است.",AuthenticationFailed:"رمز نادرست است یا فایل اصالت ندارد.",MigrationRequired:"این نسخه نیازمند مهاجرت است.",UnsupportedFutureVersion:"این نسخه پشتیبان جدیدتر و پشتیبانی‌نشده است.",QuotaExceeded:"فضای کافی نیست.",StorageUnavailable:"حافظه مرورگر در دسترس نیست.",StorageEvicted:"حافظه پاک شده است.",Conflict:"تغییر هم‌زمان رخ داده؛ گاوصندوق را قفل و دوباره باز کنید.",InvalidInput:"ورودی نمونه معتبر نیست."};
let vaultPromise,vaultBusy=false,observedRevision=null;
async function getVault(){if(!vaultPromise)vaultPromise=import("../vault/browser-vault.mjs").then(({BrowserVault})=>new BrowserVault());return vaultPromise;}
const vaultIds=["vault-unlock","vault-lock","vault-save","vault-export","vault-restore","vault-persist","vault-delete","vault-pass","vault-file"];
const message=(r,success)=>r?.ok?success:errorLabels[r?.code]??"عملیات انجام نشد.";
function updateObserved(r){if(r.ok)observedRevision=r.value;return r}
function expectedRevision(){return Number.isSafeInteger(observedRevision)?observedRevision:null}
function recoverPass(){const p=$("vault-pass").value;$("vault-pass").value="";return p}
async function vaultAction(fn){if(vaultBusy)return;vaultBusy=true;for(const id of vaultIds)$(id).disabled=true;try{const v=await getVault();txt("vault-status",await fn(v))}catch{txt("vault-status","گاوصندوق آزمایشی در این مرورگر در دسترس نیست.")}finally{vaultBusy=false;for(const id of vaultIds)$(id).disabled=false}}
$("vault-unlock").addEventListener("click",()=>vaultAction(async v=>{const r=await v.unlock(recoverPass());if(!r.ok)return message(r,"");const q=await v.read();if(!q.ok){observedRevision=null;return message(q,"")}observedRevision=q.value.revision;return q.value.snapshot?"گاوصندوق باز شد؛ شناسه نمونه رمزدار بازیابی شد.":"گاوصندوق باز شد؛ هنوز نمونه‌ای ذخیره نشده است."}));
$("vault-lock").addEventListener("click",()=>vaultAction(async v=>{const r=await v.lock();if(r.ok)observedRevision=null;return message(r,"گاوصندوق قفل شد.")}));
$("vault-save").addEventListener("click",()=>vaultAction(async v=>message(updateObserved(await v.write({mode:"SYNTHETIC",fixtureId:"fixture-demo"},expectedRevision())),"شناسه نمونه به‌صورت رمزدار ذخیره شد؛ مبلغ‌ها ذخیره نشدند.")));
$("vault-export").addEventListener("click",()=>vaultAction(async v=>{const r=await v.exportEncrypted();if(!r.ok)return message(r,"");const blob=new Blob([r.value],{type:"application/octet-stream"}),url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download="sarang-fixture.sarang";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);return "فایل پشتیبان رمزدار آماده دریافت است. رمز و فایل را جداگانه نگه دارید."}));
$("vault-restore").addEventListener("click",()=>vaultAction(async v=>{const file=$("vault-file").files[0],pass=recoverPass();$("vault-file").value="";if(!file||file.size>1000000||file.size===0)return "فایل پشتیبان معتبر با اندازه مجاز انتخاب کنید.";return message(updateObserved(await v.restoreEncrypted(new Uint8Array(await file.arrayBuffer()),pass,expectedRevision())),"شناسه نمونه در گاوصندوق بازیابی شد.")}));
$("vault-persist").addEventListener("click",()=>vaultAction(async v=>{const r=await v.requestPersistence();if(!r.ok)return message(r,"");return "نتیجه درخواست نگهداری: "+(r.value===true||r.value?.persisted===true?"پذیرفته شد":"تضمین نگهداری دریافت نشد")+"؛ همچنان پشتیبان رمزدار ضروری است."}));
$("vault-delete").addEventListener("click",()=>{if(confirm("شناسه نمونه رمزدار حذف شود؟"))vaultAction(async v=>{const r=await v.remove(expectedRevision());if(r.ok)observedRevision=null;return message(r,"شناسه نمونه حذف شد.")})});

// Backend adapter receives only a copy of the active synthetic input.
export function backendEntries(){if(ledgerActive)throw Error("ledger active");if(busy)throw Error("busy");return {entries:sampleMode?null:structuredClone(entries),state}}

export function isLedgerActive(){return ledgerActive}
export function showLedger(data){ledgerActive=true;state=data.state;renderSummary(data);updateStateExplanation();$("entry").hidden=true;$("request-error").hidden=true;$("questions").classList.remove("unavailable")}
export async function showTraining(){ledgerActive=false;await change(sampleEntries,true,"FRESH","سبد آموزشی مستقل بارگذاری شد.")}
export function clearLedger(){ledgerActive=true;document.dispatchEvent(new Event("sarang-summary-error"));$("holding-details").replaceChildren();$("allocation").replaceChildren();$("allocation-chart").hidden=true;for(const id of ["total","coverage","performance-value","performance-label","wealth-info","risk-label","comparators","concentration","liquidity","liquidity-details","value-comparison"])$(id).replaceChildren();ledgerActive=false;showTraining()}
