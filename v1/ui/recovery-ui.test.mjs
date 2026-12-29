// Integration of actual portfolio domain output with UI renderer; VM, not a real browser.
import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import {summarizeLedger,parseLedgerEvent} from '../data/portfolio-domain.mjs';
const file=name=>readFileSync(new URL(name,import.meta.url),'utf8');
function context(){
 const els=new Map(),el=id=>{if(!els.has(id))els.set(id,{innerHTML:'',textContent:'',open:false,className:'',classList:{add(){},remove(){}},showModal(){this.open=true},close(){this.open=false}});return els.get(id)};
 const ctx=vm.createContext({window:{addEventListener(){}},document:{getElementById:el,body:{classList:{remove(){}}},querySelectorAll(){return[]}},requestAnimationFrame(){},setTimeout(){},clearTimeout(){},Intl,console});
 ctx.window.scrollTo=()=>{};
 vm.runInContext(file('catalog.js')+'\nconst {CAPABILITIES,REFERENCE}=window;',ctx);
 for(const name of ['commercial.js','ops.js','app.js'])vm.runInContext(file(name),ctx);
 return ctx;
}
function demoData(source){const events=[parseLedgerEvent({requestId:randomUUID(),expectedVersion:0,kind:'deposit',account:'A',amountIRR:100001}),parseLedgerEvent({requestId:randomUUID(),expectedVersion:1,kind:'buy',account:'A',symbol:'EQ-DEMO',quantity:1,unitPriceIRR:10000,feeIRR:1})];return {...summarizeLedger(events,source),events:events.map((e,i)=>({...e,seq:i+1,createdAt:'2026-12-28T09:00:00Z',correlation:randomUUID()})),nextBefore:null}}
test('actual ledger API shape renders holdings, exact rial/toman, and legacy disclaimer',()=>{const ctx=context();ctx.result=demoData('initial');const html=vm.runInContext('ledger.data=result;portfolio()',ctx);assert.match(html,/سهم نمونه/);assert.match(html,/۹۰٬۰۰۰ ریال/);assert.match(html,/۱۲٬۰۰۰ ریال/);assert.match(html,/تصویر آموزشی مستقل/);assert.match(html,/هیچ پول یا سفارشی ارسال نمی‌شود/);});
test('stale ledger response renders unknown value and no zero-price substitution',()=>{const ctx=context();ctx.result=demoData('stale');const html=vm.runInContext('ledger.data=result;ledgerPanel()',ctx);assert.match(html,/fixture-stale/);assert.match(html,/نامعلوم/);assert.match(html,/۹۰٬۰۰۰ ریال/);});
test('missing ledger and server failure render explicit retry state',()=>{const ctx=context();const html=vm.runInContext('ledger.error="<blocked>";ledgerPanel()',ctx);assert.match(html,/&lt;blocked&gt;/);assert.match(html,/بارگیری دفتر/);assert.ok(!html.includes('<blocked>'));});
