"""scripts/check_sample.py: the synthetic committee ranked through the command line and the API matches the
committed expected result (docs/expected/), and a changed answer is reported."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "scripts"))
import check_sample  # noqa: E402


class CheckSampleTests(unittest.TestCase):
    def test_cli_and_api_match_the_expected_files(self):
        done = subprocess.run([sys.executable, "scripts/check_sample.py"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("MATCH", done.stdout)
        self.assertNotIn("DIFFERENCES", done.stdout)

    def test_expected_files_are_not_under_sample(self):
        # test_sample.py compares every file under sample/ (except its README) with the generator's output.
        self.assertTrue(check_sample.EXPECTED_CSV.is_file())
        self.assertNotIn("sample", check_sample.EXPECTED.relative_to(ROOT).parts)

    def test_a_changed_rank_is_reported(self):
        expected = check_sample.read_csv_text(check_sample.EXPECTED_CSV.read_text(encoding="utf-8"))
        changed = [dict(r) for r in expected]
        changed[0]["rank"], changed[1]["rank"] = changed[1]["rank"], changed[0]["rank"]
        self.assertEqual(check_sample.differences(expected, expected, "same"), [])
        self.assertEqual(len(check_sample.differences(expected, changed, "changed")), 2)


if __name__ == "__main__":
    unittest.main()
