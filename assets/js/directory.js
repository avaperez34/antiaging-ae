(function(){
  var form=document.getElementById('filters'), list=document.getElementById('list'), count=document.getElementById('count'), chips=document.getElementById('chips'), more=document.getElementById('more'), shown=24, D;
  var tog=document.querySelector('.filters-toggle'); if(tog) tog.addEventListener('click',function(){ var f=tog.parentNode; f.classList.toggle('open'); tog.setAttribute('aria-expanded',f.classList.contains('open')); });
  function norm(s){ return String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,''); }
  function state(){ var s={q:form.q.value.trim(),emirate:form.emirate.value,type:form.type.value,regulator:form.regulator.value,evidence:form.evidence.value,lang:form.lang.value,jci:form.jci.checked,svc:[]};
    form.querySelectorAll('input[name=svc]:checked').forEach(function(i){ s.svc.push(i.value); }); return s; }
  function fromURL(){ var u=new URLSearchParams(location.search);
    ['q','emirate','type','regulator','evidence','lang'].forEach(function(k){ if(u.get(k)!=null){ var el=form.elements[k]; if(k!=='q'&&el.tagName==='SELECT'&&![].some.call(el.options,function(o){return o.value===u.get(k);})) return; el.value=u.get(k); } });
    if(u.get('jci')) form.jci.checked=true; (u.get('svc')||'').split(',').forEach(function(v){ var el=form.querySelector('input[name=svc][value="'+v+'"]'); if(el) el.checked=true; }); }
  function toURL(s){ var u=new URLSearchParams(); ['q','emirate','type','regulator','evidence','lang'].forEach(function(k){ if(s[k]) u.set(k,s[k]); }); if(s.jci) u.set('jci','1'); if(s.svc.length) u.set('svc',s.svc.join(','));
    var qs=u.toString(); history.replaceState(null,'',location.pathname+(qs?'?'+qs:'')+location.hash); }
  function match(c,s){
    if(s.emirate&&c.emirate!==s.emirate) return false; if(s.type&&c.type!==s.type) return false; if(s.regulator&&c.regulator!==s.regulator) return false;
    if(s.evidence&&!c.evidence.some(function(e){return e.k===s.evidence;})) return false; if(s.lang&&c.langs.indexOf(s.lang)<0) return false; if(s.jci&&!c.jci) return false;
    if(s.svc.length&&!s.svc.every(function(k){ return c.services.indexOf(k)>=0; })) return false;
    if(s.q){ var hay=norm([c.name,c.area,c.city,c.emirate,c.legal.join(' '),c.services.map(function(k){return D.svcMap[k];}).join(' '),D.typeMap[c.type]].join(' '));
      if(!norm(s.q).split(/\s+/).every(function(t){ return hay.indexOf(t)>=0; })) return false; }
    return true; }
  function render(reset){ var s=state(); if(reset) shown=24; toURL(s);
    var r=D.clinics.filter(function(c){ return match(c,s); });
    count.textContent=r.length+' of '+D.clinics.length+' listings · alphabetical';
    var c=[]; if(s.q) c.push(['q','“'+s.q+'”']); if(s.emirate) c.push(['emirate',s.emirate]); if(s.type) c.push(['type',D.typeMap[s.type]]); if(s.regulator) c.push(['regulator',s.regulator]); if(s.evidence) c.push(['evidence',D.ev[s.evidence]]); if(s.lang) c.push(['lang',s.lang]); if(s.jci) c.push(['jci','JCI-accredited']);
    s.svc.forEach(function(k){ c.push(['svc:'+k,D.svcMap[k]]); });
    chips.innerHTML=c.map(function(x){ return '<button class="chip" type="button" data-k="'+AA.esc(x[0])+'" aria-label="Remove filter '+AA.esc(x[1])+'">'+AA.esc(x[1])+' ×</button>'; }).join('');
    list.innerHTML=r.length? r.slice(0,shown).map(function(x){ return AA.card(x,D); }).join('') : '<div class="empty">No listing matches all of these filters. Try removing one.</div>';
    more.hidden=r.length<=shown; more.textContent='Show more ('+(r.length-shown)+' remaining)'; }
  chips.addEventListener('click',function(e){ var b=e.target.closest('.chip'); if(!b) return; var k=b.getAttribute('data-k');
    if(k.indexOf('svc:')===0){ var el=form.querySelector('input[name=svc][value="'+k.slice(4)+'"]'); if(el) el.checked=false; } else if(k==='jci') form.jci.checked=false; else form.elements[k].value=''; render(true); });
  more.addEventListener('click',function(){ shown+=24; render(false); });
  form.addEventListener('input',function(){ render(true); }); form.addEventListener('change',function(){ render(true); }); form.addEventListener('submit',function(e){ e.preventDefault(); });
  form.addEventListener('reset',function(){ setTimeout(function(){ render(true); },0); });
  AA.bindCompare(list);
  AA.load().then(function(d){ D=d; fromURL(); var hq=document.getElementById('hq'); if(hq) hq.value=form.q.value; render(true); }).catch(function(){ count.textContent='Sorry, the directory could not be loaded.'; });
})();
