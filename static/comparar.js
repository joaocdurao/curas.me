(function(){
  const esp=window.ESPECIALIDADES.map((id,i)=>({id,nome:window.ESP_NOMES[i],ic:window.ESP_IC[i]}));
  const sels=[...document.querySelectorAll('.comp')],tab=document.getElementById('tabela');
  let dados={};
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  function desenhar(){
    const cs=sels.map(s=>dados[s.value]).filter(Boolean);
    const u=new URLSearchParams(); cs.forEach(c=>u.append('c',c.id)); history.replaceState(null,'',cs.length?'?'+u:location.pathname);
    if(!cs.length){tab.innerHTML='';return}
    let h='<thead><tr><th></th>'+cs.map(c=>`<th><a href="cartao/${c.id}.html">${esc(c.nome)}</a></th>`).join('')+'</tr></thead><tbody>';
    h+='<tr><th>Entidade</th>'+cs.map(c=>`<td>${esc(c.empresa)}</td>`).join('')+'</tr>';
    h+='<tr><th>Preço</th>'+cs.map(c=>`<td>${esc(c.preco)}</td>`).join('')+'</tr>';
    esp.forEach(e=>{if(!cs.some(c=>c.especialidades.includes(e.id)))return;
      h+=`<tr><th>${e.ic} ${e.nome}</th>`+cs.map(c=>c.especialidades.includes(e.id)?'<td class="sim">✓</td>':'<td class="nao">—</td>').join('')+'</tr>'});
    tab.innerHTML=h+'</tbody>';
  }
  fetch('static/cartoes.json').then(r=>r.json()).then(d=>{
    d.forEach(c=>dados[c.id]=c);
    new URLSearchParams(location.search).getAll('c').slice(0,3).forEach((id,i)=>sels[i].value=id);
    desenhar();
  });
  sels.forEach(s=>s.addEventListener('change',desenhar));
})();
