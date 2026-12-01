(function(){
  const norm=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
  const sinonimos={dentista:'dentista',dentaria:'dentista',dentes:'dentista','saude oral':'dentista',implante:'dentista',ortodontia:'dentista',
    psicologo:'psicologia',psiquiatra:'psicologia','saude mental':'psicologia',oculos:'otica',lentes:'otica',oftalmologia:'otica',
    fisio:'fisioterapia',reabilitacao:'fisioterapia',medicamentos:'farmacia',farmacias:'farmacia',analises:'exames',raio:'exames',ecografia:'exames',
    clinico:'medicina-geral','medico de familia':'medicina-geral',criancas:'pediatria',bebe:'pediatria',nutricionista:'nutricao',dieta:'nutricao',
    acupuntura:'terapias-alternativas',osteopatia:'terapias-alternativas',homeopatia:'terapias-alternativas',aparelho:'audicao',surdez:'audicao',
    cardiologia:'especialidades',dermatologista:'dermatologia-estetica',pele:'dermatologia-estetica',estetica:'dermatologia-estetica',
    parto:'internamento',cirurgia:'internamento',ginasio:'bem-estar',spa:'bem-estar',cao:'animais',gato:'animais',veterinario:'animais',
    'video consulta':'teleconsulta',online:'teleconsulta','em casa':'domicilio',enfermeiro:'enfermagem',urgencia:'urgencias'};
  const esp=window.ESPECIALIDADES.map((id,i)=>({id,nome:window.ESP_NOMES[i],ic:window.ESP_IC[i]}));
  let cartoes=[];
  fetch('static/cartoes.json').then(r=>r.json()).then(d=>cartoes=d);
  const q=document.getElementById('q'),box=document.getElementById('sugestoes');
  let sel=-1;
  function procurar(){
    const t=norm(q.value.trim()); sel=-1;
    if(t.length<2){box.hidden=true;return}
    const ids=new Set();
    esp.forEach(e=>{if(norm(e.nome).includes(t)||e.id.includes(t))ids.add(e.id)});
    Object.entries(sinonimos).forEach(([k,v])=>{if(k.includes(t)||t.includes(k))ids.add(v)});
    const res=[...ids].map(id=>esp.find(e=>e.id===id)).filter(Boolean).map(e=>{
      const n=cartoes.filter(c=>c.especialidades.includes(e.id)).length;
      return `<a href="especialidade/${e.id}.html"><span>${e.ic} ${e.nome}</span><small>${n} cartões</small></a>`});
    cartoes.filter(c=>norm(c.nome+' '+c.empresa).includes(t)).slice(0,5).forEach(c=>
      res.push(`<a href="cartao/${c.id}.html"><span>${c.nome}</span><small>${c.empresa}</small></a>`));
    box.innerHTML=res.length?res.join(''):'<a href="#especialidades"><span>Sem resultados. Veja todas as especialidades</span></a>';
    box.hidden=false;
  }
  q.addEventListener('input',procurar);
  q.addEventListener('keydown',e=>{
    const it=[...box.querySelectorAll('a')]; if(!it.length)return;
    if(e.key==='ArrowDown'){sel=Math.min(sel+1,it.length-1);e.preventDefault()}
    else if(e.key==='ArrowUp'){sel=Math.max(sel-1,0);e.preventDefault()}
    else if(e.key==='Enter'){location.href=(it[sel]||it[0]).href;return}
    else if(e.key==='Escape'){box.hidden=true;return} else return;
    it.forEach((a,i)=>a.classList.toggle('ativo',i===sel));
  });
  document.addEventListener('click',e=>{if(!e.target.closest('.pesquisa'))box.hidden=true});
  const fs=document.getElementById('f-setor');
  fs&&fs.addEventListener('change',()=>document.querySelectorAll('#lista>div').forEach(d=>d.style.display=(!fs.value||d.dataset.setor===fs.value)?'contents':'none'));
})();
