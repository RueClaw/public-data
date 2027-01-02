'use strict';
const $ = (s, root=document) => root.querySelector(s);
const $$ = (s, root=document) => [...root.querySelectorAll(s)];
const escapeHTML = text => String(text??'').replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const store = {get(key, fallback){try{return JSON.parse(localStorage.getItem(key))??fallback}catch{return fallback}},set(key,value){try{localStorage.setItem(key,JSON.stringify(value))}catch{}}};
const sections = {reviews:['◌','Tool reviews'],explainers:['◎','Explainers'],patterns:['⌘','Patterns'],prompts:['❯','Prompts'],agents:['◇','Agents'],tools:['⌁','Tools'],notes:['≡','Notes'],'ai-patterns':['✳','AI patterns'],inbox:['↙','Source inbox']};
let items=[],requests=[],view='library',section='reviews',limit=24,current=null,readerHTML=true;
let saved=new Set(store.get('pd-saved',[]));
let layout=store.get('pd-layout','grid');
let theme=store.get('pd-theme','catppuccin');
const readerTheme = $('#theme').cloneNode(true);
readerTheme.id = 'reader-theme';
readerTheme.setAttribute('aria-label', 'Reading theme');
$('.reader-actions').prepend(readerTheme);
const media=matchMedia('(prefers-color-scheme: dark)');
function applyTheme(){document.documentElement.dataset.theme=theme==='system'?(media.matches?'catppuccin':'paper'):theme;$('#theme').value=readerTheme.value=theme;
  if(current && readerHTML && current.html && $('#reader').open) showReaderMode();
}
applyTheme(); media.addEventListener('change',applyTheme);
for (const control of [$('#theme'), readerTheme]) control.addEventListener('change',e=>{theme=e.target.value;store.set('pd-theme',theme);applyTheme()});
let toastTimer;
function toast(message){$('#toast').textContent=message;$('#toast').classList.add('visible');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('#toast').classList.remove('visible'),3500)}
async function api(path,options={}){const response=await fetch(path,{...options,headers:{'Content-Type':'application/json','X-Public-Data':'1',...options.headers}});let data;try{data=await response.json()}catch{throw Error(response.status===403?'Queue access is available on your LAN or tailnet.':'The server returned an unreadable response.')}if(!response.ok)throw Error(data.error||`Request failed (${response.status})`);return data}
function safeURL(value){try{const url=new URL(value);return ['https:','http:'].includes(url.protocol)&&!url.username&&!url.password?url.href:null}catch{return null}}
function ratingClass(r){return /Deploy/.test(r)?'deploy':/Study/.test(r)?'study':/Harvest/.test(r)?'harvest':/Pass/.test(r)?'pass':''}
function dateLabel(date){if(!date)return 'Undated';return new Date(date+'T12:00:00Z').toLocaleDateString(undefined,{month:'short',day:'numeric',year:'numeric'})}
function displayTitle(item){return item.title.replace(/\s*[—–]\s*(?:Repo Review|Repository Review|Review)\s*$/i,'')}
function updateCounts(){const reviews=items.filter(i=>i.section==='reviews');const guides=reviews.filter(i=>i.html);$('#library-count').textContent=reviews.length;$('#guide-count').textContent=guides.length;$('#saved-count').textContent=saved.size;$('#queue-count').textContent=requests.filter(r=>['queued','reviewing'].includes(r.status)).length||'0';$('#stats').innerHTML=[ [reviews.length,'Published reviews','& counting'],[guides.length,'Visual guides','field guides'],[reviews.filter(i=>i.rating.includes('Deploy')).length,'Deploy candidates','worth a look'],[Object.keys(sections).length,'Collections','ideas to reuse'] ].map(([n,label,note])=>`<div class="stat"><strong>${n}</strong><small>${note}</small><span>${label}</span></div>`).join('');$('#collections').innerHTML=Object.entries(sections).filter(([id])=>id!=='reviews').map(([id,[icon,label]])=>`<button class="nav-item ${section===id&&view==='library'?'active':''}" data-section="${id}"><span>${icon}</span>${label}<b>${items.filter(i=>i.section===id).length}</b></button>`).join('')}
function setView(next,collection='reviews',sync=true){if((next==='settings'&&currentUser?.role!=='admin')||(next==='agent'&&!currentUser))next='library';view=next;section=collection;limit=24;$('#library-view').hidden=['requests','agent','settings'].includes(next);$('#agent-view').hidden=next!=='agent';$('#settings-view').hidden=next!=='settings';if(next==='settings')loadSettings();$('#requests-view').hidden=next!=='requests';$('#crumb').textContent=next==='guides'?'Visual guides':next==='saved'?'Saved for later':next==='requests'?'Review queue':next==='agent'?'Assistant':next==='settings'?'Settings':sections[section][1];$$('[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===next&&section==='reviews'));$('#collection-title').textContent=next==='guides'?'Visual guides':next==='saved'?'Saved for later':section==='reviews'?'The collection':sections[section][1];$('#spotlight').hidden=next!=='library'||section!=='reviews';$('#rating').hidden=next==='library'&&section!=='reviews';$('#search').value='';$('#rating').value='';$('.sidebar').classList.remove('open');$('#mobile-menu').setAttribute('aria-expanded','false');if(sync)history.replaceState(null,'',`#${next}${collection!=='reviews'?'/'+collection:''}`);updateCounts();if(next==='requests')loadQueue();searchCards()}
let searchTimer, searchController, matches, browseSort;

function searchCards() {
  clearTimeout(searchTimer);
  searchController?.abort();
  matches = null;
  limit = 24;
  const query = $('#search').value.trim();
  const relevance = $('#sort option[value="relevance"]');
  relevance.hidden = !query;
  if (!query) {
    if (browseSort) $('#sort').value = browseSort;
    browseSort = null;
    renderCards();
    return;
  }
  if (!browseSort) {
    browseSort = $('#sort').value;
    $('#sort').value = 'relevance';
  }
  $('#active-filter').textContent = 'Searching the full text…';
  $('#cards').inert = true;
  $('#result-count').textContent = $('#page-count').textContent = '';
  $('#load-more').hidden = true;
  const controller = searchController = new AbortController();
  searchTimer = setTimeout(async()=>{
    try {
      const data = await api('/api/search', {
        method:'POST', signal:controller.signal,
        body:JSON.stringify({query, inbox:section==='inbox'})
      });
      if (controller.signal.aborted) return;
      matches = new Map(data.results.map((hit,rank)=>[hit.id, {...hit,rank}]));
      renderCards();
    } catch (error) {
      if (controller.signal.aborted) return;
      $('#cards').inert = false;
      $('#active-filter').textContent = 'Search unavailable. Change the query or try again.';
      $('#cards').innerHTML = '<button class="quiet-button" id="retry-search">Retry search</button>';
    }
  }, 180);
}

function renderCards() {
  const searching = !!$('#search').value.trim();
  if (searching && !matches) return;
  $('#cards').inert = false;
  const acrossLibrary = searching && view==='library' && section==='reviews';
  const rating = $('#rating').value;
  const list = items.filter(item=>{
    if (searching && !matches.has(item.id)) return false;
    if (rating && !(rating==='legacy' ? /[🔥⭐]/u.test(item.rating) : item.rating.includes(rating))) return false;
    if (view==='saved') return saved.has(item.id);
    if (view==='guides') return item.section==='reviews' && item.html;
    return acrossLibrary || item.section===section;
  });
  const order = $('#sort').value;
  list.sort((a,b)=>{
    if (order==='relevance' && searching) return matches.get(a.id).rank - matches.get(b.id).rank;
    if (order==='az') return a.title.localeCompare(b.title);
    if (order==='guides' && !!a.html!==!!b.html) return a.html ? -1 : 1;
    return (b.date||'').localeCompare(a.date||'') || a.id.localeCompare(b.id);
  });
  $('#active-filter').textContent = searching
    ? (acrossLibrary ? 'Full text across collections · Source inbox excluded' : 'Full text in this view')
    : '';
  $('#result-count').textContent = `${list.length.toLocaleString()} ${list.length===1?'entry':'entries'}`;
  $('#cards').className = `cards ${layout==='list'?'list':''}`;
  $('#grid-mode').classList.toggle('active',layout==='grid');
  $('#list-mode').classList.toggle('active',layout==='list');
  $('#cards').innerHTML = list.slice(0,limit).map((item,index)=>{
    const title = displayTitle(item);
    const glyphs = ['⌘','⟐','{ }','✳','⌁','⧉','↗','◈'];
    const hit = searching && matches.get(item.id);
    const passage = hit?.line && !hit.excerpt.startsWith('# ');
    const label = passage ? `${item.path} · L${hit.line}` : item.sourceName||item.path;
    const description = passage
      ? hit.excerpt.replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replace(/\*\*|`|<br\s*\/?>/gi,'')
      : item.description;
    return `<article class="card color-${index%4}" data-id="${escapeHTML(item.id)}"><button class="save-button ${saved.has(item.id)?'saved':''}" aria-label="${saved.has(item.id)?'Unsave':'Save'} ${escapeHTML(title)}" aria-pressed="${saved.has(item.id)}" data-save="${escapeHTML(item.id)}">${saved.has(item.id)?'◆':'◇'}</button><div class="card-art">${item.html?'<span class="guide-label">◈ VISUAL GUIDE</span>':''}<span class="card-initial">${escapeHTML((item.sourceName||title).split('/').pop().slice(0,20).toUpperCase())}</span><span class="card-glyph" aria-hidden="true">${glyphs[index%glyphs.length]}</span></div><div class="card-body"><div class="card-meta"><span class="rating ${ratingClass(item.rating)}">${escapeHTML(item.rating||sections[item.section][1])}</span><time>${escapeHTML(dateLabel(item.date))}</time></div><h3><button class="card-title" aria-haspopup="dialog" data-open="${escapeHTML(item.id)}">${escapeHTML(title)}</button></h3><div class="source-name">${escapeHTML(label)}</div><p class="description">${escapeHTML(description||'Open the field notes to explore this entry.')}</p><div class="card-footer"><span title="${escapeHTML(item.license||item.stack)}">${escapeHTML(item.license||item.stack||sections[item.section][1])}</span><span class="open-review" aria-hidden="true">${item.html?'Explore guide':'Read notes'} ↗</span></div></div></article>`}).join('')||`<div class="empty"><h3>${view==='saved'?'Your reading list starts here.':'Nothing here just yet.'}</h3><p>${view==='saved'?'Save an entry with the diamond icon to return to it later.':'Try another search or clear the filters.'}</p><button class="quiet-button" id="clear-filters">${view==='saved'?'Explore the library':'Clear filters'}</button></div>`;$('#load-more').hidden=list.length<=limit;$('#page-count').textContent=list.length?`Showing ${Math.min(limit,list.length)} of ${list.length}`:''}
function toggleSave(id){saved.has(id)?saved.delete(id):saved.add(id);store.set('pd-saved',[...saved]);updateCounts();renderCards();if(current)$('#reader-save').textContent=saved.has(current.id)?'Saved ◆':'Save ◇'}
function inline(text){return escapeHTML(text).replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,(all,label,url)=>safeURL(url.replace(/&amp;/g,'&'))?`<a href="${url}" target="_blank" rel="noopener noreferrer">${label}</a>`:label).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>')}
function markdown(text){const lines=text.split('\n');let html='',code=false,buffer=[],list=false,table=false;const closeList=()=>{if(list){html+='</ul>';list=false}};const closeTable=()=>{if(table){html+='</tbody></table>';table=false}};for(let i=0;i<lines.length;i++){const line=lines[i];if(line.startsWith('```')){closeList();closeTable();if(code){html+=`<pre><code>${escapeHTML(buffer.join('\n'))}</code></pre>`;buffer=[]}code=!code;continue}if(code){buffer.push(line);continue}if(line.startsWith('|')){closeList();if(/^\|?\s*:?-+/.test(line))continue;const cells=line.replace(/^\||\|$/g,'').split(/(?<!\\)\|/);if(!table){table=true;html+='<table><tbody>'}html+='<tr>'+cells.map(c=>`<td>${inline(c)}</td>`).join('')+'</tr>';continue}closeTable();const heading=line.match(/^(#{1,6})\s+(.+)/);if(heading){closeList();html+=`<h${heading[1].length}>${inline(heading[2])}</h${heading[1].length}>`;continue}if(/^[-*+]\s|^\d+\.\s/.test(line)){if(!list){list=true;html+='<ul>'}html+=`<li>${inline(line.replace(/^([-*+]|\d+\.)\s+/,''))}</li>`;continue}closeList();if(/^---+$/.test(line)){html+='<hr>';continue}if(line.startsWith('>')){html+=`<blockquote>${inline(line.replace(/^>\s?/,''))}</blockquote>`;continue}if(line.trim())html+=`<p>${inline(line)}</p>`}closeList();closeTable();if(code)html+=`<pre><code>${escapeHTML(buffer.join('\n'))}</code></pre>`;return html}
const reader = $('#reader');
const frame = $('#guide-frame');
const notes = $('#markdown');
let readerReturn, focusTimer, tabbing = false, readerGeneration = 0;

async function showReaderMode() {
  const generation = ++readerGeneration;
  const item = current;
  const useHTML = readerHTML && !!item.html;
  frame.hidden = !useHTML;
  notes.hidden = useHTML;
  $('#reader-mode').textContent = useHTML ? 'Read text' : 'Visual guide';
  $('#reader-type').textContent = useHTML ? 'VISUAL FIELD GUIDE' : 'RESEARCH NOTES';
  clearInterval(focusTimer);
  if (useHTML) {
    const live = item.section === 'explainers';
    frame.setAttribute('sandbox',live ? 'allow-scripts' : '');
    frame.src = '/content/' + item.html + '?theme=' + encodeURIComponent(document.documentElement.dataset.theme);
    // Firefox can move focus into an opaque frame without firing window blur.
    if (!live) focusTimer = setInterval(restorePointerFocus, 80);
    return;
  }
  frame.removeAttribute('src');
  notes.textContent = 'Loading field notes…';
  try {
    const response = await fetch('/content/' + item.path);
    if (!response.ok) throw Error('Could not load these notes.');
    const text = await response.text();
    if (generation !== readerGeneration) return;
    notes.innerHTML = markdown(text);
    notes.scrollTop = 0;
  } catch (error) {
    if (generation === readerGeneration) notes.textContent = error.message;
  }
}

function openReader(id, opener) {
  const item = items.find(i=>i.id===id);
  if (!item) return;
  if (!reader.open) {
    readerReturn = {opener, x:scrollX, y:scrollY, hash:opener ? location.hash : '#library'};
  }
  reader.classList.remove('closing');
  current = item;
  readerHTML = !!item.html;
  $('#reader-title').textContent = displayTitle(item);
  const related = $('#reader-related');
  const links = (item.related || []).map(id=>items.find(entry=>entry.id===id)).filter(Boolean);
  related.hidden = !links.length;
  related.replaceChildren(...links.map(entry=>{
    const button = document.createElement('button');
    button.dataset.open = entry.id;
    button.textContent = (entry.section==='reviews' ? 'Project review' : 'Related pattern') + ' · ' + displayTitle(entry) + ' →';
    return button;
  }));
  $('#reader-save').textContent = saved.has(id) ? 'Saved ◆' : 'Save ◇';
  $('#reader-mode').hidden = !item.html;
  const url = safeURL(item.source);
  $('#reader-source').hidden = !url;
  if (url) $('#reader-source').href = url;
  if (!reader.open) reader.showModal();
  else $('#reader-close').focus({preventScroll:true});
  history.replaceState(null,'',`#entry/${encodeURIComponent(id)}`);
  showReaderMode();
}

async function closeReader() {
  if (!reader.open || reader.classList.contains('closing')) return;
  reader.classList.add('closing');
  // Keep the frame and modal focus in place until the exit transition ends.
  await Promise.allSettled(reader.getAnimations().map(animation=>animation.finished));
  if (!reader.classList.contains('closing')) return;
  clearInterval(focusTimer);
  readerGeneration++;
  reader.close();
  reader.classList.remove('closing');
  frame.removeAttribute('src');
  const {opener, x, y, hash} = readerReturn;
  current = readerReturn = null;
  history.replaceState(null,'',location.pathname + location.search + hash);
  // Saving in the reader can replace the original card.
  const target = opener?.isConnected ? opener :
    $$('.card-title').find(button=>button.dataset.open===opener?.dataset.open);
  (target || $('#main')).focus({preventScroll:true});
  window.scrollTo(x,y);
}

$('#reader-close').onclick = closeReader;
reader.addEventListener('cancel',event=>{
  event.preventDefault();
  closeReader();
});
reader.addEventListener('click',event=>{
  if (event.target !== reader) return;
  const rect = reader.getBoundingClientRect();
  if (event.clientX < rect.left || event.clientX > rect.right ||
      event.clientY < rect.top || event.clientY > rect.bottom) closeReader();
});

// Scriptless frames cannot forward Escape. Keep pointer focus on the dialog,
// but let keyboard users Tab into links and disclosures inside the frame.
reader.addEventListener('keydown',event=>{
  tabbing = event.key === 'Tab';
});
reader.addEventListener('focusin',event=>{
  if (event.target !== frame) tabbing = false;
});
function restorePointerFocus() {
  if (!tabbing && reader.open && current.section !== 'explainers' && document.activeElement === frame) {
    reader.focus({preventScroll:true});
  }
}
window.addEventListener('blur',()=>setTimeout(restorePointerFocus, 0));
window.addEventListener('message',event=>{
  if (reader.open && !frame.hidden && current.section === 'explainers' &&
      event.source === frame.contentWindow && event.data === 'reader:escape') closeReader();
});

function openSubmit(){ $('#form-error').textContent='';$('#submit-dialog').showModal()}
async function loadQueue(){ $('#queue').innerHTML='<div class="empty">Loading the review queue…</div>';try{requests=(await api('/api/requests')).requests;updateCounts();renderQueue()}catch(e){$('#queue').innerHTML=`<div class="empty"><h3>Queue unavailable</h3><p>${escapeHTML(e.message)}</p><button class="quiet-button" id="retry-queue">Try again</button></div>`}}
function renderQueue(){const names={queued:'On the radar',reviewing:'In review',completed:'Completed',declined:'Declined'};$('#queue').innerHTML=Object.entries(names).map(([status,title])=>{const group=requests.filter(r=>r.status===status).sort((a,b)=>({high:0,normal:1,low:2}[a.priority]-{high:0,normal:1,low:2}[b.priority]));return `<section class="queue-column"><h2>${title}<span>${group.length}</span></h2>${group.map(r=>`<article class="queue-card"><span class="priority">${escapeHTML(r.priority)} priority</span><h3>${escapeHTML(r.title)}</h3>${safeURL(r.url)?`<a href="${escapeHTML(r.url)}" target="_blank" rel="noopener noreferrer">${escapeHTML(r.url)} ↗</a>`:''}<p>${escapeHTML(r.notes)}</p><small>${escapeHTML(dateLabel(r.created.slice(0,10)))}</small><select ${currentUser?'':'disabled'} data-status="${r.id}" aria-label="Status for ${escapeHTML(r.title)}">${Object.entries(names).map(([value,label])=>`<option value="${value}" ${value===status?'selected':''}>${label}</option>`).join('')}</select></article>`).join('')||'<p class="muted queue-empty">No requests here yet.</p>'}</section>`}).join('')}
$('#request-form').addEventListener('submit',async e=>{e.preventDefault();const button=$('[type=submit]',e.target);button.disabled=true;$('#form-error').textContent='';try{await api('/api/requests',{method:'POST',body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});$('#submit-dialog').close();e.target.reset();setView('requests');toast('Source added to the review queue')}catch(e){$('#form-error').textContent=e.message}finally{button.disabled=false}});
$('#queue').addEventListener('change',async e=>{const id=e.target.dataset.status;if(!id)return;const item=requests.find(r=>r.id===id);e.target.disabled=true;try{await api('/api/requests/'+id,{method:'PATCH',body:JSON.stringify({status:e.target.value,revision:item.revision})});await loadQueue();toast('Request status updated')}catch(error){toast(error.message);await loadQueue()}});
document.addEventListener('click',event=>{
  const button = event.target.closest('button');
  const card = event.target.closest('.card');
  // Allow selecting a passage on a card without opening the reader.
  if (!button && card) {
    const selection = window.getSelection();
    if (selection && !selection.isCollapsed && selection.containsNode(card,true)) return;
  }
  const target = button || card?.querySelector('.card-title');
  if (!target) return;
  if (target.dataset.view) setView(target.dataset.view);
  if (target.dataset.section) setView('library',target.dataset.section);
  if (target.dataset.open) openReader(target.dataset.open,target);
  if (target.dataset.save) toggleSave(target.dataset.save);
  if (target.id === 'retry-search') searchCards();
  if (target.id === 'clear-filters') {
    if (view === 'saved') setView('library');
    else { $('#search').value=''; $('#rating').value=''; searchCards() }
  }
  if (target.id === 'retry-queue') loadQueue();
});
$('#search').addEventListener('input',searchCards);
['rating','sort'].forEach(id=>$('#'+id).addEventListener('change',()=>{limit=24;renderCards()}));$('#grid-mode').onclick=()=>{layout='grid';store.set('pd-layout',layout);renderCards()};$('#list-mode').onclick=()=>{layout='list';store.set('pd-layout',layout);renderCards()};$('#load-more').onclick=()=>{limit+=24;renderCards()};$('#browse-guides').onclick=()=>setView('guides');$('#new-request').onclick=openSubmit;$('#queue-submit').onclick=openSubmit;$('.close-submit').onclick=()=>$('#submit-dialog').close();$('#reader-save').onclick=()=>toggleSave(current.id);$('#reader-mode').onclick=()=>{readerHTML=!readerHTML;showReaderMode()};$('#mobile-menu').onclick=()=>{const open=$('.sidebar').classList.toggle('open');$('#mobile-menu').setAttribute('aria-expanded',String(open))};document.addEventListener('keydown',e=>{if(e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)&&!$('dialog[open]')){e.preventDefault();$('#search').focus()}});
function restoreRoute(){const hash=location.hash.slice(1);if(hash.startsWith('entry/')){setView('library','reviews',false);openReader(decodeURIComponent(hash.slice(6)))}else{const [next,collection]=hash.split('/');setView(['library','guides','saved','requests','agent','settings'].includes(next)?next:'library',Object.hasOwn(sections,collection)?collection:'reviews',false)}}
window.addEventListener('hashchange',restoreRoute);
async function startLibrary(){items=(await api('/api/catalog')).items;restoreRoute();requests=(await api('/api/requests')).requests;updateCounts();if(currentUser)await loadAgent()}


let agentCapabilities={actions:['search','stale'],github:false};
async function loadAgent(){try{agentCapabilities=await api('/api/agent');$('#agent-action').innerHTML='<option value="search">Find tools and ideas</option><option value="stale">Check outdated reviews</option>';$('#ai-choice').innerHTML='<option value="">Default connection</option>'+(agentCapabilities.configurations||[]).map(c=>`<option value="${escapeHTML(c.id)}">${escapeHTML(c.name)}</option>`).join('');const labels={ask:'Ask configured agent',refresh:'Update a review',guide:'Improve HTML deep dive'};for(const action of agentCapabilities.actions){if(!labels[action])continue;const option=document.createElement('option');option.value=action;option.textContent=labels[action];$('#agent-action').append(option)}$('#agent-capabilities').textContent=agentCapabilities.actions.includes('ask')?'Configured agent available. Maintenance operations change local files; review changes before publishing.':'Local full-text search and age checks are ready. Configure an operator-owned adapter to enable AI answers and maintenance.'}catch(e){$('#agent-capabilities').textContent=e.message}}
$('#agent-action').onchange=()=>{const action=$('#agent-action').value;$('#agent-target-label').hidden=!['refresh','guide'].includes(action);$('#agent-days-label').hidden=action!=='stale';$('#agent-github-label').hidden=action!=='stale'||!agentCapabilities.github;$('#agent-target').innerHTML=items.filter(i=>i.section==='reviews').map(i=>`<option value="${escapeHTML(i.id)}">${escapeHTML(displayTitle(i))}</option>`).join('')};
$('#agent-form').onsubmit=async e=>{e.preventDefault();const button=$('#agent-run');button.disabled=true;$('#agent-results').textContent='Working…';try{const action=$('#agent-action').value;const result=await api('/api/agent',{method:'POST',body:JSON.stringify({action,configuration:$('#ai-choice').value,query:$('#agent-query').value,target:['refresh','guide'].includes(action)?$('#agent-target').value:undefined,days:Number($('#agent-days').value),github:action==='stale'&&$('#agent-github').checked})});if(result.answer!==undefined){$('#agent-results').innerHTML='<div class="agent-answer"></div>';$('#agent-results .agent-answer').textContent=result.answer;items=(await api('/api/catalog')).items;updateCounts();renderCards()}else{$('#agent-results').innerHTML=result.results.map(i=>`<article class="agent-result"><button class="quiet-button" data-open="${escapeHTML(i.id)}">${escapeHTML(displayTitle(i))} ↗</button><small>${escapeHTML(i.path)}${i.line?':'+i.line:''}</small><p>${escapeHTML(i.excerpt||i.reason||i.description)}</p>${i.activity?`<small>${escapeHTML(i.activity)} · Age: ${i.ageDays??'unknown'} days${i.commitsAhead!==undefined?' · '+i.commitsAhead+' commits ahead':''}</small>`:''}</article>`).join('')||'<p>No matching entries.</p>'}}catch(error){$('#agent-results').textContent=error.message}finally{button.disabled=false}};

let currentUser=null;
async function loadSettings(){
 try{const [u,a]=await Promise.all([api('/api/settings/users'),api('/api/settings/ai')]);
 $('#user-list').replaceChildren(...u.users.map(user=>{const b=document.createElement('button');b.className='quiet-button';b.textContent=`${user.username} · ${user.role} · ${user.active?'active':'disabled'}`;b.onclick=()=>{const f=$('#user-form');for(const k of ['id','username','role'])f.elements[k].value=user[k];f.elements.active.checked=!!user.active;f.elements.password.value=''};return b}));
 $('#ai-list').replaceChildren(...a.configurations.map(c=>{const wrap=document.createElement('div');const b=document.createElement('button');b.className='quiet-button';b.textContent=`${c.name} · ${c.enabled?'enabled':'disabled'}`;b.onclick=()=>{const f=$('#ai-form');f.reset();f.elements.id.value=c.id;f.elements.name.value=c.name;f.elements.enabled.checked=!!c.enabled};const del=document.createElement('button');del.className='quiet-button';del.textContent='Delete';del.onclick=async()=>{try{await api('/api/settings/ai',{method:'POST',body:JSON.stringify({id:c.id,delete:true})});await loadSettings();await loadAgent()}catch(e){$('#settings-message').textContent=e.message}};wrap.append(b,del);return wrap}));
 }catch(e){$('#settings-message').textContent=e.message}
}
for(const kind of ['user','ai'])$('#'+kind+'-form').onsubmit=async e=>{e.preventDefault();const f=e.target;const data=Object.fromEntries(new FormData(f));data[kind==='user'?'active':'enabled']=f.elements[kind==='user'?'active':'enabled'].checked;try{await api('/api/settings/'+(kind==='user'?'users':'ai'),{method:'POST',body:JSON.stringify(data)});f.reset();f.elements.id.value='';$('#settings-message').textContent='Saved.';if(kind==='user'&&data.id===currentUser.id){location.reload();return}await loadSettings();await loadAgent()}catch(error){$('#settings-message').textContent=error.message}};
function updateAccess(){
 $('#login').hidden=!!currentUser;
 $('#logout').hidden=!currentUser;
 $('#settings-nav').hidden=currentUser?.role!=='admin';
 $('[data-view=agent]').hidden=!currentUser;
 $('#new-request').hidden=!currentUser;
 $('#queue-submit').hidden=!currentUser;
}
$('#login').onclick=()=>{$('#login-error').textContent='';$('#login-dialog').showModal()};
$('#cancel-login').onclick=()=>$('#login-dialog').close();
$('#login-form').onsubmit=async e=>{e.preventDefault();try{const result=await api('/api/login',{method:'POST',body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});currentUser=result.user;updateAccess();e.target.reset();$('#login-dialog').close();await startLibrary()}catch(error){$('#login-error').textContent=error.message}};
$('#logout').onclick=async()=>{await api('/api/logout',{method:'POST',body:'{}'});location.reload()};
(async()=>{try{currentUser=(await api('/api/session')).user;updateAccess();await startLibrary()}catch(error){toast(error.message)}})();

for(const kind of ['user','ai'])$('#'+kind+'-form [type=reset]').onclick=()=>{$('#'+kind+'-form').elements.id.value=''};
