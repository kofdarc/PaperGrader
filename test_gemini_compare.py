import json
import unittest

from gemini_compare import CONTENT, choose, grade_payload, validate_grade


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

    def test_sample_comes_from_one_allowed_committee_and_is_repeatable(self):
        records = [record(f"P{i}", "A" if i < 12 else "B") for i in range(20)]
        committee, sample = choose(records, {"A"}, 10, seed=3)
        self.assertEqual(committee, "A")
        self.assertEqual(len({r["paper_id"] for r in sample}), 10)
        self.assertEqual([r["paper_id"] for r in sample], [r["paper_id"] for r in choose(records, {"A"}, 10, 3)[1]])
        self.assertEqual(len(CONTENT), 4)


if __name__ == "__main__":
    unittest.main()
