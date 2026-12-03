import unittest

import numpy as np

from reliability import fitted_labels, human_references, summarize


def fixture():
    return [(dict(paper_id=pid, grader_id=gid, committee="C"), [q + offset] * 5)
            for pid, q in [("P1", 5), ("P2", 7), ("P3", 9)]
            for gid, offset in [("G1", -1), ("G2", 0), ("G3", 1)]]


class ReliabilityTests(unittest.TestCase):
    def test_held_grader_cannot_influence_any_reference(self):
        original, _ = human_references(fixture())
        changed = [(r, [v + 3 for v in values] if r["grader_id"] == "G1" else values)
                   for r, values in fixture()]
        updated, _ = human_references(changed)
        a = [r for r in original if r["grader_id"] == "G1"]
        b = [r for r in updated if r["grader_id"] == "G1"]
        for left, right in zip(a, b):
            np.testing.assert_allclose(left["refit_peer"], right["refit_peer"])
            np.testing.assert_allclose(left["raw_peer"], right["raw_peer"])
            self.assertEqual(left["peer_count"], 2)
            self.assertNotEqual(left["human"][0], right["human"][0])

    def test_shrinkage_and_total(self):
        unshrunk, _ = fitted_labels(fixture(), 0)
        shrunk, _ = fitted_labels(fixture(), 1)
        self.assertAlmostEqual(unshrunk["P1"]["values"][0], 5)
        self.assertAlmostEqual(shrunk["P1"]["values"][0], 5.5)
        self.assertAlmostEqual(shrunk["P1"]["values"][-1], 27.5)

    def test_no_peer_paper_is_not_scored(self):
        rows, refits = human_references([(dict(paper_id="P1", grader_id="G1", committee="C"), [5] * 5)])
        self.assertEqual(rows, [])
        self.assertEqual(refits[0]["remaining_grades"], 0)

    def test_disconnected_reference_is_marked(self):
        records = [(dict(paper_id=p, grader_id=g, committee="C"), [5] * 5)
                   for p, g in [("P1", "G1"), ("P2", "G1"), ("P1", "G2"), ("P2", "G3")]]
        rows, _ = human_references(records)
        self.assertTrue(all(r["reference_components"] == 2 for r in rows if r["grader_id"] == "G1"))

    def test_grader_rank_agreement_does_not_mix_strictness(self):
        rows = [dict(paper_id=str(i), committee="C", grader_id=g)
                for g in ["G1", "G2"] for i in range(3)]
        truth = np.tile(np.asarray([1., 2., 3., 1., 2., 3.])[:, None], (1, 6))
        human = truth + np.asarray([-10.] * 3 + [10.] * 3)[:, None]
        pooled = summarize(rows, truth, human, "test", 1)
        macro = summarize(rows, truth, human, "test", 1, by_grader=True)
        self.assertAlmostEqual(macro[0]["spearman"], 1)
        self.assertLess(pooled[0]["spearman"], .6)


if __name__ == "__main__":
    unittest.main()
