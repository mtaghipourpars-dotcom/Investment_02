// Test the actual presentation functions with a minimal DOM/canvas double.
// This is not a browser-rendering or accessibility certification.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const source=fs.readFileSync(new URL('./web/app.mjs',import.meta.url),'utf8');
const fragment=source.slice(source.indexOf('const chartColors='),source.indexOf('let entries='));
function setup(){
  const arcs=[];
  const ctx={clearRect(){},beginPath(){},arc(...a){arcs.push(a)},stroke(){}};
  const canvas={hidden:false,getContext:()=>ctx,setAttribute(){}};
  const parent={hidden:false,children:[]};
  const add=(tag,p,value,cls)=>{const node={tag,value,cls,children:[],setAttribute(){}};p.children.push(node);return node};
  const context=vm.createContext({$:()=>canvas,clear:()=>{parent.children=[];return parent},add,irrToToman:x=>String(x/10),Math,Number,Array});
  vm.runInContext(fragment,context);
  return {canvas,parent,arcs,chart:(a,b)=>context.renderAllocationChart(a,b),comparison:p=>context.renderValueComparison(p)};
}
const shares=(...w)=>w.map(tenths=>({share:{tenths}}));
test('known allocation uses exactly approved shares, no synthetic segments',()=>{
  const r=setup();r.chart(shares(526,316,158),true);assert.equal(r.canvas.hidden,false);
  assert.equal(r.arcs.length,3);assert.ok(Math.abs(r.arcs[2][4]-r.arcs[0][3]-2*Math.PI)<1e-12);
});
test('empty, invalid and unavailable shares clear the visual',()=>{
  const r=setup();
  for(const [a,b] of [[[],true],[shares(1000),false],[shares(500,501),true],[shares(500,-1,501),true],[shares(500,null),true]]){r.chart(a,b);assert.equal(r.canvas.hidden,true)}
  r.chart(shares(1000,0),true);assert.equal(r.arcs.length,1);assert.equal(r.canvas.hidden,false);
});
test('two observations have common absolute scale, unavailable data hides them',()=>{
  const r=setup();r.comparison({status:"SAMPLE",start_irr:2018000000,end_irr:2280000000});
  assert.equal(r.parent.hidden,false);
  assert.deepEqual(r.parent.children.slice(1).map(row=>[row.children[2].max,row.children[2].value]),[[2280000000,2018000000],[2280000000,2280000000]]);
  for(const p of [{},{status:"SAMPLE",start_irr:1,end_irr:null},{status:"SAMPLE",start_irr:0,end_irr:0},{status:"SAMPLE",start_irr:-1,end_irr:2},{status:"MISSING",start_irr:1,end_irr:2}]){r.comparison(p);assert.equal(r.parent.hidden,true);assert.equal(r.parent.children.length,0)}
});
