import unittest

import numpy as np

import pooled_data


class NameMatching(unittest.TestCase):
    def test_spelling_and_abbreviations_match(self):
        self.assertEqual(pooled_data.name_key("UAE"), pooled_data.name_key("United Arab Emirates"))
        self.assertEqual(pooled_data.name_key("Alghanistan"), pooled_data.name_key("Afghanistan"))
        self.assertEqual(pooled_data.name_key("US"), pooled_data.name_key("United States of America"))
        self.assertEqual(pooled_data.name_key("Côte d'Ivoire"), pooled_data.name_key("Cote dIvoire"))

    def test_ambiguous_names_stay_apart(self):
        self.assertNotEqual(pooled_data.name_key("Congo"),
                            pooled_data.name_key("Democratic Republic of the Congo"))

    def test_sessions_and_years_share_a_family(self):
        self.assertEqual(pooled_data.family("United Nations Human Rights Council II"),
                         pooled_data.family("United Nations Human Rights Council"))
        self.assertNotEqual(pooled_data.family("United Nations General Assembly Sixth Committee"),
                            pooled_data.family("United Nations General Assembly Fourth Committee"))


class Split(unittest.TestCase):
    def setUp(self):
        self.committee_years = ([(2025, f"Committee {i}") for i in range(10)] +
                                [(2026, f"Committee {i}") for i in range(5, 20)])

    def test_families_never_straddle_the_split(self):
        split = pooled_data.draw_split(self.committee_years, seed=1)
        test = {entry.split("|")[1] for entry in split["test_committee_years"]}
        development = {entry.split("|")[1] for entry in split["development_committee_years"]}
        self.assertFalse(test & development)
        self.assertEqual(len(split["test_families"]), round(0.2 * 20))

    def test_both_years_are_in_the_final_test(self):
        for seed in range(20):
            split = pooled_data.draw_split(self.committee_years, seed=seed)
            years = [entry.split("|")[0] for entry in split["test_committee_years"]]
            self.assertGreaterEqual(years.count("2025"), 2)
            self.assertGreaterEqual(years.count("2026"), 2)

    def test_same_seed_gives_same_split(self):
        self.assertEqual(pooled_data.draw_split(self.committee_years, seed=7),
                         pooled_data.draw_split(self.committee_years, seed=7))


class Metrics(unittest.TestCase):
    def test_pairwise_agreement(self):
        from pooled_eval import pairwise_agreement
        truth = np.array([1.0, 2.0, 3.0, 4.0])
        self.assertEqual(pairwise_agreement(truth, truth), 1.0)
        self.assertEqual(pairwise_agreement(truth, -truth), 0.0)
        # A tie in the human score is left out; a tie in the prediction counts as half.
        self.assertEqual(pairwise_agreement(np.array([1.0, 1.0, 2.0]), np.array([5.0, 9.0, 9.0])), 0.75)

    def test_centre_and_scale_within_group(self):
        from pooled_eval import within_group
        values = np.array([1.0, 3.0, 10.0, 30.0])
        groups = np.array(["a", "a", "b", "b"])
        np.testing.assert_allclose(within_group(values, groups), [-1, 1, -10, 10])
        np.testing.assert_allclose(within_group(values, groups, scale=True), [-1, 1, -1, 1])

    def test_rank_scale_blend_ignores_units(self):
        from pooled_eval import rank_scale
        groups = np.array(["a"] * 3 + ["b"] * 3)
        small = np.array([0.1, 0.2, 0.3, 3.0, 2.0, 1.0])
        np.testing.assert_allclose(rank_scale(small, groups), rank_scale(small * 1000, groups))


if __name__ == "__main__":
    unittest.main()
