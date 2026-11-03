'use strict';
// Checking Claude's pilot labels: each question sits beside the section it is about, filled in with
// Claude's answer. Confirming saves the paper's answers through /api/labels.
const themePreference = window.matchMedia('(prefers-color-scheme: dark)');
let savedTheme = null;
try { savedTheme = localStorage.getItem('papergrader-theme'); } catch(e) {}
function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const button = document.getElementById('theme-toggle');
  if(button) { button.textContent = theme==='dark'?'Light mode':'Dark mode'; button.setAttribute('aria-pressed',String(theme==='dark')); }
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
const names = {introduction:'Introduction', national:'National', international:'International', resolutions:'Resolutions'};
let papers = [], questions = [], token = '', current = null, answers = {}, dirty = false, busy = false;
function node(tag, text, cls) { const n = document.createElement(tag); if(text !== undefined) n.textContent = text; if(cls) n.className=cls; return n; }
function wc(text) { return (text || '').match(/\S+/g)?.length || 0; }
function state(p) { return !p.reviewed ? 'Not checked' : changedFields(p.reviewed, p.claude).length ? 'Checked, changed' : 'Checked, agreed'; }
function changedFields(values, claude) { return questions.filter(q => values[q.field] !== claude[q.field]).map(q => q.field); }
function shown() {
  const f = $('filter').value;
  return papers.filter(p => f==='all' || (f==='pending'&&!p.reviewed) || (f==='done'&&p.reviewed) ||
    (f==='changed'&&p.reviewed&&changedFields(p.reviewed,p.claude).length));
}
function renderQueue() {
  const list = shown();
  $('paper-list').replaceChildren(...list.map(p => {
    const b = node('button', undefined, 'paper-row'); b.type='button';
    const top = node('span', undefined, 'row-top'); top.append(node('strong', p.paper_id), node('span', state(p), 'row-state'));
    b.append(top, node('small', p.country || p.committee));
    b.setAttribute('aria-current', String(current && p.paper_id===current.paper_id));
    b.onclick = () => open(p.paper_id); return b;
  }));
  $('queue-count').textContent = list.length + ' shown';
  const done = papers.filter(p => p.reviewed).length;
  $('progress').textContent = done + ' of ' + papers.length + ' checked';
}
function setStatus() {
  const changed = changedFields(answers, current.claude);
  $('review-state').textContent = (current.reviewed ? 'Checked ' + new Date(current.reviewed_at).toLocaleString() + '. ' : 'Not checked yet. ') +
    (changed.length ? changed.length + ' answer' + (changed.length>1?'s differ':' differs') + ' from Claude.' : 'All answers match Claude.');
  $('review-state').className = current.reviewed && !dirty ? 'reviewed-state' : 'pending-state';
  for(const q of questions) {
    const row = document.querySelector('[data-field="'+q.field+'"]');
    if(row) row.classList.toggle('label-changed', answers[q.field] !== current.claude[q.field]);
  }
}
function input(q) {
  const id = 'answer-' + q.field;
  const wrap = node('div', undefined, 'label-question'); wrap.dataset.field = q.field;
  const head = node('div', undefined, 'label-head');
  const label = node('label', q.label); label.htmlFor = id;
  let control;
  if(q.kind === 'yes_no') {
    control = document.createElement('select');
    for(const [v, t] of [[1,'Yes'],[0,'No']]) { const o = node('option', t); o.value = String(v); control.append(o); }
  } else {
    control = document.createElement('input'); control.type='number'; control.min='0'; control.max='99'; control.step='1'; control.inputMode='numeric';
  }
  control.id = id; control.value = String(answers[q.field]);
  control.oninput = () => { const v = Number(control.value); if(control.value!=='' && Number.isInteger(v)) { answers[q.field]=v; dirty=true; $('save-status').textContent='Unsaved changes.'; setStatus(); } };
  head.append(label, control);
  const claude = q.kind==='yes_no' ? (current.claude[q.field] ? 'Yes' : 'No') : String(current.claude[q.field]);
  const reset = node('button', 'Use Claude’s answer (' + claude + ')', 'link-button'); reset.type='button';
  reset.onclick = () => { answers[q.field]=current.claude[q.field]; control.value=String(answers[q.field]); dirty=true; setStatus(); };
  wrap.append(head, node('p', q.help, 'muted'), reset);
  return wrap;
}
function render() {
  $('paper-title').textContent = current.paper_id + (current.country ? ' · ' + current.country : '');
  $('committee').textContent = current.committee || 'Not recorded';
  $('topic').textContent = current.topic || 'Not recorded';
  const blocks = Object.keys(names).map(section => {
    const block = node('section', undefined, 'label-block');
    const text = node('div', undefined, 'label-text');
    const heading = node('div', undefined, 'reading-heading');
    heading.append(node('h3', names[section]), node('span', wc(current.sections[section]) + ' words', 'muted'));
    text.append(heading, node('div', current.sections[section] || '(empty)', 'paper-text'));
    const side = node('div', undefined, 'label-side');
    side.append(...questions.filter(q => q.section===section).map(input));
    block.append(text, side); return block;
  });
  $('label-blocks').replaceChildren(...blocks);
  $('notes').value = current.notes || '';
  $('save-status').textContent = '';
  setStatus(); renderQueue();
}
function open(pid) {
  if(dirty && !confirm('Leave this paper without saving your changes?')) return;
  current = papers.find(p => p.paper_id===pid);
  answers = {...(current.reviewed || current.claude)};
  dirty = false; render(); window.scrollTo(0,0); document.body.classList.remove('queue-open');
}
function step(delta) { const i = papers.indexOf(current); const next = papers[i+delta]; if(next) open(next.paper_id); }
$('previous').onclick = () => step(-1); $('next').onclick = () => step(1);
$('filter').onchange = renderQueue;
$('queue-toggle').onclick = () => document.body.classList.toggle('queue-open');
$('notes').oninput = () => { dirty = true; $('save-status').textContent='Unsaved changes.'; };
$('label-form').onsubmit = async event => {
  event.preventDefault(); if(busy) return;
  const andNext = event.submitter && event.submitter.id === 'save-next';
  busy = true; $('save').disabled = $('save-next').disabled = true; $('save-status').textContent = 'Saving…';
  try {
    const response = await fetch('/api/labels', {method:'POST', headers:{'Content-Type':'application/json','X-Review-Token':token},
      body: JSON.stringify({paper_id: current.paper_id, values: answers, notes: $('notes').value})});
    const value = await response.json();
    if(!response.ok) throw new Error(value.error || 'Could not save.');
    current.reviewed = {...answers}; current.notes = $('notes').value; current.reviewed_at = value.reviewed_at;
    dirty = false; $('save-status').textContent = 'Saved.'; setStatus(); renderQueue();
    if(andNext) { const i = papers.indexOf(current); const next = papers.slice(i+1).concat(papers.slice(0,i)).find(p => !p.reviewed); if(next) open(next.paper_id); else $('save-status').textContent = 'Saved. Every paper is checked.'; }
  } catch(error) { $('save-status').textContent = error.message; }
  finally { busy = false; $('save').disabled = $('save-next').disabled = false; }
};
window.addEventListener('beforeunload', event => { if(dirty) { event.preventDefault(); event.returnValue=''; } });
fetch('/api/labels').then(r => r.ok ? r.json() : Promise.reject(new Error('Label check is not available. Is labels.csv in artifacts/slm_extract?')))
  .then(value => {
    papers = value.papers; questions = value.questions; token = value.token;
    if(!papers.length) throw new Error('No pilot papers found in labels.csv.');
    open((papers.find(p => !p.reviewed) || papers[0]).paper_id);
  })
  .catch(error => { $('load-error').hidden = false; $('load-error').textContent = error.message; $('progress').textContent = ''; });
});
