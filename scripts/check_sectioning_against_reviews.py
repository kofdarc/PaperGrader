"""Score the local section splitter against human corrections and Gemini paragraph splits.

Human corrections are the reference: each one is re-split from the text the
reviewer started from. Gemini splits are a second, weaker reference.

  python scripts/check_sectioning_against_reviews.py [--show]
"""
import argparse
import difflib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gemini_review import SECTIONS, VERSION, strip_headings  # noqa: E402
from sectioning import split_ordered  # noqa: E402

DATASET = Path(__file__).resolve().parents[1] / 'artifacts/dataset'


def clean(text, section):
    return re.sub(r'\s+', ' ', strip_headings(text or '', section == 'references')).strip()


def matches(a, b, section):
    a, b = clean(a, section), clean(b, section)
    # Reviewers also fix OCR spacing and small typos, so allow near-identical text.
    return a == b or difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= .97


def score(name, cases, show):
    good = 0
    for pid, text, reference in cases:
        sections, method, _ = split_ordered(text)
        wrong = [s for s in SECTIONS if not matches(sections[s], reference[s], s)]
        good += not wrong
        if wrong and show:
            print(f'  {name} {pid} ({method}) differs in: {", ".join(wrong)}')
    print(f'{name}: {good}/{len(cases)} papers fully match')
    return good


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--show', action='store_true', help='List each paper that does not match')
    args = parser.parse_args()
    records = {r['paper_id']: r for r in
               (json.loads(line) for line in (DATASET / 'candidates.jsonl').read_text(encoding='utf-8').splitlines())}
    corrections = json.loads((DATASET / 'manual_corrections.json').read_text(encoding='utf-8'))
    started_from = {}
    for line in (DATASET / 'review_history.jsonl').read_text(encoding='utf-8').splitlines():
        entry = json.loads(line)
        if entry.get('previous_record') and entry['paper_id'] not in started_from:
            started_from[entry['paper_id']] = entry['previous_record']['text']
    human = [(pid, started_from[pid], c['sections']) for pid, c in sorted(corrections.items()) if pid in started_from]
    gemini = []
    for path in sorted((DATASET / 'gemini_reviews').glob('P*.json')):
        saved = json.loads(path.read_text(encoding='utf-8'))
        result = saved.get('result', {})
        record = records.get(saved['paper_id'])
        if (saved.get('prompt_version') != VERSION or not record or saved['paper_id'] in corrections or
                record['text_sha256'] != saved['text_sha256'] or not result.get('split', {}).get('structure_ok')):
            continue
        reference = result['corrected_sections'] or record['sections']
        gemini.append((saved['paper_id'], record['text'], reference))
    score('Human corrections', human, args.show)
    score('Gemini splits', gemini, args.show)


if __name__ == '__main__':
    main()
