import unittest

import numpy as np

from pooled_awards import (ceiling_hits, chance, grader_targets, hit, hits, recommend, shortlist_size, spec_label,
                           usable_total)


class HitTest(unittest.TestCase):
    def test_best_paper_inside_and_outside_the_top_k(self):
        truth = np.array([9.0, 5.0, 7.0, 1.0])
        self.assertEqual(hit(truth, [4, 3, 2, 1], 1), 1.0)
        self.assertEqual(hit(truth, [1, 4, 3, 2], 2), 0.0)
        self.assertEqual(hit(truth, [1, 4, 3, 2], 4), 1.0)  # the whole committee always holds it

    def test_any_paper_tied_for_best_counts(self):
        truth = np.array([9.0, 9.0, 5.0, 1.0])
        self.assertEqual(hit(truth, [1, 4, 3, 2], 1), 1.0)  # the second paper is also best
        self.assertEqual(hit(truth, [1, 2, 4, 3], 2), 0.0)

    def test_scorer_ties_at_the_cut_are_a_probability(self):
        truth = np.array([9.0, 5.0, 4.0, 1.0])
        # Top 1 is a three-way tie that holds the best paper: one chance in three.
        self.assertAlmostEqual(hit(truth, [3, 3, 3, 1], 1), 1 / 3)
        # Top 2 out of the same tie: 1 - C(2,2)/C(3,2) = 2/3.
        self.assertAlmostEqual(hit(truth, [3, 3, 3, 1], 2), 2 / 3)
        # A paper above the tie is chosen for sure; the best paper is not in the tie.
        self.assertEqual(hit(truth, [1, 5, 3, 3], 2), 0.0)

    def test_ties_on_both_sides(self):
        truth = np.array([9.0, 9.0, 5.0, 1.0])
        # Best papers are two of the four tied; one slot: chance 2/4.
        self.assertAlmostEqual(hit(truth, [2, 2, 2, 2], 1), 0.5)


class ShortlistSizeTest(unittest.TestCase):
    def test_share_is_rounded_up_to_a_whole_paper(self):
        self.assertEqual(shortlist_size(31, ("share", 0.1)), 4)
        self.assertEqual(shortlist_size(30, ("share", 0.1)), 3)  # exactly 3, not 4 from float error
        self.assertEqual(shortlist_size(5, ("share", 0.1)), 1)
        self.assertEqual(shortlist_size(31, ("k", 3)), 3)
        self.assertEqual(spec_label(("share", 0.2)), "top 20%")
        self.assertEqual(spec_label(("k", 8)), "top 8")

    def test_share_shortlists_on_two_committee_sizes(self):
        specs = [("share", 0.2)]
        small = hits([5, 4, 3, 2, 1], [1, 5, 4, 3, 2], specs)  # top 1 of 5 misses
        large = hits(list(range(10, 0, -1)), [9, 10, 8, 7, 6, 5, 4, 3, 2, 1], specs)  # top 2 of 10 holds it
        self.assertEqual(small["top 20%"], 0.0)
        self.assertEqual(large["top 20%"], 1.0)

    def test_chance_matches_k_over_n_without_ties(self):
        self.assertAlmostEqual(chance(10, [("k", 3)])["top 3"], 0.3)
        self.assertAlmostEqual(chance(10, [("k", 3)], best=2)["top 3"], 1 - 21 / 45)


class GraderTargetTest(unittest.TestCase):
    def setUp(self):
        self.marks = {f"p{i}": {"a": float(i), "b": float(10 - i), "c": float(10 - i)} for i in range(6)}
        self.marks["p6"] = {"a": 1.0, "b": 2.0}  # only two graders: left out

    def test_other_graders_mean_is_the_target(self):
        targets = {t["grader"]: t for t in grader_targets(self.marks)}
        self.assertEqual(sorted(targets), ["a", "b", "c"])
        a = targets["a"]
        self.assertEqual(len(a["papers"]), 6)
        np.testing.assert_allclose(a["others"], [10 - i for i in range(6)])
        np.testing.assert_allclose(targets["b"]["others"], [(i + 10 - i) / 2 for i in range(6)])

    def test_graders_with_too_few_papers_are_dropped(self):
        marks = {f"p{i}": {"a": 1.0, "b": 2.0, "c": 3.0} for i in range(5)}
        marks["p5"] = {"a": 1.0, "b": 2.0, "d": 3.0}
        self.assertEqual([t["grader"] for t in grader_targets(marks)], ["a", "b", "c"])

    def test_ceiling_scores_grader_and_model_on_the_same_target(self):
        targets = grader_targets(self.marks)
        model = {p: -float(p[1:]) for p in self.marks}  # agrees with b and c, not with a
        result = ceiling_hits(targets, {"M1": model}, [("k", 1)])
        # For a, the others' best is p0 and a picks p5 (miss). For b and c, the other two average 5
        # on every paper, so every paper ties for best and any pick hits.
        self.assertAlmostEqual(result["one human"]["top 1"], 2 / 3)
        # The model picks p0: a hit against a's target, and a hit on the all-tied targets.
        self.assertAlmostEqual(result["M1"]["top 1"], 1.0)


class FilterAndRuleTest(unittest.TestCase):
    def test_all_zero_and_out_of_range_rows_are_dropped(self):
        row = dict(intro="10", national="15", international="15", resolutions="30", format="5")
        self.assertEqual(usable_total(row, "Any"), 75)
        self.assertIsNone(usable_total(dict(row, intro="0", national="0", international="0", resolutions="0",
                                            format="0"), "Any"))
        self.assertIsNone(usable_total(dict(row, resolutions="41"), "Any"))

    def test_r8_picks_the_smallest_share_whose_lower_bound_reaches_080(self):
        entry = {f"top {p}%": dict(low=low) for p, low in ((10, 0.3), (20, 0.6), (30, 0.81), (40, 0.9), (50, 0.95))}
        self.assertEqual(recommend(entry), "top 30%")
        self.assertIsNone(recommend({k: dict(low=0.5) for k in entry}))


if __name__ == "__main__":
    unittest.main()
