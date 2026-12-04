import unittest

import numpy as np

from paperranker import CRITERIA, fit_offsets, inspect


class PreparationTests(unittest.TestCase):
    def test_recovers_quality_and_strictness(self):
        records = []
        for pid, quality in [('P1', 8), ('P2', 12), ('P3', 10)]:
            for gid, offset in [('G1', -2), ('G2', 2)]:
                records.append((dict(paper_id=pid, grader_id=gid), [quality + offset] * 5))
        pids, gids, fitted, _, components = fit_offsets(records)
        self.assertEqual(components, 1)
        np.testing.assert_allclose(fitted[:len(pids), 0], [8, 12, 10])
        np.testing.assert_allclose(fitted[len(pids):, 0], [-2, 2])

    def test_disconnected_grading_is_detected(self):
        records = [(dict(paper_id='P1', grader_id='G1'), [5] * 5),
                   (dict(paper_id='P2', grader_id='G2'), [10] * 5)]
        *_, components = fit_offsets(records)
        self.assertEqual(components, 2)

    def test_invalid_format_is_not_used(self):
        row = dict(paper_id='P1', grader_id='G1', committee='Example', total='46',
                   **dict(zip(CRITERIA, ['10', '10', '10', '10', '6'])))
        papers = [dict(paper_id='P1', committee='Example', n_grades='1', file_path='x')]
        issues, valid = inspect([row], papers)
        self.assertEqual(valid, [])
        self.assertEqual(issues[0]['kind'], 'score_out_of_range')


if __name__ == '__main__':
    unittest.main()
