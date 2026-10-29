import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

from baselines import TARGETS
from benchmark import averaged_predictions, grader_correlations, panel_rows


def panel_fixture(shift=0):
    records = [(dict(paper_id=pid, grader_id=gid, committee="C"), [q + offset + (shift if gid == "G1" else 0)] * 5)
               for pid, q in [("P1", 1), ("P2", 2), ("P3", 4)]
               for gid, offset in [("G1", 0), ("G2", 10), ("G3", 20)]]
    predictions = {("m", t, pid): value for t in TARGETS for pid, value in [("P1", -1), ("P2", 0), ("P3", 1)]}
    return panel_rows(records, {"P1", "P2", "P3"}, predictions, "m")


class BenchmarkTests(unittest.TestCase):
    def test_predictions_average_repeats_for_selected_models(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "predictions.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["model", "target", "paper_id", "predicted_centered"])
                writer.writeheader()
                writer.writerows([dict(model="m", target="total", paper_id="P1", predicted_centered=1),
                                  dict(model="m", target="total", paper_id="P1", predicted_centered=3),
                                  dict(model="other", target="total", paper_id="P1", predicted_centered=9)])
            self.assertEqual(averaged_predictions(path, ["m"]), {("m", "total", "P1"): 2.0})

    def test_scorers_are_paired_on_each_graders_papers(self):
        rows = [dict(committee="C", grader_id=g, paper_id=str(i)) for g in ["G1", "G2"] for i in range(3)]
        reference = np.asarray([1., 2., 3., 1., 2., 3.])
        # Human strictness differs by grader but ranks perfectly; the model ranks one grader's papers backwards.
        human = reference + np.asarray([-10.] * 3 + [10.] * 3)
        model = np.asarray([1., 2., 3., 3., 2., 1.])
        result = grader_correlations(rows, reference, dict(human=human, model=model))
        self.assertAlmostEqual(result["C"]["human"], 1)
        self.assertAlmostEqual(result["C"]["model"], 0)

    def test_grader_dropped_when_any_scorer_undefined(self):
        rows = [dict(committee="C", grader_id="G1", paper_id=str(i)) for i in range(3)]
        reference = np.asarray([1., 2., 3.])
        result = grader_correlations(rows, reference, dict(human=np.asarray([5., 5., 5.]), model=reference))
        self.assertEqual(result, {})

    def test_reference_grader_never_enters_a_panel(self):
        original, changed = panel_fixture(), panel_fixture(shift=100)
        self.assertEqual(len(original), 3 * 3 * 2)
        for left, right in zip(original, changed):
            if left["grader_id"].startswith("G1|"):
                for name in ["fewer_humans", "humans", "humans_with_model"]:
                    np.testing.assert_allclose(left[name], right[name])

    def test_model_replaces_grader_on_their_own_scale(self):
        rows = [r for r in panel_fixture() if r["grader_id"] == "G1|G3"]
        # G3 grades 21, 22, 24 (mean 22.33); the replacement keeps that mean and spread.
        replaced = np.asarray([2 * r["humans_with_model"][0] - r["fewer_humans"][0] for r in rows])
        self.assertAlmostEqual(replaced.mean(), np.mean([21, 22, 24]))
        self.assertAlmostEqual(replaced.std(), np.std([21, 22, 24]))
        self.assertEqual([r["panel_size"] for r in rows], [2, 2, 2])


if __name__ == "__main__":
    unittest.main()
