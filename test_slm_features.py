import argparse
import contextlib
import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from baselines import TARGETS, run
from slm_features import extract_records, load_features, parse_evidence


class SlmFeatureTests(unittest.TestCase):
    def test_quote_requires_contiguous_evidence(self):
        section = "The ministry published\na report."
        self.assertEqual(parse_evidence('QUOTE: "The ministry published a report."', section)["value"], 1)
        self.assertIsNone(parse_evidence("QUOTE: ministry report published", section)["value"])
        self.assertEqual(parse_evidence("NONE", section)["value"], 0)

    def test_cached_features_feed_paired_evaluation_and_padding(self):
        records = []
        evidence = "The country funded a public alert system."
        for committee in range(5):
            for index in range(1, 7):
                sections = dict(
                    introduction=evidence if index % 2 else "Some context about storms.",
                    national=evidence if index >= 3 else "Some historical background.",
                    international=evidence if index % 3 else "The international community met.",
                    resolutions=("We recommend local radio alerts. " * index).strip(),
                )
                records.append(dict(paper_id=f"p{committee}-{index}", committee=f"c{committee}",
                                    sections=sections, targets=dict.fromkeys(TARGETS, index),
                                    training_ready=True))

        def generate(prompt):
            if evidence in prompt:
                return f"QUOTE: {evidence}"
            if prompt.count("We recommend local radio alerts.") >= 4:
                return "QUOTE: We recommend local radio alerts."
            return "NONE"

        with TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            root = Path(directory)
            source, cache, features = root / "source.jsonl", root / "cache", root / "features.jsonl"
            cache.mkdir()
            source.write_text("".join(json.dumps(row) + "\n" for row in records), encoding="utf-8")
            extracted = list(extract_records(records, generate, cache, "fixture", padding=True))
            cached = list(extract_records(records, lambda _: self.fail("Cache miss"),
                                          cache, "fixture", padding=True))
            self.assertEqual(extracted, cached)
            features.write_text("".join(json.dumps(row) + "\n" for row in extracted), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "stale"):
                load_features(features, [dict(records[0], sections={})])

            output = root / "results"
            run(argparse.Namespace(input=source, output=output, slm_features=features, eligibility="reviewed",
                                   skip_proposal_baselines=True, folds=5, repeats=2, seed=43,
                                   permutations=0, alphas="1,10,100"))
            with (output / "slm_comparison.csv").open() as stream:
                compared = list(csv.DictReader(stream))
            self.assertEqual(len(compared), 24)
            self.assertTrue(all(row["committees"] == "5" for row in compared))
            with (output / "slm_padding.csv").open() as stream:
                padding = list(csv.DictReader(stream))
            self.assertEqual(len(padding), 15)
            self.assertTrue(all(float(row["mean_percentile_gain"]) == 0
                                for row in padding if row["model"] == "slm_features"))
