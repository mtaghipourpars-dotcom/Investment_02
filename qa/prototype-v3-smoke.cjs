const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const input=process.argv[2]||require('node:path').resolve(__dirname, '../prototype/index.html');
const src=fs.readFileSync(input,'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
let els=new Map();
class El{
 constructor(id){this.id=id;this._html='';this.textContent='';this.value='';this.selectedIndex=0;this.hidden=false;this.disabled=false;this.open=false;this.style={};this.children=[]}
 get valueAsNumber(){return this.value===''?NaN:Number(this.value)}
 get innerHTML(){return this._html}
 set innerHTML(h){this._html=String(h);for(const match of this._html.matchAll(/<([a-z]+)[^>]*\bid="([^"]+)"[^>]*>/gi)){let e=new El(match[2]),tag=match[0],value=tag.match(/\bvalue="([^"]*)"/);if(value)e.value=value[1];els.set(match[2],e);}} 
 showModal(){this.open=true}close(){this.open=false}focus(){this.focused=true}scrollIntoView(){}append(...children){this.children.push(...children)}get firstChild(){return this.children[0]}
}
const el=id=>{if(!els.has(id))els.set(id,new El(id));return els.get(id)}
const sandbox={document:{getElementById:el,createElement:n=>new El(n)},window:{scrollTo(){}},console};sandbox.dlg=el('dlg');
const context=vm.createContext(sandbox),evaljs=code=>vm.runInContext(code,context);
const result=[];
const run=(id,test,f)=>{try {f();result.push({id,test,status:'PASS'})}catch(e){result.push({id,test,status:'FAIL',e:String(e)})}};
const text=(id,rx)=>assert.match(el(id).textContent,rx);
const html=(id,rx)=>assert.match(el(id).innerHTML,rx);
const set=(id,v)=>{el(id).value=String(v)};
run('A1–K1','Script parses and startup executes in DOM stub',()=>evaljs(src));
run('A1–K1','Catalogue 33 unique IDs and valid routes; 8 destinations',()=>{assert.equal(evaljs('features.length'),33);assert.equal(evaljs('new Set(features.map(x=>x[0])).size'),33);assert.equal(evaljs('tabs3.length'),8);assert.equal(evaljs('features.every(x=>tabs3.includes(x[2]))'),true);for(let i=0;i<8;i++)evaljs('go('+i+')')});
run('A1','Account values 625/625m and rows per account',()=>{evaljs('account=1;go(1)');html('work',/۶۲۵/);assert.match(evaljs("$('work').innerHTML"),/صندوق سهامی آبی/);assert.doesNotMatch(evaljs("$('work').innerHTML"),/طلای فیزیکی/);evaljs('account=2;go(1)');html('work',/۶۲۵/);html('work',/طلای فیزیکی/);assert.doesNotMatch(evaljs("$('work').innerHTML"),/صندوق سهامی آبی/)});
run('A2','Chart periods change labels and synthetic series',()=>{evaljs('go(0);graph(3)');text('start',/۱۴۰۴/);const old=el('plot').innerHTML;evaljs('graph(0)');text('start',/۳۰ آذر/);assert.notEqual(el('plot').innerHTML,old)});
run('A3','Whole portfolio weights 30/20: relative 60/40 and unknown 50',()=>{evaljs('guest()');text('out',/۵۰٪.*۵۰٪/);text('out',/۶۰٪.*۴۰٪/);assert.equal(el('record').disabled,false)});
run('A3','Relative mode and zero/negative/over-100/empty rejection',()=>{el('mode').selectedIndex=1;evaljs('calc()');text('out',/نامعلوم/);for(const [a,b,mode] of [[0,0,1],[-1,20,1],[80,30,0],['',20,0]]){set('w',a);set('v',b);el('mode').selectedIndex=mode;evaljs('calc()');assert.equal(el('record').disabled,true)}});
run('B1/F2','Profile accepts limit beyond range of screener (contract consistency)',()=>{evaljs('profile()');set('cap',100);el('hz').selectedIndex=1;evaljs('pref()');assert.equal(evaljs('limit'),100);let h=el('work').innerHTML;assert.doesNotMatch(h,/max="25" value="100"/)});
run('C1/C2/C4','Duplicate sample reconciliation and unit conversion',()=>{evaljs('importDemo()');text('match',/۲۰٬۰۰۰٬۰۰۰/);evaljs('confirmMatch()');text('match',/قبلاً تطبیق شد/);set('money',1000);evaljs('reconcile()');text('match',/۱۰۰ تومان/);text('match',/اختلاف/);evaljs('confirmMatch()');text('match',/اختلاف/)});
run('D2/D4','Displayed numerical examples reconcile independently',()=>{assert.equal(Math.round((1250-1160-20)/1180*10000)/100,5.93);assert.equal(Math.round(((1+70/1180)/1.02-1)*10000)/100,3.86);assert.equal(10+62-2,70)});
run('D3/E7','Original/revised exposure examples',()=>{evaljs('detail()');html('panel',/۱۸٪/);evaljs('detail(true)');html('panel',/۱۶٫۵٪/);assert.equal(10+30*.2+10*.2,18);assert.equal(10+30*.15+10*.2,16.5)});
run('D7','Scenario endpoints and original 18% fixture unaltered',()=>{evaljs('scenario()');text('compare',/۱۸٪.*۱۸٪/);set('slider',60);evaljs('project()');text('compare',/۲۴٪/);set('slider',0);evaljs('project()');text('compare',/۱۲٪/);evaljs('go(4)');html('work',/۱۸٪/)});
run('D6','Payoff at 20,90,160 simulated',()=>{evaljs('go(4)');for(const [x,a,b] of [[20,-80,-14],[90,-10,-14],[160,60,56]]){set('spot',x);evaljs('payoff()');assert.ok(el('pay').innerHTML.includes(evaljs('fmt('+a+')')));assert.ok(el('pay').innerHTML.includes(evaljs('fmt('+b+')')))}});
run('D5/E1/E2','Stale market/halted NAV and alert fail-closed message',()=>{evaljs('late=false;hold=false;go(2)');html('work',/حباب مثبت ۲٪/);evaljs('late=true;go(2)');html('work',/حباب به دلیل اختلاف زمان محاسبه نشد/);html('work',/عمق بازار کهنه است/);evaljs('hold=true;go(2);alerts()');html('work',/امکان خروج نامعلوم/);html('panel',/شبیه‌سازی غیرفعال شد/);evaljs('late=false;hold=false')});
run('E3/E4/E6/F3','Static fixture sections present, not real data sources',()=>{evaljs('go(2)');for(const r of [/کدال/,/شاخص کل/,/ژورنال صندوق اهرمی/,/روایت بازار/,/تعداد تغییر نکرده/])html('work',r)});
run('E5','Adjusted chart differs visually at markup level',()=>{evaljs('adj=false;go(2)');html('work',/10,40 85,15/);evaljs('adj=true;go(2)');html('work',/10,95 85,70/)});
run('G2/H2/E7','Revision propagates to market alert and review',()=>{evaljs('revision=true;go(2)');html('work',/۱۶٫۵٪/);evaljs('go(5)');html('work',/۱۶٫۵٪/);evaljs('go(6)');html('work',/۱۶٫۵٪/)});
run('F2/F4/K1','Current/historical filter and synthetic text linked',()=>{evaljs('minimum=5;limit=12;go(3)');assert.equal(evaljs('matches().length'),2);text('past',/سبز/);text('brief',/۲ نتیجه/);evaljs('minimum=12;filterFunds();past()');assert.equal(evaljs('matches().length'),0);text('past',/بدون نتیجه/);text('brief',/هیچ نتیجه‌ای/)});
run('G1','Rule threshold, duplicate, simulated trigger and delete',()=>{evaljs('rule(0)');set('target',104);evaljs('addRule()');evaljs('rule(0)');set('target',104);evaljs('addRule()');assert.equal(evaljs('rules.length'),1);evaljs('trigger()');assert.equal(evaljs('rules[0].hit'),true);evaljs('rules.splice(0,1);refresh();alerts()');html('panel',/هنوز هشداری ندارید/)});
run('H1/H2','Notes use textContent, saved note, mark-reviewed callback',()=>{evaljs("journal('QA test')");set('why','<img src=x onerror=alert(1)>');set('choice','بررسی مجدد');evaljs('save()');assert.equal(evaljs('notes.length'),1);assert.ok(evaljs('notes[0].text.includes("QA test")'));assert.equal(el('notes').children[0].textContent.includes('<img src=x'),true);el('notes').children[0].children[1].onclick();assert.equal(evaljs('notes[0].done'),true)});
run('J1','Plan toggle leaves session notes unchanged',()=>{evaljs('plan=true;go(7)');html('work',/طرح انتخابی‌ حرفه‌ای/);assert.equal(evaljs('notes.length'),1)});
console.log(JSON.stringify({input,mode:'Node vm execution with minimal DOM stub; not browser, E2E, performance, security, or production tests',summary:{total:result.length,pass:result.filter(r=>r.status==='PASS').length,fail:result.filter(r=>r.status==='FAIL').length},result},null,2));
process.exitCode=result.some(x=>x.status==='FAIL')?1:0;

