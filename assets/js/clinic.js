(function(){
  var root=document.getElementById('clinic'), esc=AA.esc, NS=AA.NS;
  function link(u,t){ return '<a href="'+esc(u)+'" rel="noopener" target="_blank">'+esc(t||u)+'</a>'; }
  function host(u){ try{ return new URL(u).hostname.replace(/^www\./,''); }catch(e){ return u; } }
  AA.load().then(function(D){
    var id=(window.__DETAIL_ID__||new URLSearchParams(location.search).get('id')||(location.pathname.match(/\/clinic\/([^\/]+)\.html$/)||[])[1]), c=D.byId[id];
    if(!c){ root.innerHTML='<h1 class="ptitle">Clinic not found</h1><p>This listing doesn’t exist or has been removed. <a href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'index.html#directory">Back to the directory</a>.</p>'; return; }
    document.title=c.name+' – '+c.emirate+' – AntiAging.ae';
    var md=document.querySelector('meta[name=description]'); if(md) md.setAttribute('content',c.name+' ('+c.emirate+'): regulator, licence evidence, services and sources.');
    
    var inC=AA.compareList().indexOf(c.id)>=0;
    var ev=c.evidence.map(function(e){ return '<div class="evbox"><b>'+esc(D.ev[e.k])+'</b>'+esc(e.t)+(e.u?' '+link(e.u,'View source'):'')+'</div>'; }).join('');
    var regNote={DHA:'Check the facility and its practitioners in the DHA Dubai Medical Registry.',DHCR:'Check the facility with Dubai Healthcare City Authority – Regulation.',DoH:'Confirm the facility licence with the Department of Health – Abu Dhabi (via TAMM).',SHA:'Ask the clinic for its Sharjah Health Authority licence and confirm it with SHA.',MOHAP:'Search the facility in the MOHAP medical facilities directory.'}[c.regulator]||'';
    var sv=c.services.length? '<div class="svc-list">'+c.services.map(function(k){ var sl=c.svc_link&&c.svc_link[k]; return '<a href="'+esc(sl||((/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+(D.svcpage[k]||'procedures.html')))+'"'+(sl?' rel="noopener" target="_blank"':'')+'>'+esc((c.svc_label&&c.svc_label[k])||D.svcMap[k])+'</a>'; }).join('')+'</div><p class="small muted" style="margin-top:10px">As listed on the clinic’s official website. Sources: '+c.services.map(function(k){ return c.svc_src[k]?'<a href="'+esc(c.svc_src[k])+'" rel="noopener" target="_blank">'+esc((c.svc_label&&c.svc_label[k])||D.svcMap[k])+'</a>':''; }).filter(Boolean).join(', ')+'.</p>' : NS;
    var docs=c.doctors.length? '<ul class="docs">'+c.doctors.map(function(d){ return '<li>'+esc(d.n)+'<small>'+esc(d.s)+' · DHA registry · Languages: not stated by our sources</small></li>'; }).join('')+'</ul><p class="small muted">Practitioners named on the clinic’s website who also appear in the DHA Dubai Medical Registry, with the registry specialty. Confirm who will treat you directly.</p>' : NS;
    var legal=c.legal.length? c.legal.map(esc).join('<br>')+(c.legal_more?'<br><span class="muted">+ '+c.legal_more+' related licence'+(c.legal_more>1?'s':'')+'</span>':'') : NS;
    var price=c.price? link(c.price.u,'Price list published by the clinic')+' <span class="muted">(checked '+esc(c.price.checked)+')</span>' : NS;
    root.innerHTML='<nav class="crumbs" aria-label="Breadcrumb"><a href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'index.html">Home</a> <span>/</span> <a href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'index.html?emirate='+encodeURIComponent(c.emirate)+'#directory">'+esc(c.emirate)+'</a> <span>/</span> <span aria-current="page">'+esc(c.name)+'</span></nav>'+
     '<div class="cl-head"><div><p class="eyebrow">'+esc(D.typeMap[c.type])+' · '+esc(c.emirate)+'</p><h1>'+esc(c.name)+'</h1><p class="loc">'+esc(AA.loc(c))+'</p></div><label class="btn-ghost cmp-toggle" style="margin:0"><input type="checkbox" data-cmp="'+esc(c.id)+'"'+(inC?' checked':'')+'> Add to compare</label></div>'+
     '<div class="notice" role="note" style="margin:0 0 20px"><b>Information only.</b> This listing is not a recommendation or medical advice. Verify the licence with the regulator and consult a licensed practitioner.</div>'+
     '<div class="cl-grid"><div><section class="panel"><h2>Licence &amp; regulator</h2><dl class="kv"><dt>Regulator</dt><dd>'+esc(c.regulator_name)+'</dd><dt>Licensed name(s)</dt><dd>'+legal+'</dd><dt>Accreditation</dt><dd>'+(c.jci?'JCI-accredited, as stated by '+link(c.jci.u,host(c.jci.u)):NS)+'</dd></dl>'+ev+'<p class="small muted">'+esc(regNote)+' <a href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'guide-check-a-licence.html">How to check a licence</a>.</p></section>'+
     '<section class="panel"><h2>Services listed</h2>'+sv+'</section><section class="panel"><h2>Plastic surgeons &amp; dermatologists</h2>'+docs+'</section></div>'+
     '<div><section class="panel"><h2>Details</h2><dl class="kv"><dt>Facility type</dt><dd>'+esc(D.typeMap[c.type])+'</dd><dt>Area</dt><dd>'+(c.area?esc(c.area):NS)+'</dd><dt>Address</dt><dd>'+(c.address?esc(c.address):NS)+'</dd>'+(c.phone?'<dt>Phone</dt><dd><a href="tel:'+esc(c.phone.replace(/[^\d+]/g,''))+'">'+esc(c.phone)+'</a></dd>':'')+(c.hours?'<dt>Opening hours</dt><dd>'+esc(c.hours)+'</dd>':'')+'<dt>Languages</dt><dd>'+(c.langs.length?esc(c.langs.join(', ')):NS)+'</dd><dt>Website</dt><dd>'+(c.website?link(c.website,host(c.website)):NS)+'</dd><dt>Prices</dt><dd>'+price+'</dd>'+
     (c.dha&&(c.dha.ps||c.dha.derm)?'<dt>DHA registry</dt><dd>'+c.dha.ps+' plastic surgery and '+c.dha.derm+' dermatology licences registered across the licensed name(s)</dd>':'')+'</dl></section>'+
     '<section class="panel"><h2>Sources</h2><ol class="sources">'+c.sources.map(function(s){ var lb=s.l||host(s.u); if(/^Official site page$/.test(lb)){ try{ var U=new URL(s.u); lb='Official site: '+U.hostname.replace(/^www\./,'')+decodeURI(U.pathname).replace(/\/$/,''); }catch(e){} } return '<li>'+link(s.u,lb)+'</li>'; }).join('')+'</ol><p class="small muted">Checked '+esc(c.checked)+'. Listings are in alphabetical order. Inclusion is not an endorsement.</p></section></div></div>';
    var pageUrl='https://antiaging.ae'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'clinic/'+encodeURIComponent(c.id)+'.html';
    var typ=c.type==='hospital'?'Hospital':(c.type==='clinic'?'MedicalClinic':'MedicalBusiness');
    var addr={}; addr['@type']='PostalAddress'; addr.addressRegion=c.emirate; addr.addressCountry='AE';
    if(c.area) addr.addressLocality=c.area;
    if(c.address) addr.streetAddress=c.address;
    var ld={}; ld['@context']='https://schema.org'; ld['@type']=typ; ld.name=c.name; ld.url=pageUrl; ld.address=addr;
    if(c.website) ld.sameAs=c.website;
    if(c.phone) ld.telephone=c.phone;
    var crumbs={}; crumbs['@context']='https://schema.org'; crumbs['@type']='BreadcrumbList';
    crumbs.itemListElement=[
      {'@type':'ListItem',position:1,name:'Home',item:'https://antiaging.ae/'},
      {'@type':'ListItem',position:2,name:c.emirate,item:'https://antiaging.ae/index.html?emirate='+encodeURIComponent(c.emirate)+'#directory'},
      {'@type':'ListItem',position:3,name:c.name,item:pageUrl}
    ];
    function addLd(obj){ if(document.querySelector('script[data-static-ld]')) return; var sc=document.createElement('script'); sc.type='application/ld+json'; sc.textContent=JSON.stringify(obj); document.head.appendChild(sc); }
    addLd(ld); addLd(crumbs);
    AA.bindCompare(root);
  }).catch(function(){ root.innerHTML='<p>Sorry, this listing could not be loaded.</p>'; });
})();
