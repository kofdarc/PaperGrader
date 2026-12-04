"""Tests for pooled_third_reading.py on synthetic panels; nothing private is read."""
import unittest

import numpy as np

import pooled_third_reading as tr


class BudgetTests(unittest.TestCase):
    def test_rounded_up_to_a_whole_paper(self):
        self.assertEqual(1, tr.third_count(5, 0.1))   # 0.5 papers -> 1
        self.assertEqual(2, tr.third_count(10, 0.2))  # exactly 2, not 3 from floating point
        self.assertEqual(5, tr.third_count(10, 0.5))
        self.assertEqual(3, tr.third_count(3, 1.0))


class ChooseTests(unittest.TestCase):
    def test_highest_priorities_first(self):
        chosen = tr.choose([1, 9, 5, 7], 2, np.zeros(4))
        self.assertEqual({1, 3}, set(chosen.tolist()))

    def test_ties_at_the_edge_follow_the_draw(self):
        priority = [5, 1, 5, 5]
        self.assertEqual([2], tr.choose(priority, 1, np.array([0.9, 0.0, 0.1, 0.5])).tolist())
        self.assertEqual([3], tr.choose(priority, 1, np.array([0.9, 0.0, 0.6, 0.5])).tolist())


class PolicyTests(unittest.TestCase):
    def test_third_reading_only_on_chosen_papers(self):
        a, b, c = np.array([10., 20., 30.]), np.array([20., 20., 10.]), np.array([30., 50., 20.])
        score = tr.policy(a, b, c, [1])
        self.assertTrue(np.allclose([15., 30., 20.], score))

    def test_inputs_are_not_changed(self):
        a, b, c = np.array([1., 2.]), np.array([3., 4.]), np.array([5., 6.])
        tr.policy(a, b, c, [0, 1])
        self.assertTrue(np.allclose([1., 2.], a))

    def test_priorities(self):
        a, b = np.array([10., 20., 30.]), np.array([30., 20., 30.])
        order = tr.priorities(a, b, {"M4": np.array([3., 2., 1.])})
        self.assertTrue(np.allclose([20., 0., 0.], order["disagreement"]))
        self.assertTrue(np.allclose([0., 0., 0.], order["random"]))
        # A + B = 40, 40, 60 -> percentile ranks 0.5, 0.5, 1; M4 3, 2, 1 -> 1, 2/3, 1/3
        self.assertTrue(np.allclose([0.5, 1 / 6, 2 / 3], order["M4"]))


class CaseTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.a = rng.integers(40, 90, 12).astype(float)
        self.b = self.a + rng.integers(-20, 20, 12)
        self.c = self.a + rng.integers(-20, 20, 12)
        self.others = {"M4": self.a + rng.normal(0, 5, 12)}
        self.tiebreaks = [rng.random(12) for _ in range(5)]

    def test_reading_every_paper_recovers_the_target(self):
        result = tr.case(self.a, self.b, self.c, self.others, self.tiebreaks, budgets=(1.0,))
        for trigger in ("disagreement", "M4", "random"):
            self.assertAlmostEqual(1.0, result["arms"][tr.arm_name(trigger, 1.0)]["spearman"])
        self.assertAlmostEqual(1.0, result["arms"]["three chairs"]["spearman"])

    def test_gap_rule_counts_its_readings(self):
        result = tr.case(self.a, self.b, self.c, self.others, self.tiebreaks, budgets=(0.2,), gap_points=10)
        self.assertEqual(int((np.abs(self.a - self.b) >= 10).sum()), result["gap_readings"])

    def test_constant_target_is_dropped(self):
        same = np.full(6, 50.)
        self.assertIsNone(tr.case(same, same, same, {}, [np.zeros(6)]))


class ReadingTests(unittest.TestCase):
    def test_three_readings(self):
        self.assertIn("model chooses", tr.reading(dict(low=0.01, high=0.05)))
        self.assertIn("disagreement chooses", tr.reading(dict(low=-0.05, high=-0.01)))
        self.assertEqual("no difference shown", tr.reading(dict(low=-0.01, high=0.02)))


if __name__ == "__main__":
    unittest.main()
