"""Download only the selected paper keys through Cloudflare's authenticated REST API.

The MCP connector currently decodes binary responses as text. This script keeps
the original bytes. Credentials are read from the environment and never logged.
"""
import argparse
import csv
import hashlib
import os
import re
import time
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from pypdf import PdfReader

from papergrader import read_csv, write_csv


def selection(data):
    labels = {r['paper_id']: r for r in read_csv(data / 'labels.csv')}
    papers = read_csv(Path('data/papers.csv'))
    return [r for r in papers if r['paper_id'] in labels
            and int(labels[r['paper_id']]['n_grades']) >= 2 and r['file_path'].strip()]


def check_pdf(content):
    if not content.startswith(b'%PDF-'):
        raise ValueError('Response is not a PDF')
    if len(PdfReader(BytesIO(content)).pages) < 1:
        raise ValueError('PDF has no pages')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--account-id', default=os.environ.get('CLOUDFLARE_ACCOUNT_ID'))
    parser.add_argument('--bucket', default='aubmunc-private')
    parser.add_argument('--labels-dir', type=Path, default=Path('artifacts/prepared'))
    parser.add_argument('--output', type=Path, default=Path('data/pdfs'))
    parser.add_argument('--manifest-only', action='store_true')
    args = parser.parse_args()
    rows = selection(args.labels_dir)
    write_csv(Path('data/download_manifest.csv'), rows,
              ['paper_id', 'committee', 'file_path', 'n_grades'])
    print(f'Selected {len(rows)} papers with at least two usable grades and a PDF path.')
    if args.manifest_only:
        return
    token = os.environ.get('CLOUDFLARE_API_TOKEN')
    if not token or not args.account_id:
        parser.error('Set CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID locally; do not paste credentials into chat.')
    if not re.fullmatch(r'[a-fA-F0-9]{32}', args.account_id):
        parser.error('Invalid account ID')
    args.output.mkdir(parents=True, exist_ok=True)
    report = []
    for row in rows:
        pid, key = row['paper_id'], row['file_path']
        if not re.fullmatch(r'P[0-9]+', pid) or not key.startswith('papers/') or '..' in key.split('/'):
            raise ValueError('Unsafe manifest entry')
        dest = args.output / f'{pid}.pdf'
        status, content = 'downloaded', None
        try:
            if dest.exists():
                content = dest.read_bytes()
                check_pdf(content)
                status = 'verified_existing'
            else:
                url = (f'https://api.cloudflare.com/client/v4/accounts/{args.account_id}'
                       f'/r2/buckets/{quote(args.bucket, safe="")}/objects/{quote(key, safe="/")}')
                for attempt in range(3):
                    try:
                        request = Request(url, headers={'Authorization': f'Bearer {token}'})
                        with urlopen(request, timeout=60) as response:
                            content = response.read()
                        break
                    except HTTPError as exc:
                        if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                            raise
                        time.sleep(2 ** attempt)
                check_pdf(content)
                partial = dest.with_suffix('.part')
                partial.write_bytes(content)
                partial.replace(dest)
            report.append(dict(paper_id=pid, status=status, bytes=len(content),
                               sha256=hashlib.sha256(content).hexdigest()))
        except Exception as exc:
            # No URLs or error bodies: they may contain identifying keys.
            status = f'http_{exc.code}' if isinstance(exc, HTTPError) else type(exc).__name__
            report.append(dict(paper_id=pid, status=status, bytes='', sha256=''))
        write_csv(Path('data/download_results.csv'), report, ['paper_id', 'status', 'bytes', 'sha256'])
        print(f'{pid}: {report[-1]["status"]}')
    failures = sum(r['status'] not in ('downloaded', 'verified_existing') for r in report)
    print(f'Finished: {len(report) - failures} verified, {failures} failed.')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
