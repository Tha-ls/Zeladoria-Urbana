/* Navegação dos mapas de consulta, sem interferir nos mapas dos formulários. */
(()=>{'use strict';
const ids=['mapa-app','mapa-site-home','mapa-site','mapa-admin'];
const colors={'Aberta':'#a56800','Em análise':'#8054a5','Em atendimento':'#2474b5','Resolvida':'#16866b'};
const states=new Map();let community=[],communityVersion=-1,lastFetch=0,pending=null,communityError='';
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const valid=o=>o.latitude!=null&&o.longitude!=null&&Number.isFinite(Number(o.latitude))&&Number.isFinite(Number(o.longitude))&&Math.abs(Number(o.latitude))<=90&&Math.abs(Number(o.longitude))<=180;
const coords=o=>[Number(o.latitude),Number(o.longitude)];
// A única linha de feedback alterna entre a contagem e avisos temporários.
function updateFeedback(st){const text=st.feedback||st.resultText||'';if(st.note.textContent!==text)st.note.textContent=text;st.note.classList.toggle('mapnav-empty',!st.feedback&&!!st.empty);}
function statusText(st,text=''){clearTimeout(st.feedbackTimer);st.feedback=text;updateFeedback(st);if(text)st.feedbackTimer=setTimeout(()=>{st.feedback='';updateFeedback(st);},5000);}
function regionView(st){const m=window._maps[st.id];if(!m)return statusText(st,'Mapa indisponível.');const center=st.regionAnchor||st.location||m.getCenter();m.setView(center,13,{animate:false});statusText(st);render();}
function own(o){return currentUser?o.ownerId===currentUser.id:true;}
function candidates(st){const mine=ownRequests();if(st.id==='mapa-admin')return staff()?siteRequests.map(o=>({...o,mine:own(o)})):[];const other=communityVersion===sessionVersion?community:[];return [...mine.map(o=>({...o,mine:true})),...other];}
function filtered(st){
 const m=window._maps[st.id],area=st.area.value;
 return candidates(st).filter(o=>valid(o)&&(st.scope.value==='all'||(st.scope.value==='mine'?o.mine:!o.mine))&&(!st.category.value||o.category===st.category.value)&&(!st.status.value||o.status===st.status.value)&&(
 area==='all'||(area==='visible'?!!m?.getBounds().contains(coords(o)):!!st.location&&!!m&&m.distance(st.location,coords(o))<=Number(area)*1000)));
}
function emptyText(st){return st.area.value==='all'?'Nenhuma ocorrência para os filtros selecionados.':'Nenhuma ocorrência nesta região.';}
function updateRadius(st){const m=window._maps[st.id];if(!m)return;if(st.radiusLayer){m.removeLayer(st.radiusLayer);st.radiusLayer=null;}if(st.location&&Number(st.area.value)>0){st.radiusLayer=L.circle(st.location,{radius:Number(st.area.value)*1000,color:'#2474b5',weight:2,dashArray:'5 5',fillOpacity:.035,interactive:false}).addTo(m);}}

function fit(st,rows=filtered(st)){
 const m=window._maps[st.id];if(!m||!rows.length)return false;
 m.invalidateSize({pan:true,animate:false});
 const points=rows.map(coords);
 if(points.length===1)m.setView(points[0],rows[0].approx?14:16,{animate:false});
 else if(points.length)m.fitBounds(L.latLngBounds(points),{padding:[30,30],maxZoom:15,animate:false});
 return true;
}
function ready(m){const st=states.get(m.getContainer().id);if(!st||st.initialized)return;st.initialized=true;if(!st.wired){st.wired=true;m.on('moveend',()=>{if(st.area.value==='visible'&&m.getContainer().getClientRects().length)render();});}}
function tip(el,text){el.dataset.uxTip=text;return el;}
function makeButton(text,handler,description=text){const b=document.createElement('button');b.type='button';b.className='back mapnav-button';b.textContent=text;tip(b,description);b.addEventListener('click',handler);return b;}
function select(label,choices){const el=document.createElement('label');el.textContent=label;const sel=document.createElement('select');for(const [v,t] of choices)sel.add(new Option(t,v));el.append(sel);return [el,sel];}
function addControls(id){
 const el=document.getElementById(id);if(!el||states.has(id))return;
 const box=document.createElement('section');box.className='mapnav-tools';box.setAttribute('aria-label','Navegação e filtros do mapa');
 const [scopeLabel,scope]=select('Ocorrências',[['all','Todas disponíveis'],['mine','Minhas ocorrências'],['others',id==='mapa-admin'?'Outras ocorrências':'Da comunidade']]);
 const [categoryLabel,category]=select('Categoria',[['','Todas']]);
 const [statusLabel,status]=select('Status',[['','Todos'],...Object.keys(colors).map(s=>[s,s])]);
 const [areaLabel,area]=select('Região',[['all','Todas as áreas'],['visible','Área visível do mapa'],['1','Até 1 km de mim'],['2','Até 2 km de mim'],['5','Até 5 km de mim'],['10','Até 10 km de mim'],['20','Até 20 km de mim']]);
 tip(scope,'Filtre pela autoria das ocorrências.');tip(category,'Exiba apenas a categoria escolhida.');tip(status,'Exiba apenas ocorrências na etapa escolhida.');tip(area,'Filtre por distância em linha reta da sua localização ou pela área visível.');
 const filters=document.createElement('div');filters.className='mapnav-filters';filters.append(scopeLabel,categoryLabel,statusLabel,areaLabel);
 const search=document.createElement('form');search.className='mapnav-search';const input=document.createElement('input');input.type='search';input.placeholder='Rua, bairro, cidade…';input.maxLength=180;input.setAttribute('aria-label','Buscar endereço');const submit=document.createElement('button');submit.type='submit';submit.className='back mapnav-button';submit.textContent='Buscar';tip(submit,'Procure um endereço e navegue até ele.');search.append(input,submit);
 const note=document.createElement('p');note.className='mapnav-note';note.setAttribute('role','status');const results=document.createElement('div');results.className='mapnav-results';
 const st={id,scope,category,status,area,input,submit,note,results,initialized:false,signature:null,session:sessionVersion,location:null,regionAnchor:null,locSeq:0};states.set(id,st);
 const actions=document.createElement('div');actions.className='mapnav-actions';actions.append(makeButton('Minha localização',()=>locate(st),'Centraliza o mapa na sua localização atual, com sua permissão.'),makeButton('Ver ocorrências',()=>{statusText(st);const rows=filtered(st);fit(st,rows);render();},'Ajusta o mapa aos resultados. Se não houver ocorrências, mantém sua posição.'),makeButton('Visão da região',()=>regionView(st),'Mostra uma visão mais ampla da última localização ou endereço buscado. Sem referência, usa o centro atual do mapa.'));
 if(id!=='mapa-admin'&&id!=='mapa-app')actions.append(makeButton('Registrar ocorrência',()=>id==='mapa-app'?go('a5'):startSiteRequest(),'Abre o formulário para registrar um novo problema.'));
 const help=document.createElement('details');help.className='mapnav-help';const summary=document.createElement('summary');summary.textContent='Sobre o mapa e a privacidade';tip(summary,'Informações sobre localização, compartilhamento e busca de endereços.');help.append(summary);
 const info=document.createElement('p');info.textContent=id==='mapa-admin'?'O gestor visualiza as coordenadas registradas.':'Suas ocorrências têm posição exata. Registros compartilhados aparecem em áreas aproximadas (cerca de 1 km), sem identificar o autor.';help.append(info);
 const hint=document.createElement('p');hint.textContent='A busca externa, quando configurada, envia o endereço digitado à Geoapify. Não informe dados pessoais. Os raios usam distância em linha reta e posições aproximadas para registros da comunidade.';help.append(hint);
 tip(input,'A busca externa pode enviar o endereço à Geoapify. Não informe dados pessoais.');
 if(id==='mapa-app'){
  const filterPanel=document.createElement('details');filterPanel.className='app-map-filters';
  const filterTitle=document.createElement('summary');filterTitle.textContent='Filtros de ocorrências';tip(filterTitle,'Filtre por autoria, categoria, status ou distância.');filterPanel.append(filterTitle,filters);
  // Deixe o mapa em destaque. Os filtros permanecem ativos ao recolher.
  box.append(search,actions,results,note);el.before(box);el.after(filterPanel);
 }else if(id==='mapa-site'||id==='mapa-site-home'){
  const layout=document.createElement('div');layout.className='web-map-layout';const canvas=document.createElement('div');canvas.className='web-map-canvas';const side=document.createElement('div');side.className='web-map-side';side.innerHTML='<h3>Localizar ocorrências</h3><p>Escolha como deseja explorar o mapa.</p>';const filterPanel=document.createElement('details');filterPanel.className='web-map-filters';filterPanel.open=true;const title=document.createElement('summary');title.textContent='Filtros de ocorrências';tip(title,'Filtre por autoria, categoria, status ou distância.');filterPanel.append(title,filters);box.append(search,actions,filterPanel,results,note);side.append(box);el.before(layout);layout.append(side,canvas);canvas.append(el);const legend=el.closest('.ux-map-frame')?.querySelector('.ux-legend');if(legend)canvas.append(legend);
 }else{box.append(filters,search,actions,results,note);el.before(box);}
 const frame=el.closest('.ux-map-frame');if(frame){frame.classList.add('mapnav-compact-frame');frame.append(help);}else el.after(help);
 for(const sel of [scope,category,status])sel.addEventListener('change',()=>{statusText(st);render();if(sel===scope)fetchCommunity(true);});
 area.addEventListener('change',()=>{if(Number(area.value)>0&&!st.location){locate(st,false);return;}updateRadius(st);statusText(st);render();});
 search.addEventListener('submit',e=>{e.preventDefault();searchAddress(st);});
}
function locate(st,center=true){
 const m=window._maps[st.id];if(!m)return statusText(st,'Mapa indisponível.');
 const version=sessionVersion,seq=++st.locSeq;
 const fail=message=>{if(version!==sessionVersion||seq!==st.locSeq)return;st.area.disabled=false;if(Number(st.area.value)>0&&!st.location)st.area.value='all';updateRadius(st);render();statusText(st,message);};
 if(!navigator.geolocation)return fail('Este navegador não oferece geolocalização.');
 if(!center)st.area.disabled=true;
 statusText(st,'Buscando sua localização…');
 navigator.geolocation.getCurrentPosition(pos=>{if(version!==sessionVersion||seq!==st.locSeq)return;st.area.disabled=false;const p=[pos.coords.latitude,pos.coords.longitude];st.location=p;if(center||!st.regionAnchor)st.regionAnchor=p;if(st.position)m.removeLayer(st.position);st.position=L.circleMarker(p,{radius:9,weight:3,color:'#fff',fillColor:'#1553d1',fillOpacity:1}).addTo(m).bindPopup('Sua localização (somente neste mapa)');updateRadius(st);if(center&&m.getContainer().getClientRects().length){m.setView(p,16);st.position.openPopup();}statusText(st);render();},err=>fail(err.code===1?'Permissão negada. Escolha a área visível ou busque um endereço.':'Não foi possível obter a localização. Tente novamente.'),{enableHighAccuracy:true,timeout:10000,maximumAge:30000});
}
async function searchAddress(st){const query=st.input.value.trim(),m=window._maps[st.id];if(!m||query.length<3)return statusText(st,'Digite pelo menos três caracteres.');const seq=(st.searchSeq||0)+1;st.searchSeq=seq;const version=sessionVersion;st.results.replaceChildren();const local=candidates(st).filter(o=>valid(o)&&!o.approx&&normalize(o.address).includes(normalize(query)));if(local.length){fit(st,local);st.regionAnchor=m.getCenter();statusText(st,`${local.length} endereço(s) correspondente(s).`);return;}
 st.submit.disabled=true;statusText(st,'Buscando endereço…');try{const rows=await api('/mapa/buscar-endereco?q='+encodeURIComponent(query));if(seq!==st.searchSeq||version!==sessionVersion)return;if(!rows.length){statusText(st,'Endereço não encontrado. Informe também a cidade e o estado.');return;}statusText(st,'Selecione um endereço encontrado.');for(const r of rows.filter(valid)){st.results.append(makeButton(r.endereco,()=>{if(st.searchMarker)m.removeLayer(st.searchMarker);st.searchMarker=L.marker(coords(r)).addTo(m).bindPopup(esc(r.endereco));st.regionAnchor=coords(r);m.setView(st.regionAnchor,16);st.searchMarker.openPopup();st.results.replaceChildren();statusText(st,'Endereço localizado.');},'Centraliza o mapa neste endereço.'));}}catch(e){if(seq===st.searchSeq&&version===sessionVersion)statusText(st,e.message);}finally{if(seq===st.searchSeq)st.submit.disabled=false;}}
async function share(st,o){if(!currentUser||!o.mine||!o.id)return;const publish=!o.publicarMapa;if(publish&&!confirm('Compartilhar a categoria, o status e uma localização aproximada (cerca de 1 km) no mapa da comunidade? Nenhum dado pessoal, foto ou endereço será publicado.'))return;const version=sessionVersion;try{const r=await api('/ocorrencias/'+o.id+'/mapa-publico',{method:'PATCH',data:{publicar:publish}});if(version!==sessionVersion)return;for(const item of siteRequests)if(item.id===o.id)item.publicarMapa=r.publicar_mapa;st.signature=null;render();statusText(st,publish?'Ocorrência compartilhada com a comunidade.':'Compartilhamento removido.');await fetchCommunity(true);}catch(e){statusText(st,e.message);}}
function render(){
 for(const st of states.values()){
  const m=window._maps[st.id];if(!m?.ocorrenciasLayer)continue;
  if(st.session!==sessionVersion){st.session=sessionVersion;st.signature=null;st.initialized=false;st.userMoved=false;st.autoFitted=false;st.input.value='';st.results.replaceChildren();st.submit.disabled=false;st.searchSeq=(st.searchSeq||0)+1;st.scope.value='all';st.category.value='';st.status.value='';st.area.value='all';st.area.disabled=false;st.location=null;st.regionAnchor=null;st.locSeq++;for(const k of ['position','searchMarker','radiusLayer'])if(st[k]){m.removeLayer(st[k]);st[k]=null;}statusText(st,'');}
  const cats=[...new Set([...categories.map(c=>c.nome),...candidates(st).map(o=>o.category)].filter(Boolean))].sort();const old=st.category.value;const catKey=JSON.stringify(cats);if(st.catKey!==catKey){st.catKey=catKey;st.category.replaceChildren(new Option('Todas',''),...cats.map(c=>new Option(c,c)));if(cats.includes(old))st.category.value=old;}
  const rows=filtered(st);const sig=JSON.stringify(rows.map(o=>[o.id,o.latitude,o.longitude,o.status,o.category,o.address,o.description,o.count,o.mine,o.publicarMapa]));
  if(st.signature!==sig){st.signature=sig;m.ocorrenciasLayer.clearLayers();for(const o of rows){const col=colors[o.status]||'#64748b';const mark=o.approx?L.circle(coords(o),{radius:550,color:col,weight:2,fillColor:col,fillOpacity:.25,dashArray:'5 4'}):L.circleMarker(coords(o),{radius:9,color:'#fff',weight:2,fillColor:col,fillOpacity:1});const content=document.createElement('div');content.innerHTML='<b>'+esc(o.category||'Ocorrência')+'</b><div>Status: '+esc(o.status||'—')+'</div>'+(o.approx?'<div>'+o.count+' ocorrência(s) compartilhada(s) • área aproximada</div>':'<div>'+esc(o.address||'')+'</div>');if(o.mine&&currentUser&&o.id&&st.id!=='mapa-admin'){content.append(makeButton(o.publicarMapa?'Deixar de compartilhar':'Compartilhar no mapa público',()=>share(st,o),o.publicarMapa?'Retira esta ocorrência do mapa público.':'Compartilha apenas a categoria, status e região aproximada.'));}if(!o.approx&&(o.mine||st.id==='mapa-admin')&&o.description){const d=document.createElement('p');d.textContent=o.description;content.append(d);const tipText=document.createElement('span');tipText.textContent=String(o.description).slice(0,160);mark.bindTooltip(tipText,{direction:'top',opacity:.95});}mark.bindPopup(content).addTo(m.ocorrenciasLayer);}
  }
  const n=rows.reduce((total,o)=>total+(o.count||1),0);const failed=communityError&&st.id!=='mapa-admin'&&st.scope.value!=='mine';st.resultText=failed?(n?`${n} ocorrência(s) • comunidade indisponível.`:'Não foi possível atualizar as ocorrências da comunidade.'):n===1?'1 ocorrência encontrada.':n?`${n} ocorrências encontradas.`:emptyText(st);st.empty=n===0&&!failed;updateFeedback(st);
  if(!st.initialized&&m.getContainer().getClientRects().length)ready(m);
 }
}
async function fetchCommunity(force=false){if(!window.L||!ids.slice(0,3).some(id=>document.getElementById(id)?.getClientRects().length))return;const version=sessionVersion;if(pending?.version===version)return pending.promise;if(!force&&communityVersion===version&&Date.now()-lastFetch<12000)return;const task=(async()=>{try{const data=await api('/ocorrencias/mapa-publico');if(version!==sessionVersion)return;community=data.map(o=>({latitude:o.latitude,longitude:o.longitude,status:o.status,category:o.categoria,count:o.quantidade,approx:true,mine:false}));communityVersion=version;communityError='';lastFetch=Date.now();}catch(e){if(version===sessionVersion)communityError=e.message;}finally{if(pending?.version===version)pending=null;render();}})();pending={version,promise:task};return task;}
function init(){ids.forEach(addControls);render();fetchCommunity();setInterval(()=>{if(!document.hidden){render();fetchCommunity();}},12000);}
window.zuMapNav={render,ready(m){ready(m);fetchCommunity();}};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
