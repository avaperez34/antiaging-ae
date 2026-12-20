/* AntiAging.ae shared helpers */
var AA=(function(){
  var KEY='aa-compare', data=null, p=null;
  function load(){ if(data) return Promise.resolve(data); if(!p) p=fetch('/data/clinics.json').then(function(r){ if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }).then(function(j){
    j.svcMap={}; j.services.forEach(function(s){ j.svcMap[s[0]]=s[1]; }); j.typeMap={}; j.types.forEach(function(t){ j.typeMap[t[0]]=t[1]; }); j.regMap={}; j.regs.forEach(function(r){ j.regMap[r[0]]=r[1]; });
    j.byId={}; j.clinics.forEach(function(c){ j.byId[c.id]=c; }); data=j; return j; }); return p; }
  function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];}); }
  var NS='<span class="ns">Not stated by our sources</span>';
  function compareList(){ try{ var a=JSON.parse(localStorage.getItem(KEY)||'[]'); return Array.isArray(a)?a.slice(0,4):[]; }catch(e){ return []; } }
  function setCompare(a){ try{ localStorage.setItem(KEY,JSON.stringify(a.slice(0,4))); }catch(e){} updateNavCount(); }
  function toggleCompare(id,on){ var a=compareList(), i=a.indexOf(id); if(on&&i<0){ if(a.length>=4){ alert('You can compare up to 4 clinics. Remove one first.'); return false; } a.push(id); } if(!on&&i>=0) a.splice(i,1); setCompare(a); return true; }
  function updateNavCount(){ var n=compareList().length; document.querySelectorAll('[data-cmp-count]').forEach(function(el){ el.textContent=n; el.hidden=!n; }); }
  function loc(c){ return [c.area, c.city&&c.city!==c.area?c.city:null, c.emirate].filter(Boolean).join(', '); }
  function card(c,D){
    var inC=compareList().indexOf(c.id)>=0, ev=c.evidence[0]||{}, sv=c.services.slice(0,5);
    return '<article class="card"><div class="top"><span class="pill">'+esc(c.emirate)+'</span><span>'+esc(D.typeMap[c.type]||c.type)+' · '+esc(c.regulator)+'</span></div>'+
      '<h3><a href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'clinic/'+encodeURIComponent(c.id)+'.html">'+esc(c.name)+'</a></h3><p class="loc">'+esc(loc(c))+'</p>'+
      '<span class="ev '+esc(ev.k)+'">'+esc(D.ev[ev.k]||'')+(c.jci?' · JCI-accredited':'')+'</span>'+
      '<div class="tags">'+sv.map(function(k){ return '<span class="tag">'+esc(D.svcMap[k])+'</span>'; }).join('')+(c.services.length>5?'<span class="tag more">+'+(c.services.length-5)+' more</span>':'')+'</div>'+
      '<div class="foot"><label class="cmp-toggle"><input type="checkbox" data-cmp="'+esc(c.id)+'"'+(inC?' checked':'')+'> Compare</label><a class="more" href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'clinic/'+encodeURIComponent(c.id)+'.html">Details →</a></div></article>';
  }
  function bindCompare(root){ root.addEventListener('change',function(e){ var t=e.target; if(t&&t.matches&&t.matches('[data-cmp]')){ if(!toggleCompare(t.getAttribute('data-cmp'),t.checked)) t.checked=false; } }); }
  function init(){ var b=document.querySelector('.menu-btn'), n=document.querySelector('.nav'); if(b&&n) b.addEventListener('click',function(){ n.classList.toggle('open'); b.setAttribute('aria-expanded',n.classList.contains('open')); }); updateNavCount(); }
  document.addEventListener('DOMContentLoaded',init);
  return {load:load,esc:esc,NS:NS,compareList:compareList,setCompare:setCompare,toggleCompare:toggleCompare,card:card,bindCompare:bindCompare,loc:loc};
})();
(function(){var s=document.createElement('script');s.src='assets/js/infinitle.js';s.defer=true;document.head.appendChild(s);})();
/* inf-legal-nav */
(function(){
  function mount(){
    if (document.querySelector('.inf-legal')) return;
    var net = document.querySelector('nav.inf-net');
    if (!net) return;
    var ar = /^ar\b/i.test(document.documentElement.lang || '');
    var nav = document.createElement('nav');
    nav.className = 'inf-legal';
    nav.setAttribute('aria-label', ar ? 'قانوني' : 'Legal');
    nav.innerHTML = ar
      ? '<a href="privacy.html">الخصوصية</a><span aria-hidden="true"> · </span><a href="contact.html">اتصل بنا</a>'
      : '<a href="privacy.html">Privacy</a><span aria-hidden="true"> · </span><a href="contact.html">Contact</a>';
    net.insertAdjacentElement('afterend', nav);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount);
  else mount();
})();
