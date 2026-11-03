import tempfile
import unittest
from pathlib import Path

import numpy as np

from final_model import train
from format_rules import CHECKS
from grade import assess, collect, human_flags, likely_ranks, place
from test_final_model import fixture
from test_format_rules import BODY, compliant_body, docx, paragraph


def grade_row(pid, gid, total):
    return dict(paper_id=pid, grader_id=gid), [0, 0, 0, total, 0]


class GradeTests(unittest.TestCase):
    def test_files_with_the_same_name_are_one_paper(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / name for name in ["a.docx", "a.pdf", "b.pdf"]]
            for path in paths:
                path.write_bytes(b"")
            self.assertEqual({k: sorted(v) for k, v in collect(paths).items()}, {"a": ["pdf", "word"], "b": ["pdf"]})
            self.assertEqual(sorted(collect([folder])), ["a", "b"])
            (Path(folder) / "c.txt").write_bytes(b"")
            with self.assertRaises(SystemExit):
                collect([Path(folder) / "c.txt"])
            (Path(folder) / "d.doc").write_bytes(b"")
            with self.assertRaisesRegex(SystemExit, "resave it as .docx"):
                collect([folder])

    def test_positions_are_placed_on_the_user_distribution(self):
        grades = place([3.0, -1.0, 0.5, -2.5], 70, 10)
        self.assertEqual(list(np.argsort(-grades)), [0, 2, 1, 3])
        self.assertAlmostEqual(grades.mean(), 70)
        # Only the order matters, not the size of the predicted gaps.
        np.testing.assert_allclose(place([30.0, -1.0, 0.5, -2.5], 70, 10), grades)

    def test_likely_ranks_widen_with_the_error(self):
        best, worst = likely_ranks([10, 4, 3, -8], 2)
        self.assertEqual((best, worst), ([1, 2, 2, 4], [1, 3, 3, 4]))

    def test_flags_strict_graders_disagreement_and_model_gaps(self):
        grades = []
        for i, quality in enumerate([60, 70, 80, 90]):
            grades += [grade_row(f"P{i}", "A", quality + 10), grade_row(f"P{i}", "B", quality - 10)]
        grades.append(grade_row("P0", "C", 30))  # C disagrees sharply on P0 only
        deviations = dict(P0=-12.0, P1=-4.0, P2=4.0, P3=40.0)
        flags, graders, consensus, components = human_flags(grades, deviations, error=5)
        self.assertEqual(components, 1)
        offsets = {g["grader"]: g["offset"] for g in graders}
        self.assertGreater(offsets["A"], 9)
        self.assertTrue(any("lenient" in f for f in flags["P1"]))
        self.assertTrue(any("disagree" in f for f in flags["P0"]))
        self.assertTrue(any("above the dais consensus" in f for f in flags["P3"]))

    def test_a_committee_is_ranked_and_a_lone_paper_rejected(self):
        model = train(fixture(), [0.1], 1)
        run = dict(penalties=dict(zip(CHECKS, np.full(len(CHECKS), .25))))
        with tempfile.TemporaryDirectory() as folder:
            short, long = Path(folder) / "short", Path(folder) / "long"
            short.mkdir(), long.mkdir()
            papers = {"short": dict(word=docx(short, compliant_body())),
                      "long": dict(word=docx(long, paragraph(BODY * 4) * 4 + compliant_body()))}
            rows, _ = assess(papers, model, run, 70, 10, error=1)
            with self.assertRaises(SystemExit):
                assess({"short": papers["short"]}, model, run, 70, 10)
        self.assertEqual([r["paper"] for r in rows], ["long", "short"])
        self.assertGreater(rows[0]["grade"], 70)
        self.assertGreater(70, rows[1]["grade"])
        # Page placement and the emblem need the PDF.
        self.assertIn("image_top_right", rows[0]["unknown_checks"])


if __name__ == "__main__":
    unittest.main()
