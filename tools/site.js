const one=s=>document.querySelector(s), all=s=>document.querySelectorAll(s);
const menu=one('#menu'), nav=one('#nav'), dialog=one('dialog');
function toggleMenu(show){
  menu.setAttribute('aria-expanded',show);
  nav.classList.toggle('open',show);
}
menu.onclick=()=>toggleMenu(!nav.classList.contains('open'));
document.addEventListener('click',e=>{if(!e.target.closest('header'))toggleMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape') toggleMenu(false)});
all('[data-tier]').forEach(button=>button.onclick=()=>{
  all('[data-tier]').forEach(b=>b.setAttribute('aria-pressed',b===button));
  all('.table').forEach(t=>t.classList.toggle('inactive',t.id!=='tier'+button.dataset.tier));
});
all('[data-duration]').forEach(button=>button.onclick=()=>{
  const table=button.closest('.table');
  table.querySelectorAll('[data-duration]').forEach(b=>b.setAttribute('aria-pressed',b===button));
  table.querySelectorAll('.plan').forEach(p=>p.classList.toggle('selected',p.dataset.m===button.dataset.duration));
});
function openChat(){
  try{sessionStorage.setItem('iptv-es-chat','1')}catch{}
  if(!dialog.open)dialog.showModal();
}
all('[data-wa]').forEach(b=>b.onclick=openChat);
dialog.addEventListener('click',e=>{if(e.target===dialog||e.target.closest('a'))dialog.close()});
const hero=one('.hero'),sticky=one('#sticky'),prices=one('#planes'),final=one('.final');
let auto=!!hero;
try{if(sessionStorage.getItem('iptv-es-chat'))auto=false}catch{auto=false}
function scrollState(){
 if(!hero)return;
 const y=window.innerHeight,box=prices.getBoundingClientRect();
 sticky.hidden=hero.getBoundingClientRect().bottom>0||(box.top<y&&box.bottom>0)||final.getBoundingClientRect().top<y;
 if(auto&&window.scrollY>(document.documentElement.scrollHeight-y)*.7&&!dialog.open){
   auto=false;openChat();
 }
}
window.addEventListener('scroll',scrollState,{passive:true});
window.addEventListener('resize',scrollState);scrollState();
