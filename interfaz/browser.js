(()=>{
'use strict';
const $=id=>document.getElementById(id);
const panel=$('browserPanel');
if(!panel)return;
const historyItems=[];
const sites=[
 {name:'NASA',url:'https://www.nasa.gov/'},
 {name:'Wikipedia',url:'https://www.wikipedia.org/'},
 {name:'GitHub',url:'https://github.com/'},
 {name:'BBC',url:'https://www.bbc.com/'},
 {name:'Google',url:'https://www.google.com/'},
 {name:'DuckDuckGo',url:'https://duckduckgo.com/'}
];
function open(){panel.classList.add('open');panel.setAttribute('aria-hidden','false');setTimeout(()=>$('browserQuery').focus(),80)}
function openYouTubeHome(){openUrl('https://www.youtube.com/','YouTube')}\nfunction openYouTubeSearch(query){const q=String(query||'').trim();if(!q)throw new Error('Escribe qué vídeo quieres buscar en YouTube.');openUrl('https://www.youtube.com/results?search_query='+encodeURIComponent(q),'YouTube: '+q)}
function openYouTubeShorts(){openUrl('https://www.youtube.com/shorts/','YouTube Shorts')}
function extractYouTubeId(raw){try{const u=new URL(String(raw||'').trim());if(!/(^|\\.)youtube\\.com$|(^|\\.)youtu\\.be$/i.test(u.hostname))return null;if(u.hostname==='youtu.be')return u.pathname.split('/').filter(Boolean)[0]||null;if(u.pathname==='/watch')return u.searchParams.get('v');const p=u.pathname.split('/').filter(Boolean);if(['shorts','embed','live'].includes(p[0]))return p[1]||null;return null}catch(e){return null}}
function playYouTubeHere(raw){const id=extractYouTubeId(raw);if(!id||! /^[A-Za-z0-9_-]{6,20}$/.test(id))throw new Error('Pega un enlace válido de YouTube o Shorts.');$('youtubePlayer').src='https://www.youtube-nocookie.com/embed/'+encodeURIComponent(id)+'?autoplay=1&playsinline=1&rel=0';$('youtubePlayerStatus').textContent='Intentando reproducir el vídeo aquí. Algunos vídeos no permiten inserción; en ese caso, ábrelo en YouTube.';addHistory('Vídeo YouTube','https://www.youtube.com/watch?v='+encodeURIComponent(id))}
function close(){panel.classList.remove('open');panel.setAttribute('aria-hidden','true')}
function addHistory(title,url){historyItems.unshift({title,url});historyItems.splice(12);renderHistory()}
function safeUrl(raw){
 let value=String(raw||'').trim();
 if(!value)return null;
 if(!/^https?:\/\//i.test(value)&&!/\s/.test(value)&&/^[\w.-]+\.[a-z]{2,}(?:\/.*)?$/i.test(value))value='https://'+value;
 try{const u=new URL(value);if(!['http:','https:'].includes(u.protocol))return null;return u.href}catch(e){return null}
}
function renderHistory(){
 const list=$('browserHistory');list.replaceChildren();
 if(!historyItems.length){const p=document.createElement('p');p.className='browser-muted';p.textContent='Tus páginas abiertas aparecerán aquí durante esta sesión.';list.append(p);return}
 for(const item of historyItems){const a=document.createElement('a');a.href=item.url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=item.title+' · '+item.url;a.addEventListener('click',()=>addHistory(item.title,item.url));list.append(a)}
}
function openUrl(url,title){
 const safe=safeUrl(url);if(!safe)throw new Error('Solo puedo abrir direcciones web HTTP o HTTPS.');
 window.open(safe,'_blank','noopener,noreferrer');
 addHistory(title||new URL(safe).hostname,safe);
}
async function search(query){
 const q=String(query||'').trim();if(!q)throw new Error('Escribe qué quieres buscar.');
 const url=safeUrl(q);
 if(url){openUrl(url,new URL(url).hostname);return}
 $('browserResults').replaceChildren();
 const status=$('browserStatus');status.textContent='Buscando: '+q;
 const base=String(localStorage.getItem('jarvis-g.apiBaseUrl')||'').replace(/\/$/,'');
 const token=String(localStorage.getItem('jarvis-g.apiToken')||'');
 if(base&&token){
  try{
   const response=await fetch(base+'/v1/research',{method:'POST',headers:{'Content-Type':'application/json','Authorization':'Bearer '+token},body:JSON.stringify({query:q,max_results:8})});
   const data=await response.json().catch(()=>({}));
   if(!response.ok)throw new Error(data.detail||'HTTP '+response.status);
   const results=Array.isArray(data.results)?data.results:[];
   if(!results.length){status.textContent='No se encontraron resultados. Prueba otra búsqueda.';return}
   status.textContent=results.length+' resultados · pulsa uno para abrirlo en una pestaña.';
   for(const item of results){
    const card=document.createElement('article');card.className='browser-result';
    const a=document.createElement('a');a.href=item.url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=item.title||item.url;
    a.addEventListener('click',()=>addHistory(item.title||item.url,item.url));
    const p=document.createElement('p');p.textContent=item.snippet||'';
    const domain=document.createElement('small');domain.textContent=item.url||'';
    card.append(a,p,domain);$('browserResults').append(card);
   }
   return;
  }catch(error){status.textContent='La búsqueda propia no está disponible ('+error.message+'). Abriendo un buscador público.'}
 }
 const fallback='https://duckduckgo.com/?q='+encodeURIComponent(q);
 openUrl(fallback,'Búsqueda: '+q);
 status.textContent='He abierto la búsqueda en DuckDuckGo. Para mostrar resultados aquí, configura el servidor privado de J.A.R.V.I.S.';
}
$('browserBtn').addEventListener('click',open);
$('browserClose').addEventListener('click',close);
$('browserSearch').addEventListener('click',()=>search($('browserQuery').value).catch(e=>{$('browserStatus').textContent=e.message}));
$('browserQuery').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();$('browserSearch').click()}});
$('browserOpenAddress').addEventListener('click',()=>{try{openUrl($('browserQuery').value)}catch(e){$('browserStatus').textContent=e.message}});
$('browserSites').addEventListener('click',e=>{const b=e.target.closest('[data-url]');if(!b)return;try{openUrl(b.dataset.url,b.textContent.trim())}catch(err){$('browserStatus').textContent=err.message}});
$('youtubeSearch').addEventListener('click',()=>{try{openYouTubeSearch($('youtubeQuery').value)}catch(e){$('youtubePlayerStatus').textContent=e.message}});
$('youtubeQuery').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();$('youtubeSearch').click()}});
$('youtubeShorts').addEventListener('click',()=>{try{openYouTubeShorts()}catch(e){$('youtubePlayerStatus').textContent=e.message}});
$('youtubePlay').addEventListener('click',()=>{try{playYouTubeHere($('youtubeVideoUrl').value)}catch(e){$('youtubePlayerStatus').textContent=e.message}});
window.JARVIS_BROWSER={open,close,search,openYouTubeHome,openYouTubeSearch,openYouTubeShorts,matches(text){return /^(?:jarvis[, ]*)?(?:abre|abrir|muestra|muestrame) (?:tu )?(?:navegador|buscador|youtube|youtube shorts)$|^(?:jarvis[, ]*)?(?:ver|ponme|abre) (?:youtube )?shorts$|^(?:jarvis[, ]*)?busca(?:r)? (?:en youtube|en internet )?.+/i.test(String(text||'').trim())}};
renderHistory();
})();