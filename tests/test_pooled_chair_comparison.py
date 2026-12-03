"""Tests for pooled_chair_comparison.py on synthetic panels; nothing private is read."""
import unittest

import numpy as np

import pooled_chair_comparison as cc


class ReadingPositionTests(unittest.TestCase):
    def test_best_paper_read_first(self):
        self.assertEqual(1.0, cc.reading_position([1, 5, 2], [0.1, 0.9, 0.5]))

    def test_best_paper_read_last(self):
        self.assertEqual(3.0, cc.reading_position([1, 5, 2], [0.9, 0.1, 0.5]))

    def test_ties_in_the_order_are_read_at_random(self):
        # all three tied, one best: expected position (3 + 1) / (1 + 1) = 2
        self.assertEqual(2.0, cc.reading_position([1, 5, 2], [0, 0, 0]))

    def test_two_papers_tied_for_best(self):
        # the first of two best papers, both above the third: position 1
        self.assertEqual(1.0, cc.reading_position([5, 5, 2], [0.2, 0.9, 0.5]))

    def test_random_order_matches_its_formula(self):
        result = cc.random_outcomes([1, 2, 3, 4, 5])
        self.assertAlmostEqual(3.0, result["reading_position"])
        self.assertAlmostEqual(0.4, result["hit_top_40"])  # top 2 of 5 holds the one best paper


class AssistedTests(unittest.TestCase):
    def test_equal_weight_rank_average(self):
        combined = cc.assisted([10, 20, 30], [3, 2, 1])
        self.assertTrue(np.allclose(combined, [2 / 3] * 3))

    def test_equal_rank_sums_stay_tied(self):
        # n = 5 in reciprocal order: every paper's rank sum is 6, so all five must tie exactly. Adding
        # percentiles divided first gives 0.4 + 0.8 = 1.2000000000000002 but 0.6 + 0.6 = 1.2.
        first, second = [1, 2, 3, 4, 5], [5, 4, 3, 2, 1]
        split = cc.percentile_rank(first) + cc.percentile_rank(second)
        self.assertGreater(len(set(split.tolist())), 1)  # the case still exercises the old rounding
        combined = cc.assisted(first, second)
        self.assertEqual({0.6}, set(combined.tolist()))

    def test_units_do_not_matter(self):
        self.assertTrue(np.allclose(cc.assisted([1, 2, 3], [0.1, 0.3, 0.2]),
                                    cc.assisted([100, 200, 300], [10, 30, 20])))


class PanelTests(unittest.TestCase):
    def papers(self):
        three = {p: {"a": p, "b": p + 1.0, "c": 2.0 * p} for p in range(6)}
        three[6] = {"a": 1.0, "b": 2.0}                       # two graders: left out
        three[7] = {"a": 1.0, "b": 2.0, "c": 3.0, "d": 4.0}   # four graders: left out
        three.update({p: {"a": p, "b": p, "e": p} for p in range(8, 10)})  # panel of two papers: too small
        return three

    def test_exact_panels_and_counts(self):
        found, counts = cc.panels(self.papers())
        self.assertEqual(1, len(found))
        members, chosen, totals = found[0]
        self.assertEqual(("a", "b", "c"), members)
        self.assertEqual(list(range(6)), chosen)
        self.assertEqual({"fewer graders": 1, "more graders": 1, "panel too small": 2}, dict(counts))
        self.assertTrue(np.array_equal(totals["c"], [0, 2, 4, 6, 8, 10]))

    def test_part_b_two_chairs_beat_a_reversed_model(self):
        _, _, totals = cc.panels(self.papers())[0][0]
        model = {"M4": -np.arange(6, dtype=float)}  # the exact reverse of every chair
        cases = cc.part_b(totals, ("a", "b", "c"), model)
        self.assertEqual(3, len(cases))
        for case in cases:
            self.assertAlmostEqual(1.0, case["two chairs"]["spearman"])
            self.assertAlmostEqual(-1.0, case["M4"]["spearman"])
            self.assertEqual(1.0, case["two chairs"]["reading_position"])
            self.assertEqual(6.0, case["M4"]["reading_position"])

    def test_part_a_drops_a_constant_target(self):
        totals = {"a": np.arange(5.0), "b": np.ones(5), "c": np.ones(5)}
        cases = cc.part_a(totals, ("a", "b", "c"), {"M4": np.arange(5.0)}, np.arange(5.0))
        self.assertEqual(2, len(cases))  # chair a's target (b and c) is constant


class ReadingTests(unittest.TestCase):
    def test_reading_of_the_primary_contrast(self):
        self.assertEqual("non-inferior in this retrospective proxy", cc.reading(dict(low=-0.03, high=0.05)))
        self.assertEqual("worse", cc.reading(dict(low=-0.2, high=-0.06)))
        self.assertEqual("inconclusive", cc.reading(dict(low=-0.08, high=0.02)))


if __name__ == "__main__":
    unittest.main()
