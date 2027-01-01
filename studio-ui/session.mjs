// Candidate session facade. Token remains in the canonical backend controller closure.
let authenticatedCall=null, role='NORMAL', generation=0;
const by=id=>document.getElementById(id);
const privileged=()=>role==='ADMIN'||role==='PROFESSIONAL';
function enforceView(){
  const link=document.querySelector('[data-tab="archetypes"]');
  if(link)link.hidden=!privileged();
  if(!privileged()&&location.hash==='#outlook')location.hash='home';
  by('studio-admin').hidden=role!=='ADMIN';
  by('studio-role').textContent=authenticatedCall?({NORMAL:'کاربر عادی',PROFESSIONAL:'کاربر حرفه‌ای',ADMIN:'مدیر'}[role]):'نمونه بدون ورود';
  if(!authenticatedCall){by('studio-users').replaceChildren();by('studio-admin-form').reset();by('studio-admin-status').textContent=''}
}
window.addEventListener('hashchange',enforceView);
export async function beginSession(call){
  const g=++generation;authenticatedCall=call;role='NORMAL';enforceView();
  try{const r=await call('studio/role');if(g!==generation)return;if(['NORMAL','PROFESSIONAL','ADMIN'].includes(r.role))role=r.role;enforceView();}
  catch{if(g===generation){role='NORMAL';enforceView()}}
}
export function endSession(){generation++;authenticatedCall=null;role='NORMAL';enforceView();by('out-results').replaceChildren();by('out-chart').hidden=true;}
export async function fitRequest(payload, ledger){
  if(ledger){
    if(!authenticatedCall)throw Error('AUTH_REQUIRED');
    return authenticatedCall('studio/fit',payload);
  }
  const r=await fetch('/api/backend/studio/fit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),cache:'no-store'});
  if(!r.ok)throw Error('FIT_REQUEST_FAILED');return r.json();
}
export async function outlookRequest(payload){
  if(!authenticatedCall||!privileged())throw Error('ROLE_FORBIDDEN');
  return authenticatedCall('outlook',payload);
}
function report(s){by('studio-admin-status').textContent=s}
async function reloadUsers(){
  if(role!=='ADMIN'||!authenticatedCall)return;
  const g=generation,r=await authenticatedCall('studio/users');if(g!==generation)return;
  const list=by('studio-users');list.replaceChildren();
  for(const u of r.users){
    const row=document.createElement('li'),label=document.createElement('span'),select=document.createElement('select'),save=document.createElement('button');
    label.textContent=u.alias;select.setAttribute('aria-label','نقش '+u.alias);
    for(const [v,t] of [['NORMAL','عادی'],['PROFESSIONAL','حرفه‌ای'],['ADMIN','مدیر']]){
      const op=document.createElement('option');op.value=v;op.textContent=t;select.append(op)
    }
    select.value=u.role;save.textContent='تغییر نقش';save.type='button';save.className='outline';
    save.onclick=async()=>{try{await authenticatedCall('studio/roles',{alias:u.alias,role:select.value});await beginSession(authenticatedCall);await reloadUsers();report('نقش ثبت شد.')}catch{report('تغییر نقش پذیرفته نشد.')}};row.append(label,select,save);list.append(row);
  }
}
by('studio-users-refresh').onclick=()=>reloadUsers().catch(()=>report('دریافت ناموفق'));
by('studio-admin-form').onsubmit=async e=>{
  e.preventDefault();const p=by('studio-user-password').value;by('studio-user-password').value='';
  if(!authenticatedCall||role!=='ADMIN')return;
  try{await authenticatedCall('studio/users',{alias:by('studio-user-alias').value,password:p,role:by('studio-user-role').value,synthetic_consent:by('studio-user-consent').checked});e.target.reset();await reloadUsers();report('حساب نمونه ساخته شد.')}catch{report('ساخت حساب پذیرفته نشد.')}
};
enforceView();
