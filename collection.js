(() => {
  const catalog=document.querySelector('#catalog');
  if(!catalog)return;
  const cards=[...catalog.querySelectorAll('[data-project]')];
  const master=document.querySelector('#spotlight');
  const input=document.querySelector('#search');
  const count=document.querySelector('#count'),status=document.querySelector('#status');
  const layout=document.querySelector('.catalog-layout');
  const defaults=master.innerHTML;
  const filters=[...document.querySelectorAll('[data-filter]')];
  const views=[...document.querySelectorAll('[data-view]')];
  const origin=cards[0].dataset.project;
  const tags=new Set(filters.map(b=>b.dataset.filter).filter(Boolean));
  let rendered=origin;
  const get=()=>{
    const p=new URLSearchParams(location.search);
    return {project:cards.some(x=>x.dataset.project===p.get('project'))?p.get('project'):origin,
      q:p.get('q')||'',view:p.get('view')==='exhibition'?'exhibition':'library',
      filters:new Set((p.get('filters')||'').split(',').filter(x=>tags.has(x)))};
  };
  let state=get();
  function save(mode){
    const u=new URL(location.href);
    for(const [k,v] of Object.entries({project:state.project===origin?'':state.project,q:state.q,view:state.view==='library'?'':state.view,filters:[...state.filters].join(',')})){
      if(v)u.searchParams.set(k,v);else u.searchParams.delete(k);
    }
    history[mode+'State'](null,'',u);
  }
  const normalized=s=>s.toLowerCase().normalize('NFKD').replace(/[^a-z0-9 ]/g,' ').replace(/\s+/g,' ').trim();
  function render(announce=false){
    if(input.value!==state.q)input.value=state.q;
    filters.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter?state.filters.has(b.dataset.filter):!state.filters.size)));
    views.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===state.view)));
    layout.dataset.layout=state.view;
    catalog.toggleAttribute('data-exhibit',state.view==='exhibition');
    let n=0;
    for(const c of cards){
      const words=normalized(state.q).split(' ').filter(Boolean);
      const text=normalized(c.textContent+' '+c.dataset.tags);
      c.hidden=!(words.every(w=>text.includes(w))&&[...state.filters].every(t=>c.dataset.tags.split('|').includes(t)));
      if(!c.hidden)n++;
      if(c.dataset.project===state.project)c.setAttribute('aria-current','true');else c.removeAttribute('aria-current');
    }
    count.textContent=n+' '+(n===1?'project':'projects');
    document.querySelector('#empty').hidden=!!n;
    if(rendered!==state.project){
      master.querySelectorAll('video').forEach(x=>x.pause());
      const tpl=document.getElementById('spot-'+state.project);
      if(tpl)master.replaceChildren(tpl.content.cloneNode(true));else master.innerHTML=defaults;
      rendered=state.project;
      master.scrollTop=0;
    }
    if(announce)status.textContent='Selected project: '+master.querySelector('h2').textContent;
  }
  document.querySelectorAll('[data-controls]').forEach(x=>x.hidden=false);
  cards.forEach(c=>c.addEventListener('click',ev=>{
    if(ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey||ev.button!==0)return;
    ev.preventDefault();
    if(state.project!==c.dataset.project){
      state.project=c.dataset.project;save('push');
    }
    render(true);
    if(matchMedia('(max-width: 690px)').matches||state.view==='exhibition'){
      master.focus({preventScroll:true});master.scrollIntoView({block:'start',behavior:'instant'});
    }
  }));
  input.addEventListener('input',()=>{state.q=input.value;save('replace');render()});
  filters.forEach(b=>b.addEventListener('click',()=>{
    const key=b.dataset.filter;
    if(!key)state.filters.clear();else if(state.filters.has(key))state.filters.delete(key);else state.filters.add(key);
    save('push');render();
  }));
  views.forEach(b=>b.addEventListener('click',()=>{
    if(state.view!==b.dataset.view){state.view=b.dataset.view;save('push');render();}
  }));
  addEventListener('popstate',()=>{state=get();render(true)});
  master.addEventListener('click', event=>{
    if(!event.target.closest('.spot-return'))return;
    event.preventDefault();
    const target=cards.find(c=>c.dataset.project===state.project && !c.hidden) || document.querySelector('#catalogue-title');
    target.focus({preventScroll:true});
    target.scrollIntoView({block:'center',behavior:'auto'});
  });
  render();
  if(location.hash==='#spotlight' && matchMedia('(max-width: 690px)').matches){
    requestAnimationFrame(()=>master.scrollIntoView({block:'start',behavior:'auto'}));
  }
})();
