import unittest

import numpy as np

from awards import grouped_shares, top_share, top_weights


class TopShareTests(unittest.TestCase):
    def test_exact_overlap(self):
        reference = [10, 9, 8, 1, 0, -1]
        self.assertEqual(top_share(reference, [5, 0, 4, 3, 2, 1], 2), 0.5)
        self.assertEqual(top_share(reference, reference, 3), 1.0)

    def test_shortlist_counts_the_scorers_top_2k(self):
        reference = [10, 9, 8, 1, 0, -1]
        self.assertEqual(top_share(reference, [0, 5, 1, 4, 3, 2], 1), 0.0)
        self.assertEqual(top_share(reference, [0, 5, 1, 4, 3, 2], 1, 2), 0.0)
        self.assertEqual(top_share(reference, [4, 5, 1, 0, 3, 2], 1, 2), 1.0)

    def test_ties_at_the_cut_off_count_fractionally(self):
        np.testing.assert_allclose(top_weights([7, 5, 5, 5, 1], 2), [1, 1 / 3, 1 / 3, 1 / 3, 0])
        # A grader who ties the reference's best paper with two others found it a third of the time.
        self.assertAlmostEqual(top_share([9, 1, 0, -1], [5, 5, 5, 0], 1), 1 / 3)
        self.assertAlmostEqual(top_weights([3, 3], 1).sum(), 1.0)


class GroupedShareTests(unittest.TestCase):
    def test_groups_average_within_committee_and_report_chance(self):
        rows = [dict(committee=c, grader_id=g) for c, g in [("A", "x")] * 4 + [("A", "y")] * 4 + [("B", "z")] * 3]
        reference = np.asarray([4, 3, 2, 1, 4, 3, 2, 1, 3, 2, 1], dtype=float)
        score = np.asarray([4, 3, 2, 1, 1, 2, 3, 4, 3, 2, 1], dtype=float)
        result = grouped_shares(rows, reference, {"model": score}, k=1)
        self.assertEqual(result["A"]["model"], 0.5)
        self.assertEqual(result["A"]["chance"], 0.25)
        # Shortlists of 2 need groups of at least 4 papers, so committee B is left out.
        self.assertNotIn("B", grouped_shares(rows, reference, {"model": score}, k=1, m=2))

    def test_constant_reference_is_skipped(self):
        rows = [dict(committee="A", grader_id="x")] * 4
        self.assertEqual(grouped_shares(rows, np.ones(4), {"model": np.arange(4.0)}, k=1), {})


if __name__ == "__main__":
    unittest.main()
