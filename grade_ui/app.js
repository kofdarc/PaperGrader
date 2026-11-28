'use strict';
const $ = id => document.getElementById(id);
const PAPER = /\.(docx|pdf)$/i;
let settings = null, papers = new Map(), gradesFile = null, result = null, busy = false;

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key === 'class') node.className = value;
    else if (key === 'text') node.textContent = value;
    else node.setAttribute(key, value);
  }
  for (const child of children.flat()) if (child != null) node.append(child);
  return node;
}

async function api(path, options = {}) {
  const response = await fetch(path, {...options, headers: {'X-Grade-Token': settings?.token || '', ...(options.headers || {})}});
  const value = await response.json().catch(() => ({error: `The server answered ${response.status}.`}));
  if (!response.ok) throw new Error(value.error || `The server answered ${response.status}.`);
  return value;
}

function setStatus(text) { $('status').textContent = text; }
function showError(text) { $('error').textContent = text; $('error').hidden = !text; }

function addFiles(list) {
  const skipped = [];
  for (const file of list) {
    if (!PAPER.test(file.name)) { if (!file.name.startsWith('.')) skipped.push(file.name); continue; }
    const stem = file.name.replace(/\.[^.]+$/, '');
    const kind = /\.pdf$/i.test(file.name) ? 'pdf' : 'word';
    const entry = papers.get(stem) || {};
    entry[kind] = file;
    papers.set(stem, entry);
  }
  showError(skipped.length ? `Skipped ${skipped.length} file(s) that are not .docx or .pdf (resave a .doc as .docx): ${skipped.slice(0, 5).join(', ')}${skipped.length > 5 ? '…' : ''}` : '');
  renderList();
}

function renderList() {
  const names = [...papers.keys()].sort((a, b) => a.localeCompare(b, undefined, {numeric: true}));
  $('paper-list').replaceChildren(...names.map(name => {
    const entry = papers.get(name);
    const remove = el('button', {type: 'button', 'aria-label': `Remove ${name}`, text: '×'});
    remove.addEventListener('click', () => { papers.delete(name); renderList(); });
    return el('li', {}, el('span', {class: 'name', title: name, text: name}),
      el('span', {class: 'kinds'},
        entry.word ? el('span', {class: 'tag', text: entry.word.name.split('.').pop().toLowerCase()}) : null,
        entry.pdf ? el('span', {class: 'tag', text: 'pdf'}) : el('span', {class: 'tag warn', title: 'Format and emblem checks need the PDF', text: 'no pdf'}),
        remove));
  }));
  const n = names.length;
  $('paper-count').textContent = `${n} paper${n === 1 ? '' : 's'}`;
  $('paper-list-wrap').hidden = n === 0;
  $('clear').hidden = n === 0;
  $('grade').disabled = busy || n < 2;
  if (!busy) setStatus(n === 1 ? 'Add at least one more paper: the model ranks papers against each other.' : '');
}

async function rank() {
  busy = true;
  $('grade').disabled = true;
  showError('');
  let batch = null;
  try {
    batch = (await api('/api/batch', {method: 'POST'})).batch;
    const files = [...papers.values()].flatMap(entry => [entry.word, entry.pdf].filter(Boolean));
    if (gradesFile) files.push(gradesFile);
    for (const [i, file] of files.entries()) {
      setStatus(`Sending file ${i + 1} of ${files.length} to the local grader…`);
      await api(`/api/batch/${batch}/file`, {method: 'POST', headers: {'X-File-Name': encodeURIComponent(file.name)}, body: file});
    }
    setStatus(`Reading and ranking ${papers.size} papers. This can take a minute or two; the first batch also loads the emblem model.`);
    const body = JSON.stringify({mean: Number($('mean').value), sd: Number($('sd').value)});
    result = await api(`/api/batch/${batch}/grade`, {method: 'POST', headers: {'Content-Type': 'application/json'}, body});
    batch = null;
    setStatus('');
    renderResults();
  } catch (error) {
    setStatus('');
    showError(error.message);
    if (batch) api(`/api/batch/${batch}/discard`, {method: 'POST'}).catch(() => {});
  } finally {
    busy = false;
    renderList();
  }
}

const checkText = c => settings.check_text[c] || c;

function attention(row) {
  const pills = [];
  if (row.flags.length) pills.push(el('span', {class: 'pill', text: `${row.flags.length} flag${row.flags.length > 1 ? 's' : ''}`}));
  if (row.review.length) pills.push(el('span', {class: 'pill', text: 'check by hand'}));
  if (row.failed_checks.length) pills.push(el('span', {class: 'pill', text: `${row.failed_checks.length} format rule${row.failed_checks.length > 1 ? 's' : ''} failed`}));
  if (row.emblem === 'review') pills.push(el('span', {class: 'pill', text: 'emblem'}));
  return pills.length ? pills : [el('span', {class: 'pill ok', text: 'none'})];
}

function list(title, items) {
  return items.length ? el('div', {}, el('h3', {text: title}), el('ul', {}, items.map(text => el('li', {text})))) : null;
}

const ranked = () => result.rows.filter(row => !row.not_graded);

function detail(row) {
  const ranks = settings.content.map(t => `${settings.labels[t]}: ${row[`${t}_rank`]} of ${ranked().length}`);
  return el('div', {class: 'detail-grid'},
    list('Flags', row.flags),
    list('Check by hand', row.review),
    list(row.format_points == null ? 'Format points unavailable' : `Format: ${row.format_points.toFixed(1)} / 5`, row.failed_checks.length
      ? row.failed_checks.map(c => result.penalties ? `Fails ${checkText(c)} (−${result.penalties[c].toFixed(2)})` : `Fails ${checkText(c)}`) : ['Passes every checked rule']),
    list('Not checked', row.unknown_checks.map(checkText)),
    list('Criterion ranks', ranks),
    list('Files', [`${row.files.replace('+', ' and ')}, ${row.words} words read`, ...(row.emblem ? [`Emblem: ${row.emblem}`] : [])]));
}

function renderResults() {
  const n = ranked().length, ungraded = result.rows.length - n;
  const scale = Boolean(result.scale_position), columns = scale ? 10 : 9;
  $('results-summary').textContent = `${n} papers ranked against each other ${result.ranking_opening} The model ranks papers; it predicts no grade.` +
    (scale ? ` Scale positions place each rank on the usual grade scale (mean ${result.mean.toFixed(1)}, spread ` +
      `${result.sd.toFixed(1)}); a scale position is not a predicted grade.` : '') + ' Select a paper for its details.' +
    (ungraded ? ` ${ungraded} paper${ungraded > 1 ? 's' : ''} could not be graded and ${ungraded > 1 ? 'are' : 'is'} listed at the end without a rank.` : '');
  const body = [];
  for (const row of result.rows) {
    if (row.not_graded) {
      // No rank or grade: the reason spans the score columns so it is not read as a last place.
      body.push(el('tr', {class: 'paper not-graded'},
        el('td', {class: 'num rank', text: '–'}),
        el('td', {text: row.paper}),
        el('td', {colspan: String(columns - 2)}, el('span', {class: 'pill', text: 'not graded'}), ' ', row.not_graded,
          ...row.flags.map(text => ` Flag: ${text}.`))));
      continue;
    }
    const likely = row.likely_best != null ? (row.likely_best === row.likely_worst ? `${row.likely_best}` : `${row.likely_best}–${row.likely_worst}`) : '–';
    const tr = el('tr', {class: 'paper', tabindex: '0', 'aria-expanded': 'false'},
      el('td', {class: 'num rank', text: String(row.rank)}),
      el('td', {}, row.paper, row.award_reading_list ? el('span', {class: 'tag award', title: 'On the award reading list: read first for awards; not a choice of winner', text: 'award reading list'}) : null),
      scale ? el('td', {class: 'num', title: settings.scale_position_note, text: row.scale_position.toFixed(1)}) : null,
      el('td', {class: 'num', text: likely}),
      settings.content.map(t => el('td', {class: 'num', text: String(row[`${t}_rank`])})),
      el('td', {class: 'num', text: row.format_points == null ? '–' : row.format_points.toFixed(1)}),
      el('td', {}, el('div', {class: 'attention'}, attention(row))));
    const more = el('tr', {class: 'detail', hidden: ''}, el('td', {colspan: String(columns)}, detail(row)));
    const toggle = () => { more.hidden = !more.hidden; tr.setAttribute('aria-expanded', String(!more.hidden)); };
    tr.addEventListener('click', toggle);
    tr.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); toggle(); } });
    body.push(tr, more);
  }
  $('rows').replaceChildren(...body);
  const graders = result.graders || [];
  $('graders').hidden = !graders.length;
  $('grader-list').replaceChildren(...graders.map(g => el('li', {text: g.note || `${g.grader}: ${g.offset >= 0 ? '+' : ''}${g.offset.toFixed(1)}`})));
  $('footnote').textContent = (result.typical_error ? `Likely rank: the ranks a paper could hold if its standing were one typical model error ` +
    `(${result.typical_error.toFixed(1)} points on the total) better or worse. ` : '') +
    'Criterion columns are ranks within this committee (1 is best). ' +
    (result.penalties ? 'Format starts at 5 and loses the grader-fitted penalty for each failed rule. '
      : 'Format points show – because the grader-fitted format penalties are not available on this computer; failed rules are still listed in each paper\'s details. ') +
    'Ranks hold only within this upload. ' +
    (scale ? `Scale position: ${settings.scale_position_note}. ` : '') +
    `Award reading list: the top ${Math.round(settings.award_share * 100)}% of the ranked papers, a list for the chairs to read first for awards, not a choice of winner ` +
    `(it held the best paper in ${result.award_hit}); papers that could not be graded must be read anyway. The dais remains the final grader.`;
  $('results').hidden = false;
  $('results').scrollIntoView({behavior: 'smooth', block: 'start'});
}

function csvCell(value) {
  const text = Array.isArray(value) ? value.join('; ') : value == null ? '' : String(value);
  return /[",\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

function download() {
  const scale = Boolean(result.scale_position), column = 'scale_position_not_a_predicted_grade';
  const fields = ['rank', 'paper', 'not_graded', ...(scale ? [column] : []), 'award_reading_list', 'likely_best', 'likely_worst', ...settings.content.map(t => `${t}_rank`),
    'format_points', 'failed_checks', 'unknown_checks', 'emblem', 'review', 'flags', 'files', 'words', 'ranked_by', 'ranked_by_note'];
  const lines = [fields.join(','), ...result.rows.map(row => fields.map(f => csvCell(f === column ? (row.scale_position == null ? '' : row.scale_position.toFixed(1)) : row[f])).join(','))];
  const url = URL.createObjectURL(new Blob([lines.join('\r\n') + '\r\n'], {type: 'text/csv'}));
  const link = el('a', {href: url, download: 'committee_ranking.csv'});
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function reset() {
  papers.clear();
  gradesFile = null;
  $('grades-input').value = '';
  result = null;
  $('results').hidden = true;
  showError('');
  renderList();
  window.scrollTo({top: 0, behavior: 'smooth'});
}

async function start() {
  try {
    settings = await api('/api/settings');
  } catch (error) {
    showError(`Could not reach the local grader: ${error.message}`);
    return;
  }
  $('mean').value = settings.mean.toFixed(1);
  $('sd').value = settings.sd.toFixed(1);
  if (settings.scale_position) {
    // Opt-in only (grade_app.py --scale-position): the rank placed on the grade scale, never shown as a grade.
    for (const node of document.querySelectorAll('.scale-only')) node.hidden = false;
    $('scale-head').hidden = false;
    const note = settings.scale_position_note;
    $('scale-head').title = note.charAt(0).toUpperCase() + note.slice(1);
    $('options-summary').textContent = 'Grade scale for scale positions and dais grades (optional)';
  }
  $('grades-help').textContent = `Optional. Columns: paper (the file name without its extension), grader_id, ${settings.criteria.join(', ')}. ` +
    'With grades, the ranking also flags strict or lenient graders, graders who disagree, and papers where the model and the dais differ.';
  const zone = $('drop-zone');
  for (const name of ['dragenter', 'dragover']) zone.addEventListener(name, event => { event.preventDefault(); zone.classList.add('over'); });
  for (const name of ['dragleave', 'drop']) zone.addEventListener(name, () => zone.classList.remove('over'));
  zone.addEventListener('drop', event => { event.preventDefault(); addFiles(event.dataTransfer.files); });
  $('file-input').addEventListener('change', event => { addFiles(event.target.files); event.target.value = ''; });
  $('folder-input').addEventListener('change', event => { addFiles(event.target.files); event.target.value = ''; });
  $('grades-input').addEventListener('change', event => { gradesFile = event.target.files[0] || null; });
  $('clear').addEventListener('click', () => { papers.clear(); renderList(); });
  $('grade').addEventListener('click', rank);
  $('download').addEventListener('click', download);
  $('again').addEventListener('click', reset);
  renderList();
}

start();
