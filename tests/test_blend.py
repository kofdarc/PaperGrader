import unittest

import numpy as np

from blend import blend, choose_weight, fold_predictions


def committees(count, size):
    return np.repeat([f"C{i}" for i in range(count)], size)


class BlendTests(unittest.TestCase):
    def test_blend_ignores_each_models_scale(self):
        rng = np.random.default_rng(0)
        first, second = rng.normal(size=20), rng.normal(size=20)
        np.testing.assert_allclose(blend(first, second, 0.3), blend(50 * first, 0.1 * second, 0.3))

    def test_weight_follows_the_informative_model(self):
        rng = np.random.default_rng(1)
        groups = committees(6, 10)
        truth = rng.normal(size=60)
        noise = rng.normal(size=60)
        self.assertEqual(choose_weight(noise, truth, truth, groups), 1.0)
        self.assertEqual(choose_weight(truth, noise, truth, groups), 0.0)
        # Equal information on both sides is a tie, broken toward the middle.
        self.assertEqual(choose_weight(truth, truth, truth, groups), 0.5)

    def test_held_out_labels_never_reach_the_weight_or_predictions(self):
        rng = np.random.default_rng(2)
        groups = committees(10, 12)
        x_first = rng.normal(size=(120, 4))
        x_second = np.column_stack([x_first, rng.normal(size=(120, 30))])
        y = x_first[:, 0] + x_second[:, 6] + rng.normal(scale=0.5, size=120)
        weights = np.ones(120)
        train = ~np.isin(groups, ["C0", "C1"])
        first, w_first = fold_predictions(x_first, x_second, y, weights, groups, train, [1.0, 10.0], 5)
        changed = y.copy()
        changed[~train] = rng.normal(size=(~train).sum()) * 100
        second, w_second = fold_predictions(x_first, x_second, changed, weights, groups, train, [1.0, 10.0], 5)
        self.assertEqual(w_first, w_second)
        for model in first:
            np.testing.assert_array_equal(first[model], second[model])


if __name__ == "__main__":
    unittest.main()
