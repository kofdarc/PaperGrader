import json
import unittest

from gemini_compare import CONTENT, choose, grade_payload, summarise, validate_grade


def record(pid, committee, method="ordered_paragraphs"):
    sections = dict(introduction="i", national="n", international="t", resolutions="r", references="s")
    return dict(paper_id=pid, committee=committee, section_method=method, sections=sections, text="x",
                text_sha256="a", sections_sha256="b")


class GeminiCompareTests(unittest.TestCase):
    def test_scores_must_be_whole_numbers_within_the_rubric(self):
        good = dict(introduction=15, national=0, international=20, resolutions=40)
        self.assertEqual(list(validate_grade(good).values()), [15, 0, 20, 40])
        for bad in [dict(good, resolutions=41), dict(good, introduction=12.5), dict(good, national=-1), {}]:
            with self.assertRaises(ValueError):
                validate_grade(bad)

    def test_payload_holds_only_the_body_sections_and_context(self):
        body = grade_payload(record("P1", "WHO"), "Vaccines", "Spain")
        sent = json.loads(body["contents"][0]["parts"][0]["text"])
        self.assertEqual(set(sent), {"committee", "topic", "country", "sections"})
        self.assertEqual(set(sent["sections"]), {"introduction", "national", "international", "resolutions"})
        self.assertIn("0-40", body["systemInstruction"]["parts"][0]["text"])

    def test_samples_come_from_allowed_committees_and_are_repeatable(self):
        records = [record(f"P{i}", "ABC"[i // 12]) for i in range(36)] + [record("Q1", "D")]
        sample = choose(records, {"A", "B", "D"}, committees=5, per_committee=10, seed=3)
        self.assertEqual(sorted(sample), ["A", "B"])  # C is not allowed; D is too small
        self.assertTrue(all(len({r["paper_id"] for r in members}) == 10 for members in sample.values()))
        again = choose(records, {"A", "B", "D"}, committees=5, per_committee=10, seed=3)
        self.assertEqual({c: [r["paper_id"] for r in m] for c, m in sample.items()},
                         {c: [r["paper_id"] for r in m] for c, m in again.items()})
        self.assertEqual(len(CONTENT), 4)

    def test_summary_skips_committees_without_a_correlation(self):
        per_committee = {"A": dict(x=0.5, y=0.2), "B": dict(x=float("nan"), y=0.4), "C": dict(x=0.7, y=0.3)}
        rows = {r["scorer"]: r for r in summarise(per_committee, ["x", "y"], "y", seed=1)}
        self.assertAlmostEqual(rows["x"]["mean"], 0.6)
        self.assertEqual(rows["x"]["committees"], 2)
        self.assertAlmostEqual(rows["x"]["minus"], 0.35)
        self.assertNotIn("minus", rows["y"])


if __name__ == "__main__":
    unittest.main()
