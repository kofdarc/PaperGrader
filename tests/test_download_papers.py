import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from zipfile import ZipFile

from botocore.exceptions import ClientError
from pypdf import PdfWriter

import download_papers as downloader


class DownloadTests(unittest.TestCase):
    def test_word_validation_checks_actual_package(self):
        valid = io.BytesIO()
        with ZipFile(valid, 'w') as archive:
            archive.writestr('[Content_Types].xml', '<Types/>')
            archive.writestr('word/document.xml',
                             '<document xmlns="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
        downloader.check_word(valid.getvalue(), '.docx')
        with self.assertRaises(downloader.InvalidPaperFile):
            downloader.check_word(b'<html>not Word</html>', '.docx')
        # A genuine legacy Word container is still refused: only .docx is accepted.
        with self.assertRaisesRegex(downloader.InvalidPaperFile, 'legacy_doc_not_accepted'):
            downloader.check_word(bytes.fromhex('D0CF11E0A1B11AE1') + b'rest', '.doc')

    def test_invalid_source_files_have_actionable_status(self):
        for content, expected in [(b'', 'empty_object'),
                                  (b'<!DOCTYPE html><html></html>', 'html_instead_of_pdf')]:
            with self.subTest(expected=expected), self.assertRaisesRegex(
                    downloader.InvalidPaperFile, expected):
                downloader.check_pdf(content)

    def test_auth_failure_stops_before_second_paper(self):
        rows = [dict(paper_id=f'P000{i}', file_path=f'papers/private-{i}.pdf')
                for i in (1, 2)]
        client = MagicMock()
        client.get_object.side_effect = ClientError(
            {'Error': {'Code': 'AccessDenied', 'Message': 'secret-key-must-not-appear'},
             'ResponseMetadata': {'HTTPStatusCode': 403}}, 'GetObject')
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(downloader, 'selection', return_value=rows), \
                patch.object(downloader, 'make_client', return_value=client), \
                patch.object(downloader, 'write_csv'), \
                patch('sys.argv', ['download_papers.py', '--account-id', 'a' * 32,
                                   '--output', tmp]), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            with self.assertRaises(SystemExit) as result:
                downloader.main()
            self.assertEqual(result.exception.code, 1)
            self.assertEqual(list(Path(tmp).glob('*.pdf')), [])
        self.assertEqual(client.get_object.call_count, 1)
        self.assertIn('Stopping immediately', output.getvalue())
        self.assertNotIn('secret-key-must-not-appear', output.getvalue())
        self.assertNotIn('private-1', output.getvalue())

    def test_binary_pdf_is_preserved_and_stream_closed(self):
        pdf = io.BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        writer.write(pdf)
        original = pdf.getvalue()
        body = io.BytesIO(original)
        client = MagicMock()
        client.get_object.return_value = {'Body': body}
        actual = downloader.fetch_pdf(client, 'aubmunc-private', 'papers/exact.pdf')
        self.assertEqual(original, actual)
        downloader.check_pdf(actual)
        self.assertTrue(body.closed)
        client.get_object.assert_called_once_with(Bucket='aubmunc-private', Key='papers/exact.pdf')

    def test_client_uses_r2_endpoint_and_sigv4(self):
        with patch.dict('os.environ', {'R2_ACCESS_KEY_ID': 'example-id',
                                     'R2_SECRET_ACCESS_KEY': 'example-secret'}, clear=True), \
                patch.object(downloader.boto3, 'client') as create:
            downloader.make_client('a' * 32)
        settings = create.call_args.kwargs
        self.assertEqual(settings['endpoint_url'], 'https://' + 'a' * 32 + '.r2.cloudflarestorage.com')
        self.assertEqual(settings['config'].signature_version, 's3v4')
        self.assertEqual(settings['region_name'], 'auto')


if __name__ == '__main__':
    unittest.main()
