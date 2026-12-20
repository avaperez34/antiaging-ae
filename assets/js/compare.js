(function(){
  var root=document.getElementById('cmp'), esc=AA.esc, NS=AA.NS;
  function draw(D){
    var ids=AA.compareList().filter(function(i){ return D.byId[i]; }), cs=ids.map(function(i){ return D.byId[i]; });
    if(!cs.length){ root.innerHTML='<div class="empty"><p>No clinics selected yet.</p><p><a class="btn" href="index.html#directory">Choose clinics in the directory</a></p></div>'; return; }
    var rows=[['Emirate',function(c){return esc(c.emirate);}],['Area',function(c){return c.area?esc(c.area):NS;}],['Facility type',function(c){return esc(D.typeMap[c.type]);}],['Regulator',function(c){return esc(c.regulator_name);}],
      ['Licence evidence',function(c){return esc(D.ev[c.evidence[0].k]);}],['JCI accreditation',function(c){return c.jci?'<span class="yes">Yes</span>':NS;}],['Languages',function(c){return c.langs.length?esc(c.langs.join(', ')):NS;}],
      ['Registry doctors shown',function(c){return c.doctors.length?String(c.doctors.length):NS;}],['Published price list',function(c){return c.price?'<a href="'+esc(c.price.u)+'" rel="noopener" target="_blank">Yes, on clinic site</a>':NS;}]];
    var h='<div class="cmp-wrap"><table class="cmp"><thead><tr><th></th>'+cs.map(function(c){ return '<th><a href="'+(/^ar\b/i.test(document.documentElement.lang||'')?'/ar/':'/')+'clinic/'+encodeURIComponent(c.id)+'.html" style="color:inherit;text-decoration:none">'+esc(c.name)+'</a><button class="rm" data-rm="'+esc(c.id)+'">Remove</button></th>'; }).join('')+'</tr></thead><tbody>';
    rows.forEach(function(r){ h+='<tr><th>'+r[0]+'</th>'+cs.map(function(c){ return '<td>'+r[1](c)+'</td>'; }).join('')+'</tr>'; });
    D.services.forEach(function(s){ h+='<tr><th>'+esc(s[1])+'</th>'+cs.map(function(c){ return '<td>'+(c.services.indexOf(s[0])>=0?'<span class="yes">Listed</span>':'<span class="no">Not listed</span>')+'</td>'; }).join('')+'</tr>'; });
    h+='</tbody></table></div><p class="small muted">“Not listed” means the service wasn’t found on the clinic’s official website, not that the clinic doesn’t offer it. Sources are on each clinic page. Checked '+esc(D.meta.checked)+'.</p>';
    root.innerHTML=h;
  }
  AA.load().then(function(D){ draw(D); root.addEventListener('click',function(e){ var b=e.target.closest('[data-rm]'); if(!b) return; AA.toggleCompare(b.getAttribute('data-rm'),false); draw(D); }); });
})();
