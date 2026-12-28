import http from 'node:http';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync} from 'node:fs';
import {randomBytes} from 'node:crypto';
import {Readable} from 'node:stream';
import {api} from './api.mjs';
export function sqliteAdapter(path=':memory:'){
 const db=new DatabaseSync(path);db.exec('PRAGMA foreign_keys=ON; PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000;');
 db.exec(readFileSync(new URL('../drizzle/0000_operational.sql',import.meta.url),'utf8'));
 const wrap=(sql,params=[])=>({bind(...p){return wrap(sql,p)},first(){return db.prepare(sql).get(...params)??null},all(){return {results:db.prepare(sql).all(...params)}},run(){return db.prepare(sql).run(...params)}});
 return {raw:db,prepare:wrap,batch(stmts){db.exec('BEGIN IMMEDIATE');try{const result=stmts.map(s=>s.run());db.exec('COMMIT');return result}catch(e){db.exec('ROLLBACK');throw e}},close(){db.close()}};
}
export function localServer({dbPath=':memory:',users=1000}={}){
 const db=sqliteAdapter(dbPath),tokens=Array.from({length:users},()=>randomBytes(32).toString('hex')),identities=new Map(tokens.map((t,i)=>[t,'local-test-'+i]));
 let active=0,peak=0,total=0;
 const server=http.createServer(async(req,res)=>{
  active++;peak=Math.max(active,peak);total++;
  try{
   const url=new URL(req.url,'http://127.0.0.1:'+server.address().port);
   const id=identities.get((req.headers.authorization||'').replace(/^Bearer /,''));
   // Never accept caller-supplied identity headers. This adapter exists only on localhost.
   const headers=new Headers();for(const [k,v] of Object.entries(req.headers)){if(!k.startsWith('oai-authenticated-')&&k!=='authorization'&&typeof v==='string')headers.set(k,v)}
   if(id)headers.set('oai-authenticated-user-id',id);
   const init={method:req.method,headers};if(!['GET','HEAD'].includes(req.method)){init.body=Readable.toWeb(req);init.duplex='half'}
   const result=await api(new Request(url,init),{DB:db});
   if(!result){res.writeHead(404);res.end();return}
   res.writeHead(result.status,Object.fromEntries(result.headers));res.end(Buffer.from(await result.arrayBuffer()))
  }catch{if(!res.headersSent)res.writeHead(500);res.end('local failure')}
  finally{active--}
 });
 server.keepAliveTimeout=30000;server.maxConnections=2200;server.requestTimeout=15000;server.headersTimeout=10000;
 return {db,server,tokens,stats:()=>({peakHandlers:peak,requests:total}),async start(){await new Promise((ok,err)=>{server.once('error',err);server.listen({port:0,host:'127.0.0.1',backlog:2048},ok)});return 'http://127.0.0.1:'+server.address().port},async close(){server.closeAllConnections();await new Promise(resolve=>server.close(resolve));db.close()}};
}
