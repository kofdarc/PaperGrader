"""The synthetic sample (scripts/make_sample.py): deterministic, gradable, rankable by the API, and
readable by the study code. Everything runs in temporary folders; the data is invented."""

import logging
import sys
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

import api
import grade
import pooled_eval

sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import make_sample  # noqa: E402
import prepare_sample  # noqa: E402


def snapshot(folder):
    """Every file's bytes; the CSV's line endings are normalised, as Git may convert them on checkout."""
    return {p.relative_to(folder).as_posix(): p.read_bytes().replace(b"\r\n", b"\n") if p.suffix == ".csv"
            else p.read_bytes() for p in sorted(Path(folder).rglob("*")) if p.is_file()}


class SampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        api.log.setLevel(logging.WARNING)  # the per-request count line is not needed in test output
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name) / "sample"
        cls.rows = make_sample.generate(cls.root)
        cls.committee = cls.root / "2026" / make_sample.COMMITTEES[0]["folder"]

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_same_seed_gives_identical_files(self):
        with tempfile.TemporaryDirectory() as other:
            make_sample.generate(other)
            self.assertEqual(snapshot(self.root), snapshot(other))
        with tempfile.TemporaryDirectory() as other:
            changed = make_sample.generate(other, seed=make_sample.SEED + 1)
        self.assertNotEqual([r["score"] for r in self.rows], [r["score"] for r in changed])
        # The committed sample/ is exactly what the generator writes (its README is written by hand).
        committed = Path(__file__).resolve().parents[1] / "sample"
        if committed.is_dir():
            files = {k: v for k, v in snapshot(committed).items() if k != "README.md"}
            self.assertEqual(files, snapshot(self.root))

    def test_layout_and_every_paper_says_it_is_synthetic(self):
        self.assertEqual(len(self.rows), 60)
        self.assertEqual(len({r["folder"] for r in self.rows}), 6)
        self.assertTrue(all(r["synthetic"] == "yes" for r in self.rows))
        from text_pipeline import extract_docx
        text = extract_docx(next(self.committee.glob("*.docx")))[0]
        self.assertTrue(text.startswith(make_sample.NOTICE))

    def test_a_sample_committee_is_graded_and_ranked(self):
        model, format_run, error = grade.load_inputs(grade.DEFAULT_MODEL, "no-such-file.json", "no-such-file.csv")
        self.assertIsNone(format_run)
        rows, _ = grade.assess(grade.collect([self.committee]), model, format_run, 70.0, 14.0, error)
        self.assertEqual(sorted(r["rank"] for r in rows), list(range(1, 11)))
        self.assertFalse([r for r in rows if r.get("not_graded")])
        # The API gives the same order for the same files.
        client = TestClient(api.create_app(format_run_path="no-such-file.json", force_ridge=True))
        files = [("files", (p.name, p.read_bytes(), "application/octet-stream"))
                 for p in sorted(self.committee.glob("*.docx"))]
        response = client.post("/rank", files=files)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual([p["paper"] for p in response.json()["ranked"]], [r["paper"] for r in rows])

    def test_prepared_records_load_in_the_study_code(self):
        with tempfile.TemporaryDirectory() as output:
            records, kept = prepare_sample.prepare(self.root, output)
            data = pooled_eval.load(output)
        self.assertEqual(len(kept), 60)
        self.assertEqual(len(data["records"]), 60)
        self.assertEqual(sorted(set(data["year"])), [2025, 2026])
        self.assertEqual(len(set(data["family"])), 3)
        self.assertEqual(data["surface"].shape, (60, 15))


if __name__ == "__main__":
    unittest.main()
