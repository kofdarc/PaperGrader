"""The public comparison checker (scripts/check_public_comparison.py) and the output guard of the reviewer
re-check (scripts/recheck_final_comparison.py). Both run on committed files only; nothing private is read."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import check_public_comparison as checker  # noqa: E402
import recheck_final_comparison as recheck  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


class PublicComparisonTests(unittest.TestCase):
    def copy_records(self, folder):
        # every committed record the checker reads: its module-level paths to .json and .md files
        names = [value for key, value in vars(checker).items() if key.isupper() and isinstance(value, str)
                 and value.endswith((".json", ".md")) and (ROOT / value).is_file()]
        for name in names:
            target = Path(folder) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)

    def test_committed_records_pass(self):
        checks = checker.run(ROOT)
        self.assertEqual([], checks.failed)
        details = {name: detail for name, _, detail in checks.rows}
        self.assertIn("7 of 9", details[f"M1 {checker.SHORTLIST} shortlist held the best paper, final_test"])
        self.assertIn("7 of 9", details[f"{checker.LENGTH} {checker.SHORTLIST} shortlist held the best paper, final_test"])
        self.assertIn("29 of 31", details[f"M1 {checker.SHORTLIST} shortlist held the best paper, development"])
        self.assertIn("44 of 48", details["chair comparison: M4 reading list held the other chairs' best paper"])
        self.assertIn("(3 - 3) / 48", details["chair comparison, development: 'M4 - one chair' reading-list "
                                              "difference from discordant cases"])
        self.assertIn("1980 - 182 = 1798", details["grade log: gaps = events - chair-committee-days (the first "
                                                   "event of a day has no gap)"])

    def failed_after(self, name, change):
        """Copy the records, change one JSON record in the copy, and return the names of the failed checks."""
        with tempfile.TemporaryDirectory() as folder:
            self.copy_records(folder)
            path = Path(folder) / name
            record = json.loads(path.read_text(encoding="utf-8"))
            change(record)
            path.write_text(json.dumps(record), encoding="utf-8")
            return [row[0] for row in checker.run(folder).failed]

    def test_every_check_says_whether_it_recomputes_or_quotes(self):
        checks = checker.run(ROOT)
        self.assertEqual({checker.RECOMPUTED, checker.QUOTED}, set(checks.kinds.values()))
        self.assertEqual(len(checks.rows), checks.count(checker.RECOMPUTED) + checks.count(checker.QUOTED))
        for document in (checker.README, checker.DECISION, checker.CHAIRS_README):
            self.assertEqual(checker.QUOTED, checks.kinds[f"{document} quotes B1 on the final test"])
        self.assertEqual(checker.RECOMPUTED, checks.kinds["1,500-word timing: median seconds"])

    def test_a_document_drifting_from_its_record_is_caught_as_a_quote(self):
        with tempfile.TemporaryDirectory() as folder:
            self.copy_records(folder)
            path = Path(folder) / checker.DECISION
            path.write_text(path.read_text(encoding="utf-8").replace("+0.033 [0.028, 0.038]",
                                                                     "+0.032 [0.028, 0.037]"), encoding="utf-8")
            checks = checker.run(folder)
        failed = [row[0] for row in checks.failed]
        self.assertEqual([f"{checker.DECISION} quotes B1 on the final test"], failed)
        self.assertEqual(checker.QUOTED, checks.kinds[failed[0]])

    def test_a_changed_discordant_count_is_caught(self):
        def change(record):
            record["development"]["part_a"]["reading_list_discordant_cases"]["M4 - one chair"][
                "first_hits_second_misses"] = 4.0
        self.assertIn("chair comparison, development: 'M4 - one chair' reading-list difference from discordant "
                      "cases", self.failed_after(checker.CHAIRS, change))

    def test_grade_log_counts_that_do_not_add_up_are_caught(self):
        def change(record):
            record["papers_by_number_of_chairs"]["3"] += 1
        failed = self.failed_after(checker.CADENCE, change)
        self.assertIn("grade log: grade events = sum of papers times their number of chairs", failed)
        self.assertIn("grade log: papers by number of chairs add up to the papers", failed)

    def test_a_timing_summary_that_does_not_match_its_timings_is_caught(self):
        def change(record):
            record["seconds"][0] = 2.0     # a new worst case the stored max_seconds does not show
        self.assertIn("1,500-word timing: worst seconds", self.failed_after(checker.BOUNDARY, change))

    def test_an_untruncated_text_is_caught(self):
        def change(record):
            record["full_tokens"][0] = 900
        self.assertIn("1,500-word timing: every text longer than the model reads (truncated)",
                      self.failed_after(checker.BOUNDARY, change))

    def test_a_changed_committee_value_is_caught(self):
        with tempfile.TemporaryDirectory() as folder:
            self.copy_records(folder)
            path = Path(folder) / checker.CONFIRMATION
            record = json.loads(path.read_text(encoding="utf-8"))
            first = sorted(record["per_committee_year"]["M4"])[0]
            record["per_committee_year"]["M4"][first] += 0.01
            path.write_text(json.dumps(record), encoding="utf-8")
            failed = [name for name, _, _ in checker.run(folder).failed]
        self.assertIn("M4 mean Spearman, all (9 c-y)", failed)
        self.assertIn("M4 - M1 paired mean, all", failed)

    def test_half_up_rounding_matches_the_readme(self):
        self.assertEqual("0.507", checker.three(0.5065))
        self.assertEqual("+0.041", checker.three(0.0408, sign=True))
        self.assertEqual("-0.012", checker.three(-0.0123, sign=True))
        self.assertEqual("0.000", checker.three(-0.0))     # a stored -0.0 is written as zero, no sign
        self.assertEqual("0.008", checker.three(0.0075))   # half up, as the documents round


class RecheckOutputGuardTests(unittest.TestCase):
    def test_refuses_protected_folders(self):
        for name in ("docs/runs/x.json", "models/x.json", "artifacts/finetune/final/x.json",
                     "artifacts/pooled/x.json", "data/x.json"):
            with self.assertRaises(SystemExit):
                recheck.safe_output(ROOT / name, root=ROOT)

    def test_refuses_the_committed_confirmation(self):
        with self.assertRaises(SystemExit):
            recheck.safe_output(ROOT / recheck.CONFIRMATION, root=ROOT)

    def test_refuses_an_existing_file_and_accepts_a_new_one(self):
        with tempfile.TemporaryDirectory() as folder:
            existing = Path(folder) / "done.json"
            existing.write_text("{}", encoding="utf-8")
            with self.assertRaises(SystemExit):
                recheck.safe_output(existing, root=ROOT)
            self.assertEqual((Path(folder) / "new.json").resolve(),
                             recheck.safe_output(Path(folder) / "new.json", root=ROOT))


if __name__ == "__main__":
    unittest.main()
