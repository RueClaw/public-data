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
const knowledgeViews = {discover:'Discover', topics:'Topics', compare:'Compare'};
let guides = [], selectedTopic, discoveryQuery = '';
function renderKnowledge() {
  const panel = $('#knowledge-view');
  if (!guides.length) {
    panel.innerHTML = '<p role="status">Topic guides are unavailable. You can still browse the library.</p>';
    return;
  }
  const heading = {discover:'What do you want to do?', topics:'Topic guides', compare:'Compare projects'};
  panel.innerHTML = `<div class="eyebrow">RESEARCH LIBRARY / ${knowledgeViews[view].toUpperCase()}</div>
    <h1>${heading[view]}</h1>`;
  if (view === 'discover') {
    panel.insertAdjacentHTML('beforeend', `<p class="muted">Find a starting point by task, project or constraint.</p>
      <div class="search-wrap"><span>⌕</span><input type="search" id="discover-search" aria-label="Search tasks" placeholder="Try dictation, SQLite or worktrees…" maxlength="256"><kbd>/</kbd></div>
      <div id="task-results" aria-live="polite"></div>`);
    const input = $('#discover-search');
    input.value = discoveryQuery;
    input.oninput = () => {
      discoveryQuery = input.value;
      const terms = discoveryQuery.toLowerCase().trim().split(/\s+/);
      $('#task-results').innerHTML = guides.flatMap(guide => guide.columns.map(col => {
        const text = [guide.title, ...guide.aliases, col.name, col.task,
          ...col.cells.flatMap(c => [c.behavior, c.conditions, c.limitation])].join(' ').toLowerCase();
        if (!terms.every(term => text.includes(term))) return '';
        return `<article class="task">
          <div><small>${escapeHTML(guide.title)}</small><h2>${escapeHTML(col.task)}</h2>
          <p>${escapeHTML(col.reason)}</p></div><div>
          <button class="text-link" data-open="${col.source.review}">${escapeHTML(col.name)} ↗</button>
          <time>Reviewed ${dateLabel(col.source.reviewed)}</time>
          <button class="quiet-button" data-compare="${guide.id}" data-pick="${col.slug}">Compare options →</button></div></article>`;
      })).join('') || '<p>No matching tasks in these guides. <button class="text-link" data-view="library">Browse the full library →</button></p>';
    };
    input.oninput();
  } else if (view === 'topics') {
    panel.insertAdjacentHTML('beforeend', `<p class="muted">Choose a question to explore the tradeoffs, evidence and a first experiment.</p>
      <div class="topic-list">${guides.map((guide,i) => `<article class="topic-card color-${i%4}">
        ${topicArt(guide.id)}<div><small>${escapeHTML(guide.title)}</small>
        <h2><button data-topic="${guide.id}" aria-haspopup="dialog">${escapeHTML(guide.question)} ↗</button></h2>
        <p>${escapeHTML(guide.summary)}</p><button class="quiet-button" data-compare="${guide.id}">Compare ${guide.columns.map(c=>escapeHTML(c.name)).join(' / ')} →</button>
        </div></article>`).join('')}</div>`);
  } else {
    const guide = guides.find(g=>g.id===selectedTopic) || guides[0];
    panel.insertAdjacentHTML('beforeend', `<div class="choices" aria-label="Comparison topic" role="group">
      ${guides.map(g=>`<button data-compare="${g.id}" aria-pressed="${guide===g}">${escapeHTML(g.title)}</button>`).join('')}</div>
      ${comparison(guide)}`);
  }
}

function topicArt(id) {
  const art = {
    'agent-memory': '<path d="M28 39l47-21 47 21-47 21zM28 60l47 21 47-21M28 81l47 21 47-21"/><path stroke-dasharray="3 5" d="M75 39v63M28 39v42M122 39v42"/><circle cx="75" cy="39" r="5"/>',
    'local-speech-recognition': [5,12,7,27,42,24,10,17,31,15,5,12,7].map((n,i)=>`<path d="M${15+i*10} ${60-n}v${n*2}"/>`).join(''),
    'parallel-coding-agents': '<path d="M20 60h12c20 0 14-31 34-31h19c20 0 14 31 34 31h11M32 60c20 0 14 31 34 31h19c20 0 14-31 34-31"/><circle cx="75" cy="29" r="7"/><circle cx="75" cy="91" r="7"/><circle cx="20" cy="60" r="4"/><circle cx="130" cy="60" r="4"/>'
  };
  return `<svg viewBox="0 0 150 120" fill="none" stroke="currentColor" stroke-linecap="round" stroke-width="2.5" aria-hidden="true">${art[id] || art['agent-memory']}</svg>`;
}

function evidenceCell(col, cell) {
  if (!cell.behavior) return '<span class="muted">Unknown in this review</span>';
  const links = cell.sections.map(section =>
    `<button class="text-link" data-open="${col.source.review}" data-heading="${escapeHTML(section)}">${escapeHTML(section)} ↗</button>`);
  if (safeURL(cell.permalink)) links.push(`<a class="text-link" href="${escapeHTML(cell.permalink)}" target="_blank" rel="noopener noreferrer">Pinned source ↗</a>`);
  return `${escapeHTML(cell.behavior)}
    ${cell.id ? `<p>${escapeHTML(cell.conditions)}</p><p class="caution">${escapeHTML(cell.limitation)}</p>` : ''}
    <details><summary>${cell.id ? escapeHTML(cell.verification.replaceAll('-',' ')) + ' · ' : ''}Evidence</summary>${links.join('')}</details>`;
}

function trialTools(guide) {
  const forms = guide.columns.filter(col => col.trial).map(col => {
    const file = escapeHTML(col.slug + '-trial.json');
    const data = encodeURIComponent(JSON.stringify(col.trial, null, 2));
    return `<a class="quiet-button" download="${file}" href="data:application/json;charset=utf-8,${data}">
      ↓ ${escapeHTML(col.name)} <small>${escapeHTML(col.source.revision.slice(0, 8))}</small></a>`;
  });
  if (!forms.length) return '';
  const recipes = guide.lessons.filter(lesson => lesson.recipeAvailable);
  return `<details class="trial-tools">
    <summary>Try the experiment locally</summary>
    ${recipes.length ? '<p>Run the lesson with synthetic data from a local checkout on Linux with Bubblewrap. This checks the idea without installing any of the projects.</p>' : ''}
    ${recipes.map(lesson => `<code>uv run --no-project scripts/experiments.py run ${escapeHTML(lesson.id)}</code>`).join('')}
    <h4>Testing a project yourself?</h4>
    <p>Download a blank JSON form for the reviewed commit. Record installation, basic functionality and your own use case separately.</p>
    <div class="trial-files">${forms.join('')}</div>
    <p>Check the date and revision, fill in the form outside the checkout, then follow <a href="https://github.com/RueClaw/public-data/blob/main/knowledge/EXPERIMENTS.md" target="_blank" rel="noopener noreferrer">the trial instructions ↗</a>. Your results stay off this site.</p>
  </details>`;
}

function comparison(guide) {
  const cols = guide.columns;
  const rows = cols[0].cells.map((cell,i) => {
    if (!cols.some(c=>c.cells[i].behavior)) return '';
    return `<tr><th scope="row">${escapeHTML(cell.label)}</th>${cols.map(col =>
      `<td><strong class="mobile-name">${escapeHTML(col.name)}</strong>${evidenceCell(col,col.cells[i])}</td>`).join('')}</tr>`;
  });
  return `<section class="comparison">
    <h2>${escapeHTML(guide.question)}</h2><p>${escapeHTML(guide.summary)}</p>
    <div class="choice-box">
      <div class="eyebrow">CHOOSE YOUR TASK</div>
      <div class="choices" role="group" aria-label="Your task">${cols.map((col,i)=>
        `<button data-choice="${col.slug}" aria-pressed="${!i}">${escapeHTML(col.task)}</button>`).join('')}</div>
      <div aria-live="polite">${cols.map((col,i)=>`<div data-fit="${col.slug}" ${i?'hidden':''}>
        <button class="text-link" data-open="${col.source.review}">${escapeHTML(col.name)} ↗</button> · Reviewed ${dateLabel(col.source.reviewed)}
        <p>${escapeHTML(col.reason)}</p></div>`).join('')}</div>
    </div>
    <button class="text-link jump-lesson" data-lesson>Lesson and experiment ↓</button>
    <table><caption>Comparison and evidence</caption><thead><tr><th scope="col">Decision</th>${cols.map(col=>
      `<th scope="col"><button class="text-link" data-open="${col.source.review}">${escapeHTML(col.name)} ↗</button>
      <time>Reviewed ${dateLabel(col.source.reviewed)}</time></th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table>
    <section class="takeaways" tabindex="-1">${guide.lessons.map(lesson=>`
      <div class="eyebrow">LESSON FROM THE REVIEWS</div>
      <h2>${escapeHTML(lesson.title)}</h2>
      <p><strong>${escapeHTML(lesson.decision)}</strong> ${escapeHTML(lesson.rationale)}</p>
      <p>Applies when ${escapeHTML(lesson.applies_when[0].toLowerCase()+lesson.applies_when.slice(1))}</p>
      <p class="caution">${escapeHTML(lesson.failure_mode)}</p><p>${escapeHTML(lesson.counterexample)}</p>
      <h3>First experiment</h3><p>${escapeHTML(lesson.first_experiment)}</p>`).join('')}
      ${trialTools(guide)}
      ${Object.entries(guide.patterns).map(([path,reason])=>`<button class="text-link" data-open="${escapeHTML(path)}">Implementation pattern ↗</button> ${escapeHTML(reason)}`).join('')}
      <h3>Open questions</h3><ul>${guide.questions.map(q=>`<li>${escapeHTML(q)}</li>`).join('')}</ul>
    </section></section>`;
}

function pickTask(panel, slug) {
  $$('[data-choice]',panel).forEach(b=>b.setAttribute('aria-pressed',b.dataset.choice===slug));
  $$('[data-fit]',panel).forEach(el=>el.hidden=el.dataset.fit!==slug);
}

function setView(next,collection='reviews',sync=true) {
  if ((next==='settings' && currentUser?.role!=='admin') || (next==='agent' && !currentUser)) next='library';
  const knowledge = Object.hasOwn(knowledgeViews,next);
  const returning = Object.hasOwn(knowledgeViews,view) && next==='library' && collection==='reviews' && section==='reviews';
  view=next;
  if (!knowledge) section=collection;
  $('#knowledge-view').hidden=!knowledge;
  $('#library-view').hidden=knowledge || ['requests','agent','settings'].includes(next);
  for (const name of ['agent','settings','requests']) $('#'+name+'-view').hidden=next!==name;
  $('.sidebar').classList.remove('open');
  $('#mobile-menu').setAttribute('aria-expanded','false');
  const titles = {...knowledgeViews, guides:'Visual guides', saved:'Saved for later', requests:'Review queue', agent:'Assistant', settings:'Settings'};
  $('#crumb').textContent=titles[next] || sections[section][1];
  $$('[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===next && (knowledge || section==='reviews')));
  const subpath = next==='compare' ? selectedTopic || guides[0]?.id : collection!=='reviews' ? collection : '';
  if (sync) history.replaceState(null,'','#'+next+(subpath?'/'+subpath:''));
  updateCounts();
  if (knowledge) {
    renderKnowledge();
    window.scrollTo(0,0);
    return;
  }
  if (next==='settings') loadSettings();
  if (next==='requests') loadQueue();
  $('#collection-title').textContent=titles[next] || (section==='reviews'?'The collection':sections[section][1]);
  $('#spotlight').hidden=next!=='library'||section!=='reviews';
  $('#rating').hidden=next==='library'&&section!=='reviews';
  if (returning) return renderCards();
  if (sync || next!=='library' || section!=='reviews') $('#search').value=$('#rating').value='';
  searchCards();
}
let searchTimer, searchController, matches, browseSort;

function searchCards() {
  clearTimeout(searchTimer);
  searchController?.abort();
  matches = null;
  $('#topic-hits').hidden = true;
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
  const hits = $('#topic-hits');
  const terms = $('#search').value.trim().toLowerCase().split(/\s+/);
  const suggested = acrossLibrary && !rating ? guides.filter(g=>{
    const keywords = [g.title, ...g.aliases, ...g.columns.flatMap(c=>[c.name,c.task])].join(' ').toLowerCase();
    return terms.every(t=>keywords.includes(t));
  }) : [];
  hits.hidden = !suggested.length;
  hits.innerHTML = suggested.map(g=>`<button class="text-link" data-topic="${g.id}" aria-haspopup="dialog">Topic guide · ${escapeHTML(g.title)} ↗</button>`).join('');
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

async function showReaderMode(heading) {
  const generation = ++readerGeneration;
  const item = current;
  const useHTML = readerHTML && !!item.html;
  frame.hidden = !useHTML;
  notes.hidden = useHTML;
  notes.classList.toggle('markdown', !item.guide);
  notes.classList.toggle('topic-reader', !!item.guide);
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
  if (item.guide) {
    $('#reader-type').textContent = 'TOPIC GUIDE';
    const previous = readerReturn.topic;
    if (previous?.id === item.id) {
      notes.replaceChildren(previous.panel);
      notes.scrollTop = previous.y;
      previous.focus?.focus({preventScroll:true});
    } else {
      notes.innerHTML = comparison(item.guide);
      notes.scrollTop = 0;
    }
    return;
  }
  notes.textContent = 'Loading field notes…';
  try {
    const response = await fetch('/content/' + item.path);
    if (!response.ok) throw Error('Could not load these notes.');
    const text = await response.text();
    if (generation !== readerGeneration) return;
    notes.innerHTML = markdown(text);
    notes.scrollTo({top:0,behavior:'instant'});
    if (heading && heading !== 'Review header') {
      const target = $$('h2,h3,h4,h5,h6',notes).find(el=>el.textContent.trim()===heading);
      if (target) {
        target.tabIndex = -1;
        target.focus({preventScroll:true});
        target.scrollIntoView({block:'start',behavior:'instant'});
      }
    }
  } catch (error) {
    if (generation === readerGeneration) notes.textContent = error.message;
  }
}

function openReader(id, opener, heading) {
  const guide = guides.find(g=>'topic/'+g.id===id);
  const item = guide ? {id, title:guide.title, guide} : items.find(i=>i.id===id);
  if (!item) return;
  if (!reader.open) {
    readerReturn = {opener, x:scrollX, y:scrollY, hash:opener ? location.hash : guide ? '#topics' : '#library'};
  }
  if (current?.guide && !guide) {
    readerReturn.topic = {id:current.id, y:notes.scrollTop, panel:notes.firstElementChild, focus:opener};
  }
  reader.classList.remove('closing');
  current = item;
  readerHTML = !!item.html && !heading;
  $('#reader-title').textContent = displayTitle(item);
  const related = $('#reader-related');
  const links = (item.related || []).map(id=>items.find(entry=>entry.id===id)).filter(Boolean);
  related.replaceChildren(...links.map(entry=>{
    const button = document.createElement('button');
    button.dataset.open = entry.id;
    button.textContent = (entry.section==='reviews' ? 'Project review' : 'Related pattern') + ' · ' + displayTitle(entry) + ' →';
    return button;
  }));
  const topic = guide || guides.find(g=>g.columns.some(c=>c.source.review===id) || Object.hasOwn(g.patterns,id));
  if (topic) {
    const button = document.createElement('button');
    const returning = readerReturn.topic?.id === 'topic/'+topic.id;
    button.textContent = guide ? 'Lesson and experiment ↓' : (returning ? '← Back to ' : 'Topic · ') + topic.title;
    if (guide) button.dataset.lesson = '';
    else button.dataset.topic = topic.id;
    related.prepend(button);
    for (const path of Object.keys(topic.patterns)) {
      if (path===id || links.some(link=>link.id===path)) continue;
      const pattern = document.createElement('button');
      pattern.textContent = 'Implementation pattern →';
      pattern.dataset.open = path;
      related.append(pattern);
    }
  }
  related.hidden = !related.childElementCount;
  $('#reader-save').hidden = !!guide;
  $('#reader-save').textContent = saved.has(id) ? 'Saved ◆' : 'Save ◇';
  $('#reader-mode').hidden = !item.html;
  const url = safeURL(item.source);
  $('#reader-source').hidden = !url;
  if (url) $('#reader-source').href = url;
  if (!reader.open) reader.showModal();
  else $('#reader-close').focus({preventScroll:true});
  history.replaceState(null,'',guide ? '#'+id : `#entry/${encodeURIComponent(id)}`);
  showReaderMode(heading);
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
  notes.replaceChildren();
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
  if (target.dataset.open) openReader(target.dataset.open,target,target.dataset.heading);
  if (target.dataset.topic) openReader('topic/'+target.dataset.topic,target);
  if (target.hasAttribute('data-lesson')) {
    const lesson = $('.takeaways',target.closest('.comparison') || notes);
    lesson.focus({preventScroll:true});
    lesson.scrollIntoView({block:'start'});
  }
  if (target.dataset.choice) pickTask(target.closest('.comparison'),target.dataset.choice);
  if (target.dataset.compare) {
    selectedTopic = target.dataset.compare;
    setView('compare');
    const panel = $('#knowledge-view');
    if (target.dataset.pick) pickTask(panel,target.dataset.pick);
    $('[data-compare][aria-pressed=true]',panel).focus({preventScroll:true});
  }
  if (target.dataset.save) toggleSave(target.dataset.save);
  if (target.id === 'retry-search') searchCards();
  if (target.id === 'clear-filters') {
    if (view === 'saved') setView('library');
    else { $('#search').value=''; $('#rating').value=''; searchCards() }
  }
  if (target.id === 'retry-queue') loadQueue();
});
$('#search').addEventListener('input',searchCards);
['rating','sort'].forEach(id=>$('#'+id).addEventListener('change',()=>{limit=24;renderCards()}));$('#grid-mode').onclick=()=>{layout='grid';store.set('pd-layout',layout);renderCards()};$('#list-mode').onclick=()=>{layout='list';store.set('pd-layout',layout);renderCards()};$('#load-more').onclick=()=>{limit+=24;renderCards()};$('#browse-guides').onclick=()=>setView('guides');$('#new-request').onclick=openSubmit;$('#queue-submit').onclick=openSubmit;$('.close-submit').onclick=()=>$('#submit-dialog').close();$('#reader-save').onclick=()=>toggleSave(current.id);$('#reader-mode').onclick=()=>{readerHTML=!readerHTML;showReaderMode()};$('#mobile-menu').onclick=()=>{const open=$('.sidebar').classList.toggle('open');$('#mobile-menu').setAttribute('aria-expanded',String(open))};document.addEventListener('keydown',e=>{if(e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)&&!$('dialog[open]')){const search=view==='discover'?$('#discover-search'):$('#search');if(search?.getClientRects().length){e.preventDefault();search.focus()}}});
function restoreRoute() {
  const hash = location.hash.slice(1);
  const [next,collection] = hash.split('/');
  if (next==='entry' || next==='topic') {
    setView(next==='topic'?'topics':'library','reviews',false);
    openReader(next==='topic'?hash:decodeURIComponent(hash.slice(6)));
    return;
  }
  if (next==='compare') selectedTopic = guides.find(g=>g.id===collection)?.id;
  if (Object.hasOwn(knowledgeViews,next)) setView(next,'reviews',false);
  else setView(['library','guides','saved','requests','agent','settings'].includes(next)?next:'library',
    Object.hasOwn(sections,collection)?collection:'reviews',false);
}
window.addEventListener('hashchange',restoreRoute);
async function startLibrary(){
  const [catalog, knowledge] = await Promise.all([api('/api/catalog'), api('/api/topics').catch(()=>({topics:[]}))]);
  items = catalog.items;
  guides = knowledge.topics;
  restoreRoute();
  requests=(await api('/api/requests')).requests;
  updateCounts();
  if(currentUser)await loadAgent();
}


let agentCapabilities = {actions:['search','stale'],github:false};
const researchLabels = {discover:'Discover projects',compare:'Compare projects',lessons:'Find lessons',context:'Prepare a context brief'};

async function loadAgent() {
  try {
    agentCapabilities = await api('/api/agent');
    const labels = {search:'Find tools and ideas',stale:'Check outdated reviews',...researchLabels,
      ask:'Ask configured agent',refresh:'Update a review',guide:'Improve HTML deep dive'};
    $('#agent-action').replaceChildren(...agentCapabilities.actions.filter(a=>Object.hasOwn(labels,a))
      .map(action=>new Option(labels[action],action)));
    $('#ai-choice').replaceChildren(new Option('Default connection',''),...(agentCapabilities.configurations||[])
      .map(c=>new Option(c.name,c.id)));
    $('#agent-action').onchange();
  } catch (error) {
    $('#agent-capabilities').textContent = error.message;
  }
}

$('#agent-action').onchange = () => {
  const action = $('#agent-action').value;
  const research = Object.hasOwn(researchLabels,action);
  $('#agent-capabilities').textContent = research
    ? 'Read-only research from the library. Try dictation, worktrees or agent memory. No model or network calls.'
    : agentCapabilities.actions.includes('ask')
      ? 'Configured agent available. Maintenance operations change local files. Review changes before publishing.'
      : 'Local full-text search and age checks are ready. Configure an operator-owned adapter to enable AI answers and maintenance.';
  $('#ai-choice').parentElement.hidden = action!=='ask';
  $('#agent-query-title').textContent = research ? 'Question, topic or project' : 'Question or instructions';
  $('#agent-query').placeholder = research ? 'Which project supports offline dictation?' : 'Find tools for running coding agents in isolated worktrees';
  $('#agent-query').maxLength = research ? 512 : 8000;
  $('#agent-query').required = ['compare','context','ask'].includes(action);
  $('#agent-budget-label').hidden = action!=='context';
  $('#agent-budget').disabled = action!=='context';
  $('#agent-target-label').hidden = !['refresh','guide'].includes(action);
  $('#agent-days-label').hidden = action!=='stale';
  $('#agent-github-label').hidden = action!=='stale'||!agentCapabilities.github;
  if (['refresh','guide'].includes(action)) {
    $('#agent-target').replaceChildren(...items.filter(i=>i.section==='reviews').map(i=>new Option(displayTitle(i),i.id)));
  }
};

function researchResults(result) {
  const esc = escapeHTML;
  const topic = id => `<button class="text-link" data-topic="${esc(id)}">${esc(guides.find(g=>g.id===id)?.title||id)} ↗</button>`;
  const source = (entry,heading) => `<button class="text-link" data-open="${esc(entry.review)}"
    ${heading ? `data-heading="${esc(heading)}"` : ''}>${esc(entry.project)} ↗</button> · ${esc(entry.reviewed)}`;
  if (result.gap) return `<p>${esc(result.gap)}</p>${(result.topics||[]).map(topic).join(' · ')}`;
  if (result.guide) return comparison(result.guide);
  if (result.action==='discover') {
    const choices = result.results.map(g=>`<article class="agent-result">${topic(g.topic)}<h3>${esc(g.question)}</h3>
      ${g.alternatives.map(a=>`<p>${source(a)} · ${esc(a.task)}</p>`).join('')}</article>`).join('');
    const leads = result.leads.map(l=>`<article class="agent-result">
      <button class="text-link" data-open="${esc(l.path)}">${esc(l.title)} ↗</button>
      <small>${esc(l.path)}${l.line?' · L'+l.line:''}</small><p>${esc(l.excerpt)}</p></article>`).join('');
    return (choices || '<p>No matching curated options.</p>') + (leads ? '<h3>Full-text leads</h3>'+leads : '');
  }
  if (result.action==='lessons') return result.results.map(l=>`<article class="agent-result">
    ${topic(l.topic)}<h3>${esc(l.title)}</h3><p>${esc(l.decision)} ${esc(l.rationale)}</p>
    <p><strong>Failure mode</strong> · ${esc(l.failure_mode)}</p><p><strong>Exception</strong> · ${esc(l.counterexample)}</p>
    <p><strong>Proposed experiment</strong> · ${esc(l.first_experiment)}</p>
    <details><summary>Supporting findings</summary>${l.evidence.map(e=>`<p>${source(e,e.sections[0])} · ${esc(e.verification)}<br>${esc(e.behavior)} ${esc(e.limit)}</p>`).join('')}</details>
    </article>`).join('');
  const constraints = result.evidence.filter(e=>e.constraint);
  const citation = e => source(result.alternatives.find(a=>a.review===e.review),e.sections[0]);
  return `<article class="agent-result">${topic(result.topic)}<h3>${esc(result.decision)}</h3>
    <p>${esc(result.summary)}</p>
    ${result.alternatives.map(a=>{
      const fact = result.evidence.find(e=>e.review===a.review);
      return `<p>${source(a,fact.sections[0])} · ${esc(a.task)}<br>${esc(a.reason||fact.behavior)} ${esc(fact.limit)}</p>`;
    }).join('')}
    ${result.conflicts.map(c=>`<p><strong>Conflicting evidence</strong> · ${citation(c)}<br>${esc(c.finding)} ${esc(c.limit)}</p>`).join('')}
    ${constraints.length ? `<details><summary>Constraints and review sections</summary>
      ${constraints.map(c=>`<p>${citation(c)} · ${esc(c.constraint)}<br>${esc(c.value)}</p>`).join('')}</details>` : ''}
    <p><strong>Proposed experiment</strong> · ${esc(result.experiment)}</p>
    <h3>Open questions</h3><ul>${result.questions.map(q=>`<li>${esc(q)}</li>`).join('')}</ul>
    ${result.truncated ? '<p>Some details were omitted to fit the budget. Open the topic for the full comparison.</p>' : ''}
    </article>`;
}

function showResearch(result) {
  const root = $('#agent-results');
  root.innerHTML = researchResults(result) + `<p class="muted">${escapeHTML(result.trust)}</p>
    <details class="research-export"><summary>View JSON</summary><textarea readonly rows="8" aria-label="Research JSON"></textarea></details>`;
  const output = $('textarea',root);
  output.value = JSON.stringify(result);
  if (navigator.clipboard) {
    const copy = document.createElement('button');
    copy.className = 'quiet-button';
    copy.textContent = 'Copy JSON';
    copy.onclick = async () => {
      try { await navigator.clipboard.writeText(output.value); toast('Research JSON copied') }
      catch { output.parentElement.open = true; output.select(); toast('Copy the selected JSON') }
    };
    root.append(copy);
  }
}

$('#agent-form').onsubmit = async e => {
  e.preventDefault();
  const button = $('#agent-run'), root = $('#agent-results');
  button.disabled = true;
  root.textContent = 'Working…';
  try {
    const action = $('#agent-action').value;
    const body = {action,query:$('#agent-query').value};
    if (action==='context') body.budget = Number($('#agent-budget').value);
    if (action==='ask') body.configuration = $('#ai-choice').value;
    if (action==='stale') Object.assign(body,{days:Number($('#agent-days').value),github:$('#agent-github').checked});
    if (['refresh','guide'].includes(action)) body.target = $('#agent-target').value;
    const result = await api('/api/agent',{method:'POST',body:JSON.stringify(body)});
    if (Object.hasOwn(researchLabels,action)) return showResearch(result);
    if (result.answer!==undefined) {
      root.innerHTML = '<div class="agent-answer"></div>';
      $('.agent-answer',root).textContent = result.answer;
      items = (await api('/api/catalog')).items;
      updateCounts();
      renderCards();
    } else {
      root.innerHTML = result.results.map(i=>`<article class="agent-result">
        <button class="quiet-button" data-open="${escapeHTML(i.id)}">${escapeHTML(displayTitle(i))} ↗</button>
        <small>${escapeHTML(i.path)}${i.line?':'+i.line:''}</small><p>${escapeHTML(i.excerpt||i.reason||i.description)}</p>
        ${i.activity?`<small>${escapeHTML(i.activity)} · Age: ${i.ageDays??'unknown'} days${i.commitsAhead!==undefined?' · '+i.commitsAhead+' commits ahead':''}</small>`:''}</article>`).join('') || '<p>No matching entries.</p>';
    }
  } catch (error) { root.textContent = error.message }
  finally { button.disabled = false }
};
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
