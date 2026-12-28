import fs from 'node:fs/promises';
const assets={};
for(const name of ['index.html','style.css','catalog.js','commercial.js','ops.js','app.js'])assets['/'+name]=await fs.readFile('dist/'+name,'utf8');
assets['/']=assets['/index.html'];
const api=await fs.readFile('operational/api.mjs','utf8');
const serve=`
const assets=${JSON.stringify(assets)};
export default {async fetch(request,env){
 const result=await api(request,env);if(result)return result;
 if(!request.headers.get('oai-authenticated-user-id'))return new Response('Authentication required',{status:401,headers:{'Cache-Control':'no-store'}});
 if(request.method!=='GET'&&request.method!=='HEAD')return new Response('Method not allowed',{status:405});
 const path=new URL(request.url).pathname;
 if(!Object.hasOwn(assets,path))return new Response('Not found',{status:404});
 const type=path.endsWith('.js')?'text/javascript':path.endsWith('.css')?'text/css':'text/html';
 return new Response(request.method==='HEAD'?null:assets[path],{headers:{
 'Content-Type':type+'; charset=utf-8','Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',
 'Permissions-Policy':'camera=(), microphone=(), geolocation=()',
 'Content-Security-Policy':"default-src 'self'; script-src 'self'; script-src-attr 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self' https://chatgpt.com; form-action 'self'"
 }});
}};
`;
await fs.mkdir('dist/server',{recursive:true});await fs.writeFile('dist/server/index.js',api+'\n'+serve);
await fs.mkdir('dist/.openai',{recursive:true});
await fs.copyFile('.openai/hosting.json','dist/.openai/hosting.json');
await fs.cp('drizzle','dist/.openai/drizzle',{recursive:true});
