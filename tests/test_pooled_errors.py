import unittest

import numpy as np

from pooled_errors import (coverage, family_correlation, human_rank_bounds, level, percentile_ranks, rank_error,
                           terciles, within_cell_spearman)


class PercentileRankTest(unittest.TestCase):
    def test_ranks_run_from_0_to_100_inside_each_group(self):
        values = np.array([10, 30, 20, 5, 1])
        groups = np.array(["a", "a", "a", "b", "b"])
        np.testing.assert_allclose(percentile_ranks(values, groups), [0, 100, 50, 100, 0])

    def test_ties_share_the_average_rank(self):
        np.testing.assert_allclose(percentile_ranks([1, 2, 2, 3], ["g"] * 4), [0, 50, 50, 100])

    def test_single_paper_sits_in_the_middle_and_missing_stays_missing(self):
        result = percentile_ranks([7.0, np.nan, 1.0, 2.0], ["solo", "g", "g", "g"])
        self.assertEqual(result[0], 50)
        self.assertTrue(np.isnan(result[1]))
        np.testing.assert_allclose(result[2:], [0, 100])


class RankErrorTest(unittest.TestCase):
    def test_perfect_order_has_no_error(self):
        truth = np.array([3.0, 1.0, 2.0])
        np.testing.assert_allclose(rank_error(truth * 10, truth, ["g"] * 3), 0)

    def test_reversed_order_is_positive_for_papers_ranked_too_high(self):
        error = rank_error([1, 2, 3], [3, 2, 1], ["g"] * 3)
        np.testing.assert_allclose(error, [-100, 0, 100])


class TercileTest(unittest.TestCase):
    def test_nine_papers_split_three_three_three(self):
        result = terciles(np.arange(9)[::-1], np.zeros(9))
        np.testing.assert_array_equal(result, [2, 2, 2, 1, 1, 1, 0, 0, 0])

    def test_groups_are_split_separately_and_missing_gets_minus_one(self):
        values = np.array([1, 2, 3, 100, 200, 300, np.nan])
        groups = np.array(["a", "a", "a", "b", "b", "b", "b"])
        np.testing.assert_array_equal(terciles(values, groups), [0, 1, 2, 0, 1, 2, -1])

    def test_uneven_group_keeps_every_paper_in_a_third(self):
        result = terciles(np.arange(10), np.zeros(10))
        self.assertEqual(set(result), {0, 1, 2})
        self.assertEqual(sorted(np.bincount(result)), [3, 3, 4])


class CoverageTest(unittest.TestCase):
    def test_human_rank_bounds_with_ties(self):
        best, worst = human_rank_bounds([90, 80, 80, 70])
        np.testing.assert_array_equal(best, [1, 2, 2, 4])
        np.testing.assert_array_equal(worst, [1, 3, 3, 4])

    def test_inside_outside_and_width(self):
        inside, width = coverage(best=[1, 2, 3], worst=[2, 4, 3], human_best=[2, 5, 1], human_worst=[2, 5, 1], size=5)
        np.testing.assert_array_equal(inside, [True, False, False])
        np.testing.assert_allclose(width, [0.4, 0.6, 0.2])

    def test_a_tie_counts_when_any_tied_place_is_inside(self):
        inside, _ = coverage(best=[3], worst=[4], human_best=[1], human_worst=[3], size=6)
        self.assertTrue(inside[0])


class OtherHelpersTest(unittest.TestCase):
    def test_level_uses_thirds(self):
        self.assertEqual([level(10), level(50), level(90), level(np.nan)], ["low", "mid", "high", "missing"])

    def test_family_correlation_of_a_perfect_relation(self):
        x = np.arange(12, dtype=float)
        result = family_correlation(x, 2 * x, np.repeat(list("abcdef"), 2), resamples=200)
        self.assertEqual((result["rho"], result["low"], result["high"]), (1.0, 1.0, 1.0))
        self.assertEqual(result["families"], 6)

    def test_within_cell_spearman_skips_small_cells(self):
        truth = np.array([1, 2, 3, 4, 1, 2.0])
        groups = np.array(["a"] * 4 + ["b"] * 2)
        scores = within_cell_spearman(truth, truth, groups, np.zeros(6), 0)
        self.assertEqual(scores, {"a": 1.0})


if __name__ == "__main__":
    unittest.main()
