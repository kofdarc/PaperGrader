import unittest

import numpy as np

from baselines import (TARGETS, balanced_group_folds, center_by_group, extract_features,
                       fit_ridge, special_predictions, within_committee_permutation_test)


class BaselineTests(unittest.TestCase):
    def test_features_use_sections_and_references(self):
        record = {
            "sections": {
                "introduction": "A short introduction.",
                "national": "The country signed a treaty.",
                "international": "The United Nations adopted resolution 12.",
                "resolutions": "We propose creating a fund.",
                "references": "https://example.org\nAuthor. Title.",
            }
        }
        result = extract_features(record)
        self.assertEqual(result["words_introduction"], 3)
        self.assertGreaterEqual(result["treaty_mentions"], 2)
        self.assertGreaterEqual(result["un_body_mentions"], 1)
        self.assertGreaterEqual(result["proposal_mentions"], 2)
        self.assertEqual(result["reference_url_count"], 1)

    def test_group_folds_are_disjoint_and_complete(self):
        groups = ["A"] * 5 + ["B"] * 4 + ["C"] * 3 + ["D"] * 2
        folds = balanced_group_folds(groups, 3, 7)
        flattened = [group for fold in folds for group in fold]
        self.assertEqual(set(flattened), set(groups))
        self.assertEqual(len(flattened), len(set(flattened)))

    def test_group_centering_has_zero_means(self):
        values = np.array([[1.0], [3.0], [10.0], [14.0]])
        centered = center_by_group(values, ["A", "A", "B", "B"])
        np.testing.assert_allclose(centered, [[-1], [1], [-2], [2]])

    def test_ridge_recovers_simple_signal(self):
        x = np.array([[-2.0], [-1.0], [1.0], [2.0]])
        y = x[:, 0] * 3
        coefficient = fit_ridge(x, y, np.ones(4), alpha=0.0)
        self.assertAlmostEqual(coefficient[0], 3.0)

    def test_permutation_test_keeps_committees_separate(self):
        rows = ([{"committee": "A"}] * 4) + ([{"committee": "B"}] * 4)
        truth = np.array([1, 2, 3, 4, 11, 12, 13, 14], dtype=float)
        observed, low, high, p_value = within_committee_permutation_test(
            rows, truth, truth.copy(), seed=9, replicates=199
        )
        self.assertAlmostEqual(observed, 1.0)
        self.assertLess(high, observed)
        self.assertLessEqual(p_value, 0.02)

    def proposal_data(self):
        rng = np.random.default_rng(0)
        x = rng.normal(size=(120, 3))
        total = x[:, 0] + .1 * rng.normal(size=120)
        # Criteria share the total's signal at different scales; format is unrelated noise.
        y = np.column_stack([.15 * total, .2 * total, .2 * total, .4 * total, rng.normal(size=120), total])
        return x, y, np.ones(120), np.asarray([f"C{i % 6}" for i in range(120)])

    def test_reused_total_rescales_one_prediction_per_criterion(self):
        x, y, w, groups = self.proposal_data()
        prediction, chosen = special_predictions("total_reused", x[:100], x[100:], y[:100], w[:100], groups[:100],
                                                 [0.1, 1], 1)
        self.assertEqual(prediction.shape, (20, len(TARGETS)))
        np.testing.assert_allclose(prediction[:, 3] / prediction[:, 5], .4, rtol=.05)
        self.assertLess(abs(prediction[:, 4]).max(), abs(prediction[:, 5]).max() / 3)

    def test_gradient_boosting_learns_a_threshold(self):
        x, y, w, groups = self.proposal_data()
        y = np.column_stack([np.where(x[:, 1] > 0, 1.0, -1.0)] * len(TARGETS))
        prediction, chosen = special_predictions("handcrafted_gbm", x[:100], x[100:], y[:100], w[:100],
                                                 groups[:100], [1], 1)
        self.assertTrue(all(c.startswith("depth") for c in chosen))
        self.assertGreater(np.corrcoef(prediction[:, 0], y[100:, 0])[0, 1], .9)


if __name__ == "__main__":
    unittest.main()
