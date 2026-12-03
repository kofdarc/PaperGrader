"""scripts/verify_results.py: the recorded results re-derive from the committed records, and a changed record
is caught. Reads committed files only; no private data, no model."""

import copy
import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "scripts"))
import verify_results  # noqa: E402


class VerifyResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = verify_results.load_records()
        cls.results = dict(verify_results.run_checks(cls.records))

    def assert_group_passes(self, prefix):
        title = next(t for t in self.results if t.startswith(prefix))
        failed = [r for r in self.results[title] if r["status"] == "FAIL"]
        self.assertFalse(failed, failed)
        self.assertTrue(any(r["status"] == "PASS" for r in self.results[title]))

    def test_development_comparison(self):
        self.assert_group_passes("1.")

    def test_final_test(self):
        self.assert_group_passes("2.")
        derived = [r for r in self.results[next(t for t in self.results if t.startswith("2."))]
                   if r["status"] == "DERIVED"]
        # M1 - B0 and M4 - B0, each for all, 2025 and 2026, like the recorded differences.
        self.assertEqual([r["check"] for r in derived],
                         [f"Final test {pair} - B0, paired family bootstrap, {part}"
                          for pair in ("M1", "M4") for part in ("all", "2025", "2026")])
        self.assertTrue(all("not a new run of the final test" in r["note"] for r in derived))
        self.assertTrue(all(r["recorded"] == "none recorded" for r in derived))

    def test_m4_minus_b0_needs_the_same_committee_years(self):
        changed = copy.deepcopy(self.records)
        m4 = changed["enc_final"]["per_committee_year"]["M4"]
        m4.pop(sorted(m4)[0])
        rows = verify_results.final_checks(changed)
        self.assertIn("FAIL", [r["status"] for r in rows])
        self.assertFalse([r for r in rows if r["check"].startswith("Final test M4 - B0")])

    def test_encoder(self):
        self.assert_group_passes("3.")

    def test_split_integrity(self):
        self.assert_group_passes("4.")

    def test_model_identity(self):
        self.assert_group_passes("5.")

    def test_readme_against_records(self):
        self.assert_group_passes("6.")

    def test_a_changed_committee_score_is_caught(self):
        changed = copy.deepcopy(self.records)
        name = "M1 pooled"
        changed["dev_rows"][0][name] = f"{float(changed['dev_rows'][0][name]) + 0.01:.4f}"
        statuses = [r["status"] for r in verify_results.development_checks(changed)]
        self.assertIn("FAIL", statuses)

    def test_a_shared_family_is_caught(self):
        changed = copy.deepcopy(self.records)
        changed["final"]["test_committee_years"] = changed["final"]["test_committee_years"] + \
            [changed["dev_rows"][0]["committee_year"]]
        first = verify_results.split_checks(changed)[0]
        self.assertEqual(first["status"], "FAIL")

    def test_quote_precision_rule(self):
        # 0.6365 (4 decimals) can be quoted as 0.636 or 0.637; 0.5853 only as 0.585.
        self.assertTrue(verify_results.matches(0.636, 3, 0.6365))
        self.assertTrue(verify_results.matches(0.637, 3, 0.6365))
        self.assertTrue(verify_results.matches(0.585, 3, 0.5853))
        self.assertFalse(verify_results.matches(0.586, 3, 0.5853))

    def test_line_endings_do_not_change_the_hash_variants(self):
        lf = verify_results.sha256_variants(b'{\n "a": 1\n}\n')
        crlf = verify_results.sha256_variants(b'{\r\n "a": 1\r\n}\r\n')
        self.assertEqual(lf, crlf)


if __name__ == "__main__":
    unittest.main()
