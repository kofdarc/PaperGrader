import json
import tempfile
import unittest
import contextlib
import io
from types import SimpleNamespace
from pathlib import Path

import numpy as np

from baselines import (fit_ridge, choose_alpha, balanced_group_folds, standardize,
                       run, TARGETS, own_section_features)
from embeddings import load_embeddings, section_hash, token_chunks


class EmbeddingTests(unittest.TestCase):
    def test_artifact_alignment_and_stale_text_rejection(self):
        rows = [{"paper_id": pid, "sections": {"introduction": pid}} for pid in ["A", "B"]]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.npz"
            np.savez(path, paper_ids=["A", "B"], section_hashes=[section_hash(r) for r in rows],
                     vectors=[[1., 2.], [3., 4.]], metadata=json.dumps({"frozen": True}))
            vectors, _ = load_embeddings(path, rows[::-1])
            np.testing.assert_equal(vectors, [[3, 4], [1, 2]])
            rows[0]["sections"]["introduction"] = "edited"
            with self.assertRaisesRegex(ValueError, "stale"):
                load_embeddings(path, rows)

    def test_chunking_keeps_final_tokens(self):
        class Tokenizer:
            def __call__(self, text, **kwargs):
                return {"offset_mapping": [(i, i + 1) for i in range(len(text))]}
        chunks = list(token_chunks("abcdefg", Tokenizer(), 3))
        self.assertEqual(chunks, [("abc", 3), ("def", 3), ("g", 1)])
        self.assertEqual(list(token_chunks("", Tokenizer(), 3)), [])

    def test_dual_ridge_matches_primal_with_weights(self):
        rng = np.random.default_rng(7)
        x, y = rng.normal(size=(8, 15)), rng.normal(size=8)
        weights = rng.uniform(.2, 1, 8)
        expected = np.linalg.solve(x.T @ (weights[:, None] * x) + np.eye(15) * 2,
                                   x.T @ (weights * y))
        np.testing.assert_allclose(fit_ridge(x, y, weights, 2), expected, atol=1e-12)

    def test_fast_alpha_selection_matches_direct_fits(self):
        rng = np.random.default_rng(8)
        for shape in [(24, 70), (90, 65)]:
            x, y = rng.normal(size=shape), rng.normal(size=shape[0])
            groups = np.asarray([str(i % 6) for i in range(shape[0])])
            weights = rng.uniform(.2, 1, shape[0])
            penalties = [.1, 10, 1000]
            losses = {a: [] for a in penalties}
            for held in balanced_group_folds(groups, 4, 4):
                test = np.isin(groups, held)
                train_x, test_x = standardize(x[~test], x[test])
                for a in penalties:
                    prediction = test_x @ fit_ridge(train_x, y[~test], weights[~test], a)
                    losses[a].append(np.average((y[test] - prediction) ** 2, weights=weights[test]))
            expected = min(penalties, key=lambda a: np.mean(losses[a]))
            self.assertEqual(choose_alpha(x, y, weights, groups, penalties, 4), expected)

    def test_embedding_evaluation_includes_section_models_for_content_only(self):
        rng = np.random.default_rng(12)
        rows = [{"paper_id": str(i), "committee": str(i // 4),
                 "sections": {"introduction": "Some text " * (i + 1)},
                 "targets": {t: float(rng.normal()) for t in TARGETS}}
                for i in range(24)]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, artifact = root / "input.jsonl", root / "embeddings.npz"
            source.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            np.savez(artifact, paper_ids=[r["paper_id"] for r in rows],
                     section_hashes=[section_hash(r) for r in rows],
                     vectors=rng.normal(size=(24, 80)), metadata=json.dumps({"frozen": True,
                         "sections": ["introduction", "national", "international", "resolutions"],
                         "dimension": 20}))
            args = SimpleNamespace(input=source, output=root / "out", embeddings=artifact,
                                   eligibility="all", folds=3, repeats=1, seed=4,
                                   alphas="1,10", permutations=0, section_specific=True,
                                   skip_proposal_baselines=True)
            with contextlib.redirect_stdout(io.StringIO()):
                run(args)
            metadata = json.loads((root / "out/run.json").read_text())
            self.assertEqual(len(metadata["feature_sets"]), 7)
            self.assertTrue(metadata["embeddings"]["frozen"])
            self.assertEqual(metadata["papers"], 24)
            import csv
            with (root / "out/predictions.csv").open(encoding="utf-8") as stream:
                predictions = list(csv.DictReader(stream))
            own = [r for r in predictions if r["model"].startswith("own_section")]
            self.assertEqual(len(own), 24 * 4 * 2)
            self.assertEqual({r["target"] for r in own}, set(TARGETS[:4]))
            self.assertTrue(all(np.isfinite(float(r["predicted_centered"])) for r in own))

    def test_own_section_mapping_uses_artifact_order(self):
        names = [f"e{i}" for i in range(8)]
        meta = {"dimension": 2, "sections": ["resolutions", "international", "national", "introduction"]}
        mapped = own_section_features(names, meta, ["length"])
        self.assertEqual(mapped["own_section_embeddings"]["crit1_intro"], ["e6", "e7"])
        self.assertEqual(mapped["own_section_embeddings_handcrafted"]["crit4_resolutions"],
                         ["length", "e0", "e1"])
        with self.assertRaises(ValueError):
            own_section_features(names[:-1], meta, [])


if __name__ == "__main__":
    unittest.main()
