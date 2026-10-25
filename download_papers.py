"""Download only selected paper keys through R2's S3-compatible API.

The MCP connector currently decodes binary responses as text. This script keeps
the original bytes. Credentials are read from the environment and never logged.
"""
import argparse
import hashlib
import os
import re
import sys
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from xml.etree import ElementTree

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from pypdf import PdfReader

from papergrader import read_csv, write_csv


class InvalidPaperFile(ValueError):
    """A safe, actionable file validation code, without document content."""


def selection(data, path_field='file_path'):
    labels = {r['paper_id']: r for r in read_csv(data / 'labels.csv')}
    papers = read_csv(Path('data/papers.csv'))
    return [r for r in papers if r['paper_id'] in labels
            and int(labels[r['paper_id']]['n_grades']) >= 2 and r.get(path_field, '').strip()]


def check_pdf(content):
    if not content:
        raise InvalidPaperFile('empty_object')
    if not content.startswith(b'%PDF-'):
        if content.lstrip()[:32].lower().startswith((b'<!doctype html', b'<html')):
            raise InvalidPaperFile('html_instead_of_pdf')
        raise InvalidPaperFile('not_a_pdf')
    if len(PdfReader(BytesIO(content)).pages) < 1:
        raise InvalidPaperFile('pdf_has_no_pages')


def check_word(content, suffix):
    if not content:
        raise InvalidPaperFile('empty_object')
    if suffix == '.doc':
        if not content.startswith(bytes.fromhex('D0CF11E0A1B11AE1')):
            raise InvalidPaperFile('not_legacy_word_container')
        # OLE signature only: legacy Word still requires conversion for extraction.
        return
    if suffix != '.docx':
        raise InvalidPaperFile('unsupported_word_extension')
    try:
        with ZipFile(BytesIO(content)) as archive:
            if '[Content_Types].xml' not in archive.namelist():
                raise InvalidPaperFile('not_docx_package')
            if archive.getinfo('word/document.xml').file_size > 50_000_000:
                raise InvalidPaperFile('word_xml_too_large')
            root = ElementTree.fromstring(archive.read('word/document.xml'))
            if root.tag not in (
                    '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}document',
                    '{http://purl.oclc.org/ooxml/wordprocessingml/main}document'):
                raise InvalidPaperFile('invalid_word_document')
    except (BadZipFile, KeyError, ElementTree.ParseError):
        raise InvalidPaperFile('invalid_docx_package') from None


def make_client(account_id):
    access_key = os.environ.get('R2_ACCESS_KEY_ID', '').strip()
    secret_key = os.environ.get('R2_SECRET_ACCESS_KEY', '').strip()
    if not access_key or not secret_key:
        raise ValueError('Set R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY from an R2 '
                         'Object Read only token scoped to this bucket. '
                         'CLOUDFLARE_API_TOKEN is not used; do not paste secrets into chat.')
    return boto3.client(
        's3', endpoint_url=f'https://{account_id}.r2.cloudflarestorage.com',
        aws_access_key_id=access_key, aws_secret_access_key=secret_key,
        aws_session_token=os.environ.get('R2_SESSION_TOKEN') or None,
        region_name='auto',
        config=Config(signature_version='s3v4', s3={'addressing_style': 'path'},
                      retries={'total_max_attempts': 3, 'mode': 'standard'},
                      connect_timeout=10, read_timeout=60))


def auth_failure(exc):
    return (exc.response.get('ResponseMetadata', {}).get('HTTPStatusCode') in (401, 403)
            or exc.response.get('Error', {}).get('Code') in (
                'AccessDenied', 'InvalidAccessKeyId', 'SignatureDoesNotMatch',
                'ExpiredToken', 'InvalidToken', 'RequestTimeTooSkewed'))


def fetch_pdf(client, bucket, key):
    # Small position papers: one GET, no bucket-wide listing or permission probe.
    with client.get_object(Bucket=bucket, Key=key)['Body'] as body:
        return body.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--account-id', default=os.environ.get('CLOUDFLARE_ACCOUNT_ID'))
    parser.add_argument('--bucket', default='aubmunc-private')
    parser.add_argument('--labels-dir', type=Path, default=Path('artifacts/prepared'))
    parser.add_argument('--format', choices=['pdf', 'word'], default='pdf')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--manifest-only', action='store_true')
    args = parser.parse_args()
    word_mode = args.format == 'word'
    path_field = 'word_path' if word_mode else 'file_path'
    args.output = args.output or Path('data/word' if word_mode else 'data/pdfs')
    manifest_path = Path('data/word_download_manifest.csv' if word_mode else 'data/download_manifest.csv')
    results_path = Path('data/word_download_results.csv' if word_mode else 'data/download_results.csv')
    rows = selection(args.labels_dir, path_field)
    write_csv(manifest_path, rows,
              ['paper_id', 'committee', 'file_path', 'word_path', 'n_grades'])
    print(f'Selected {len(rows)} papers with at least two usable grades and a {args.format} path.')
    if args.manifest_only:
        return
    if not args.account_id or not re.fullmatch(r'[a-fA-F0-9]{32}', args.account_id):
        parser.error('Set CLOUDFLARE_ACCOUNT_ID to the 32-character Cloudflare account ID.')
    try:
        client = make_client(args.account_id)
    except ValueError as exc:
        parser.error(str(exc))
    args.output.mkdir(parents=True, exist_ok=True)
    report = []
    stopped = False
    for row in rows:
        pid, key = row['paper_id'], row[path_field]
        if not re.fullmatch(r'P[0-9]+', pid) or not key.startswith('papers/') or '..' in key.split('/'):
            raise ValueError('Unsafe manifest entry')
        suffix = Path(key).suffix.lower() if word_mode else '.pdf'
        if word_mode and suffix not in ('.doc', '.docx'):
            raise ValueError('Unsupported Word file extension in manifest')
        validate = (lambda content: check_word(content, suffix)) if word_mode else check_pdf
        dest = args.output / f'{pid}{suffix}'
        status, content = 'downloaded', None
        try:
            if dest.exists():
                content = dest.read_bytes()
                validate(content)
                status = 'verified_existing'
            else:
                content = fetch_pdf(client, args.bucket, key)
                validate(content)
                partial = dest.with_suffix('.part')
                partial.write_bytes(content)
                partial.replace(dest)
            report.append(dict(paper_id=pid, status=status, bytes=len(content),
                               sha256=hashlib.sha256(content).hexdigest()))
        except InvalidPaperFile as exc:
            report.append(dict(paper_id=pid, status=str(exc), bytes='', sha256=''))
        except ClientError as exc:
            # Never print raw SDK exceptions: they include object keys or URLs.
            code = exc.response.get('ResponseMetadata', {}).get('HTTPStatusCode', 'unknown')
            status = f'http_{code}'
            stopped = auth_failure(exc)
            report.append(dict(paper_id=pid, status=status, bytes='', sha256=''))
            if stopped:
                print('Authentication/authorization failed. Stopping immediately. Check the R2 '
                      'Access Key ID, Secret Access Key, account ID, bucket scope, expiry, '
                      'and local clock. No further papers will be requested.', file=sys.stderr)
        except BotoCoreError:
            status = 'connection_or_sdk_error'
            stopped = True
            report.append(dict(paper_id=pid, status=status, bytes='', sha256=''))
            print('Connection/SDK failure. Stopping; rerun to resume.', file=sys.stderr)
        except Exception as exc:
            status = type(exc).__name__
            report.append(dict(paper_id=pid, status=status, bytes='', sha256=''))
        write_csv(results_path, report, ['paper_id', 'status', 'bytes', 'sha256'])
        print(f'{pid}: {report[-1]["status"]}')
        if stopped:
            break
    failures = sum(r['status'] not in ('downloaded', 'verified_existing') for r in report)
    print(f'Finished: {len(report) - failures} verified, {failures} failed, '
          f'{len(rows) - len(report)} not attempted.')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
