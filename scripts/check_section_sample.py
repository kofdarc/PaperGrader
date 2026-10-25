"""Check a stratified sample's boundaries against local Word/XML structure."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from papergrader import read_csv, write_csv
from text_pipeline import Redactor, extract_docx, digest, split_sections

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--identity-key', required=True)
args = parser.parse_args()
out = Path('artifacts/dataset')
rows = [json.loads(line) for line in (out / 'candidates.jsonl').read_text(encoding='utf-8').splitlines()]
redactor = Redactor(read_csv(args.identity_key))
selected = {}
groups = [
    ('four_paragraphs', 4, lambda r: r['section_method'] == 'ordered_paragraphs' and r['section_diagnostics']['references_boundary'] == 'heading'),
    ('multiple_paragraphs', 2, lambda r: r['section_method'] == 'ordered_cues' and 'ambiguous_section_boundaries' not in r['quality_flags']),
    ('ambiguous', 2, lambda r: 'ambiguous_section_boundaries' in r['quality_flags']),
    ('missing_sources', 1, lambda r: r['section_diagnostics']['references_boundary'] == 'missing'),
    ('inferred_sources', 1, lambda r: r['section_diagnostics']['references_boundary'] == 'mla_pattern'),
    ('converted_doc', 2, lambda r: r['source'] == 'converted_doc'),
]
for category, count, predicate in groups:
    found = 0
    for record in sorted(rows, key=lambda r: r['paper_id']):
        if record['paper_id'] in selected or record['source'] == 'pdf_ocr' or not predicate(record):
            continue
        selected[record['paper_id']] = (category, record)
        found += 1
        if found == count:
            break
report = []
for pid, (category, record) in selected.items():
    source = Path('data/word') / (pid + '.docx')
    if not source.exists():
        source = out / 'conversions' / (pid + '.docx')
    original, _ = extract_docx(source)
    text, _ = redactor.redact(original, pid)
    assert digest(text.encode('utf-8')) == record['text_sha256'], f'Extraction changed: {pid}'
    sections, method, diagnostics = split_sections(text)
    assert sections == record['sections'], f'Section mismatch: {pid}'
    assert diagnostics['model_text'] == record['model_text'], f'Model text mismatch: {pid}'
    boundaries = diagnostics['boundaries']
    assert [b['section'] for b in boundaries] == ['introduction', 'national', 'international', 'resolutions']
    assert all(a['end'] <= b['start'] for a, b in zip(boundaries, boundaries[1:]))
    if diagnostics['references_offset'] is not None:
        assert all(b['end'] <= diagnostics['references_offset'] for b in boundaries)
    report.append(dict(paper_id=pid, sample_group=category, extraction_matches_word=True,
                       ordered_boundaries=True, references_boundary=diagnostics['references_boundary'],
                       check_scope='Word/XML structural checks; not semantic gold-label validation'))
write_csv(out / 'section_sample_check.csv', report, list(report[0]))
print(f'{len(report)} stratified Word/XML structural checks passed.')
