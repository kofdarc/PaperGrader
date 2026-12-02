"""Copy missing BEYMUN position papers from R2 to a Google Drive folder.

Run in hosted Colab or another cloud Python runtime. In hosted Colab, run
`%pip install boto3 psycopg2-binary google-api-python-client`, then
`from google.colab import auth; auth.authenticate_user()` using the Google
account with access to Tech Drive. Other cloud runners can install the same
packages and use Google Application Default Credentials with the Drive scope.

Provide DATABASE_URL, R2_ENDPOINT_URL, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY,
and R2_PRIVATE_BUCKET_NAME as runtime secrets or environment variables. Set
R2_BUCKET_NAME only if older papers can also be in the public bucket. Colab
Secrets with the same names work directly. Use a read-only database role and
R2 credentials with object read access.

Pass the existing position-paper folder's URL or ID as --folder. In Colab,
preview with `%run scripts/backfill_position_papers_to_drive.py --folder FOLDER_URL`
from the repository checkout in the hosted runtime, then repeat with --apply
to copy. Use `%run` to make Colab Secrets available to the script. In another
cloud runtime, use `python` in place of `%run`. Run one writer at a time because
Google Drive allows duplicate names. The default year is 2026. Files are compared
by committee folder and the existing export notebook's filename convention.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
import hashlib
import os
from pathlib import PurePosixPath
import re
import sys
from tempfile import TemporaryFile


FOLDER_MIME = 'application/vnd.google-apps.folder'
MIME_TYPES = {
    '.pdf': 'application/pdf',
    '.doc': 'application/msword',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
}
DRIVE_SCOPE = 'https://www.googleapis.com/auth/drive'
CHUNK_SIZE = 8 * 1024 * 1024

SQL = '''
WITH final_seat AS (
    SELECT s.delegate_id, s.committee_id, s.country_id, s.rep_name
    FROM delegate_allocation_seat s
    JOIN event e ON e.id = s.event_id
    WHERE e.year = %(year)s AND e.classification = 'final'
)
SELECT DISTINCT d.id, d.first_name, d.last_name,
       COALESCE(c.name, c2.name), COALESCE(co.name, co2.name), fs.rep_name,
       d.position_paper_pdf_file, d.position_paper_word_file
FROM delegate d
LEFT JOIN final_seat fs ON fs.delegate_id = d.id
LEFT JOIN committee c ON c.id = fs.committee_id
LEFT JOIN country co ON co.id = fs.country_id
LEFT JOIN committee c2 ON c2.id = d.committee_id
LEFT JOIN country co2 ON co2.id = d.country_id
WHERE d.year = %(year)s
  AND (d.position_paper_pdf_file IS NOT NULL OR d.position_paper_word_file IS NOT NULL)
ORDER BY d.id
'''


def secret(name, required=True):
    value = os.environ.get(name)
    if not value and os.environ.get('COLAB_RELEASE_TAG'):
        from IPython import get_ipython

        if getattr(get_ipython(), 'kernel', None) is not None:
            from google.colab import userdata

            try:
                value = userdata.get(name)
            except (userdata.SecretNotFoundError, userdata.NotebookAccessError):
                pass
    if required and not value:
        raise RuntimeError(f'Missing cloud secret {name}.')
    return value


def clean(value):
    value = re.sub(r'[\\/:*?"<>|]+', '-', str(value or '')).strip()
    return re.sub(r'\s+', ' ', value)[:120] or 'Unknown'


def paper_jobs(rows):
    jobs = defaultdict(dict)
    delegates = set()
    for did, first, last, committee, country, rep, pdf, word in rows:
        if did in delegates:
            raise RuntimeError(f'Ambiguous final seat for delegate {did}.')
        delegates.add(did)
        folder = clean(committee or 'No committee')
        stem = f'{clean(rep or country)} - {clean(first)} {clean(last)} ({did})'
        for key, extensions in ((pdf, {'.pdf'}), (word, {'.doc', '.docx'})):
            if not key or not key.strip():
                continue
            ext = PurePosixPath(key).suffix.lower()
            if ext not in extensions:
                raise RuntimeError(f'Unexpected paper extension for delegate {did}.')
            jobs[folder][stem + ext] = (did, key, MIME_TYPES[ext])
    return jobs


def children(files, folder_id, drive_id):
    options = dict(q=f"'{folder_id}' in parents and trashed = false",
                   fields='nextPageToken,incompleteSearch,files(id,name,mimeType,size)',
                   pageSize=100, supportsAllDrives=True, includeItemsFromAllDrives=True)
    if drive_id:
        options.update(corpora='drive', driveId=drive_id)
    items = defaultdict(list)
    while True:
        page = files.list(**options).execute(num_retries=4)
        if page.get('incompleteSearch'):
            raise RuntimeError('Google Drive returned an incomplete folder listing.')
        for entry in page.get('files', []):
            items[entry['name']].append(entry)
        if not page.get('nextPageToken'):
            return items
        options['pageToken'] = page['nextPageToken']


def plan(files, root, jobs):
    folders = children(files, root['id'], root.get('driveId'))
    pending = []
    present = 0
    conflicts = 0
    for committee, papers in sorted(jobs.items()):
        matches = folders.get(committee, [])
        if matches and (len(matches) != 1 or matches[0]['mimeType'] != FOLDER_MIME):
            raise RuntimeError(f'Ambiguous destination for committee {committee!r}.')
        folder_id = matches[0]['id'] if matches else None
        existing = children(files, folder_id, root.get('driveId')) if folder_id else {}
        for name, (did, key, mime) in papers.items():
            if name in existing:
                if any(int(item.get('size') or 0) > 0 for item in existing[name]):
                    present += 1
                else:
                    print(f'Delegate {did} ({PurePosixPath(key).suffix}): existing Drive item has no file bytes.')
                    conflicts += 1
            else:
                pending.append((committee, folder_id, name, did, key, mime))
    return present, pending, conflicts


def source_object(client, buckets, key):
    from botocore.exceptions import ClientError

    for bucket in buckets:
        try:
            return client.get_object(Bucket=bucket, Key=key)
        except ClientError as exc:
            if exc.response.get('Error', {}).get('Code') not in {'404', 'NoSuchKey', 'NotFound'}:
                raise
    return None


def copy_missing(files, root_id, client, buckets, pending, show_progress=True):
    from googleapiclient.http import MediaIoBaseUpload

    counters = Counter()
    new_folders = {}
    for committee, folder_id, name, did, key, mime in pending:
        obj = source_object(client, buckets, key)
        if obj is None:
            print(f'Delegate {did} ({PurePosixPath(key).suffix}): missing in R2.')
            counters['missing in R2'] += 1
            continue
        with closing(obj['Body']) as source, TemporaryFile() as paper:
            digest = hashlib.md5(usedforsecurity=False)
            for chunk in source.iter_chunks(chunk_size=CHUNK_SIZE):
                paper.write(chunk)
                digest.update(chunk)
            size = paper.tell()
            if not size or size != obj['ContentLength']:
                print(f'Delegate {did} ({PurePosixPath(key).suffix}): empty or incomplete R2 object.')
                counters['invalid R2 object'] += 1
                continue

            if not folder_id:
                if committee not in new_folders:
                    folder = files.create(
                        body={'name': committee, 'parents': [root_id], 'mimeType': FOLDER_MIME},
                        supportsAllDrives=True, fields='id',
                    ).execute()
                    new_folders[committee] = folder['id']
                folder_id = new_folders[committee]

            paper.seek(0)
            media = MediaIoBaseUpload(paper, mimetype=mime, chunksize=CHUNK_SIZE, resumable=True)
            request = files.create(body={'name': name, 'parents': [folder_id]},
                                   media_body=media, supportsAllDrives=True,
                                   fields='id,size,md5Checksum')
            saved = None
            while saved is None:
                _, saved = request.next_chunk(num_retries=4)
            if int(saved.get('size') or 0) != size or saved.get('md5Checksum') != digest.hexdigest():
                raise RuntimeError(f'Drive checksum or size differs for delegate {did}.')
            counters['copied'] += 1
            if show_progress and counters['copied'] % 25 == 0:
                print(f"Copied {counters['copied']} files so far.", flush=True)
    return counters


def copy_committees(make_files, root_id, client, buckets, pending, workers):
    committees = defaultdict(list)
    for job in pending:
        committees[job[0]].append(job)

    def copy_committee(jobs):
        # The Drive client owns an HTTP transport that cannot be shared between threads.
        files = make_files()
        try:
            return copy_missing(files, root_id, client, buckets, jobs, show_progress=False)
        finally:
            files.close()

    counts = Counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(copy_committee, jobs): committee
                   for committee, jobs in committees.items()}
        for future in as_completed(futures):
            counts.update(future.result())
            print(f"Finished {futures[future]}. Copied {counts['copied']} files so far.", flush=True)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', required=True, help='Existing Tech Google Drive folder URL or ID')
    parser.add_argument('--year', type=int, default=2026)
    parser.add_argument('--apply', action='store_true', help='Upload. Default is a read-only preview.')
    parser.add_argument('--workers', type=int, default=1, help='Committees to copy concurrently.')
    args = parser.parse_args()
    if sys.platform == 'darwin':
        parser.error('Run this script in hosted Colab or another cloud runtime.')
    if args.workers < 1:
        parser.error('--workers must be positive.')
    folder_id = args.folder
    folder_url = re.fullmatch(r'https://drive\.google\.com/drive/(?:u/\d+/)?folders/'
                              r'([\w-]+)/?(?:[?#].*)?', args.folder, flags=re.ASCII)
    if folder_url:
        folder_id = folder_url.group(1)
    if not re.fullmatch(r'[\w-]+', folder_id, flags=re.ASCII) or folder_id == 'root':
        parser.error('--folder must identify the exact destination folder.')

    import boto3
    from botocore.config import Config
    import google.auth
    from googleapiclient.discovery import build
    import psycopg2

    def make_files():
        credentials, _ = google.auth.default(scopes=[DRIVE_SCOPE])
        return build('drive', 'v3', credentials=credentials).files()

    files = make_files()
    root = files.get(fileId=folder_id, supportsAllDrives=True,
                     fields='id,name,webViewLink,mimeType,driveId,trashed,capabilities(canAddChildren)',
                     ).execute(num_retries=4)
    if root.get('trashed') or root['mimeType'] != FOLDER_MIME:
        raise RuntimeError('The destination must be an active Drive folder.')
    print(f"Destination: {root['name']} ({root.get('webViewLink') or root['id']})")
    if args.apply and not root.get('capabilities', {}).get('canAddChildren'):
        raise RuntimeError('The cloud Google account cannot add files to the destination.')

    with closing(psycopg2.connect(secret('DATABASE_URL'), connect_timeout=15,
                                  sslmode='require')) as conn:
        conn.set_session(readonly=True)
        with conn.cursor() as cursor:
            cursor.execute(SQL, {'year': args.year})
            jobs = paper_jobs(cursor)

    present, pending, conflicts = plan(files, root, jobs)
    print(f'{args.year}: {present} already present, {len(pending)} missing in Drive, '
          f'{conflicts} Drive conflicts.')
    if not args.apply or not pending:
        return int(bool(conflicts))

    client = boto3.client('s3', endpoint_url=secret('R2_ENDPOINT_URL'), region_name='auto',
                          aws_access_key_id=secret('R2_ACCESS_KEY_ID'),
                          aws_secret_access_key=secret('R2_SECRET_ACCESS_KEY'),
                          config=Config(signature_version='s3v4',
                                        s3={'addressing_style': 'path'},
                                        max_pool_connections=max(10, args.workers),
                                        retries={'mode': 'standard', 'total_max_attempts': 5}))
    buckets = list(dict.fromkeys(filter(None, (secret('R2_PRIVATE_BUCKET_NAME'),
                                               secret('R2_BUCKET_NAME', required=False)))))
    if args.workers == 1:
        counts = copy_missing(files, root['id'], client, buckets, pending)
    else:
        counts = copy_committees(make_files, root['id'], client, buckets, pending, args.workers)
    print(f"Copied {counts['copied']}; missing in R2 {counts['missing in R2']}; "
          f"invalid R2 objects {counts['invalid R2 object']}.")
    return int(bool(conflicts) or counts['copied'] != len(pending))


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        sys.exit(str(exc))
    except Exception as exc:
        # API exceptions may include object keys or URLs with sensitive parameters.
        response = getattr(exc, 'response', {})
        status = getattr(getattr(exc, 'resp', None), 'status', None)
        if status is None and isinstance(response, dict):
            status = response.get('ResponseMetadata', {}).get('HTTPStatusCode')
        sys.exit(f'Transfer stopped ({type(exc).__name__}, HTTP status {status or "unavailable"}).')
