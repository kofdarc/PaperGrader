import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from papergrader import read_csv, write_csv
from review_app import FIELDS, LABEL_FIELDS, LabelReview, ReviewStore
from text_pipeline import digest, refresh_sections


class ReviewAppTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        records = [dict(paper_id=pid, text_sha256='text-' + pid, sections_sha256='sections-' + pid,
                        committee='Test', quality_flags=[], source='docx', training_ready=False)
                   for pid in ['P0001', 'P0002']]
        (self.directory / 'candidates.jsonl').write_text('\n'.join(json.dumps(r) for r in records))
        reviews = [dict.fromkeys(FIELDS, '') for _ in records]
        for row, record in zip(reviews, records):
            row.update({k: record[k] for k in ['paper_id', 'text_sha256', 'sections_sha256']})
        reviews[1]['notes'] = 'Keep existing human note'
        write_csv(self.directory / 'review_decisions.csv', reviews, FIELDS)
        self.store = ReviewStore(self.directory)

    def tearDown(self):
        self.temp.cleanup()

    def payload(self):
        return dict(paper_id='P0001', text_sha256='text-P0001', sections_sha256='sections-P0001',
                    privacy_reviewed=False, sections_reviewed=False, quality_reviewed=False, notes='Needs correction')

    def test_saving_note_preserves_other_reviews_and_does_not_approve(self):
        with patch('review_app.refresh_sections') as refresh:
            self.store.save(self.payload())
        rows = {r['paper_id']: r for r in read_csv(self.directory / 'review_decisions.csv')}
        self.assertEqual(rows['P0002']['notes'], 'Keep existing human note')
        self.assertEqual(rows['P0001']['notes'], 'Needs correction')
        self.assertEqual(rows['P0001']['privacy_reviewed'], '')
        refresh.assert_called_once_with(self.directory)

    def test_stale_hash_does_not_write_review(self):
        value = self.payload()
        value['sections_sha256'] = 'old'
        before = (self.directory / 'review_decisions.csv').read_bytes()
        with self.assertRaises(ValueError):
            self.store.save(value)
        self.assertEqual(before, (self.directory / 'review_decisions.csv').read_bytes())

    def test_approval_requires_boolean_not_truthy_string(self):
        value = self.payload()
        value['privacy_reviewed'] = 'false'
        with self.assertRaises(ValueError):
            self.store.save(value)

    def test_unknown_ids_are_rejected(self):
        with self.assertRaises(KeyError):
            self.store.detail('../key_papers.csv')

    def test_ai_result_shows_separately_and_disappears_when_stale(self):
        from gemini_review import VERSION
        path = self.directory / 'gemini_reviews'
        path.mkdir()
        saved = dict(prompt_version=VERSION, text_sha256='text-P0001', sections_sha256='sections-P0001',
                     model='test-model', reviewed_at='2026-10-25', result=dict(status='uncertain'))
        (path / 'P0001.json').write_text(json.dumps(saved))
        record = self.store.detail('P0001')
        self.assertEqual(record['gemini_review']['result']['status'], 'uncertain')
        self.assertEqual(record['review']['privacy_reviewed'], '')
        saved['sections_sha256'] = 'outdated'
        (path / 'P0001.json').write_text(json.dumps(saved))
        self.assertIsNone(self.store.detail('P0001')['gemini_review'])

    def test_manual_check_lists_unsettled_papers_only(self):
        from review_app import manual_check_reasons
        body = dict(introduction='Intro words here', national='National words', international='Global words',
                    resolutions='Proposal words', references='Author. Title. 2024.')
        record = dict(quality_flags=['heuristic_sections', 'sources_heading_missing'], sections=body, training_ready=False)
        self.assertEqual(manual_check_reasons(record), [])
        record['quality_flags'].append('opening_cue_conflict')
        self.assertEqual(manual_check_reasons(record), ['A paragraph opens with a label for a different section'])
        self.assertEqual(manual_check_reasons(dict(record, training_ready=True)), [])

    def test_manual_check_counts_gemini_moves_but_not_dropped_author_text(self):
        from review_app import manual_check_reasons
        body = dict(introduction='Quote. Intro words here', national='National words', international='Global words',
                    resolutions='Proposal words', references='')
        record = dict(quality_flags=[], sections=body, training_ready=False)
        dropped = dict(body, introduction='Intro words here')
        record['gemini_review'] = dict(result=dict(status='changes_needed', corrected_sections=dropped))
        self.assertEqual(manual_check_reasons(record), [])
        moved = dict(body, national='National words Global', international='words')
        record['gemini_review'] = dict(result=dict(status='changes_needed', corrected_sections=moved))
        self.assertEqual(manual_check_reasons(record), ['Gemini moves text between body sections'])
        record['gemini_review'] = dict(result=dict(status='uncertain', corrected_sections={}))
        self.assertEqual(manual_check_reasons(record), ['Gemini could not map the paragraphs onto the sections'])

    def test_index_reports_manual_check_reasons(self):
        records = [json.loads(line) for line in (self.directory / 'candidates.jsonl').read_text().splitlines()]
        records[0]['quality_flags'] = ['ambiguous_section_boundaries']
        (self.directory / 'candidates.jsonl').write_text('\n'.join(json.dumps(r) for r in records))
        self.store.reload()
        rows = {r['paper_id']: r for r in self.store.index()['papers']}
        self.assertEqual(rows['P0001']['manual_check'], ['Two possible splits score almost the same'])
        self.assertEqual(rows['P0002']['manual_check'], [])

    def test_real_refresh_requires_all_three_current_reviews(self):
        text = ('Introduction\n\nClimate change threatens food production worldwide.\n\n'
                'National Position\n\nOur country supports domestic renewable energy policies.\n\n'
                'International Efforts\n\nThe United Nations supports international cooperation.\n\n'
                'Resolutions\n\nWe propose funding new research and sharing technology.\n\n'
                'Sources\n\nUnited Nations. "Climate." 2025.')
        record = dict(paper_id='P0001', text=text, text_sha256=digest(text.encode()),
                      quality_flags=[], committee='Test', source='docx', targets={},
                      n_grades=3, weight=1)
        (self.directory / 'candidates.jsonl').write_text(json.dumps(record), encoding='utf-8')
        write_csv(self.directory / 'manifest.csv', [{'paper_id': 'P0001'}], ['paper_id'])
        (self.directory / 'summary.json').write_text('{}')
        refresh_sections(self.directory)
        self.store.reload()
        paper = self.store.detail('P0001')
        value = dict(paper_id='P0001', text_sha256=paper['text_sha256'],
                     sections_sha256=paper['sections_sha256'], privacy_reviewed=True,
                     sections_reviewed=True, quality_reviewed=False, notes='Synthetic test')
        self.assertFalse(self.store.save(value)['paper']['training_ready'])
        self.assertEqual((self.directory / 'training_ready.jsonl').read_text(), '')
        value['quality_reviewed'] = True
        self.assertTrue(self.store.save(value)['paper']['training_ready'])
        self.assertEqual(json.loads((self.directory / 'training_ready.jsonl').read_text())['paper_id'], 'P0001')

    def test_manual_edit_and_review_survive_refresh_and_reextraction(self):
        # Exercise the actual dataset writer, not a mocked refresh.
        original = dict(paper_id='P0001', text='Old OCR text', text_sha256=digest(b'Old OCR text'),
                        quality_flags=['ocr_text_needs_review'], committee='Test', source='pdf_ocr',
                        targets={}, n_grades=3, weight=1)
        (self.directory / 'candidates.jsonl').write_text(json.dumps(original), encoding='utf-8')
        write_csv(self.directory / 'manifest.csv', [{'paper_id':'P0001','pdf_sha256':'original-pdf'}],
                  ['paper_id','pdf_sha256'])
        (self.directory / 'summary.json').write_text('{}')
        refresh_sections(self.directory)
        self.store.reload()
        paper = self.store.detail('P0001')
        edited = dict(introduction='The issue threatens global food security.', national='Domestic policies support clean energy.',
                      international='United Nations treaties promote cooperation.', resolutions='We propose a research fund.',
                      references='United Nations. Climate Report. 2025.')
        value = dict(paper_id='P0001', text_sha256=paper['text_sha256'], sections_sha256=paper['sections_sha256'],
                     edited_sections=edited, privacy_reviewed=True, sections_reviewed=True, quality_reviewed=True, notes='Fixed OCR')
        saved = self.store.save(value)['paper']
        self.assertTrue(saved['training_ready'])
        self.assertEqual(saved['sections']['introduction'], edited['introduction'])
        self.assertEqual(saved['section_method'], 'manual_review')
        self.assertNotIn(edited['references'], saved['model_text'])
        self.assertEqual(saved['manual_revision'], 1)
        refresh_sections(self.directory)
        self.store.reload()
        self.assertTrue(self.store.detail('P0001')['training_ready'])
        # A full extraction run produces the old raw OCR again; override must win.
        (self.directory / 'candidates.jsonl').write_text(json.dumps(original), encoding='utf-8')
        refresh_sections(self.directory)
        self.store.reload()
        self.assertTrue(self.store.detail('P0001')['training_ready'])
        self.assertEqual(self.store.detail('P0001')['text_sha256'], saved['text_sha256'])
        manifest = read_csv(self.directory / 'manifest.csv')
        manifest[0]['pdf_sha256'] = 'changed-source'
        write_csv(self.directory / 'manifest.csv', manifest, list(manifest[0]))
        refresh_sections(self.directory)
        self.store.reload()
        self.assertFalse(self.store.detail('P0001')['training_ready'])
        self.assertIn('correction_source_changed', self.store.detail('P0001')['quality_flags'])

    def test_invalid_edit_does_not_modify_correction_files(self):
        value = self.payload()
        value['edited_sections'] = {'introduction': 'Wrong schema'}
        with self.assertRaises(ValueError):
            self.store.save(value)
        self.assertFalse((self.directory / 'manual_corrections.json').exists())


class LabelReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        records = [dict(paper_id=pid, committee='Test', sections=dict(introduction='Intro ' + pid))
                   for pid in ['P0001', 'P0002']]
        (self.directory / 'candidates.jsonl').write_text('\n'.join(json.dumps(r) for r in records))
        write_csv(self.directory / 'review_decisions.csv', [], FIELDS)
        claude = [dict(paper_id=pid, intro_stance=1, national_actions=3, international_actions=2,
                       recommendations=4, with_oversight=2, with_risk=1) for pid in ['P0001', 'P0002']]
        write_csv(self.directory / 'labels.csv', claude, ['paper_id'] + LABEL_FIELDS)
        self.labels = LabelReview(self.directory, ReviewStore(self.directory))

    def tearDown(self):
        self.temp.cleanup()

    def answers(self, **changes):
        values = dict(intro_stance=1, national_actions=3, international_actions=2, recommendations=4,
                      with_oversight=2, with_risk=1)
        return dict(paper_id='P0001', values={**values, **changes}, notes='')

    def test_fields_match_the_extraction_pilot(self):
        from slm_extract import FIELDS as PILOT_FIELDS
        self.assertEqual(LABEL_FIELDS, PILOT_FIELDS)

    def test_index_prefills_claude_and_save_records_changes(self):
        paper = self.labels.index()['papers'][0]
        self.assertEqual((paper['claude']['national_actions'], paper['reviewed']), (3, None))
        self.assertEqual(paper['sections']['introduction'], 'Intro P0001')
        self.labels.save(self.answers(national_actions=5, intro_stance=0))
        self.labels.save(dict(self.answers(), paper_id='P0002'))
        rows = {r['paper_id']: r for r in read_csv(self.directory / 'labels_reviewed.csv')}
        self.assertEqual((rows['P0001']['national_actions'], rows['P0001']['changed']),
                         ('5', 'intro_stance national_actions'))
        self.assertEqual(rows['P0002']['changed'], '')
        self.assertEqual(self.labels.index()['papers'][0]['reviewed']['national_actions'], 5)

    def test_invalid_answers_are_rejected_without_writing(self):
        for bad in [self.answers(national_actions=True), self.answers(intro_stance=2),
                    self.answers(with_risk=5), self.answers(national_actions='3'),
                    dict(paper_id='P0001', values={'intro_stance': 1}, notes='')]:
            with self.assertRaises(ValueError):
                self.labels.save(bad)
        with self.assertRaises(KeyError):
            self.labels.save(dict(self.answers(), paper_id='P9999'))
        self.assertFalse((self.directory / 'labels_reviewed.csv').exists())
