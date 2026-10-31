"""Local paper-review workspace. Run: python review_app.py"""
import argparse
import json
from pathlib import Path
import re
import secrets
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from papergrader import read_csv, write_csv
from text_pipeline import refresh_sections, digest, SECTIONS
from gemini_review import current_result

ROOT = Path(__file__).resolve().parent
FIELDS = ['paper_id', 'text_sha256', 'sections_sha256', 'privacy_reviewed',
          'sections_reviewed', 'quality_reviewed', 'notes']
# Flags the splitter cannot settle by itself. Others, such as sources found by citation
# pattern or an epigraph joined to the introduction, were checked against human corrections.
MANUAL_CHECKS = {
    'opening_cue_conflict': 'A paragraph opens with a label for a different section',
    'ambiguous_section_boundaries': 'Two possible splits score almost the same',
    'sentence_boundaries_used': 'A section boundary falls inside a paragraph',
    'insufficient_section_blocks': 'The paper could not be split automatically',
    'out_of_order_or_repeated_headings': 'The paper could not be split automatically',
    'heading_constraints_conflict': 'The paper could not be split automatically',
    'missing_rubric_sections': 'A body section is empty',
    'sources_unavailable': 'No sources were found',
    'word_pdf_mismatch': 'The Word and PDF versions differ',
    'pdf_text_unavailable': 'The Word text could not be compared with the PDF',
    'ocr_text_needs_review': 'The text comes from OCR',
    'broken_characters': 'The text contains a broken character',
    'correction_source_changed': 'The source file changed after a saved correction',
}


def manual_check_reasons(record):
    """Why a pending paper still needs a human look; empty when automatic checks found nothing."""
    if record.get('training_ready'):
        return []
    flags = set(record.get('quality_flags', []))
    reasons = list(dict.fromkeys(text for flag, text in MANUAL_CHECKS.items() if flag in flags))
    result = (record.get('gemini_review') or {}).get('result') or {}
    proposed = result.get('corrected_sections') or {}
    if result.get('status') == 'uncertain' and not proposed:
        reasons.append('Gemini could not map the paragraphs onto the sections')
    elif result.get('status') in ('changes_needed', 'uncertain') and proposed:
        body = SECTIONS[:4]
        words = lambda sections: sum(len(sections.get(name, '').split()) for name in body)
        current = record.get('sections', {})
        moved = any(' '.join(proposed[name].split()) != ' '.join(current.get(name, '').split()) for name in body)
        # When Gemini only drops words, it has discarded author text such as an opening quote;
        # reviewed cases showed the local split was right. Moving text between sections is a real question.
        if moved and abs(words(proposed) - words(current)) <= .02 * max(words(current), 1):
            reasons.append('Gemini moves text between body sections')
    return reasons


class ReviewStore:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.lock = threading.RLock()
        self.token = secrets.token_urlsafe(32)
        self.reload()

    def reload(self):
        self.records = {r['paper_id']: r for r in
                        (json.loads(line) for line in (self.directory / 'candidates.jsonl').read_text(encoding='utf-8').splitlines())}
        self.reviews = {r['paper_id']: r for r in read_csv(self.directory / 'review_decisions.csv')}

    def detail(self, pid):
        if not re.fullmatch(r'P\d+', pid) or pid not in self.records:
            raise KeyError('Unknown paper')
        record = dict(self.records[pid])
        review = self.reviews.get(pid, {})
        current = (review.get('text_sha256') == record['text_sha256'] and
                   review.get('sections_sha256') == record['sections_sha256'])
        record['review'] = {k: review.get(k, '') for k in FIELDS}
        record['review_current'] = current
        ai_path = self.directory / 'gemini_reviews' / (pid + '.json')
        record['gemini_review'] = None
        if ai_path.exists():
            try:
                ai = json.loads(ai_path.read_text(encoding='utf-8'))
                if current_result(ai, record):
                    record['gemini_review'] = {k: ai[k] for k in ['model', 'result', 'reviewed_at']}
            except (ValueError, KeyError, OSError):
                pass
        record['manual_check'] = manual_check_reasons(record)
        return record

    def index(self):
        rows = []
        for pid in sorted(self.records):
            r = self.detail(pid)
            row = {k: r[k] for k in ['paper_id', 'committee', 'quality_flags', 'source', 'training_ready']}
            row['ai_status'] = r['gemini_review']['result']['status'] if r['gemini_review'] else None
            row['manual_check'] = r['manual_check']
            rows.append(row)
        return dict(papers=rows, token=self.token)

    def save(self, value):
        with self.lock:
            pid = value.get('paper_id', '')
            current = self.detail(pid)
            # Detect changes made by another pipeline run since the page was opened.
            disk = {r['paper_id']: r for r in (json.loads(line) for line in
                    (self.directory / 'candidates.jsonl').read_text(encoding='utf-8').splitlines())}
            for field in ['text_sha256', 'sections_sha256']:
                if value.get(field) != current[field] or disk[pid][field] != current[field]:
                    raise ValueError('Paper changed. Reload before saving a review.')
            notes = value.get('notes', '')
            if not isinstance(notes, str) or len(notes) > 4000:
                raise ValueError('Notes must be text of at most 4,000 characters.')
            row = {k: current[k] for k in ['paper_id', 'text_sha256', 'sections_sha256']}
            for field in ['privacy_reviewed', 'sections_reviewed', 'quality_reviewed']:
                if type(value.get(field)) is not bool:
                    raise ValueError('Review checks must be true or false.')
                row[field] = 'yes' if value[field] else ''
            row['notes'] = notes
            edited = value.get('edited_sections')
            if edited is not None:
                if (not isinstance(edited, dict) or set(edited) != set(SECTIONS[:5]) or
                    any(not isinstance(v, str) or len(v) > 100000 for v in edited.values())):
                    raise ValueError('Provide text for exactly the five section fields.')
                if edited != {k: current['sections'][k] for k in SECTIONS[:5]}:
                    # Persist explicit boundaries independently of automatic re-segmentation.
                    labels = ['Introduction', 'National', 'International', 'Resolutions', 'Sources']
                    text = '\n\n'.join(label + '\n\n' + edited[k] for label, k in zip(labels, SECTIONS[:5]))
                    sections = {**edited, 'unassigned': ''}
                    row['text_sha256'] = digest(text.encode('utf-8'))
                    row['sections_sha256'] = digest(json.dumps(sections, sort_keys=True, ensure_ascii=False).encode('utf-8'))
                    path = self.directory / 'manual_corrections.json'
                    corrections = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
                    previous = corrections.get(pid)
                    revision = (previous or {}).get('revision', 0) + 1
                    manifest = {r['paper_id']: r for r in read_csv(self.directory / 'manifest.csv')}
                    correction = dict(sections=sections, text=text, revision=revision,
                                      source_hashes={k: manifest[pid].get(k, '') for k in ['word_sha256', 'pdf_sha256']},
                                      saved_at=datetime.now(timezone.utc).isoformat())
                    history = self.directory / 'review_history.jsonl'
                    with history.open('a', encoding='utf-8') as handle:
                        handle.write(json.dumps(dict(paper_id=pid, revision=revision, previous=previous,
                            previous_record=current, previous_review=self.reviews.get(pid, {})), ensure_ascii=False) + '\n')
                    corrections[pid] = correction
                    temporary = path.with_suffix('.json.tmp')
                    temporary.write_text(json.dumps(corrections, ensure_ascii=False, indent=2), encoding='utf-8')
                    temporary.replace(path)
            # Re-read before writing so another locally entered review is preserved.
            reviews = {r['paper_id']: r for r in read_csv(self.directory / 'review_decisions.csv')}
            reviews[pid] = row
            path = self.directory / 'review_decisions.csv'
            temporary = path.with_suffix('.csv.tmp')
            write_csv(temporary, [r for _, r in sorted(reviews.items())], FIELDS)
            temporary.replace(path)
            refresh_sections(self.directory)
            self.reload()
            return dict(saved=True, paper=self.detail(pid))


# The slm_extract.py pilot questions, worded for a reviewer. Field names match slm_extract.FIELDS.
LABEL_QUESTIONS = [
    dict(field='intro_stance', section='introduction', kind='yes_no', label='States the country’s position',
         help='Yes if the introduction says what the country supports, believes or is committed to on the topic. '
              'Background or a description of the problem alone is No.'),
    dict(field='national_actions', section='national', kind='count', label='National actions',
         help='Distinct concrete measures by the country itself: a law, policy, programme, institution, funding '
              'or enforcement. Not general support, background facts or aims. The same action twice counts once.'),
    dict(field='international_actions', section='international', kind='count', label='International actions',
         help='Distinct treaties, resolutions, programmes, initiatives or joint measures, or the country’s part in '
              'one. Only naming the UN, the IMF or another body is not an action.'),
    dict(field='recommendations', section='resolutions', kind='count', label='Recommendations',
         help='Distinct new proposals for future action. Measures already taken do not count. A proposal that '
              'names several bodies or funders counts once; sub-points that only explain it are not separate.'),
    dict(field='with_oversight', section='resolutions', kind='count', label='…with oversight',
         help='Of those recommendations, how many have oversight, monitoring, reporting, evaluation or accountability.'),
    dict(field='with_risk', section='resolutions', kind='count', label='…with a risk and a response',
         help='Of those recommendations, how many name a specific risk or obstacle and a way to address it.'),
]
LABEL_FIELDS = [q['field'] for q in LABEL_QUESTIONS]
LABEL_COLUMNS = ['paper_id', *LABEL_FIELDS, 'changed', 'notes', 'reviewed_at']


class LabelReview:
    """Checking reference labels made by Claude for the slm_extract.py pilot, instead of entering them
    from scratch. Claude's answers are read from labels.csv; checked answers go to labels_reviewed.csv,
    with the fields the reviewer changed."""

    def __init__(self, directory, store, countries=None, grades=None):
        self.directory = Path(directory)
        self.store = store
        self.lock = threading.RLock()
        path = Path(countries) if countries else None
        self.countries = ({r['paper_id']: r.get('country', '') for r in read_csv(path)}
                          if path and path.is_file() else {})
        grades = Path(grades) if grades else None
        self.topics = ({r['paper_id']: r.get('topic', '') for r in read_csv(grades)}
                       if grades and grades.is_file() else {})

    def claude(self):
        path = self.directory / 'labels.csv'
        return {r['paper_id']: r for r in read_csv(path)} if path.is_file() else {}

    def reviewed(self):
        path = self.directory / 'labels_reviewed.csv'
        return {r['paper_id']: r for r in read_csv(path)} if path.is_file() else {}

    def index(self):
        claude, reviewed = self.claude(), self.reviewed()
        papers = []
        for pid in sorted(claude):
            record = self.store.records.get(pid)
            if record is None:
                continue
            done = reviewed.get(pid)
            papers.append(dict(
                paper_id=pid, committee=record.get('committee', ''), topic=self.topics.get(pid, ''),
                country=self.countries.get(pid, ''),
                sections={k: record.get('sections', {}).get(k, '') for k in SECTIONS[:4]},
                claude={f: int(claude[pid][f]) for f in LABEL_FIELDS},
                reviewed={f: int(done[f]) for f in LABEL_FIELDS} if done else None,
                notes=(done or {}).get('notes', ''), reviewed_at=(done or {}).get('reviewed_at', '')))
        return dict(papers=papers, questions=LABEL_QUESTIONS, token=self.store.token)

    def save(self, value):
        with self.lock:
            pid = value.get('paper_id', '')
            claude = self.claude()
            if not isinstance(pid, str) or pid not in claude or pid not in self.store.records:
                raise KeyError('Unknown paper')
            answers = value.get('values')
            if not isinstance(answers, dict) or set(answers) != set(LABEL_FIELDS):
                raise ValueError('Provide an answer for every question.')
            for field, answer in answers.items():
                top = 1 if field == 'intro_stance' else 99
                if type(answer) is not int or not 0 <= answer <= top:
                    raise ValueError(f'{field} must be a whole number from 0 to {top}.')
            if max(answers['with_oversight'], answers['with_risk']) > answers['recommendations']:
                raise ValueError('Oversight and risk counts cannot exceed the number of recommendations.')
            notes = value.get('notes', '')
            if not isinstance(notes, str) or len(notes) > 2000:
                raise ValueError('Notes must be text of at most 2,000 characters.')
            row = dict(paper_id=pid, **answers, notes=notes, reviewed_at=datetime.now(timezone.utc).isoformat(),
                       changed=' '.join(f for f in LABEL_FIELDS if answers[f] != int(claude[pid][f])))
            reviewed = self.reviewed()
            reviewed[pid] = row
            path = self.directory / 'labels_reviewed.csv'
            temporary = path.with_suffix('.csv.tmp')
            write_csv(temporary, [r for _, r in sorted(reviewed.items())], LABEL_COLUMNS)
            temporary.replace(path)
            return dict(saved=True, paper_id=pid, changed=row['changed'], reviewed_at=row['reviewed_at'])


def make_handler(store, data, port, labels=None):
    allowed = {f'127.0.0.1:{port}', f'localhost:{port}'}

    class Handler(BaseHTTPRequestHandler):
        def handle(self):
            try:
                super().handle()
            except ConnectionError:
                # Navigating to another paper may cancel an in-flight page image.
                pass

        def log_message(self, *args):
            pass

        def reply(self, status, body, content_type='application/json', headers=None):
            if not isinstance(body, bytes):
                body = json.dumps(body, ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; frame-ancestors 'self'; connect-src 'self'; object-src 'none'")
            for key, value in (headers or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def same_origin(self):
            if self.headers.get('Host') not in allowed:
                return False
            origin = self.headers.get('Origin')
            return not origin or origin in {f'http://{host}' for host in allowed}

        def do_GET(self):
            if not self.same_origin():
                return self.reply(403, {'error': 'Local access only.'})
            path = urlparse(self.path).path
            try:
                if path == '/api/health':
                    return self.reply(200, {'app': 'PaperGrader review', 'papers': len(store.records)})
                if path == '/favicon.ico':
                    return self.reply(204, b'', 'image/x-icon')
                if path == '/api/index':
                    with store.lock:
                        return self.reply(200, store.index())
                if path == '/api/labels' and labels:
                    with store.lock:
                        return self.reply(200, labels.index())
                match = re.fullmatch(r'/api/paper/(P\d+)', path)
                if match:
                    with store.lock:
                        return self.reply(200, store.detail(match[1]))
                match = re.fullmatch(r'/api/pdf/(P\d+)(?:/(\d+)\.png)?', path)
                if match:
                    pid, page_number = match.groups()
                    store.detail(pid)
                    source = data / 'pdfs' / (pid + '.pdf')
                    if page_number is None:
                        import pymupdf
                        with pymupdf.open(source) as document:
                            return self.reply(200, {'pages': len(document)})
                    import pymupdf
                    with pymupdf.open(source) as document:
                        page = int(page_number) - 1
                        if not 0 <= page < len(document):
                            raise KeyError('Page does not exist')
                        image = document[page].get_pixmap(dpi=130, alpha=False)
                        return self.reply(200, image.tobytes('png'), 'image/png')
                match = re.fullmatch(r'/api/word/(P\d+)', path)
                if match:
                    pid = match[1]
                    store.detail(pid)
                    source = next((data / 'word' / (pid + ext) for ext in ['.docx', '.doc']
                                   if (data / 'word' / (pid + ext)).is_file()), None)
                    if source is None:
                        raise KeyError('Word file not found')
                    return self.reply(200, source.read_bytes(), 'application/octet-stream',
                                      {'Content-Disposition': f'attachment; filename="{source.name}"'})
                static = {'/': ('index.html', 'text/html; charset=utf-8'),
                          '/app.js': ('app.js', 'text/javascript; charset=utf-8'),
                          '/labels': ('labels.html', 'text/html; charset=utf-8'),
                          '/labels.js': ('labels.js', 'text/javascript; charset=utf-8'),
                          '/style.css': ('style.css', 'text/css; charset=utf-8')}
                if path in static:
                    file, mime = static[path]
                    return self.reply(200, (ROOT / 'review_ui' / file).read_bytes(), mime)
                return self.reply(404, {'error': 'Not found.'})
            except (KeyError, FileNotFoundError):
                return self.reply(404, {'error': 'Paper or file not found.'})
            except Exception:
                return self.reply(500, {'error': 'Could not load this local file.'})

        def do_POST(self):
            if not self.same_origin() or self.headers.get('X-Review-Token') != store.token:
                return self.reply(403, {'error': 'Local review authorization failed.'})
            target = {'/api/review': store, '/api/labels': labels}.get(self.path)
            if target is None:
                return self.reply(404, {'error': 'Not found.'})
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 700000:
                    raise ValueError('Invalid review size.')
                value = json.loads(self.rfile.read(size))
                if not isinstance(value, dict):
                    raise ValueError('Invalid review.')
                return self.reply(200, target.save(value))
            except (ValueError, KeyError) as exc:
                return self.reply(409, {'error': str(exc)})
            except Exception:
                return self.reply(500, {'error': 'Review could not be applied. Reload to check saved state.'})
    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8766)
    parser.add_argument('--dataset', type=Path, default=ROOT / 'artifacts/dataset')
    parser.add_argument('--data', type=Path, default=ROOT / 'data')
    parser.add_argument('--labels', type=Path, default=ROOT / 'artifacts/slm_extract',
                        help='folder with Claude\'s pilot labels.csv, checked at /labels')
    parser.add_argument('--countries', type=Path, default=ROOT / 'artifacts/format/coat_of_arms.csv')
    args = parser.parse_args()
    store = ReviewStore(args.dataset)
    labels = LabelReview(args.labels, store, args.countries, args.data / 'grades.csv')
    server = ThreadingHTTPServer(('127.0.0.1', args.port), make_handler(store, args.data, args.port, labels))
    print(f'PaperGrader review: http://127.0.0.1:{args.port}', flush=True)
    print(f'Check pilot labels: http://127.0.0.1:{args.port}/labels', flush=True)
    print('Local files only. Press Ctrl+C to stop.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
