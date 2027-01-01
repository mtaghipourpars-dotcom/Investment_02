import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {dirname,resolve} from 'node:path';
import assert from 'node:assert/strict';
const here=dirname(fileURLToPath(import.meta.url));
const c=JSON.parse(readFileSync(resolve(here,'ui-contract.json'),'utf8'));
const bytes=readFileSync(resolve(here,'../..',c.source.path));
assert.equal(createHash('sha256').update(bytes).digest('hex'),c.source.sha256,'Owner reference drift');
const s=bytes.toString('utf8');
assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),c.source.git_blob_sha);
assert.ok(s.includes(c.crm_link.url));
assert.match(s,/<html lang="fa" dir="rtl" data-theme="light">/);
const tabs=Array.from(s.matchAll(/data-tab="([^"]+)" role="tab">([^<]+)<\/button>/g),m=>({id:m[1],label:m[2]}));
assert.deepEqual(tabs,c.tabs);assert.equal(c.default_perspective,'customer');
const css=s.match(/<style>([\s\S]*?)<\/style>/)[1];
for(const [theme,selector] of [['light',':root'],['dark','html[data-theme="dark"]']]){
 const start=css.indexOf(selector+' {');assert.ok(start!==-1,theme);
 const block=css.slice(start,css.indexOf('}',start));
 const actual=Object.fromEntries(Array.from(block.matchAll(/(--[\w-]+):\s*([^;]+);/g),m=>[m[1],m[2]]));
 assert.deepEqual(actual,c.tokens[theme],theme+' token drift');
}
for(const selector of c.reference_selectors)assert.ok(s.includes(selector),'missing '+selector);
console.log('UI REFERENCE PASS: exact SHA-256, 6 tabs, '+Object.keys(c.tokens.light).length+' light and '+Object.keys(c.tokens.dark).length+' dark tokens; source integrity only, NOT rendered UI acceptance.');
