import json
import unittest

import numpy as np

from baselines import TARGETS
from final_model import score, train


def paper(pid, committee, length, quality):
    body = " ".join(["word"] * length)
    return dict(paper_id=pid, committee=committee, weight=1.0,
                sections=dict(introduction=body, national=body, international=body, resolutions=body),
                targets={t: quality for t in TARGETS})


def fixture():
    return [paper(f"{c}{i}", c, 10 + 5 * i + (3 if c == "B" else 0), i + (20 if c == "B" else 0))
            for c in "ABCD" for i in range(5)]


class FinalModelTests(unittest.TestCase):
    def test_model_round_trips_and_ranks_within_committee(self):
        model = json.loads(json.dumps(train(fixture(), [0.1, 1], 1)))
        rows = score(model, [paper(f"N{i}", "New", 10 + 5 * i, 0) for i in range(4)])
        self.assertEqual([r["total_rank"] for r in rows], [4, 3, 2, 1])
        self.assertAlmostEqual(sum(r["total_deviation"] for r in rows), 0)

    def test_scores_ignore_committee_level_differences(self):
        model = train(fixture(), [1], 1)
        a = [paper(f"N{i}", "X", 10 + 5 * i, 0) for i in range(3)]
        b = json.loads(json.dumps(a))
        for record in b:
            # A shared bibliography shifts every paper's reference features by the same amount.
            record["sections"]["references"] = "Smith. Title. 2020.\nJones. Report. 2021."
        a, b = score(model, a), score(model, b)
        np.testing.assert_allclose([r["total_deviation"] for r in a], [r["total_deviation"] for r in b])

    def test_conference_distribution_is_saved(self):
        records = fixture()
        model = train(records, [1], 1)
        totals = [r["targets"]["total"] for r in records]
        self.assertAlmostEqual(model["label_mean"]["total"], np.mean(totals))
        self.assertAlmostEqual(model["label_sd"]["total"], np.std(totals))

    def test_single_paper_committee_is_rejected(self):
        model = train(fixture(), [1], 1)
        with self.assertRaises(ValueError):
            score(model, [paper("N1", "Alone", 10, 0)])

    def test_format_is_marked_diagnostic(self):
        model = train(fixture(), [1], 1)
        self.assertTrue(model["targets"]["crit5_format"]["diagnostic"])
        self.assertFalse(model["targets"]["total"]["diagnostic"])


if __name__ == "__main__":
    unittest.main()
