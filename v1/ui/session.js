'use strict';
// Fixture session is opaque HttpOnly; neither JWT nor credentials are exposed to browser JS.
let localBusy=false,localActor=null;
function localBroadcast(){try{localStorage.setItem('investment-v1-session-change',crypto.randomUUID())}catch{}}
window.addEventListener('storage',e=>{if(e.key==='investment-v1-session-change')localLock('نشست در برگه دیگری تغییر کرده است. برای جلوگیری از ثبت اشتباه، صفحه را دوباره بارگیری کنید.')});
function localLock(message){
 localActor=null;ledgerReset();document.body.classList.add('local-locked');$('local-gate').hidden=false;$('local-status').textContent=message;
 // erase volatile account state and API-rendered data before another session is selected.
 ops={tab:'profile',status:'idle',profile:null,options:null,history:null,cursors:[{}],pageIndex:0,error:'',busy:false};s=initial();
 if($('modal').open)$('modal').close();render();
}
function localUnlock(actor){
 ledgerReset();localActor={principalId:actor.principalId,tenantId:actor.tenantId};$('local-account').textContent='حساب ساختگی · '+({owner:'مالک',member:'عضو',viewer:'مشاهده‌گر'}[actor.role]??'کاربر');
 document.body.classList.remove('local-locked');$('local-gate').hidden=true;s=initial();render();opsRefresh();
}
async function localFetch(path,body){
 const opts=body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)};
 const r=await fetch(path,{...opts,cache:'no-store',credentials:'same-origin'}),a=await r.json();if(!r.ok||!a.ok)throw Error(a.code||'REQUEST_FAILED');return a;
}
async function localLogin(event){
 event.preventDefault();if(localBusy)return;localBusy=true;$('local-login-btn').disabled=true;$('local-status').textContent='در حال ورود...';
 try{await localFetch('/v1/session/login',{fixtureId:$('local-fixture').value});localBroadcast();location.reload()}
 catch{localLock('ورود آزمایشی موفق نبود. دوباره تلاش کنید.')}
 finally{localBusy=false;$('local-login-btn').disabled=false}
}
async function localLogout(){
 if(localBusy)return;localBusy=true;
 try{await localFetch('/v1/session/logout',{});localBroadcast();location.reload()}
 catch{localLock('خروج کامل تأیید نشد. صفحه را دوباره بارگیری کنید.')}
 finally{localBusy=false}
}
$('local-login-form').addEventListener('submit',localLogin);
$('local-logout').addEventListener('click',localLogout);
localFetch('/v1/me').then(localUnlock).catch(()=>localLock('حساب ساختگی را انتخاب کنید.'));
