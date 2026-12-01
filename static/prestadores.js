(function(){
  const norm=s=>(s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
  const esc=s=>(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const nomes={}; (window.CARTOES_NOMES||[]).forEach((id,i)=>nomes[id]=window.CARTOES_LBL[i]);
  const $=id=>document.getElementById(id);
  const q=$('p-q'),esp=$('p-esp'),dist=$('p-dist'),conc=$('p-conc'),tipo=$('p-tipo'),cart=$('p-cartao'),lista=$('p-lista'),total=$('p-total');
  let dados=[],limite=60;
  const par=new URLSearchParams(location.search);
  q.value=par.get('q')||''; esp.value=par.get('esp')||''; dist.value=par.get('d')||''; tipo.value=par.get('t')||''; cart.value=par.get('cartao')||'';
  function concelhos(){
    const atual=conc.value||par.get('c')||'';
    const cs=[...new Set(dados.filter(p=>!dist.value||p.d===dist.value).map(p=>p.c))].sort((a,b)=>a.localeCompare(b,'pt'));
    conc.innerHTML='<option value="">Todos</option>'+cs.map(c=>`<option${c===atual?' selected':''}>${esc(c)}</option>`).join('');
  }
  function mostrar(){
    const t=norm(q.value.trim());
    const r=dados.filter(p=>(!t||norm(p.n+' '+p.c+' '+p.d+' '+p.m).includes(t))&&(!esp.value||p.e.includes(esp.value))&&
      (!dist.value||p.d===dist.value)&&(!conc.value||p.c===conc.value)&&(!tipo.value||p.t===tipo.value)&&(!cart.value||p.k.includes(cart.value)));
    total.textContent=r.length===1?'1 prestador':r.length+' prestadores';
    lista.innerHTML=r.slice(0,limite).map(p=>`<a class="prest${p.x?' destaque':''}" href="prestador/${p.id}.html">
      ${p.x?'<span class="selo">Destaque</span>':''}<strong>${esc(p.n)}</strong>
      <span class="prest-local">${esc(p.t)} · ${esc(p.c)}, ${esc(p.d)}</span>
      <span class="prest-cart">${p.k.length} ${p.k.length===1?'cartão':'cartões'}: ${p.k.slice(0,3).map(k=>esc(nomes[k]||k)).join(', ')}${p.k.length>3?'…':''}</span></a>`).join('')
      +(r.length>limite?'<button class="btn-sec" id="p-mais" type="button">Mostrar mais</button>':'');
    const m=$('p-mais'); m&&m.addEventListener('click',()=>{limite+=60;mostrar()});
    const u=new URLSearchParams(); [['q',q.value],['esp',esp.value],['d',dist.value],['c',conc.value],['t',tipo.value],['cartao',cart.value]].forEach(([k,v])=>v&&u.set(k,v));
    history.replaceState(null,'',location.pathname+(u.toString()?'?'+u:''));
  }
  [q,esp,conc,tipo,cart].forEach(el=>el.addEventListener('input',()=>{limite=60;mostrar()}));
  dist.addEventListener('input',()=>{conc.value='';concelhos();limite=60;mostrar()});
  fetch('static/prestadores.json').then(r=>r.json()).then(d=>{dados=d;concelhos();mostrar()});
})();
