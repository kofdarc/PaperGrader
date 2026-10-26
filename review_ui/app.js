'use strict';
const themePreference = window.matchMedia('(prefers-color-scheme: dark)');
let savedTheme = null;
try { savedTheme = localStorage.getItem('papergrader-theme'); } catch(e) {}
function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const button = document.getElementById('theme-toggle');
  if(button) { button.textContent = theme==='dark'?'Light mode':'Dark mode'; button.setAttribute('aria-pressed',String(theme==='dark')); button.setAttribute('aria-label','Switch to '+(theme==='dark'?'light':'dark')+' mode'); }
}
setTheme(['light','dark'].includes(savedTheme)?savedTheme:themePreference.matches?'dark':'light');
themePreference.addEventListener('change',event=>{if(!savedTheme)setTheme(event.matches?'dark':'light');});
document.addEventListener('DOMContentLoaded',()=>{
setTheme(document.documentElement.dataset.theme);
document.getElementById('theme-toggle').onclick=()=>{
  savedTheme=document.documentElement.dataset.theme==='dark'?'light':'dark';setTheme(savedTheme);
  try{localStorage.setItem('papergrader-theme',savedTheme);}catch(e){}
};
const $ = id => document.getElementById(id);
const sections = ['introduction', 'national', 'international', 'resolutions', 'references'];
const names = {introduction:'Introduction', national:'National', international:'International', resolutions:'Resolutions', references:'Sources'};
const tips = {
  introduction: 'Check that this is the opening explanation of the problem or topic. It should stop before the country’s stance and actions begin.',
  national: 'Check that this contains the represented country’s stance, domestic policies, and past national actions. Use Edit section text to move any misplaced paragraphs into the correct tab.',
  international: 'Check that this contains past international efforts, UN action, treaties, or cooperation. It should stop before the paper starts proposing solutions.',
  resolutions: 'Check that this contains proposed solutions and future actions. The final sentence should belong to the proposal, not the bibliography.',
  references: 'Find Sources, References, Bibliography, or Works Cited in the original. The first extracted entry should follow that label. MLA author/title/year formatting is a clue, not proof that the cutoff is right.'
};
const attentionFlags = new Set(['ambiguous_section_boundaries', 'opening_cue_conflict', 'sources_heading_missing', 'word_pdf_mismatch', 'ocr_text_needs_review', 'broken_characters', 'missing_rubric_sections', 'correction_source_changed']);
let draftSections = {}, editing = false, geminiUndo = null;
let papers = [], filtered = [], current = null, active = 'introduction', token = '', dirty = false, busy = false, showHelp = true;
function node(tag, text, cls) { const n = document.createElement(tag); if(text !== undefined) n.textContent = text; if(cls) n.className=cls; return n; }
function wc(text) { return (text || '').match(/\S+/g)?.length || 0; }
function issueCount(p) { return p.quality_flags.filter(f => attentionFlags.has(f)).length; }
function priority(p) { return (p.quality_flags.includes('word_pdf_mismatch') ? 10 : 0) + (p.quality_flags.includes('sources_unavailable') ? 8 : 0) + issueCount(p); }
async function api(path, options) {
  const response = await fetch(path, options);
  const value = await response.json();
  if(!response.ok) throw new Error(value.error || 'The local request failed.');
  return value;
}
function draftKey(){return 'papergrader-draft-'+current.paper_id;}
function stashDraft(){if(!current)return;try{localStorage.setItem(draftKey(),JSON.stringify({text_sha256:current.text_sha256,sections_sha256:current.sections_sha256,sections:draftSections,privacy:$('privacy').checked,sectionCheck:$('sections').checked,quality:$('quality').checked,notes:$('notes').value,geminiUndo}));}catch(e){$('save-status').textContent='Draft storage unavailable. Save before leaving.';}}
function setDirty() { dirty=true; $('save-status').textContent='Draft saved in this browser. Click Save to apply.'; $('save').disabled=busy;$('save-next').disabled=busy;stashDraft(); }
function hasEdits(){return sections.some(k=>draftSections[k]!==current.sections[k]);}
function updateEditState(){ $('edit-state').textContent=hasEdits()?'Unsaved text corrections':editing?'Editing - changes are drafts until saved':'Read mode'; }
function updateReviewState(){
  $('review-state').textContent=hasEdits()?'Unsaved corrected text - check this version before approving.':current.training_ready?'Reviewed and saved - no further review needed for this version.':current.manual_revision?'Saved correction - revision '+current.manual_revision+' - finish any unchecked approvals.':'Review pending';
  $('review-state').className=current.training_ready&&!hasEdits()?'reviewed-state':'pending-state';
}
function updateDraftViews(){
  for(const b of $('section-strip').children){b.style.flexGrow=String(wc(draftSections[b.dataset.section]));b.title=names[b.dataset.section]+': '+wc(draftSections[b.dataset.section])+' words';b.setAttribute('aria-label',b.title);}
  $('transition-content').replaceChildren();
  for(let i=0;i<4;i++){
    const a=sections[i],b=sections[i+1],block=node('div',undefined,'transition');
    block.append(node('strong',names[a]+' → '+names[b]));
    block.append(node('p','Ends: … '+(draftSections[a]||'').split(/\s+/).slice(-20).join(' ')));
    block.append(node('p','Starts: '+(draftSections[b]||'').split(/\s+/).slice(0,20).join(' ')+' …'));
    $('transition-content').append(block);
  }
}
function updateGeminiButtons(){
  const apply=$('apply-gemini'),undo=$('undo-gemini');if(!apply)return;
  apply.disabled=busy||sections.every(k=>draftSections[k]===current.gemini_review.result.corrected_sections[k]);
  undo.hidden=!geminiUndo;
}
function applyGeminiText(){
  if(busy)return;
  const suggested=current.gemini_review?.result.corrected_sections;
  if(!suggested||sections.some(k=>typeof suggested[k]!=='string'))return;
  geminiUndo={sections:{...draftSections},privacy:$('privacy').checked,sectionCheck:$('sections').checked,quality:$('quality').checked,notes:$('notes').value,dirty,editing,status:$('save-status').textContent};
  draftSections=Object.fromEntries(sections.map(k=>[k,suggested[k]]));
  for(const id of ['privacy','sections','quality'])$(id).checked=false;
  editing=true;showSection(active);setDirty();updateGeminiButtons();
  $('save-status').textContent='Gemini text applied to all five draft sections. Check it, then Save. Approvals are unchecked.';
  $('gemini-apply-status').textContent='Applied to draft. Your saved paper is unchanged until you Save.';
}
function undoGeminiText(){
  if(busy||!geminiUndo)return;
  const previous=geminiUndo;geminiUndo=null;draftSections={...previous.sections};editing=previous.editing;
  $('privacy').checked=previous.privacy;$('sections').checked=previous.sectionCheck;$('quality').checked=previous.quality;
  dirty=previous.dirty||$('notes').value!==previous.notes;showSection(active);updateGeminiButtons();
  if(dirty)stashDraft();else{try{localStorage.removeItem(draftKey());}catch(e){}}
  $('save').disabled=!dirty;$('save-next').disabled=!dirty;$('save-status').textContent=previous.status;
  $('gemini-apply-status').textContent='Application undone. Your previous text and checks are restored.';
}

function filterPapers() {
  const query=$('search').value.trim().toLowerCase(), filter=$('filter').value;
  filtered = papers.filter(p => (p.paper_id+' '+p.committee).toLowerCase().includes(query)).filter(p => {
    if(filter==='manual') return p.manual_check.length>0;
    if(filter==='attention') return !p.training_ready && issueCount(p)>0;
    if(filter==='boundary') return !p.training_ready && p.quality_flags.some(f=>['ambiguous_section_boundaries','opening_cue_conflict'].includes(f));
    if(filter==='sources') return !p.training_ready && p.quality_flags.includes('sources_heading_missing');
    if(filter==='quality') return !p.training_ready && p.quality_flags.some(f=>['word_pdf_mismatch','ocr_text_needs_review','broken_characters'].includes(f));
    if(filter.startsWith('ai_')) return !p.training_ready && p.ai_status===filter.slice(3);
    if(filter==='pending') return !p.training_ready;
    if(filter==='done') return p.training_ready;
    return true;
  }).sort((a,b)=> $('filter').value==='attention' ? priority(b)-priority(a) || a.paper_id.localeCompare(b.paper_id) : a.paper_id.localeCompare(b.paper_id));
  $('queue-count').textContent=filtered.length+' papers in this queue';
  $('paper-list').replaceChildren();
  if(!filtered.length) $('paper-list').append(node('p','No papers match. Try another filter or paper ID.','local-note'));
  for(const paper of filtered) {
    const b=node('button',undefined,'paper-row'); b.type='button'; b.dataset.paper=paper.paper_id;
    b.setAttribute('aria-current',String(current?.paper_id===paper.paper_id));
    const top=node('span',undefined,'row-top'); top.append(node('strong',paper.paper_id));
    top.append(node('span',paper.training_ready?'Reviewed':paper.manual_check.length?'Manual check':paper.ai_status?({pass:'AI pass',changes_needed:'AI fixes',uncertain:'AI unsure'}[paper.ai_status]):issueCount(paper)?'Check needed':'Pending','row-state'));
    b.append(top,node('small',paper.committee)); b.title=paper.committee;
    b.onclick=()=>openPaper(paper.paper_id); $('paper-list').append(b);
  }
  updateNavigation();
}
function updateNavigation() {
  const i=filtered.findIndex(p=>p.paper_id===current?.paper_id);
  $('previous').disabled=busy||i<=0; $('next').disabled=busy||i<0||i>=filtered.length-1;
}
async function reloadIndex() {
  const value=await api('/api/index'); papers=value.papers;token=value.token;
  $('progress').textContent=papers.filter(p=>p.training_ready).length+' / '+papers.length+' fully reviewed';
  const aiCount=papers.filter(p=>p.ai_status).length;if(aiCount)$('progress').textContent+='; '+aiCount+' Gemini AI reviews';
  filterPapers();
}
async function openPaper(pid) {
  if(busy) return;
  if(dirty) stashDraft();
  dirty=false; $('load-error').hidden=true;
  try {
    const value=await api('/api/paper/'+pid); current=value; renderPaper(); filterPapers();try{localStorage.setItem('papergrader-last',pid);}catch(e){}
    document.body.classList.remove('queue-open');
  } catch(e) { $('load-error').textContent=e.message; $('load-error').hidden=false; }
}
function checkInstructions() {
  const box=$('check-instructions');box.hidden=!showHelp;box.replaceChildren();
  box.append(node('p',tips[active]));
  if(current.manual_check.length) box.append(node('p','Needs a manual check: '+current.manual_check.join('; ')+'. Automatic checks could not settle this paper, so read it against the original before approving.','manual-check-note'));
  const list=node('ul');const flags=current.quality_flags;
  if(flags.includes('correction_source_changed')) list.append(node('li','The original PDF or Word file changed after correction. Rerun extraction and compare the new source before saving a new correction. The old approval does not approve the changed source.'));
  if(flags.includes('ambiguous_section_boundaries')) list.append(node('li','There is a close alternative split. Compare the last sentence and first sentence on either side of each transition below.'));
  if(flags.includes('opening_cue_conflict')) list.append(node('li','A paragraph opens with a label for a different section, such as “Internationally” inside Resolutions. Decide from the content where each paragraph belongs.'));
  if(current.section_diagnostics.references_boundary==='missing') list.append(node('li','No sources cutoff was found. Open the Sources tab and locate the first bibliography entry in the original. If you cannot find it, leave the sections check empty and note this.'));
  if(current.section_diagnostics.references_boundary==='mla_pattern') list.append(node('li','The sources cutoff was inferred from citation patterns. Confirm it is really the bibliography, and that no resolutions paragraph was removed.'));
  if(flags.includes('word_pdf_mismatch')) list.append(node('li','Word and PDF differ. Use “Open Word file” to compare both versions. Note which version contains the intended text; do not approve completeness until the difference is understood.'));
  if(flags.includes('ocr_text_needs_review')) list.append(node('li','OCR was used. Check missing lines, names, numbers, punctuation, and page breaks against the PDF.'));
  if(flags.includes('broken_characters')) list.append(node('li','A broken character was detected. Use Edit section text to replace the broken character (�) with the correct wording from the original.'));
  if(current.manual_check.includes('Gemini moves text between body sections')) list.append(node('li','Gemini splits these paragraphs differently. Open the Gemini panel and compare its sections with the current ones; apply them only if they match the content.'));
  if(flags.includes('pdf_text_unavailable')) list.append(node('li','The PDF has no readable text, so missing or extra Word text could not be detected automatically. Compare the sections with the PDF pages.'));
  if(current.section_diagnostics.flags.includes('sentence_boundaries_used')) list.append(node('li','Paragraphs were merged in extraction. Boundaries were inferred from sentences and need closer checking.'));
  list.append(node('li','For privacy: look for delegate names, IDs, school names, emails, and phone numbers in the extracted model text. The original PDF may still contain these.'));
  box.append(list);
}
function showSection(name) {
  active=name;
  $('section-name').textContent=names[name];$('word-count').textContent=wc(draftSections[name])+' words';
  $('section-text').textContent=draftSections[name]||'No text extracted for this section. Leave the sections check empty and add a note.';
  for(const b of $('section-tabs').children) b.setAttribute('aria-selected',String(b.dataset.section===name));
  for(const b of $('section-strip').children) b.classList.toggle('active',b.dataset.section===name);
  $('section-editor').value=draftSections[name]||'';
  $('section-editor').hidden=!editing;$('editor-label').hidden=!editing;
  $('editor-label').textContent='Edit '+names[name]+' - '+(name==='references'?'excluded from model input':'included in model input');
  $('section-text').hidden=editing;$('edit-text').textContent=editing?'Preview section':'Edit section text';updateEditState();
  updateDraftViews();updateReviewState();checkInstructions(); $('reading-area').scrollTop=0;
}
function renderPaper() {
  geminiUndo=null;
  $('ai-review').hidden=!current.gemini_review;$('ai-review-content').replaceChildren();
  if(current.gemini_review){
    const ai=current.gemini_review, result=ai.result;
    $('ai-review-label').textContent='Gemini AI: '+result.status.replaceAll('_',' ')+' (separate from your review)';
    $('ai-review-content').append(node('p',result.summary),node('p','Model: '+ai.model+'. Applying fills a draft and does not approve the paper.','muted'));
    const list=node('ul');for(const item of result.issues)list.append(node('li',(item.page?'Page '+item.page+' - ':'')+(names[item.section]||'Whole paper')+': '+item.fix+' Evidence: '+item.evidence));$('ai-review-content').append(list);
    if(Object.keys(result.corrected_sections).length){const details=node('details'),summary=node('summary','Suggested corrected text');details.append(summary);for(const name of sections)details.append(node('h3',names[name]),node('div',result.corrected_sections[name],'paper-text'));$('ai-review-content').append(details);}
    if(sections.every(k=>typeof result.corrected_sections[k]==='string')){
      const actions=node('div',undefined,'gemini-actions'),apply=node('button','Apply Gemini text'),undo=node('button','Undo application');
      apply.id='apply-gemini';apply.type='button';apply.onclick=applyGeminiText;undo.id='undo-gemini';undo.type='button';undo.hidden=true;undo.onclick=undoGeminiText;
      actions.append(apply,undo);$('ai-review-content').append(actions,node('p','Replaces all five draft sections. Review checks will be cleared; use Save to keep the changes.','muted'));
      const status=node('p');status.id='gemini-apply-status';status.setAttribute('role','status');$('ai-review-content').append(status);
    }else $('ai-review-content').append(node('p','No corrected text is available to apply for this review.','muted'));
  }
  draftSections=Object.fromEntries(sections.map(k=>[k,current.sections[k]||'']));editing=false;
  $('review-state').textContent=current.training_ready?'Reviewed and saved - no further review needed for this version.':current.manual_revision?'Saved correction - revision '+current.manual_revision+' - finish any unchecked approvals.':'Review pending';
  $('review-state').className=current.training_ready?'reviewed-state':'pending-state';
  $('paper-title').textContent=current.paper_id;$('committee').textContent=current.committee;
  $('word-link').href='/api/word/'+current.paper_id;
  $('issue-list').replaceChildren();
  const issue=(text,neutral=false)=>$('issue-list').append(node('span',text,'issue'+(neutral?' neutral':'')));
  if(current.manual_check.length) issue('Needs manual check');
  if(current.quality_flags.includes('correction_source_changed')) issue('Source changed since correction');
  if(current.quality_flags.includes('ambiguous_section_boundaries')) issue('Ambiguous section transitions');
  if(current.quality_flags.includes('opening_cue_conflict')) issue('Paragraph label conflicts with section');
  if(current.section_diagnostics.references_boundary==='missing') issue('Sources cutoff not found');
  if(current.section_diagnostics.references_boundary==='mla_pattern') issue('Sources cutoff inferred');
  if(current.quality_flags.includes('word_pdf_mismatch')) issue('Word / PDF mismatch');
  if(current.quality_flags.includes('broken_characters')) issue('Broken character');
  if(current.source==='pdf_ocr'&&!current.manual_revision) issue('OCR needs correction / checking');
  issue(current.manual_revision?'Manually corrected sections':current.section_method==='ordered_paragraphs'?'Four paragraph structure':'Inferred section boundaries',true);
  $('section-tabs').replaceChildren();$('section-strip').replaceChildren();
  for(const name of sections) {
    const b=node('button',(name==='references'?'Sources':(sections.indexOf(name)+1)+'. '+names[name]));b.type='button';b.dataset.section=name;b.setAttribute('role','tab');b.onclick=()=>showSection(name);$('section-tabs').append(b);
    if(name!=='references') { const mark=node('button');mark.type='button';mark.dataset.section=name;mark.style.flexGrow=String(wc(current.sections[name]));mark.title=names[name]+': '+wc(draftSections[name])+' words';mark.setAttribute('aria-label',mark.title);mark.onclick=()=>showSection(name);$('section-strip').append(mark); }
  }
  $('full-text').textContent=current.text;
  const review=current.review;
  for(const [id,key] of [['privacy','privacy_reviewed'],['sections','sections_reviewed'],['quality','quality_reviewed']]) $(id).checked=current.review_current&&['yes','true','1'].includes(review[key]?.toLowerCase());
  $('notes').value=review.notes||'';
  $('save-status').textContent=current.review_current ? (review.notes||$('privacy').checked||$('sections').checked||$('quality').checked?'Saved local review loaded.':'Not reviewed yet.') : 'Previous review is stale: check this version before saving.';
  $('save').disabled=true;$('save-next').disabled=true;dirty=false;
  try{const saved=JSON.parse(localStorage.getItem(draftKey())||'null');if(saved&&saved.text_sha256===current.text_sha256&&saved.sections_sha256===current.sections_sha256){draftSections=saved.sections;$('privacy').checked=saved.privacy;$('sections').checked=saved.sectionCheck;$('quality').checked=saved.quality;$('notes').value=saved.notes;editing=hasEdits();dirty=true;$('save').disabled=false;$('save-next').disabled=false;$('save-status').textContent='Unfinished draft restored. Save when ready.';}}catch(e){}
  try{const saved=JSON.parse(localStorage.getItem(draftKey())||'null');if(dirty&&saved?.text_sha256===current.text_sha256&&saved.sections_sha256===current.sections_sha256)geminiUndo=saved.geminiUndo||null;}catch(e){}
  showSection(active);updateGeminiButtons();loadPages(current.paper_id);
}
async function loadPages(pid) {
  $('pdf-image').hidden=true;$('image-message').hidden=false;$('image-message').textContent='Loading PDF…';
  try {
    const value=await api('/api/pdf/'+pid); if(current.paper_id!==pid) return;
    $('page').replaceChildren();
    for(let i=1;i<=value.pages;i++) {const option=node('option',i+' / '+value.pages);option.value=i;$('page').append(option);}
    loadPage();
  } catch(e) {if(current.paper_id===pid) $('image-message').textContent='Could not load the PDF. Open the Word file instead.';}
}
function loadPage() {
  $('pdf-image').hidden=true;$('image-message').hidden=false;$('image-message').textContent='Rendering page…';
  $('pdf-image').src='/api/pdf/'+current.paper_id+'/'+$('page').value+'.png';
}
$('pdf-image').onload=()=>{$('pdf-image').hidden=false;$('image-message').hidden=true;};
$('pdf-image').onerror=()=>{$('image-message').textContent='Page could not be rendered. Open the Word file instead.';};
$('page').onchange=loadPage;
$('zoom').onclick=()=>{const enlarged=$('pdf-container').classList.toggle('zoomed');$('zoom').textContent=enlarged?'Fit page':'Enlarge';};
$('instructions-toggle').onclick=()=>{showHelp=!showHelp;$('instructions-toggle').setAttribute('aria-expanded',String(showHelp));checkInstructions();};
$('queue-toggle').onclick=()=>document.body.classList.toggle('queue-open');
function toggleSource(){const showing=document.body.classList.toggle('source-view');$('toggle-source').textContent=showing?'View sections':'View PDF';}
$('toggle-source').onclick=toggleSource;$('source-switch').onclick=toggleSource;
$('search').oninput=filterPapers;$('filter').onchange=filterPapers;
$('previous').onclick=()=>{const i=filtered.findIndex(p=>p.paper_id===current?.paper_id);if(i>0)openPaper(filtered[i-1].paper_id);};
$('next').onclick=()=>{const i=filtered.findIndex(p=>p.paper_id===current?.paper_id);if(i>=0&&i+1<filtered.length)openPaper(filtered[i+1].paper_id);};
for(const id of ['privacy','sections','quality','notes']) $(id).addEventListener('input',setDirty);
$('edit-text').onclick=()=>{editing=!editing;showSection(active);if(editing)$('section-editor').focus();};
$('section-editor').oninput=()=>{draftSections[active]=$('section-editor').value;for(const id of ['privacy','sections','quality'])$(id).checked=false;$('word-count').textContent=wc(draftSections[active])+' words';updateEditState();setDirty();updateGeminiButtons();};
$('review-form').onsubmit=async event=>{
  event.preventDefault();if(!current||busy||!dirty)return;busy=true;$('save').disabled=true;$('save-next').disabled=true;const moveNext=event.submitter?.id==='save-next';const nextPending=(filtered.find(p=>!p.training_ready&&p.paper_id!==current.paper_id)||papers.find(p=>!p.training_ready&&p.paper_id!==current.paper_id))?.paper_id;updateNavigation();$('save-status').textContent='Saving locally and updating review state…';
  try {
    const value=await api('/api/review',{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':token},body:JSON.stringify({paper_id:current.paper_id,text_sha256:current.text_sha256,sections_sha256:current.sections_sha256,privacy_reviewed:$('privacy').checked,sections_reviewed:$('sections').checked,quality_reviewed:$('quality').checked,notes:$('notes').value,...(hasEdits()?{edited_sections:draftSections}:{})})});
    try{localStorage.removeItem(draftKey());}catch(e){}current=value.paper;dirty=false;renderPaper();await reloadIndex();$('save-status').textContent='Saved. Corrections and approvals apply to this version.';
    if(moveNext&&nextPending){if(!filtered.some(p=>p.paper_id===nextPending)){$('filter').value='pending';$('search').value='';filterPapers();}busy=false;await openPaper(nextPending);}else if(moveNext){$('save-status').textContent='Saved. No other pending papers in this queue.';}
  }catch(e){$('save-status').textContent=e.message;dirty=true;$('save').disabled=false;$('save-next').disabled=false;}
  finally{busy=false;updateNavigation();}
};
window.addEventListener('beforeunload',()=>{if(dirty)stashDraft();});
(async()=>{try{await reloadIndex();const requested=new URLSearchParams(location.search).get('paper');let last=null;try{last=localStorage.getItem('papergrader-last');}catch(e){}const id=requested||last;if(id&&papers.some(p=>p.paper_id===id&&(requested||!p.training_ready)))await openPaper(id);else if(filtered.length)await openPaper(filtered[0].paper_id);}catch(e){$('load-error').textContent=e.message+' Start the local Python review server, then reload.';$('load-error').hidden=false;}})();

});
