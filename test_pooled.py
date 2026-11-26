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


def synthetic_paper(index, year, committee, length, quality, method="ordered"):
    body = " ".join(["policy"] * length + [f"term{index}"] * (index % 4))
    sections = dict(introduction=body, national=body, international=body,
                    resolutions=body + " propose" * (index % 3), references="Ref one.\nRef two." * (index % 2 + 1))
    if method == "ordered_unresolved":
        sections.update(introduction="", national="", international="", resolutions="")
    return dict(paper_id=f"S{index}", year=year, committee_year=f"{year}|{committee}",
                family=committee.rstrip(" I"), label=float(quality), sections=sections,
                body="\n\n".join([body] * 4), section_method=method)


def synthetic_set():
    rng = np.random.default_rng(3)
    records, index = [], 0
    for year in (2025, 2026):
        for committee in ("Alpha", "Beta", "Gamma I", "Gamma II", "Delta"):
            for i in range(8):
                length = int(rng.integers(20, 120))
                method = "ordered_unresolved" if i == 7 else "ordered"
                records.append(synthetic_paper(index, year, committee, length, length + rng.normal(0, 15), method))
                index += 1
    return records


class DeployedModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        import pooled_model
        cls.records = synthetic_set()
        model, cls.searches = pooled_model.train(cls.records, error=False)
        cls.model = json.loads(json.dumps(model))
        cls.data = pooled_model.prepare(cls.records)

    def test_json_model_reproduces_the_pipeline_ranking(self):
        from scipy.stats import rankdata
        from final_model import score
        from pooled_eval import within_group
        rows = score(self.model, [dict(r, committee=r["committee_year"]) for r in self.records])
        deviation = np.array([r["total_deviation"] for r in rows])
        reference = self.searches["total"].predict(self.data["surface"]) * self.model["targets"]["total"]["points_per_z"]
        groups = self.data["group"]
        # Same deviations up to the dropped intercept, so the same rank in every committee.
        np.testing.assert_allclose(within_group(deviation, groups), within_group(reference, groups), atol=1e-9)
        for group in np.unique(groups):
            mask = groups == group
            np.testing.assert_array_equal(rankdata(-deviation[mask], method="min"),
                                          np.array([r["total_rank"] for r in rows])[mask])

    def test_ranks_within_a_new_committee(self):
        from final_model import score
        new = [synthetic_paper(100 + i, 2027, "New", 30 + 25 * i, 0) for i in range(4)]
        for record in new:  # identical apart from length
            record["sections"]["resolutions"] = record["sections"]["introduction"]
            record["sections"]["references"] = "Ref one."
        rows = score(self.model, [dict(r, committee="batch") for r in new])
        self.assertEqual([r["total_rank"] for r in rows], [4, 3, 2, 1])
        self.assertAlmostEqual(sum(r["total_deviation"] for r in rows), 0, places=9)

    def test_saved_model_holds_no_text_or_ids(self):
        text = str(self.model)
        self.assertNotIn("policy", text)
        self.assertNotIn("S1", text)
        self.assertEqual(self.model["feature_rule"], "pooled_surface")


if __name__ == "__main__":
    unittest.main()
