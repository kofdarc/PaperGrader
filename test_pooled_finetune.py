"""Tests for pooled_finetune.py that need no GPU and no encoder. torch is optional: the loss tests are
skipped where it is not installed, everything else runs anyway."""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from pooled_finetune import (PLANNED, POST_HOC, body_text, check_development, committee_batches, confirm,
                             confirmation_reading, decide_r9, final_training_rows, inner_split, m5_from,
                             ordered_pairs, outer_folds, padding_gains, padding_summary, padding_texts,
                             pairwise_loss, read_development, read_final_test_for_confirmation)

HAS_TORCH = importlib.util.find_spec("torch") is not None


class OrderedPairsTest(unittest.TestCase):
    def test_pairs_across_committees_are_never_formed(self):
        labels = [3, 1, 2, 5]
        groups = ["a", "a", "b", "b"]
        better, worse = ordered_pairs(labels, groups)
        self.assertEqual(sorted(zip(better.tolist(), worse.tolist())), [(0, 1), (3, 2)])

    def test_human_ties_give_no_pair(self):
        better, _ = ordered_pairs([2, 2, 2], ["a"] * 3)
        self.assertEqual(len(better), 0)


@unittest.skipUnless(HAS_TORCH, "torch is not installed")
class PairwiseLossTest(unittest.TestCase):
    def test_right_order_gives_lower_loss(self):
        import torch
        labels, groups = [3.0, 2.0, 1.0], ["a"] * 3
        right = pairwise_loss(torch.tensor([2.0, 1.0, 0.0]), labels, groups)
        wrong = pairwise_loss(torch.tensor([0.0, 1.0, 2.0]), labels, groups)
        self.assertLess(right.item(), wrong.item())

    def test_value_matches_the_formula_by_hand(self):
        import torch
        loss = pairwise_loss(torch.tensor([1.0, 0.0]), [5.0, 4.0], ["a", "a"])
        self.assertAlmostEqual(loss.item(), float(np.log1p(np.exp(-1.0))), places=6)

    def test_a_cross_committee_gap_does_not_change_the_loss(self):
        import torch
        groups = ["a", "a", "b", "b"]
        labels = [2.0, 1.0, 2.0, 1.0]
        near = pairwise_loss(torch.tensor([1.0, 0.0, 1.0, 0.0]), labels, groups)
        # Shifting committee b by 100 changes every cross pair's gap but no within-committee gap.
        far = pairwise_loss(torch.tensor([1.0, 0.0, 101.0, 100.0]), labels, groups)
        self.assertAlmostEqual(near.item(), far.item(), places=6)

    def test_no_pair_gives_zero_and_still_has_a_gradient(self):
        import torch
        scores = torch.tensor([1.0, 2.0], requires_grad=True)
        loss = pairwise_loss(scores, [1.0, 1.0], ["a", "a"])
        loss.backward()
        self.assertEqual(loss.item(), 0.0)


class BatchSamplerTest(unittest.TestCase):
    def test_every_batch_comes_from_one_committee_year_and_holds_at_most_eight(self):
        groups = np.array(["a"] * 19 + ["b"] * 8 + ["c"] * 5)
        rows = np.arange(len(groups))
        batches = committee_batches(rows, groups, np.random.default_rng(1))
        for batch in batches:
            self.assertEqual(len(set(groups[batch])), 1)
            self.assertLessEqual(len(batch), 8)
            self.assertGreaterEqual(len(batch), 2)
        used = np.concatenate(batches)
        self.assertEqual(sorted(used.tolist()), rows.tolist())  # 19 = 8 + 8 + 3: every paper once
        self.assertEqual(sorted(len(b) for b in batches), [3, 5, 8, 8, 8])

    def test_a_lone_leftover_paper_sits_out(self):
        groups = np.array(["a"] * 9)
        batches = committee_batches(np.arange(9), groups, np.random.default_rng(0))
        self.assertEqual([len(b) for b in batches], [8])

    def test_only_the_given_rows_are_used(self):
        groups = np.array(["a"] * 10)
        rows = np.array([0, 2, 4, 6, 8])
        used = np.concatenate(committee_batches(rows, groups, np.random.default_rng(0)))
        self.assertEqual(sorted(used.tolist()), rows.tolist())


class InnerSplitTest(unittest.TestCase):
    def setUp(self):
        self.family = np.repeat([f"f{i}" for i in range(12)], 4)
        self.year = np.tile([2025, 2026], 24)

    def test_no_family_on_both_sides_and_test_families_untouched(self):
        for train_rows, test_rows in outer_folds(self.year, self.family):
            fit_rows, check_rows = inner_split(train_rows, self.family)
            fit_families, check_families = set(self.family[fit_rows]), set(self.family[check_rows])
            self.assertFalse(fit_families & check_families)
            self.assertFalse((fit_families | check_families) & set(self.family[test_rows]))
            self.assertEqual(sorted(np.concatenate([fit_rows, check_rows]).tolist()), sorted(train_rows.tolist()))

    def test_one_fifth_of_the_training_families_is_held_out(self):
        train_rows = np.arange(40)  # families f0..f9
        _, check_rows = inner_split(train_rows, self.family)
        self.assertEqual(len(set(self.family[check_rows])), 2)

    def test_outer_folds_keep_families_whole(self):
        for train_rows, test_rows in outer_folds(self.year, self.family):
            self.assertFalse(set(self.family[train_rows]) & set(self.family[test_rows]))


class FinalTestGuardTest(unittest.TestCase):
    def test_a_final_test_record_raises(self):
        with self.assertRaises(ValueError):
            check_development([{"part": "development"}, {"part": "final_test"}])

    def test_reader_keeps_only_development_rows(self):
        rows = [{"paper_id": "a", "part": "development"}, {"paper_id": "b", "part": "final_test"}]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "papers.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            self.assertEqual([r["paper_id"] for r in read_development(path)], ["a"])


def _synthetic_rows():
    """Toy papers: two development families, and final-test committee-years in three families."""
    rng = np.random.default_rng(3)
    rows = []
    for part, committees in (("development", [("2025|D1", "fd1"), ("2026|D2", "fd2")]),
                             ("final_test", [("2025|A", "fa"), ("2025|B", "fb"), ("2026|A", "fa"),
                                             ("2026|C", "fc")])):
        for group, family in committees:
            for k in range(6):
                rows.append(dict(paper_id=f"{group}-{k}", part=part, committee_year=group, family=family,
                                 year=int(group[:4]), label=float(rng.integers(1, 10)),
                                 sections=dict(introduction=f"label {k}", national="", international="",
                                               resolutions="")))
    return rows


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")


class FinalTestLoaderTest(unittest.TestCase):
    def test_final_loader_returns_only_final_rows_and_ordinary_reader_still_refuses_them(self):
        rows = _synthetic_rows()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "papers.jsonl"
            _write_jsonl(path, rows)
            final = read_final_test_for_confirmation(path)
            self.assertEqual(len(final), 24)
            self.assertTrue(all(r["part"] == "final_test" for r in final))
            self.assertTrue(all(r["part"] == "development" for r in read_development(path)))
        with self.assertRaises(ValueError):
            check_development(final)

    def test_final_loader_refuses_a_file_without_final_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "papers.jsonl"
            _write_jsonl(path, [r for r in _synthetic_rows() if r["part"] == "development"])
            with self.assertRaises(ValueError):
                read_final_test_for_confirmation(path)


class TrainFinalRowsTest(unittest.TestCase):
    def test_train_final_selects_every_development_row_and_no_other(self):
        rows = _synthetic_rows()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "papers.jsonl"
            _write_jsonl(path, rows)
            records = read_development(path)
        chosen = final_training_rows(dict(records=records))
        self.assertEqual(len(chosen), 12)
        self.assertEqual({records[i]["part"] for i in chosen}, {"development"})

    def test_a_final_test_row_given_to_train_final_raises(self):
        with self.assertRaises(ValueError):
            final_training_rows(dict(records=_synthetic_rows()))


class ConfirmationReadingTest(unittest.TestCase):
    def test_three_outcomes(self):
        self.assertEqual(confirmation_reading(dict(mean=0.05, low=0.01, high=0.09)), "clearly confirmed")
        self.assertEqual(confirmation_reading(dict(mean=0.05, low=-0.02, high=0.12)), "confirmed")
        self.assertEqual(confirmation_reading(dict(mean=0.0, low=-0.05, high=0.05)), "not confirmed")
        self.assertEqual(confirmation_reading(dict(mean=-0.03, low=-0.08, high=0.02)), "not confirmed")


class ConfirmTest(unittest.TestCase):
    """confirm() end to end on synthetic papers in a temp folder, with a stub scorer instead of the GPU."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        root = Path(self.folder.name)
        self.papers, self.output, self.work = root / "papers.jsonl", root / "run" / "confirm.json", root / "final"
        self.m1_file = root / "m1.json"
        rows = _synthetic_rows()
        _write_jsonl(self.papers, rows)
        self.work.mkdir()
        (self.work / "result.json").write_text(json.dumps(dict(chosen_epoch=3, history=[
            dict(epoch=e, loss=0.5, training_spearman=0.7, validation_spearman=0.6, seconds=50.0)
            for e in range(1, 7)])), encoding="utf-8")
        groups = sorted({r["committee_year"] for r in rows if r["part"] == "final_test"})
        self.m1_file.write_text(json.dumps(dict(
            test_papers=24, spearman=dict(M1=dict(all=dict(mean=0.1, low=0.0, high=0.2))),
            per_committee_year=dict(M1={g: 0.1 for g in groups}))), encoding="utf-8")
        self.scored = []

    def tearDown(self):
        self.folder.cleanup()

    def perfect_scorer(self, texts):
        self.scored.append(len(texts))
        # The stub reads back the label it was given through the paper's position: a perfect ranking.
        return np.array(self.labels, dtype=float)

    def run_confirm(self):
        self.labels = [r["label"] for r in read_final_test_for_confirmation(self.papers)]
        with contextlib.redirect_stdout(io.StringIO()):
            return confirm(scorer=self.perfect_scorer, papers=self.papers, output=self.output, work=self.work,
                           m1_file=self.m1_file)

    def test_writes_the_result_and_scores_only_final_rows(self):
        report = self.run_confirm()
        self.assertEqual(self.scored, [24])
        self.assertTrue(self.output.exists())
        self.assertEqual(report["chosen_epoch"], 3)
        self.assertEqual(report["spearman"]["M4"]["all"]["mean"], 1.0)
        self.assertAlmostEqual(report["differences"]["M4 - M1"]["all"]["mean"], 0.9)
        self.assertEqual(report["reading"], "clearly confirmed")
        self.assertEqual(sorted(report["per_committee_year"]["M4"]), sorted(report["per_committee_year"]["M1"]))
        written = self.output.read_text(encoding="utf-8")
        self.assertNotIn("paper_id", written)
        self.assertTrue((self.work / "final_test_scores.csv").exists())

    def test_refuses_when_the_result_file_exists(self):
        self.output.parent.mkdir(parents=True)
        self.output.write_text("{}", encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.run_confirm()
        self.assertEqual(self.scored, [])
        self.assertEqual(self.output.read_text(encoding="utf-8"), "{}")

    def test_refuses_when_committee_years_differ_from_the_m1_file(self):
        report = json.loads(self.m1_file.read_text(encoding="utf-8"))
        report["per_committee_year"]["M1"].pop("2026|C")
        self.m1_file.write_text(json.dumps(report), encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.run_confirm()
        self.assertEqual(self.scored, [])
        self.assertFalse(self.output.exists())


class M5Test(unittest.TestCase):
    def test_only_the_order_inside_each_committee_matters(self):
        groups = np.array(["a"] * 4 + ["b"] * 3)
        m1 = np.array([0.1, 0.4, 0.2, 0.3, 5.0, 1.0, 3.0])
        m4 = np.array([1.0, 2.0, 3.0, 4.0, 0.5, 0.7, 0.6])
        stretched = np.array([10.0, 200.0, 3000.0, 40000.0, -5.0, 7.0, 6.0])  # same order as m4 in each committee
        np.testing.assert_allclose(m5_from(m1, m4, groups), m5_from(m1, stretched, groups))

    def test_agreeing_models_keep_their_order_and_weights_are_equal(self):
        groups = np.array(["a"] * 3)
        m5 = m5_from(np.array([1.0, 2.0, 3.0]), np.array([3.0, 1.0, 2.0]), groups)
        # Ranks (1,2,3) and (3,1,2) average to (2, 1.5, 2.5): the third paper first, the second last.
        self.assertEqual(list(np.argsort(m5)), [1, 0, 2])


class DecideR9Test(unittest.TestCase):
    def outcome(self, low, m4_padding, m1_padding=10.0):
        gain = dict(all=dict(mean=0.05, low=low, high=0.1))
        differences = {"M4 - M1": gain, "M5 - M1": gain}
        padding = {"all eight": {"M1": dict(mean=m1_padding), "M4": dict(mean=m4_padding),
                                 "M5": dict(mean=m4_padding)}}
        return decide_r9(differences, padding)

    def test_passes_only_when_more_accurate_and_not_easier_to_game(self):
        self.assertEqual(self.outcome(0.01, 5.0)["passed"], ["M4", "M5"])

    def test_an_interval_touching_zero_fails(self):
        self.assertEqual(self.outcome(0.0, 5.0)["passed"], [])

    def test_easier_to_game_fails_even_when_more_accurate(self):
        result = self.outcome(0.01, 12.0)
        self.assertEqual(result["passed"], [])
        self.assertTrue(result["M4"]["more_accurate"])
        self.assertFalse(result["M4"]["not_easier_to_game"])


class FakeReferencesTest(unittest.TestCase):
    def test_fake_references_leave_m4_input_unchanged_and_padding_changes_it(self):
        sections = dict(introduction="Intro text.", national="Our record.", international="Some history.",
                        resolutions="We propose a fund.", references="A source.")
        texts = padding_texts(dict(sections=sections))
        self.assertEqual(sorted(texts), sorted(PLANNED + POST_HOC))
        self.assertEqual(texts["fake_references_10"], body_text(sections))
        self.assertNotIn("A source.", body_text(sections))
        self.assertNotEqual(texts["filler_100"], body_text(sections))


class _FirstColumn:
    """A stand-in for a fitted ridge: the score is the first (committee-centred) feature."""
    def predict(self, x):
        return np.asarray(x)[:, 0]


class PaddingGainsTest(unittest.TestCase):
    def setUp(self):
        names = PLANNED + POST_HOC
        self.data = dict(group=np.array(["c"] * 5), surface_raw=np.arange(5, dtype=float)[:, None])
        self.folds = [(np.array([], int), np.arange(5))]
        self.m4 = np.array([5.0, 4.0, 3.0, 2.0, 1.0])
        # Every manipulation lifts M4 to the top and leaves M1's features as they were.
        self.m4_changed = {n: np.full(5, 99.0) for n in names}
        self.m1_changed = {n: self.data["surface_raw"].copy() for n in names}
        self.rows = padding_gains(self.data, self.folds, [_FirstColumn()], self.m4, self.m4_changed, self.m1_changed)

    def test_the_last_paper_lifted_to_first_gains_a_hundred_points(self):
        last = [r for r in self.rows if r["model"] == "M4" and r["manipulation"] == "filler_100"][4]
        self.assertEqual((last["rank_before"], last["rank_after"]), (5, 1))
        self.assertEqual(last["percentile_gained"], 100.0)

    def test_unchanged_features_give_no_gain_to_m1(self):
        self.assertTrue(all(r["percentile_gained"] == 0 for r in self.rows if r["model"] == "M1"))

    def test_summary_averages_committee_means(self):
        table, overall = padding_summary(self.rows)
        # M4 gains 0, 25, 50, 75 and 100 points for the five papers: mean 50.
        self.assertEqual(table["M4"]["filler_100"]["mean_percentile_gained"], 50.0)
        self.assertEqual(overall["all eight"]["M1"]["mean"], 0.0)
        self.assertEqual(overall["all eight"]["M4 - M1"]["mean"], 50.0)


if __name__ == "__main__":
    unittest.main()
