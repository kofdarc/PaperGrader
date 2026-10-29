import unittest

from error_analysis import subgroup_table, within_committee_tercile


def papers_with_bias(bias):
    """Six committees; papers marked 'yes' are under-rated by `bias`, the rest balance them out."""
    papers, flag = {}, {}
    for c in range(6):
        for i in range(6):
            pid = f"C{c}P{i}"
            residual = bias if i < 2 else -bias / 2
            papers[pid] = dict(committee=f"C{c}", actual=residual, predicted=0.0, residual=residual)
            flag[pid] = "yes" if i < 2 else "no"
    return papers, flag


class SubgroupTests(unittest.TestCase):
    def test_systematic_under_rating_is_flagged(self):
        papers, flag = papers_with_bias(3.0)
        rows = {r["level"]: r for r in subgroup_table(papers, {"group": flag}, seed=1, replicates=200)}
        self.assertTrue(rows["yes"]["biased"])
        self.assertAlmostEqual(rows["yes"]["mean_residual"], 3.0)

    def test_whole_committee_levels_are_not_judged(self):
        papers, _ = papers_with_bias(3.0)
        by_committee = {pid: "first" if p["committee"] in ("C0", "C1", "C2") else "second" for pid, p in papers.items()}
        rows = subgroup_table(papers, {"committee_group": by_committee}, seed=1, replicates=200)
        self.assertFalse(any(r["judged"] or r["biased"] for r in rows))

    def test_terciles_are_within_each_committee(self):
        values = {"a1": 1, "a2": 2, "a3": 3, "b1": 100, "b2": 200, "b3": 300}
        thirds = within_committee_tercile(values, {p: p[0] for p in values})
        self.assertEqual((thirds["a1"], thirds["a3"], thirds["b1"], thirds["b3"]), ("low", "high", "low", "high"))


if __name__ == "__main__":
    unittest.main()
