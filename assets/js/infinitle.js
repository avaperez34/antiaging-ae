/* Infinitle assistant v1 - runs entirely in the browser on this site's own JSON data.
   No external requests, no API keys, no cookies, no tracking. */
(function(){
'use strict';
if(window.__infinitle) return; window.__infinitle = true;
var esc = function(s){ return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];}); };
var STOP = new RegExp('^(?:'+('a an the and or of to in on at near with for from by me my our we i you your it its is are was were be do does did can could would should will '+
 'show find list give get tell want wanna need looking look search any some all which what where who how many much more most less than also please there here have has had '+
 'that this these those one ones kids kid child children son daughter family best top good great nice cheap cheapest affordable budget under below over above '+
 'around about between max maximum min minimum least up upto per year yearly month annual aed usd sar qar bhd omr kwd dollar dollars dirham dirhams '+
 'million thousand rated rating ratings fee fees tuition price prices priced cost costs curriculum curricula language languages teach teaches teaching taught '+
 'school schools project projects development developments community communities property properties real estate new gulf gcc middle east area areas city cities '+
 'country countries type types status handover delivery delivered lowest highest sorted option options recommend suggestions suggest something anything everything stuff things thing').split(' ').join('|')+')$');

/* ---- shared parsing helpers ---- */
var MULT = {k:1e3,thousand:1e3,m:1e6,mn:1e6,million:1e6,b:1e9,billion:1e9};
var CURW = {aed:'AED',dh:'AED',dhs:'AED',dirham:'AED',dirhams:'AED',usd:'USD','us$':'USD','$':'USD',dollar:'USD',dollars:'USD',sar:'SAR',riyal:'SAR',riyals:'SAR',qar:'QAR',bhd:'BHD',bd:'BHD',omr:'OMR',kwd:'KWD'};
/* finds money amounts, e.g. "under AED 60,000", "$1.5m", "below 40k", "between 20k and 40k". Returns {min,max,cur,rest} */
function parseMoney(q){
  var re=/(?:(aed|usd|sar|qar|bhd|omr|kwd|us\$|\$|dhs?)\s*)?(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*(k|m|mn|million|thousand|billion|b)?\b\s*(aed|usd|dollars?|dirhams?|sar|riyals?|qar|bhd|bd|omr|kwd|dhs?)?/g;
  var m, found=[], rest=q;
  while((m=re.exec(q))){
    var raw=m[2].replace(/,/g,''), val=parseFloat(raw), suf=m[3]&&m[3].toLowerCase(), cur=(m[1]||m[4]||'').toLowerCase();
    if(suf) val*=MULT[suf];
    var isYear = !suf && !cur && /^20[0-4]\d$/.test(raw);
    if(isYear || (!suf && !cur && val<1000) ) continue;
    var before=q.slice(Math.max(0,m.index-24),m.index);
    var dir = /(under|below|less than|up to|upto|max(?:imum)?|at most|within|cheaper than|no more than|<)\s*(?:aed|usd|us\$|\$|sar|qar|\s)*$/.test(before) ? 'max'
            : /(over|above|more than|at least|min(?:imum)?|from|starting|>)\s*(?:aed|usd|us\$|\$|sar|qar|\s)*$/.test(before) ? 'min' : '';
    found.push({val:val,cur:CURW[cur]||'',dir:dir,text:m[0],idx:m.index});
  }
  if(!found.length) return {rest:q};
  var out={cur:'',rest:q};
  found.forEach(function(f){ if(f.cur && !out.cur) out.cur=f.cur; });
  if(found.length>=2 && /between|from .* to|\bto\b|-/.test(q)){
    var a=found[0].val,b=found[1].val; out.min=Math.min(a,b); out.max=Math.max(a,b);
  } else {
    var f=found[0]; if(f.dir==='min') out.min=f.val; else out.max=f.val;
  }
  found.slice(0,2).forEach(function(f){ out.rest=out.rest.replace(f.text,' '); });
  out.rest=out.rest.replace(/\b(under|below|less than|up to|upto|max(?:imum)?|at most|within|cheaper than|no more than|over|above|more than|at least|min(?:imum)?|starting|between)\b/g,' ');
  return out;
}
function take(q, re){ var m=q.match(re); return m ? {hit:m, rest:q.replace(re,' ')} : null; }
function tokens(rest){ return rest.split(/[^a-z0-9\u0600-\u06ff'\-]+/).filter(function(t){ return t && t.length>1 && !STOP.test(t) && !/^(in|and|of|or)$/.test(t); }); }
function stem(t){ return t.replace(/'s$/,'').replace(/ies$/,'y').replace(/s$/,''); }
function wordRe(w){ var b=stem(w).replace(/[.*+?^${}()|[\]\\]/g,'\\$&'); return new RegExp('(?:^|[^a-z0-9])'+b+'(?:s|es|ies|y)?(?![a-z0-9])'); }
function fmtN(n){ return Math.round(n).toLocaleString('en-US'); }

/* ---- UI ---- */
var CSS = [
'.inf-btn{position:fixed;right:18px;bottom:18px;z-index:70;display:flex;align-items:center;gap:8px;height:54px;padding:0 18px 0 8px;border:0;border-radius:999px;background:#fff;color:#1C1633;font:600 14px/1 var(--sans,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif);cursor:pointer;box-shadow:0 6px 24px rgba(28,22,51,.28),0 0 0 2px rgba(255,255,255,.9);transition:transform .15s,bottom .25s}',
'.inf-btn:hover{transform:translateY(-2px)}.inf-btn:focus-visible,.inf-panel button:focus-visible,.inf-panel input:focus-visible,.inf-panel a:focus-visible{outline:3px solid #E5447F;outline-offset:2px}',
'.inf-btn img{width:46px;height:auto;display:block}',
'.inf-spin{display:inline-grid;place-items:center;perspective:180px;flex:none;line-height:0}',
'.inf-spin img{transform-origin:50% 50%;animation:inf-face-spin 5.5s ease-in-out infinite;backface-visibility:visible;will-change:transform}',
'@keyframes inf-face-spin{0%,72%{transform:rotateY(0deg)}94%{transform:rotateY(360deg)}100%{transform:rotateY(360deg)}}',
'@keyframes inf-face-spin-once{from{transform:rotateY(0deg)}to{transform:rotateY(360deg)}}',
'.inf-btn:hover .inf-spin img,.inf-logo:hover .inf-spin img,.network:hover .inf-spin img,.inf-spin:hover img{animation:inf-face-spin-once 1.2s ease-in-out}',
'.inf-panel{position:fixed;right:18px;bottom:84px;z-index:71;width:392px;max-width:calc(100vw - 20px);height:min(600px,calc(100vh - 110px));display:none;flex-direction:column;background:var(--ivory,#faf8f3);color:var(--ink,#0E1726);border:1px solid rgba(28,22,51,.14);border-radius:18px;box-shadow:0 24px 60px rgba(14,23,38,.35);overflow:hidden;font:400 14px/1.45 var(--sans,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif)}',
'.inf-panel.open{display:flex}',
'.inf-head{display:flex;align-items:center;gap:10px;padding:10px 12px;background:var(--ink,#0E1726);color:#fff}',
'.inf-head .inf-logo{flex:none;width:52px;height:38px;border-radius:12px;background:#fff;display:grid;place-items:center}.inf-head .inf-logo img{width:42px;display:block}',
'.inf-head b{display:block;font-size:15px;line-height:1.2}.inf-head small{display:block;font-size:11.5px;opacity:.75;line-height:1.25}',
'.inf-head .inf-x{margin-left:auto;background:none;border:0;color:#fff;font-size:26px;line-height:1;cursor:pointer;padding:4px 8px;border-radius:8px}.inf-head .inf-x:hover{background:rgba(255,255,255,.14)}',
'.inf-log{flex:1;overflow:auto;padding:12px;display:flex;flex-direction:column;gap:10px;-webkit-overflow-scrolling:touch}',
'.inf-m{max-width:92%;padding:9px 12px;border-radius:14px;word-wrap:break-word;overflow-wrap:anywhere}',
'.inf-m.bot{align-self:flex-start;background:#fff;border:1px solid var(--line,#e7e2d8);border-top-left-radius:4px}',
'.inf-m.me{align-self:flex-end;background:var(--ink,#0E1726);color:#fff;border-top-right-radius:4px}',
'.inf-m p{margin:0 0 6px}.inf-m p:last-child{margin-bottom:0}',
'.inf-int{display:flex;flex-wrap:wrap;gap:4px;margin:2px 0 8px}.inf-int span{font-size:11.5px;background:#f1ece0;border:1px solid var(--line,#e7e2d8);border-radius:999px;padding:1px 8px;color:#4a4a55}',
'.inf-res{display:block;margin:6px 0 0;padding:8px 10px;border:1px solid var(--line,#e7e2d8);border-radius:10px;background:var(--ivory,#faf8f3);text-decoration:none;color:inherit}',
'.inf-res:hover{border-color:var(--gold,#b08d4c);box-shadow:0 2px 8px rgba(14,23,38,.08)}.inf-res b{display:block;font-size:14px;color:var(--ink,#0E1726)}.inf-res span{display:block;font-size:12.5px;color:#5a6270;margin-top:1px}',
'.inf-all{display:inline-block;margin-top:8px;font-weight:600;color:var(--ink,#0E1726);text-decoration:underline;text-underline-offset:2px}',
'.inf-note{font-size:12.5px;color:#5a6270}',
'.inf-ex{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.inf-ex button{font:inherit;font-size:12.5px;text-align:left;background:#fff;color:var(--ink,#0E1726);border:1px solid var(--gold,#b08d4c);border-radius:999px;padding:5px 11px;cursor:pointer}.inf-ex button:hover{background:var(--ink,#0E1726);color:#fff}',
'.inf-form{display:flex;gap:8px;padding:10px 12px;border-top:1px solid var(--line,#e7e2d8);background:#fff}',
'.inf-form input{flex:1;min-width:0;font:inherit;font-size:16px;border:1px solid var(--line,#d9d3c4);border-radius:999px;padding:9px 14px;color:var(--ink,#0E1726);background:#fff}',
'.inf-form button{flex:none;font:inherit;font-weight:700;border:0;border-radius:999px;padding:0 16px;background:linear-gradient(135deg,#6A3DF0,#E5447F 60%,#FF8A3D);color:#fff;cursor:pointer}',
'.inf-foot{padding:5px 12px 8px;text-align:center;font-size:11.5px;color:#7a808c;background:#fff}',
'@media (max-width:640px){.inf-btn{right:12px;bottom:12px;width:56px;height:56px;padding:0;justify-content:center}.inf-btn img{width:42px}.inf-btn .inf-lbl{display:none}',
'.inf-panel{left:8px;right:8px;width:auto;max-width:none;bottom:8px;height:min(78vh,calc(100vh - 24px));height:min(78dvh,calc(100dvh - 24px))}.inf-btn.inf-hide{display:none}}',
'@media (prefers-reduced-motion:reduce){.inf-btn{transition:none}.inf-spin img,.inf-btn:hover .inf-spin img,.inf-logo:hover .inf-spin img,.network:hover .inf-spin img,.inf-spin:hover img{animation:none!important}}'
].join('\n');

function boot(SITE){
  var st=document.createElement('style'); st.textContent=CSS; document.head.appendChild(st);
  var btn=document.createElement('button'); btn.type='button'; btn.className='inf-btn'; btn.setAttribute('aria-label','Ask Infinitle, the assistant'); btn.setAttribute('aria-expanded','false'); btn.setAttribute('aria-controls','inf-panel');
  btn.innerHTML='<span class="inf-spin"><img src="assets/img/infinitle-logo.svg" alt="" width="46" height="32"></span><span class="inf-lbl">Ask Infinitle</span>';
  var pan=document.createElement('div'); pan.className='inf-panel'; pan.id='inf-panel'; pan.setAttribute('role','dialog'); pan.setAttribute('aria-label','Infinitle assistant');
  pan.innerHTML='<div class="inf-head"><div class="inf-logo"><span class="inf-spin"><img src="assets/img/infinitle-logo.svg" alt="" width="42" height="29"></span></div><div><b>Infinitle</b><small>'+esc(SITE.tagline)+'</small></div><button type="button" class="inf-x" aria-label="Close assistant">&times;</button></div>'+
   '<div class="inf-log" role="log" aria-live="polite"></div>'+
   '<form class="inf-form" autocomplete="off"><input type="text" name="q" placeholder="'+esc(SITE.placeholder)+'" aria-label="Ask Infinitle a question" maxlength="200"><button type="submit">Ask</button></form>'+
   '<div class="inf-foot">Powered by Infinitle</div>';
  document.body.appendChild(pan); document.body.appendChild(btn);
  document.querySelectorAll('.network img, .site-footer img[src*="infinitle-logo"]').forEach(function(img){
    if(img.closest('.inf-spin')) return;
    var w=document.createElement('span'); w.className='inf-spin';
    img.parentNode.insertBefore(w,img); w.appendChild(img);
  });
  var log=pan.querySelector('.inf-log'), form=pan.querySelector('form'), inp=form.q, data=null, loading=null, started=false;
  function add(cls,html){ var d=document.createElement('div'); d.className='inf-m '+cls; d.innerHTML=html; log.appendChild(d); log.scrollTop=log.scrollHeight; return d; }
  function load(){ if(data) return Promise.resolve(data); if(!loading) loading=fetch(SITE.dataUrl).then(function(r){ if(!r.ok) throw new Error('HTTP '+r.status); return r.json(); }).then(function(j){ data=SITE.prepare(j); return data; }); return loading; }
  function start(){
    if(started) return; started=true;
    var ex=SITE.examples.map(function(e){ return '<button type="button">'+esc(e)+'</button>'; }).join('');
    add('bot','<p>'+esc(SITE.intro)+'</p><p class="inf-note">Try one of these:</p><div class="inf-ex">'+ex+'</div>');
    load().catch(function(){});
  }
  function open(){ pan.classList.add('open'); btn.setAttribute('aria-expanded','true'); btn.classList.add('inf-hide'); start(); setTimeout(function(){ inp.focus({preventScroll:true}); },30); }
  function close(){ pan.classList.remove('open'); btn.setAttribute('aria-expanded','false'); btn.classList.remove('inf-hide'); btn.focus({preventScroll:true}); }
  btn.addEventListener('click',open);
  pan.querySelector('.inf-x').addEventListener('click',close);
  document.addEventListener('keydown',function(e){ if(e.key==='Escape' && pan.classList.contains('open')) close(); });
  log.addEventListener('click',function(e){ var b=e.target.closest('.inf-ex button'); if(b) ask(b.textContent); });
  form.addEventListener('submit',function(e){ e.preventDefault(); var q=inp.value.trim(); if(q){ inp.value=''; ask(q); } });
  function ask(q){
    add('me',esc(q));
    var wait=add('bot','<span class="inf-note">Searching the directory…</span>');
    load().then(function(d){
      var r; try{ r=SITE.answer(q,d); }catch(err){ r={html:'<p>Sorry, something went wrong while searching. Please try the filters on the directory page.</p>'}; if(window.console) console.warn('Infinitle',err); }
      wait.innerHTML=r.html; log.scrollTop=log.scrollHeight;
    }).catch(function(){ wait.innerHTML='<p>I could not load the directory data just now. Please try again in a moment.</p>'; });
  }
  /* lift the button above this site's fixed compare bar on small screens */
  var bar=document.querySelector('.compare-bar,.tray');
  if(bar && window.MutationObserver){ var sync=function(){ var up=bar.classList.contains('show') && window.matchMedia('(max-width:640px)').matches; btn.style.bottom= up ? (bar.offsetHeight+28)+'px' : ''; }; new MutationObserver(sync).observe(bar,{attributes:true,attributeFilter:['class']}); window.addEventListener('resize',sync); sync(); }
}
window.__infinitleBoot = boot;
/* ---- AntiAging.ae adapter: answers only from data/clinics.json (clinics + guide snippets). No medical advice. ---- */
(function(){
var EM=[['Abu Dhabi',/\babu ?dhabi\b|\bauh\b|\bal ain\b/],['Dubai',/\bdubai\b|\bdxb\b/],['Sharjah',/\bsharjah\b|\bshj\b/],['Ras Al Khaimah',/\bras al ?khaimah\b|\brak\b/],['Ajman',/\bajman\b/],['Umm Al Quwain',/\bumm al ?quwain\b|\buaq\b/],['Fujairah',/\bfujairah\b/]];
var SV=[['botox',/\bbotox\b|\bbotulinum\b|\banti-?wrinkle injections?\b|\bdysport\b/],['fillers',/\bfillers?\b|\blip (filler|augmentation)\b|\bhyaluronic\b/],['laser',/\blasers?\b|\bresurfacing\b|\bpeels?\b|\bco2\b|\bfractional\b/],['hair',/\bhair (transplant|restoration|loss)\b|\bfue\b|\bfut\b|\bbald\w*\b/],
 ['body',/\bbody contour\w*\b|\btummy tuck\b|\babdominoplasty\b|\bcoolsculpt\w*\b|\bbody sculpt\w*\b/],['rhino',/\brhinoplasty\b|\bnose (job|reshaping|surgery)\b/],['facelift',/\bface ?lifts?\b|\bthread lift\b|\bneck lift\b/],['bleph',/\bblepharoplasty\b|\beyelid\w*\b/],
 ['breast',/\bbreast\w*\b|\bmammoplasty\b/],['lipo',/\blipo\w*\b|\bvaser\b/],['longevity',/\blongevity\b|\bregenerative\b|\bstem cells?\b|\bexosomes?\b|\biv (drips?|therapy)\b|\bnad\b|\bprp\b|\banti-?aging\b/],['hormone',/\bhormones?\b|\bhrt\b|\btestosterone\b|\bmenopause\b/],['derm',/\bdermatolog\w*\b|\bacne\b|\beczema\b|\bpsoriasis\b|\bskin (clinic|doctor|specialist)\b/]];
var TY=[['hospital',/\bhospitals?\b/],['daysurgery',/\bday[- ]surgery\b|\bday[- ]case\b/],['medspa',/\bmed ?spas?\b|\bwellness (clinic|centre|center)\b/]];
var RG=[['DHA',/\bdha\b|\bdubai health authority\b/],['DoH',/\bdoh\b|\bdepartment of health\b/],['MOHAP',/\bmohap\b|\bministry of health\b/],['SHA',/\bsha\b|\bsharjah health authority\b/],['DHCR',/\bdhcr\b/]];
var LG=['Arabic','English','Russian','French','German','Hindi','Urdu','Farsi','Spanish','Italian','Turkish','Tagalog','Malayalam','Bengali','Tamil','Dutch','Chinese','Korean','Portuguese','Romanian','Ukrainian'];
var MED=/\b(should i|shall i|do i need|am i (a )?(good )?candidate|is it safe for me|safe for me|right for me|suitable for me|my (skin|face|nose|lips?|eyes?|breasts?|scar|wound|swelling|bruis\w*|symptoms?|results?)|dose|dosage|how many units|side effects? (i|im|i'm)|i (have|got|feel|am) (pain|swelling|swollen|infection|fever|numb\w*|lumps?|bruis\w*)|pregnan\w*|breastfeed\w*|complication i|went wrong|what medication|which (procedure|treatment) (is|would be) (best|right) for me|diagnos\w*)\b/;
function norm(s){ return ' '+String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[\u2019']/g,"'").replace(/[?!;:()"\u201c\u201d,.]/g,' ').replace(/\s+/g,' ')+' '; }
var GEN=/^(clinic|clinics|center|centre|medical|poly|polyclinic|the|and|of|aesthetic|aesthetics|dermatology|skin|laser|beauty|cosmetic|plastic|surgery|hospital|dubai|abu|dhabi|sharjah|care|health|day|specialty|specialized|dr|branches|uae|medcare|derma|wellness)$/;
function prepare(j){
  j.svcMap={}; j.services.forEach(function(s){ j.svcMap[s[0]]=s[1]; }); j.typeMap={}; j.types.forEach(function(t){ j.typeMap[t[0]]=t[1]; });
  j.clinics.forEach(function(c){ var n=norm(c.name.replace(/\(.*?\)/g,'')).trim(); c._n=n; c._toks=n.split(' ').filter(function(t){ return t.length>2 && !GEN.test(t); }); c._area=c.area?norm(c.area).trim():''; });
  return j;
}
function loc(c){ return [c.area,c.emirate].filter(Boolean).join(', '); }
function line(c,D){ var ev={register:'in regulator register',site:'licence stated on clinic site',permit:'regulator advertising approval',news:'regulator announcement',accredited:'accreditation'}[c.evidence[0].k]; return loc(c)+' \u00b7 '+D.typeMap[c.type]+' \u00b7 '+c.regulator+(ev?' ('+ev+')':'')+(c.jci?' \u00b7 JCI':''); }
function res(c,D){ return '<a class="inf-res" href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'clinic/'+encodeURIComponent(c.id)+'.html"><b>'+esc(c.name)+'</b><span>'+esc(line(c,D))+'</span></a>'; }
function intHtml(c){ return c.length? '<div class="inf-int">'+c.map(function(x){return '<span>'+esc(x)+'</span>';}).join('')+'</div>' : ''; }
function exHtml(){ return '<div class="inf-ex">'+SITE.examples.map(function(e){return '<button type="button">'+esc(e)+'</button>';}).join('')+'</div>'; }
var CONSULT='<p class="inf-note" style="margin-top:8px">General information only, not medical advice. Please consult a licensed doctor.</p>';
function procKb(D,svc){ return D.kb.filter(function(k){ return k.svc===svc; })[0]; }
function kbFind(D,q){ var tk=tokens(q.replace(/\b(guide|explain|what|is|how|does|do)\b/g,' ')); if(!tk.length) return null;
  var best=null,bs=0; D.kb.forEach(function(k){ var hay=norm(k.t+' '+k.g+' '+k.a), s=0; tk.forEach(function(t){ if(wordRe(t).test(hay)) s+=(norm(k.t).indexOf(stem(t))>=0?3:1); }); if(s>bs){bs=s;best=k;} }); return bs>=3?best:null; }
function kbHtml(k){ return '<p><b>'+esc(k.t)+(/[?.!]$/.test(k.t)?'':'.')+'</b> '+esc(k.a)+'</p><a class="inf-all" href="'+esc(k.u)+'">Read the full '+(k.g==='Procedures'?'procedure explainer':'guide')+' &rarr;</a>'; }
function answer(raw,D){
  var q=norm(raw);
  if(q.trim().length<2) return {html:'<p>Ask me about licensed clinics by emirate, treatment or regulator, or about how to check a licence.</p>'+exHtml()};
  var svcHit=SV.filter(function(s){ return s[1].test(q); }).map(function(s){ return s[0]; });
  /* 0. medical advice -> refuse, point to guides */
  if(MED.test(q)){ var pk=svcHit.length?procKb(D,svcHit[0]):null;
    return {html:'<p>I can\u2019t give medical advice or say what\u2019s right for you. Only a licensed doctor who has examined you can do that, so please consult one. If something feels wrong after a procedure, contact your treating clinic or seek urgent care.</p>'+
      (pk?'<p>For general background, our explainer covers what it is, typical recovery and risks:</p><a class="inf-all" href="'+esc(pk.u)+'">'+esc(pk.t)+' &rarr;</a>':'<a class="inf-all" href="procedures.html">Procedures explained &rarr;</a>')+
      '<p class="inf-note" style="margin-top:8px">Check a practitioner\u2019s licence first: <a href="guide-check-a-licence.html">how to check a licence</a>.</p>'}; }
  var best=/\b(best|top|leading|number one|no 1|cheapest|recommend\w*|good)\b/.test(q);
  /* 1. named clinic */
  var named=D.clinics.filter(function(c){ if(q.indexOf(' '+c._n+' ')>=0) return true; if(c._toks.length===1 && SV.some(function(s){ return s[1].test(' '+c._toks[0]+' '); })) return false; return c._toks.length && c._toks.every(function(t){ return q.indexOf(' '+t+' ')>=0; }); });
  if(named.length>1){ var exact=named.filter(function(c){ return q.indexOf(' '+c._n+' ')>=0; }); if(exact.length) named=exact; }
  if(named.length && named.length<=4){
    if(named.length===1){ var c=named[0], ev=c.evidence[0];
      var h='<p><b>'+esc(c.name)+'</b> is a '+esc(D.typeMap[c.type].toLowerCase())+' in '+esc(loc(c))+', regulated by '+esc(c.regulator_name)+'.</p><p>Licence evidence: '+esc(ev.t)+'</p>';
      h+='<p>Services listed on its website: '+(c.services.length?esc(c.services.map(function(k){return D.svcMap[k];}).join(', ')):'not stated by our sources')+'.</p>';
      if(c.jci) h+='<p>JCI accreditation is stated on its website.</p>';
      return {html:h+res(c,D)+'<p class="inf-note" style="margin-top:8px">A listing is not a recommendation. Verify the licence with the regulator.</p>'}; }
    return {html:'<p>Here are the clinics you mentioned:</p>'+named.map(function(c){ return res(c,D); }).join('')+'<a class="inf-all" href="compare.html" data-ids="'+esc(named.map(function(c){return c.id;}).join(','))+'" onclick="try{localStorage.setItem(\'aa-compare\',JSON.stringify(this.getAttribute(\'data-ids\').split(\',\')))}catch(e){}">Compare them side by side &rarr;</a>'}; }
  /* 2. structured filters */
  var f={em:[],svc:svcHit,ty:[],rg:[],lang:[],jci:/\bjci\b|\baccredit\w*\b/.test(q),area:null}, chips=[];
  EM.forEach(function(e){ if(e[1].test(q)) f.em.push(e[0]); }); TY.forEach(function(t){ if(t[1].test(q)) f.ty.push(t[0]); }); RG.forEach(function(r){ if(r[1].test(q)) f.rg.push(r[0]); });
  LG.forEach(function(l){ if(new RegExp('\\b'+l.toLowerCase()+'\\b').test(q)) f.lang.push(l); });
  var areas={}; D.clinics.forEach(function(c){ if(c._area&&c._area.length>3) areas[c._area]=1; }); Object.keys(areas).sort(function(a,b){return b.length-a.length;}).some(function(a){ if(q.indexOf(' '+a+' ')>=0){ f.area=a; return true; } return false; });
  var licQ=/\b(check|verify|look ?up|confirm)\b.*\blicen[cs]\w*\b|\blicen[cs]\w* (check|lookup|number)\b|\bis .* licensed\b|\bsheryan\b|\btamm\b/.test(q);
  var structured=f.em.length||f.svc.length||f.ty.length||f.rg.length||f.lang.length||f.jci||f.area;
  var topical=/\b(can i|after|before|what is|what are|what's|how (long|does|do|much)|recovery|risks?|explain|difference|vs|versus|insurance|covered|cost|price|tourism|travel|flying|evidence|proven|guide)\b/.test(q);
  if(licQ){ var lk=D.kb.filter(function(k){ return k.u==='guide-check-a-licence.html'; });
    var em=f.em[0]; var pick=lk.filter(function(k){ return em==='Dubai'?/Dubai/.test(k.t):em==='Abu Dhabi'?/Abu Dhabi/.test(k.t):em==='Sharjah'?/Sharjah/.test(k.t):em?/Northern/.test(k.t):/Which regulator/.test(k.t); })[0]||lk[0];
    return {html:kbHtml(pick)}; }
  var TOP=[[/\binsur\w*\b|\bcovered\b|\bcoverage\b|\bessential benefits\b/,'What insurance usually excludes'],[/\bstem cells?\b|\bexosomes?\b|\bregenerative\b/,'Stem cells, exosomes and \u201cregenerative\u201d products'],[/\biv (drips?|therapy)\b|\bdrips?\b/,'IV drips and \u201cboosters\u201d'],[/\bhormones?\b|\bhrt\b|\btestosterone\b/,'Hormones'],
    [/\b(fly|flying|flight)\b/,'Timing and flying'],[/\bmedical touris\w*\b|\btravel\w* (to|for)\b/,'Official channels'],[/\b(quote|why .*price|prices vary|how much)\b/,'Why prices vary'],[/\b(proven|evidence|work)\b.*\b(anti-?aging|longevity|aging)\b|\b(anti-?aging|longevity)\b.*\b(proven|evidence|work)\b/,'What is evidence-based'],
    [/\bplastic surgeon\b.*\b(dermatologist|doctor)\b|\b(dermatologist|cosmetic doctor)\b.*\b(vs|versus|difference|or)\b|\bdifference between\b/,'Plastic surgeons'],[/\banti-?aging specialist\b|\bcosmetologist\b|\btitles?\b/,'Titles to be careful with'],[/\b(rank|ranking|listings? chosen|how .*chosen|paid)\b/,'Is AntiAging.ae a ranking?']];
  if(!svcHit.filter(function(s){return s!=='longevity'&&s!=='hormone';}).length || topical){ for(var ti=0;ti<TOP.length;ti++){ if(TOP[ti][0].test(q)){ var tk2=D.kb.filter(function(k){ return k.t===TOP[ti][1]; })[0]; var loc2=f.em.length||f.ty.length||f.rg.length||f.lang.length||f.jci||f.area; if(tk2 && (topical||!loc2)) return {html:kbHtml(tk2)+(/ranking|Titles|Plastic surgeons/.test(tk2.t)?'':CONSULT)}; } } }
  if(topical || (!structured && !best)){
    if(svcHit.length && /\b(recovery|risks?|what is|what are|what's|how long|explain|side effects?)\b/.test(q)){ var p=procKb(D,svcHit[0]); if(p) return {html:kbHtml(p)+CONSULT}; }
    var k=kbFind(D,q); if(k) return {html:kbHtml(k)+(k.g==='Procedures'?CONSULT:'')};
    if(!structured) return {html:'<p>I couldn\u2019t find that in our sourced guide. I can list licensed clinics by emirate, treatment, facility type, regulator or language, and explain procedures, licences, longevity medicine, costs and insurance.</p>'+exHtml()};
  }
  var pool=D.clinics.filter(function(c){
    if(f.em.length&&f.em.indexOf(c.emirate)<0) return false; if(f.ty.length&&f.ty.indexOf(c.type)<0) return false; if(f.rg.length&&f.rg.indexOf(c.regulator)<0) return false;
    if(f.svc.length&&!f.svc.every(function(s){ return c.services.indexOf(s)>=0; })) return false; if(f.lang.length&&!f.lang.every(function(l){ return c.langs.indexOf(l)>=0; })) return false;
    if(f.jci&&!c.jci) return false; if(f.area&&c._area!==f.area) return false; return true; });
  if(f.em.length) chips.push('Emirate: '+f.em.join(', ')); if(f.area) chips.push('Area: '+f.area); if(f.svc.length) chips.push('Service: '+f.svc.map(function(s){return D.svcMap[s];}).join(', '));
  if(f.ty.length) chips.push('Type: '+f.ty.map(function(t){return D.typeMap[t];}).join(', ')); if(f.rg.length) chips.push('Regulator: '+f.rg.join(', ')); if(f.lang.length) chips.push('Language: '+f.lang.join(', ')); if(f.jci) chips.push('JCI-accredited');
  var pre=best?'<p>I don\u2019t rank clinics or say which is best, cheapest or recommended. Here are the licensed listings that match, in alphabetical order.</p>':'';
  if(!pool.length) return {html:intHtml(chips)+pre+'<p>No listing in our directory matches all of that from its published information. Try fewer conditions.</p><a class="inf-all" href="index.html#directory">Open the directory &rarr;</a>'};
  var n=pool.length, html=intHtml(chips)+pre+'<p>I found <b>'+n+'</b> listing'+(n>1?'s':'')+' in our directory'+(n>5?'. The first 5 alphabetically:':':')+'</p>'+pool.slice(0,5).map(function(c){ return res(c,D); }).join('');
  var u=new URLSearchParams(); if(f.em.length===1) u.set('emirate',f.em[0]); if(f.svc.length) u.set('svc',f.svc.join(',')); if(f.ty.length===1) u.set('type',f.ty[0]); if(f.rg.length===1) u.set('regulator',f.rg[0]); if(f.lang.length===1) u.set('lang',f.lang[0]); if(f.jci) u.set('jci','1'); if(f.area) u.set('q',f.area);
  html+='<a class="inf-all" href="index.html?'+esc(u.toString())+'#directory">See '+(n>5?'all '+n:'them')+' in the directory &rarr;</a>';
  var notes=['Services are as listed on each clinic\u2019s website. A listing is not a recommendation, so verify licences with the regulator.'];
  if(f.svc.length){ var pk2=procKb(D,f.svc[0]); if(pk2) notes.push('Background: <a href="'+esc(pk2.u)+'">'+esc(pk2.t)+'</a>.'); }
  return {html:html+'<p class="inf-note" style="margin-top:8px">'+notes.join(' ')+'</p>'};
}
var SITE={
  tagline:'Middle East answer engine \u00b7 UAE aesthetic clinics',
  placeholder:'Ask about licensed clinics, procedures, licences\u2026',
  intro:'Hi, I\u2019m Infinitle, the Middle East\u2019s answer engine and part of the Infinitle network. Ask me about licensed anti-aging, aesthetic and plastic surgery clinics in the UAE and I\u2019ll answer from our sourced guide.',
  examples:['Rhinoplasty clinics in Dubai','JCI-accredited hospitals in Abu Dhabi','How do I check a clinic\u2019s licence?','Is cosmetic surgery covered by insurance?'],
  dataUrl:'data/clinics.json', prepare:prepare, answer:answer
};
function go(){ window.__infinitleBoot(SITE); }
if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();

})();
