import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from gemini_review import (APIError, VERSION, build_result, current_result, load_key, payload,
                           protected_ids, request_review, validate_split)
from gemini_review import run, SECTIONS
from gemini_review import main

PAPER = '\n\n'.join(['Country Name: Brazil', 'Name of Committee: ILO',
                     'Introduction paragraph about the issue.', 'National paragraph about Brazil.',
                     'International paragraph about treaties.', 'Resolutions paragraph proposing action.',
                     'Country Name: Brazil', 'Works Cited', 'Author, A. "Title." Site, 2024, https://example.org.'])
SECTION_TEXT = dict(introduction='Introduction paragraph about the issue.', national='National paragraph about Brazil.',
                    international='International paragraph about treaties.',
                    resolutions='Resolutions paragraph proposing action.',
                    references='Author, A. "Title." Site, 2024, https://example.org.')


class GeminiReviewTests(unittest.TestCase):
    def split(self, **changes):
        value = dict(introduction_start=3, national_start=4, international_start=5, resolutions_start=6,
                     sources_start=8, discard=[7], structure_ok=True, confident=True, note='')
        value.update(changes)
        return value

    def record(self, **sections):
        return dict(paper_id='P0001', text=PAPER, sections=dict(SECTION_TEXT, **sections))

    def test_request_sends_numbered_paragraphs_but_not_grades_storage_paths_or_pdf(self):
        record = dict(self.record(), targets={'total': 82.314159}, file_path='secret/storage/name.pdf', grader_id='G991')
        body = payload(record)
        serialized = json.dumps(body)
        self.assertNotIn('82.314159', serialized)
        self.assertNotIn('secret/storage', serialized)
        self.assertNotIn('G991', serialized)
        self.assertNotIn('inlineData', serialized)
        sent = json.loads(body['contents'][0]['parts'][0]['text'])['paragraphs']
        self.assertEqual(sent[2], dict(n=3, text='Introduction paragraph about the issue.'))

    def test_out_of_order_or_out_of_range_split_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_split(self.split(national_start=3), 9)
        with self.assertRaises(ValueError):
            validate_split(self.split(sources_start=10), 9)
        with self.assertRaises(ValueError):
            validate_split(self.split(discard=[12]), 9)
        # An unmappable paper may return any numbers; it is never turned into sections.
        validate_split(self.split(national_start=1, structure_ok=False), 9)

    def test_matching_split_passes_and_uses_only_original_text(self):
        result = build_result(self.record(), validate_split(self.split(), 9))
        self.assertEqual(result['status'], 'pass')
        self.assertEqual(result['corrected_sections'], {})

    def test_different_split_suggests_sections_cut_from_original_paragraphs(self):
        record = self.record(national='National paragraph about Brazil.\n\nInternational paragraph about treaties.',
                             international='')
        result = build_result(record, validate_split(self.split(), 9))
        self.assertEqual(result['status'], 'changes_needed')
        self.assertEqual(result['corrected_sections'], SECTION_TEXT)
        self.assertEqual({i['section'] for i in result['issues']}, {'national', 'international'})

    def test_repeated_header_in_body_is_discarded(self):
        split = self.split(sources_start=0, discard=[7, 8, 9])
        result = build_result(self.record(resolutions='Resolutions paragraph proposing action.\n\nCountry Name: Brazil'),
                              validate_split(split, 9))
        self.assertEqual(result['corrected_sections']['resolutions'], 'Resolutions paragraph proposing action.')

    def test_unsure_or_unmappable_split_is_uncertain(self):
        record = self.record(international='', national='National paragraph about Brazil.\n\nInternational paragraph about treaties.')
        self.assertEqual(build_result(record, self.split(confident=False))['status'], 'uncertain')
        result = build_result(record, self.split(structure_ok=False))
        self.assertEqual((result['status'], result['corrected_sections']), ('uncertain', {}))

    def test_stale_text_sections_or_model_do_not_resume(self):
        record = dict(text_sha256='a', sections_sha256='b')
        saved = dict(**record, prompt_version=VERSION, model='test-model', result={})
        self.assertTrue(current_result(saved, record, 'test-model'))
        self.assertFalse(current_result(saved, dict(record, sections_sha256='changed')))
        self.assertFalse(current_result(saved, record, model='different-model'))
        self.assertFalse(current_result(dict(saved, prompt_version='paper-review-v2'), record))

    def test_key_loaded_from_ignored_file_without_expansion(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / '.env'
            path.write_text('# comment\nGEMINI_API_KEY="dummy-key-$UNEXPANDED"\n')
            with patch.dict(os.environ, {}, clear=True):
                self.assertEqual(load_key(path), 'dummy-key-$UNEXPANDED')

    def test_partial_human_notes_and_manual_corrections_are_protected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / 'review_decisions.csv').write_text('paper_id,notes,privacy_reviewed\nP0001,Needs checking,\nP0002,,\n')
            (path / 'manual_corrections.json').write_text('{"P0003": {}}')
            self.assertEqual(protected_ids(path), {'P0001', 'P0003'})

    def test_success_and_credentials_use_header_not_url(self):
        envelope = dict(candidates=[dict(finishReason='STOP', content=dict(parts=[dict(text=json.dumps(self.split()))]))])
        def opener(request, timeout):
            self.assertNotIn('dummy-secret', request.full_url)
            self.assertEqual(request.get_header('X-goog-api-key'), 'dummy-secret')
            return io.BytesIO(json.dumps(envelope).encode())
        value, _ = request_review('dummy-secret', 'test-model', {}, opener)
        self.assertEqual(value['national_start'], 4)

    def test_auth_failure_does_not_leak_provider_error_body(self):
        import urllib.error
        def opener(*args, **kwargs):
            raise urllib.error.HTTPError('url', 401, 'dummy-secret echoed', {}, io.BytesIO(b'dummy-secret'))
        with self.assertRaises(APIError) as caught:
            request_review('dummy-secret', 'test-model', {}, opener)
        self.assertNotIn('dummy-secret', str(caught.exception))

    def test_truncated_response_is_not_accepted(self):
        def opener(*args, **kwargs):
            return io.BytesIO(json.dumps(dict(candidates=[dict(finishReason='MAX_TOKENS')])).encode())
        with self.assertRaises(ValueError):
            request_review('dummy-secret', 'test-model', {}, opener)

    def test_response_timeout_is_retried_then_left_pending(self):
        calls = []
        def opener(*args, **kwargs):
            calls.append(1)
            raise TimeoutError('The read operation timed out')
        with patch('gemini_review.time.sleep'), patch('sys.stdout', new_callable=io.StringIO), \
             self.assertRaises(RuntimeError):
            request_review('dummy-secret', 'test-model', {}, opener)
        self.assertEqual(len(calls), 3)

    def test_local_failure_does_not_leave_running_state(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'gemini_reviews'
            output.mkdir()
            (output / 'run_state.json').write_text('{"state":"running"}')
            with patch('sys.argv', ['gemini_review.py', '--dataset', directory, '--all']), \
                 patch('gemini_review.run', side_effect=FileNotFoundError(2, 'missing', 'candidates.jsonl')), \
                 patch('sys.stdout', new_callable=io.StringIO):
                with self.assertRaises(SystemExit):
                    main()
            state = json.loads((output / 'run_state.json').read_text())
            self.assertEqual(state['state'], 'failed')
            self.assertIn('candidates.jsonl', state['reason'])

    def test_batch_resumes_and_never_changes_human_data(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dataset = root / 'dataset'
            dataset.mkdir()
            records = [dict(self.record(), paper_id=pid, text_sha256='text-'+pid, sections_sha256='sections-'+pid,
                            training_ready=False, quality_flags=[])
                       for pid in ['P0001', 'P0002', 'P0003']]
            candidates = dataset / 'candidates.jsonl'
            candidates.write_text('\n'.join(json.dumps(r) for r in records))
            reviews = dataset / 'review_decisions.csv'
            reviews.write_text('paper_id,notes\nP0001,\nP0002,\nP0003,Human work in progress\n')
            original = candidates.read_bytes(), reviews.read_bytes()
            args = SimpleNamespace(dataset=dataset, dry_run=False, model='test-model',
                                   env_file=root / '.env', all=True, limit=3, pause=0, sample=0, seed=0)
            with patch('gemini_review.load_key', return_value='dummy'), \
                 patch('gemini_review.request_review', return_value=(self.split(), {})) as request, \
                 patch('sys.stdout', new_callable=io.StringIO):
                self.assertEqual(run(args), 0)
                self.assertEqual(request.call_count, 2)
                request.reset_mock()
                self.assertEqual(run(args), 0)
                request.assert_not_called()
            self.assertEqual((candidates.read_bytes(), reviews.read_bytes()), original)
            self.assertFalse((dataset / 'gemini_reviews/P0003.json').exists())
            saved = json.loads((dataset / 'gemini_reviews/P0001.json').read_text(encoding='utf-8'))
            self.assertEqual(saved['result']['status'], 'pass')
            self.assertFalse(saved['human_approved'])

    def test_automatic_retry_cools_down_after_service_pause(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'gemini_reviews'
            output.mkdir()
            (output / 'run_state.json').write_text('{"state":"paused"}')
            with patch('sys.argv', ['gemini_review.py', '--dataset', directory, '--all', '--retry-paused']), \
                 patch('gemini_review.run', side_effect=[1, 0]) as runner, \
                 patch('gemini_review.time.sleep') as sleep, patch('sys.stdout', new_callable=io.StringIO):
                with self.assertRaises(SystemExit) as exit_value:
                    main()
                self.assertEqual(exit_value.exception.code, 0)
                sleep.assert_called_once_with(60)
                self.assertEqual(runner.call_count, 2)

    def test_automatic_retry_stops_on_quota_or_auth_block(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'gemini_reviews'
            output.mkdir()
            (output / 'run_state.json').write_text('{"state":"blocked"}')
            with patch('sys.argv', ['gemini_review.py', '--dataset', directory, '--all', '--retry-paused']), \
                 patch('gemini_review.run', return_value=1) as runner, patch('gemini_review.time.sleep') as sleep:
                with self.assertRaises(SystemExit) as exit_value:
                    main()
                self.assertEqual(exit_value.exception.code, 1)
                sleep.assert_not_called()
                self.assertEqual(runner.call_count, 1)


if __name__ == '__main__':
    unittest.main()
