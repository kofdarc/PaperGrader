from pathlib import Path
import tempfile
import unittest
import json
from zipfile import ZipFile

from text_pipeline import Redactor, extract_docx, split_sections, compare_texts, quality_flags, refresh_sections, digest
from paperranker import write_csv, CRITERIA


class TextPipelineTests(unittest.TestCase):
    def test_docx_preserves_tables_and_ignores_deleted_and_header_text(self):
        xml = '''<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:body><w:p><w:r><w:t>First</w:t></w:r><w:del><w:r><w:t>Deleted identity</w:t></w:r></w:del></w:p>
        <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Table content</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
        <w:p><w:r><w:t>Last</w:t></w:r></w:p></w:body></w:document>'''
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'paper.docx'
            with ZipFile(path, 'w') as package:
                package.writestr('word/document.xml', xml)
                package.writestr('word/header1.xml', 'Private header')
                package.writestr('docProps/core.xml', 'Private author metadata')
            text, count = extract_docx(path)
        self.assertEqual(text, 'First\n\nTable content\n\nLast')
        self.assertEqual(count, 1)

    def test_redaction_preserves_substantive_country_and_treaty_text(self):
        redactor = Redactor([dict(paper_id='P0001', first_name='Sample', last_name='Student')])
        text = ('Name: Sample Student\nSchool: Private School\n\n'
                'Sample Student represents France. Email student@example.org; ID 26234567. '
                'The UN Convention of 1948 remains relevant.')
        clean, counts = redactor.redact(text, 'P0001')
        for identifier in ['Sample Student', 'Private School', 'student@example.org', '26234567']:
            self.assertNotIn(identifier, clean)
        self.assertIn('France', clean)
        self.assertIn('1948', clean)
        self.assertFalse(redactor.remaining_known_identity(clean))
        self.assertEqual(counts['personal_metadata_lines'], 2)

    def test_explicit_sections_do_not_require_semantic_guessing(self):
        text = ('Introduction\n\nBackground text.\n\nNational Position\n\nDomestic text.\n\n'
                'International Position\n\nInternational text.\n\nProposed Solutions\n\nProposal text.')
        sections, method, _ = split_sections(text)
        self.assertEqual(method, 'ordered_headings')
        self.assertEqual(sections['national'], 'Domestic text.')
        self.assertEqual(sections['resolutions'], 'Proposal text.')
        self.assertEqual(sections['unassigned'], '')

    def test_ambiguous_text_is_not_forced_into_rubric_sections(self):
        sections, method, _ = split_sections('A short ambiguous paragraph.')
        self.assertEqual(method, 'ordered_unresolved')
        self.assertEqual(sections['unassigned'], 'A short ambiguous paragraph.')
        self.assertEqual(sections['national'], '')

    def test_short_title_does_not_consume_opening_paragraph(self):
        body = ' '.join(['Background'] * 45)
        other = [' '.join([word] * 20) for word in ['Domestic', 'International', 'Proposal']]
        sections, _, _ = split_sections('Position paper\n\n' + '\n\n'.join([body] + other))
        self.assertEqual(sections['introduction'], body)
        self.assertEqual(sections['unassigned'], 'Position paper')

    def test_fixed_order_and_unequal_paragraphs_exclude_mla_sources(self):
        paragraphs = [' '.join([word] * count) for word, count in
                      [('Background', 20), ('Domestic', 35), ('International', 18), ('Proposals', 60)]]
        citation = 'Author, First. "CITATION_ONLY_SENTINEL." Publisher, 2026, https://example.org.'
        sections, method, diagnostics = split_sections('\n\n'.join(paragraphs) + '\n\nWorks Cited\n\n' + citation)
        self.assertEqual(method, 'ordered_paragraphs')
        self.assertEqual(sections['national'], paragraphs[1])
        self.assertEqual(sections['resolutions'], paragraphs[3])
        self.assertIn('CITATION_ONLY_SENTINEL', sections['references'])
        self.assertNotIn('CITATION_ONLY_SENTINEL', diagnostics['model_text'])
        self.assertEqual(diagnostics['references_boundary'], 'heading')

    def test_out_of_order_headings_are_reported_without_reordering(self):
        text = ('Introduction\n\nBackground.\n\nInternational Position\n\nGlobal actions.\n\n'
                'National Position\n\nDomestic actions.\n\nResolutions\n\nProposals.')
        sections, method, diagnostics = split_sections(text)
        self.assertEqual(method, 'ordered_unresolved')
        self.assertIn('out_of_order_or_repeated_headings', diagnostics['flags'])
        self.assertIn('Global actions.', sections['unassigned'])

    def test_reference_word_inside_prose_does_not_cut_body(self):
        text = '\n\n'.join('The sources of this issue remain important. ' * 4 for _ in range(4))
        sections, _, diagnostics = split_sections(text)
        self.assertEqual(diagnostics['references_boundary'], 'missing')
        self.assertEqual(sections['references'], '')
        self.assertTrue(sections['resolutions'])

    def test_partial_heading_is_a_hard_boundary(self):
        paragraphs = [' '.join([word] * 20) for word in ['Background', 'Domestic', 'Global', 'Proposal']]
        text = '\n\n'.join([paragraphs[0], paragraphs[1], 'International Position', paragraphs[2], paragraphs[3]])
        sections, _, _ = split_sections(text)
        self.assertEqual(sections['international'], paragraphs[2])

    def test_bibliography_subheadings_do_not_become_body_sections(self):
        body = '\n\n'.join(' '.join([word] * 20) for word in ['Overview', 'Domestic', 'Global', 'Proposal'])
        text = body + '\n\nResources:\n\nIntroduction\n\nAuthor, First. "Title." Journal, 2026, https://example.org.'
        sections, method, diagnostics = split_sections(text)
        self.assertEqual(method, 'ordered_paragraphs')
        self.assertIn('Author', sections['references'])
        self.assertEqual(diagnostics['references_boundary'], 'heading')

    def test_mla_parenthetical_heading_is_recognized(self):
        from sectioning import heading
        self.assertEqual(heading('Works Cited (MLA 9th edition):'), 'references')
        self.assertEqual(heading('Refrences:'), 'references')
        self.assertEqual(heading('Citations:'), 'references')

    # Cases below mirror fixes reviewers made by hand (P0466, P0809, P0606, P0177, P0008, P0099).
    BODY = ['Background of the issue. ' * 15, 'On a national level, the country acted. ' * 12,
            'Internationally, the country signed treaties. ' * 12, 'To address this, the country proposes action. ' * 12]

    def test_numbered_notes_without_heading_are_sources(self):
        notes = ['[1]: Turkey Labor Law (2003)', 'https://natlex.ilo.org/download/64083',
                 '[2]: ILO Convention No. 190 (Violence and Harassment, Geneva)', 'https://www.ilo.org/normlex']
        sections, _, diagnostics = split_sections('\n\n'.join(self.BODY + notes))
        self.assertEqual(sections['resolutions'], self.BODY[3].strip())
        self.assertIn('Turkey Labor Law', sections['references'])
        self.assertEqual(diagnostics['references_boundary'], 'mla_pattern')

    def test_repeated_page_header_inside_notes_does_not_hide_sources(self):
        header = ['Country: The Republic of the Philippines', 'Committee: The World Health Organization (WHO)']
        notes = ['[1]: World Health Organization. Surveillance System.', 'https://extranet.who.int/ssa',
                 '[2] Philippines, Department of Justice. Report on Implementation. 2026, www.doj.gov.ph']
        sections, _, _ = split_sections('\n\n'.join(header + self.BODY + header + notes + header + notes))
        self.assertEqual(sections['resolutions'], self.BODY[3].strip())
        self.assertNotIn('Country:', sections['introduction'])

    def test_paragraph_split_by_line_breaks_is_rejoined_not_dropped(self):
        lines = ['Internationally, the Dominion of Canada participated in the', 'project , Canada contributed genomes',
                 'and ecological genome engineering for the world.']
        sections, _, _ = split_sections('\n\n'.join(self.BODY[:2] + lines + self.BODY[3:]))
        self.assertIn('project , Canada contributed genomes', sections['international'])
        self.assertEqual(sections['unassigned'], '')

    def test_abbreviation_list_stays_out_of_resolutions(self):
        glossary = ['Abbreviations:', '[i] Sustainable Development Goals', '[ii] Convention on Women']
        sections, _, diagnostics = split_sections('\n\n'.join(self.BODY + glossary + ['References:', 'Author. "Title." 2024.']))
        self.assertNotIn('Sustainable Development Goals', diagnostics['model_text'])
        self.assertEqual(sections['resolutions'], self.BODY[3].strip())

    def test_explicit_openings_override_paragraph_order(self):
        body = [self.BODY[0], self.BODY[2], self.BODY[1], self.BODY[3]]
        sections, _, diagnostics = split_sections('\n\n'.join(body))
        self.assertTrue(sections['national'].startswith('On a national level'))
        self.assertTrue(sections['international'].startswith('Internationally'))
        self.assertIn('national_international_swapped', diagnostics['flags'])

    def test_labels_shifted_by_one_are_flagged_not_swapped(self):
        # P0402: "Nationally" opens the international content and "Internationally" the proposals.
        body = [self.BODY[0], 'Japan has taken a strong stance with national laws. ' * 12,
                'Nationally, Japan pushes sustainability on the global arena. ' * 12,
                'Internationally, Japan urges the international community to act. ' * 12]
        sections, _, diagnostics = split_sections('\n\n'.join(body))
        self.assertTrue(sections['national'].startswith('Japan has taken'))
        self.assertNotIn('national_international_swapped', diagnostics['flags'])
        self.assertIn('opening_cue_conflict', diagnostics['flags'])

    def test_opening_quotation_joins_the_introduction(self):
        quote = '“The power to control our genetic future is awesome.” - Jennifer Doudna'
        stats = 'As of 2024, genetically modified crops were harvested widely. ' * 8
        sections, _, _ = split_sections('\n\n'.join([quote, stats] + self.BODY[1:]))
        self.assertTrue(sections['introduction'].startswith(quote))
        self.assertTrue(sections['national'].startswith('On a national level'))

    def test_extraction_checks_handle_empty_and_different_versions(self):
        self.assertIn('empty_text', quality_flags(''))
        self.assertEqual(compare_texts('text', ''), (None, None))
        overlap, ratio = compare_texts('country policy treaty', 'completely different text')
        self.assertEqual(overlap, 0)
        self.assertEqual(ratio, 1)

    def test_stale_review_cannot_promote_changed_sections(self):
        text = 'A short ambiguous paragraph.'
        record = dict(paper_id='P0001', committee='Test', source='docx', text=text,
                      text_sha256=digest(text.encode()), quality_flags=[],
                      targets={name: 1 for name in CRITERIA + ['total']}, n_grades=2, weight=.5)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            (out / 'candidates.jsonl').write_text(json.dumps(record) + '\n')
            (out / 'summary.json').write_text('{}')
            write_csv(out / 'manifest.csv', [{'paper_id': 'P0001'}], ['paper_id'])
            decision = dict(paper_id='P0001', text_sha256=record['text_sha256'],
                            sections_sha256='obsolete', privacy_reviewed='yes',
                            sections_reviewed='yes', quality_reviewed='yes', notes='Reviewed previous output')
            write_csv(out / 'review_decisions.csv', [decision], list(decision))
            refresh_sections(out)
            actual = json.loads((out / 'candidates.jsonl').read_text())
            self.assertFalse(actual['training_ready'])
            self.assertEqual((out / 'training_ready.jsonl').read_text(), '')
            self.assertIn('Reviewed previous output', (out / 'review_decisions.csv').read_text())


if __name__ == '__main__':
    unittest.main()
