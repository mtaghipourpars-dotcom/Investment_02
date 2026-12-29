// Canonical public evidence store. Annual macroeconomic data is NEVER a live market quote.
import {DatabaseSync} from 'node:sqlite';
import {readFileSync,chmodSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {HttpError} from '../../../platform/app/profile.mjs';
const APP=0x49524d31;
export const SERIES=Object.freeze({
 'FP.CPI.TOTL.ZG':{name:'تورم سالانه مصرف‌کننده',unit:'percent',publisher:'World Bank WDI / IMF IFS',min:-100,max:10000},
 'FP.CPI.TOTL':{name:'شاخص قیمت مصرف‌کننده (۲۰۱۰=۱۰۰)',unit:'index',publisher:'World Bank WDI / IMF IFS',min:0,max:1e9},
 'NY.GDP.MKTP.KD.ZG':{name:'رشد واقعی تولید ناخالص داخلی',unit:'percent',publisher:'World Bank WDI / National accounts',min:-100,max:10000},
 'PA.NUS.FCRF':{name:'نرخ رسمی متوسط سالانه ارز (ریال/دلار)',unit:'IRR/USD',publisher:'World Bank WDI / IMF IFS',min:0,max:1e12}
});
export const apiURL=id=>{if(!Object.hasOwn(SERIES,id))throw Error('UNKNOWN_SERIES');return 'https://api.worldbank.org/v2/country/IRN/indicator/'+id+'?format=json&date=2015:2025&per_page=100'};
const digest=raw=>createHash('sha256').update(raw).digest('hex');
const validDate=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s))&&new Date(s).toISOString().slice(0,10)===s;
const fail=()=>{throw new HttpError(400,'INVALID_MARKET_EVIDENCE')};
export function decodeWorldBank(id,raw){
 const cfg=SERIES[id];if(!Object.hasOwn(SERIES,id)||typeof raw!=='string'||Buffer.byteLength(raw)>250000)fail();
 let x;try{x=JSON.parse(raw)}catch{fail()}
 if(!Array.isArray(x)||x.length!==2||!x[0]||x[0].page!==1||x[0].pages!==1||x[0].sourceid!=='2'||!validDate(x[0].lastupdated)||!Array.isArray(x[1])||x[0].total!==x[1].length||x[1].length!==11)fail();
 const seen=new Set(),rows=[];
 for(const a of x[1]){
  if(a?.indicator?.id!==id||a.countryiso3code!=='IRN'||!/^20(?:1[5-9]|2[0-5])$/.test(a.date)||seen.has(a.date)||!(a.value===null||typeof a.value==='number'&&Number.isFinite(a.value)&&a.value>=cfg.min&&a.value<=cfg.max))fail();
  seen.add(a.date);rows.push({year:Number(a.date),value:a.value,status:a.value===null?'MISSING':'PUBLISHED'});
 }
 return {id,publisher:cfg.publisher,unit:cfg.unit,lastUpdated:x[0].lastupdated,sha256:digest(raw),rows:rows.sort((a,b)=>a.year-b.year)};
}
export const SOURCE_REGISTER=Object.freeze([
 {id:'WDI',name:'World Bank WDI / IMF',url:'https://data.worldbank.org/country/iran-islamic-rep',scope:'annual CPI, GDP and official FX',status:'VERIFIED_API_SNAPSHOT',license:'CC BY-4.0; source attribution',use:'annual context only'},
 {id:'TSETMC',name:'مدیریت فناوری بورس تهران',url:'https://www.tsetmc.com',scope:'exchange trades, instrument master, quotations',status:'BLOCKED_UNVERIFIED_FEED',license:'commercial data rights not verified',use:'no live decision'},
 {id:'CODAL',name:'کدال',url:'https://www.codal.ir',scope:'issuer reports and revisions',status:'BLOCKED_UNVERIFIED_FEED',license:'access/redistribution terms pending',use:'no automated ingestion'},
 {id:'FIPIRAN',name:'فیپیران',url:'https://www.fipiran.ir',scope:'fund NAV, characteristics and disclosures',status:'BLOCKED_UNVERIFIED_FEED',license:'access/redistribution terms pending',use:'no automated ingestion'},
 {id:'CBI',name:'بانک مرکزی ایران',url:'https://www.cbi.ir',scope:'official FX, monetary statistics',status:'BLOCKED_UNVERIFIED_FEED',license:'commercial permission pending',use:'no quote substitution'},
 {id:'SCI',name:'مرکز آمار ایران',url:'https://www.amar.org.ir',scope:'domestic CPI and inflation series',status:'BLOCKED_UNVERIFIED_FEED',license:'commercial permission pending',use:'no automated ingestion'}
]);
export function createEvidenceStore(path){
 if(typeof path!=='string'||!path||path===':memory:')throw Error('DURABLE_FILE_REQUIRED');
 const db=new DatabaseSync(path);try{
 const v=db.prepare('PRAGMA user_version').get().user_version,a=db.prepare('PRAGMA application_id').get().application_id;
 if(!([1,2].includes(v)&&a===APP||v===0&&a===0&&db.prepare("SELECT count(*) n FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%'").get().n===0))throw Error('MARKET_DB_UNSUPPORTED');
 chmodSync(path,0o600);db.exec('PRAGMA busy_timeout=3000;PRAGMA trusted_schema=OFF;PRAGMA foreign_keys=ON;PRAGMA journal_mode=WAL;PRAGMA synchronous=FULL;');
 db.exec('BEGIN IMMEDIATE;');try{const current=db.prepare('PRAGMA user_version').get().user_version;const app=db.prepare('PRAGMA application_id').get().application_id;
 if(current===0&&app===0)db.exec(`CREATE TABLE market_batch(seq INTEGER PRIMARY KEY, series TEXT NOT NULL, sha TEXT NOT NULL, retrieved_date TEXT NOT NULL, provider_update TEXT NOT NULL, raw TEXT NOT NULL, UNIQUE(series,sha)) STRICT;
 CREATE TRIGGER market_update BEFORE UPDATE ON market_batch BEGIN SELECT RAISE(ABORT,'immutable market batch');END;
 CREATE TRIGGER market_delete BEFORE DELETE ON market_batch BEGIN SELECT RAISE(ABORT,'immutable market batch');END;
 PRAGMA application_id=${APP}; PRAGMA user_version=1;`);
 else if(![1,2].includes(current)||app!==APP)throw Error('MARKET_DB_UNSUPPORTED');
 if(current<2){
  db.exec(`CREATE TABLE market_observation(batch_seq INTEGER NOT NULL REFERENCES market_batch(seq),year INTEGER NOT NULL CHECK(year BETWEEN 2015 AND 2025),value REAL,status TEXT NOT NULL CHECK((status='MISSING' AND value IS NULL) OR (status='PUBLISHED' AND value IS NOT NULL)),PRIMARY KEY(batch_seq,year)) STRICT;
  CREATE TRIGGER observation_update BEFORE UPDATE ON market_observation BEGIN SELECT RAISE(ABORT,'immutable market observation');END;
  CREATE TRIGGER observation_delete BEFORE DELETE ON market_observation BEGIN SELECT RAISE(ABORT,'immutable market observation');END;`);
  const insert=db.prepare('INSERT INTO market_observation VALUES(?,?,?,?)');
  for(const b of db.prepare('SELECT * FROM market_batch').all()){
   const d=decodeWorldBank(b.series,b.raw);if(d.sha256!==b.sha)throw Error('MARKET_HASH_MISMATCH');
   for(const r of d.rows)insert.run(b.seq,r.year,r.value,r.status);
  }
  db.exec('PRAGMA user_version=2;');
 }
 db.exec('COMMIT;');}catch(e){db.exec('ROLLBACK;');throw e}
 }catch(e){db.close();throw e}
 function ingest(id,raw,retrievedDate){
  const decoded=decodeWorldBank(id,raw);
  if(!validDate(retrievedDate)||decoded.lastUpdated>retrievedDate)fail();
  db.exec('BEGIN IMMEDIATE;');try{
   const exists=db.prepare('SELECT seq FROM market_batch WHERE series=? AND sha=?').get(id,decoded.sha256);
   if(exists){db.exec('COMMIT');return {seq:exists.seq,duplicate:true}}
   const result=db.prepare('INSERT INTO market_batch(series,sha,retrieved_date,provider_update,raw) VALUES(?,?,?,?,?)').run(id,decoded.sha256,retrievedDate,decoded.lastUpdated,raw);
   const seq=Number(result.lastInsertRowid),insert=db.prepare('INSERT INTO market_observation VALUES(?,?,?,?)');for(const r of decoded.rows)insert.run(seq,r.year,r.value,r.status);
   db.exec('COMMIT');return {seq,duplicate:false};
  }catch(e){db.exec('ROLLBACK');throw e}
 }
 function publicBatch(b){
  if(!b)return null;const decoded=decodeWorldBank(b.series,b.raw);if(decoded.sha256!==b.sha)throw Error('MARKET_HASH_MISMATCH');
  const normalized=db.prepare('SELECT year,value,status FROM market_observation WHERE batch_seq=? ORDER BY year').all(b.seq);if(normalized.length!==decoded.rows.length||normalized.some((r,i)=>r.year!==decoded.rows[i].year||r.status!==decoded.rows[i].status||r.value!==decoded.rows[i].value))throw Error('MARKET_NORMALIZATION_MISMATCH');
  return {...decoded,rows:normalized,seq:b.seq,retrievedDate:b.retrieved_date,sourceUrl:apiURL(b.series),license:'CC BY-4.0',classification:'PUBLISHED_ANNUAL',frequency:'annual',isLive:false};
 }
 function latest(id,asOf){
  if(!Object.hasOwn(SERIES,id)||asOf!==undefined&&!validDate(asOf))fail();
  return publicBatch(db.prepare('SELECT * FROM market_batch WHERE series=? AND (? IS NULL OR retrieved_date<=?) ORDER BY provider_update DESC,retrieved_date DESC,seq DESC LIMIT 1').get(id,asOf??null,asOf??null));
 }
 function overview(asOf){return {classification:'PUBLISHED_ANNUAL_ONLY',marketQuotes:'UNAVAILABLE',qualityPolicy:'no forward fill; no substitution between source classes; annual period only',sourceRegister:SOURCE_REGISTER,series:Object.keys(SERIES).map(id=>({id,...SERIES[id],snapshot:latest(id,asOf),versions:db.prepare('SELECT seq,sha,retrieved_date,provider_update FROM market_batch WHERE series=? AND (? IS NULL OR retrieved_date<=?) ORDER BY seq DESC LIMIT 50').all(id,asOf??null,asOf??null)}))}}
 function purchasingPower({year,nominalReturnBP}){
  if(!Number.isInteger(year)||year<2015||year>2025||!Number.isSafeInteger(nominalReturnBP)||nominalReturnBP<=-10000||nominalReturnBP>1000000)fail();
  const b=latest('FP.CPI.TOTL.ZG'),r=b?.rows.find(x=>x.year===year);
  if(!r||r.value===null||r.value<=-100)return {status:'UNKNOWN',year,nominalReturnBP,realReturnBP:null};
  return {status:'CALCULATED_ANNUAL_USER_INPUT',year,nominalReturnBP,inflationPercent:r.value,realReturnBP:Math.round(((1+nominalReturnBP/10000)/(1+r.value/100)-1)*10000),source:{id:b.id,sha256:b.sha256,retrievedDate:b.retrievedDate,providerUpdate:b.lastUpdated},notPortfolioPerformance:true};
 }
 return {ingest,latest,overview,purchasingPower,close:()=>db.close()};
}
export function seedEvidence(store){
 const manifest=JSON.parse(readFileSync(new URL('./raw/manifest.json',import.meta.url),'utf8'));
 for(const id of Object.keys(SERIES)){
  const raw=readFileSync(new URL('./raw/'+id+'.json',import.meta.url),'utf8'), m=manifest[id];
  if(digest(raw)!==m.sha256||m.url!==apiURL(id))throw Error('SEED_HASH_MISMATCH');
  store.ingest(id,raw,m.retrievedDate);
 }
}
export async function fetchWorldBank(id,{fetcher=fetch}={}){
 const r=await fetcher(apiURL(id),{redirect:'error',signal:AbortSignal.timeout(20000),headers:{Accept:'application/json'}});
 if(!r.ok||!r.headers.get('content-type')?.includes('json'))throw Error('WORLD_BANK_FETCH_FAILED');
 const reader=r.body.getReader(),chunks=[];let size=0;
 try{for(;;){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>250000){await reader.cancel();throw Error('WORLD_BANK_SIZE_LIMIT')}chunks.push(value)}}finally{reader.releaseLock()}
 const raw=new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(chunks));decodeWorldBank(id,raw);return raw;
}
