"""Local, reproducible data preparation for PaperGrader."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

CRITERIA = ['crit1_intro', 'crit2_national', 'crit3_international',
            'crit4_resolutions', 'crit5_format']
DEFAULT_MAX = [15, 20, 20, 40, 5]
OVERRIDES = {'International Criminal Court': [15, 25, 35, 20, 5]}


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, columns):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def inspect(grades, papers):
    issues, valid = [], []
    lookup = {p['paper_id']: p for p in papers}
    counts, seen = Counter(), set()
    def issue(kind, paper='', grader='', detail=''):
        issues.append(dict(kind=kind, paper_id=paper, grader_id=grader, detail=detail))
    if len(lookup) != len(papers):
        raise ValueError('Duplicate paper IDs: resolve before preparing labels')
    for row in grades:
        pid, gid = row['paper_id'], row['grader_id']
        counts[pid] += 1
        bad = False
        if pid not in lookup or lookup[pid]['committee'] != row['committee']:
            issue('paper_join_mismatch', pid, gid)
            bad = True
        if (pid, gid) in seen:
            raise ValueError(f'Duplicate paper/grader pair: {pid}, {gid}')
        seen.add((pid, gid))
        if not gid or gid != gid.strip():
            issue('grader_id_invalid', pid, gid)
            bad = True
        values = []
        for key, maximum in zip(CRITERIA, OVERRIDES.get(row['committee'], DEFAULT_MAX)):
            try:
                value = float(row[key])
            except (ValueError, TypeError):
                value = float('nan')
            values.append(value)
            if not np.isfinite(value) or not 0 <= value <= maximum:
                issue('score_out_of_range', pid, gid, f'{key}: {value}; max={maximum}')
                bad = True
        try:
            total = float(row['total'])
        except (ValueError, TypeError):
            total = float('nan')
        if not np.isfinite(total) or not np.isclose(sum(values), total):
            issue('total_mismatch', pid, gid)
            bad = True
        if all(v == 0 for v in values):
            issue('all_zero', pid, gid)
        if not bad:
            valid.append((row, values))
    for pid, row in lookup.items():
        if not counts[pid]:
            issue('no_grades', pid)
        if counts[pid] != int(row['n_grades']):
            issue('grade_count_mismatch', pid)
        if not row['file_path'].strip():
            issue('missing_pdf_path', pid)
    aliases = defaultdict(set)
    for row in grades:
        aliases[row['grader_id'].strip().casefold()].add(row['grader_id'])
    for ids in aliases.values():
        if len(ids) > 1:
            issue('grader_alias_candidates', detail=', '.join(sorted(ids)))
    return issues, valid


def fit_offsets(records):
    """Least squares paper + grader effects with sum(grader offsets)=0.

    Connected components must be reported: offsets cannot bridge components.
    """
    pids = sorted({r['paper_id'] for r, _ in records})
    gids = sorted({r['grader_id'] for r, _ in records})
    pi, gi = {p: i for i, p in enumerate(pids)}, {g: i for i, g in enumerate(gids)}
    x = np.zeros((len(records), len(pids) + len(gids)))
    graph = defaultdict(set)
    for i, (row, _) in enumerate(records):
        p, g = pi[row['paper_id']], len(pids) + gi[row['grader_id']]
        x[i, p] = x[i, g] = 1
        graph[p].add(g)
        graph[g].add(p)
    unseen, components = set(graph), []
    while unseen:
        stack, component = [min(unseen)], set()
        while stack:
            node = stack.pop()
            if node in component:
                continue
            component.add(node)
            unseen.discard(node)
            stack.extend(graph[node] - component)
        components.append(component)
    # One constraint per component makes the solution identifiable locally.
    constraints = np.zeros((len(components), x.shape[1]))
    for i, component in enumerate(components):
        for node in component:
            if node >= len(pids):
                constraints[i, node] = 1
    y = np.array([v for _, v in records])
    normal = x.T @ x
    kkt = np.block([[normal, constraints.T],
                    [constraints, np.zeros((len(components), len(components)))]])
    rhs = np.vstack([x.T @ y, np.zeros((len(components), len(CRITERIA)))])
    fitted = np.linalg.solve(kkt, rhs)[:x.shape[1]]
    component_ids = {node: i + 1 for i, c in enumerate(components) for node in c}
    return pids, gids, fitted, component_ids, len(components)


def prepare(args):
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    grades, papers = read_csv(Path(args.data) / 'grades.csv'), read_csv(Path(args.data) / 'papers.csv')
    issues, valid = inspect(grades, papers)
    write_csv(out / 'issues.csv', issues, ['kind', 'paper_id', 'grader_id', 'detail'])
    selected = [(r, v) for r, v in valid if args.keep_zero or any(v)]
    groups = defaultdict(list)
    for r, v in selected:
        groups[r['committee']].append((r, v))
    labels, offsets, diagnostics = [], [], []
    for committee, records in sorted(groups.items()):
        pids, gids, fitted, components, n_components = fit_offsets(records)
        diagnostics.append(dict(committee=committee, components=n_components,
                                comparable_across_committee=n_components == 1))
        counts = Counter(r['paper_id'] for r, _ in records)
        for i, pid in enumerate(pids):
            n = counts[pid]
            # Fixed pseudo-count; sensitivity must be evaluated before model selection.
            weight = n / (n + args.prior_strength)
            component = components[i]
            peers = [j for j in range(len(pids)) if components[j] == component]
            mean = fitted[peers].mean(axis=0)
            target = mean + weight * (fitted[i] - mean)
            labels.append(dict(paper_id=pid, committee=committee, component=component,
                               n_grades=n, weight=weight,
                               **dict(zip(CRITERIA, target)), total=float(target.sum())))
        for j, gid in enumerate(gids):
            offsets.append(dict(committee=committee, grader_id=gid,
                                component=components[len(pids) + j],
                                **dict(zip(CRITERIA, fitted[len(pids) + j]))))
    write_csv(out / 'labels.csv', labels, ['paper_id', 'committee', 'component', 'n_grades', 'weight'] + CRITERIA + ['total'])
    write_csv(out / 'grader_offsets.csv', offsets, ['committee', 'grader_id', 'component'] + CRITERIA)
    summary = dict(papers=len(papers), raw_grades=len(grades), valid_grades=len(valid),
                   retained_grades=len(selected), labeled_papers=len(labels),
                   keep_zero=args.keep_zero, prior_strength=args.prior_strength,
                   issues=dict(Counter(i['kind'] for i in issues)), committees=diagnostics)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in summary.items() if k != 'committees'}, indent=2))


def extract(args):
    from pypdf import PdfReader
    root, out = Path(args.pdf_dir).resolve(), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    report = []
    for row in read_csv(Path(args.data) / 'papers.csv'):
        pid = row['paper_id']
        if not pid.isalnum():
            raise ValueError('Unsafe paper ID')
        # Only anonymous filenames are accepted; bucket paths never become output names.
        source = root / f'{pid}.pdf'
        status, pages, chars = 'missing', 0, 0
        try:
            if source.is_file():
                reader = PdfReader(source)
                pages = len(reader.pages)
                text = '\n\n'.join(p.extract_text() or '' for p in reader.pages)
                chars = len(text.strip())
                status = 'extracted_needs_privacy_review' if chars else 'needs_ocr'
                (out / f'{pid}.txt').write_text(text, encoding='utf-8')
        except Exception as exc:
            status = f'error:{type(exc).__name__}'
        report.append(dict(paper_id=pid, status=status, pages=pages, characters=chars))
    write_csv(out / 'extraction.csv', report, ['paper_id', 'status', 'pages', 'characters'])
    print(dict(Counter(r['status'] for r in report)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('prepare')
    p.add_argument('--data', default='data')
    p.add_argument('--output', default='artifacts/prepared')
    p.add_argument('--keep-zero', action='store_true')
    p.add_argument('--prior-strength', type=float, default=1.0)
    p.set_defaults(func=prepare)
    p = sub.add_parser('extract')
    p.add_argument('--data', default='data')
    p.add_argument('--pdf-dir', default='data/pdfs')
    p.add_argument('--output', default='artifacts/text')
    p.set_defaults(func=extract)
    args = parser.parse_args()
    if getattr(args, 'prior_strength', 0) < 0:
        parser.error('--prior-strength must be nonnegative')
    args.func(args)


if __name__ == '__main__':
    main()
