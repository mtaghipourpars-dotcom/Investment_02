// Presentation-only adapter. Existing app, ledger, fit and vault controllers remain authoritative.
const by = id => document.getElementById(id);
function route(name) { location.hash=name; }
const moved=new Map();
function openDialog(id,node,target,routeName){
  const dialog=by(id);
  if(dialog.open)return;
  const marker=document.createComment('canonical control location');
  node.before(marker);moved.set(id,{node,marker});
  by(target).append(node);dialog.dataset.route=routeName;dialog.showModal();
}
for(const id of ['profileDrawer','addAssetModal']){
  by(id).addEventListener('close',()=>{
    const m=moved.get(id);if(m){m.marker.replaceWith(m.node);moved.delete(id)}
  });
}
for(const b of document.querySelectorAll('[data-close-dialog]'))b.onclick=()=>by(b.dataset.closeDialog).close();
window.addEventListener('hashchange',()=>{
  for(const id of ['profileDrawer','addAssetModal'])if(by(id).open&&location.hash!=='#'+by(id).dataset.route)by(id).close();
});
by('headerEditProfileBtn').addEventListener('click', () => {
  route('investor');openDialog('profileDrawer',document.querySelector('.fit-profile'),'profile-drawer-content','investor');
});
by('studio-profile-link').addEventListener('click', () => route('investor'));
by('headerAddAssetBtn').addEventListener('click', () => {
  by('start').click();
  const ledger=!by('ledger-panel').hidden&&!by('ledger-workspace').hidden;
  openDialog('addAssetModal',by(ledger?'ledger-form':'entry'),'asset-modal-content','assets');
});
by('hide-entry').addEventListener('click',()=>{if(by('addAssetModal').open)by('addAssetModal').close()});
by('headerVaultBtn').addEventListener('click', () => {route('quality');by('vault').open=true});
by('headerGovBtn').addEventListener('click', () => route('quality'));
by('themeToggleBtn').addEventListener('click', () => {
  const select=by('theme-select');select.value=select.value==='light'?'dark':'light';select.dispatchEvent(new Event('change'));
});
// Reuse already rendered canonical states; no additional rate calculations.
document.addEventListener('sarang-summary',()=>{
  const target=by('studio-market-preview');target.replaceChildren();
  for(const item of Array.from(by('market-items').children).slice(0,3)){
    const card=item.cloneNode(true);card.classList.add('studio-market-card');target.append(card);
  }
});
document.addEventListener('sarang-summary-error',()=>by('studio-market-preview').replaceChildren());
// Nothing here performs financial calculations, stores data, simulates quotes, or infers permissions.
