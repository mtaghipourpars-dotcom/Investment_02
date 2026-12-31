// Only a non-sensitive, allowlisted visual preference. Never store user/portfolio data.
const KEY="sarang.theme.v1";
const allowed=new Set(["light","dark"]);
const select=document.getElementById("theme-select");
function apply(value){
  const theme=allowed.has(value)?value:"light";
  document.documentElement.dataset.theme=theme;
  select.value=theme;
  document.dispatchEvent(new Event("sarang-theme-change"));
}
let initial="light";
try{initial=localStorage.getItem(KEY)??"light"}catch{/* disabled storage: still usable */}
apply(initial);
select.addEventListener("change",()=>{
  apply(select.value);
  try{localStorage.setItem(KEY,select.value)}catch{/* current session remains usable */}
});
window.addEventListener("storage",event=>{
  if(event.key===KEY||event.key===null)apply(event.newValue);
});
