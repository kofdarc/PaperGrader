"""Nested test of blending the hand-crafted and MiniLM + hand-crafted rankings.

The exploratory 50/50 blend in the rho notebook was tried after seeing the committees it was
scored on. Here the blend weight is chosen inside each outer fold, from inner committee-held-out
predictions on the training committees only, so no held-out committee influences it. The outer
folds, seeds and penalty grid match the frozen-embedding run in artifacts/baselines/minilm, so the
deployed model's predictions are reproduced and the comparison is paired.
"""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from baselines import (TARGETS, balanced_group_folds, bootstrap_interval, center_by_group, choose_alpha,
                       extract_features, fit_ridge, spearman, standardize, write_csv)

WEIGHTS = tuple(round(w, 1) for w in np.linspace(0, 1, 11))
MODELS = ["handcrafted", "embeddings_handcrafted", "blend_equal", "blend_nested"]


def ridge_predict(train_x, test_x, y, weights, groups, alphas, seed):
    """Standardize on the training papers, choose the penalty by committee-held-out validation, predict."""
    train_x, test_x = standardize(train_x, test_x)
    alpha = choose_alpha(train_x, y, weights, groups, alphas, seed)
    return test_x @ fit_ridge(train_x, y, weights, alpha)


def blend(first, second, weight):
    """Weighted average of two predictions, each divided by its spread over the papers ranked."""
    scale = lambda values: values / max(np.std(values), 1e-12)
    return (1 - weight) * scale(first) + weight * scale(second)


def committee_spearman(prediction, truth, groups, minimum=3):
    """Spearman within each committee, keyed by committee."""
    groups = np.asarray(groups)
    output = {}
    for group in sorted(set(groups)):
        mask = groups == group
        if mask.sum() >= minimum and np.std(truth[mask]) > 1e-12 and np.std(prediction[mask]) > 1e-12:
            output[group] = spearman(truth[mask], prediction[mask])
    return output


def choose_weight(first, second, truth, groups, grid=WEIGHTS):
    """Weight with the best mean committee Spearman; ties go to the weight nearest 0.5."""
    scores = {w: np.mean(list(committee_spearman(blend(first, second, w), truth, groups).values())) for w in grid}
    return max(grid, key=lambda w: (round(scores[w], 12), -abs(w - 0.5)))


def fold_predictions(x_first, x_second, y, weights, groups, train, alphas, seed, grid=WEIGHTS):
    """Outer test predictions of both models and both blends, plus the nested weight.

    Only y[train] is read: the weight comes from inner committee folds of the training papers.
    """
    groups = np.asarray(groups)
    test = ~train
    first = ridge_predict(x_first[train], x_first[test], y[train], weights[train], groups[train], alphas, seed)
    second = ridge_predict(x_second[train], x_second[test], y[train], weights[train], groups[train], alphas, seed)

    train_index = np.flatnonzero(train)
    inner_first, inner_second = np.zeros(len(train_index)), np.zeros(len(train_index))
    inner_groups = groups[train_index]
    for inner, held in enumerate(balanced_group_folds(inner_groups, min(4, len(set(inner_groups))), seed + 7)):
        validation = np.isin(inner_groups, held)
        fit, val = train_index[~validation], train_index[validation]
        inner_seed = seed + 100000 * (inner + 1)
        inner_first[validation] = ridge_predict(x_first[fit], x_first[val], y[fit], weights[fit], groups[fit],
                                                alphas, inner_seed)
        inner_second[validation] = ridge_predict(x_second[fit], x_second[val], y[fit], weights[fit], groups[fit],
                                                 alphas, inner_seed)
    weight = choose_weight(inner_first, inner_second, y[train], inner_groups, grid)
    return dict(handcrafted=first, embeddings_handcrafted=second, blend_equal=blend(first, second, 0.5),
                blend_nested=blend(first, second, weight)), weight


def load(args):
    from embeddings import load_embeddings
    from review_app import manual_check_reasons
    input_bytes = Path(args.input).read_bytes()
    records = [json.loads(line) for line in input_bytes.decode("utf-8").splitlines() if line.strip()]
    records = [record for record in records if not manual_check_reasons(record)]
    committees = np.asarray([record["committee"] for record in records])
    features = [extract_features(record) for record in records]
    handcrafted = np.asarray([list(row.values()) for row in features], dtype=float)
    vectors, metadata = load_embeddings(args.embeddings, records)
    x_first = center_by_group(handcrafted, committees)
    x_second = center_by_group(np.column_stack([handcrafted, vectors]), committees)
    y = center_by_group(np.asarray([[record["targets"][t] for t in TARGETS] for record in records], dtype=float),
                        committees)
    weights = np.asarray([float(record.get("weight", 1.0)) for record in records])
    return records, committees, x_first, x_second, y, weights, input_bytes, metadata


def check_against(path, predictions):
    """Largest absolute difference from a saved baselines run, for the two models it holds."""
    saved = {}
    with Path(path).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["model"] in ("handcrafted", "embeddings_handcrafted"):
                saved[(row["repeat"], row["model"], row["target"], row["paper_id"])] = float(row["predicted_centered"])
    gaps = [abs(saved[(str(r["repeat"]), r["model"], r["target"], r["paper_id"])] - r["predicted_centered"])
            for r in predictions if r["model"] in ("handcrafted", "embeddings_handcrafted")]
    return max(gaps)


def summarize(predictions, records, y, committees, bootstraps, seed):
    """Committee Spearman per repeat, averaged over repeats, then over committees; paired with the deployed model."""
    index = {record["paper_id"]: i for i, record in enumerate(records)}
    runs = defaultdict(lambda: defaultdict(dict))
    for row in predictions:
        runs[(row["model"], row["target"])][row["repeat"]][row["paper_id"]] = row["predicted_centered"]
    per_committee = {}
    for (model, target), by_repeat in runs.items():
        values = defaultdict(list)
        for repeat in sorted(by_repeat):
            prediction = np.asarray([by_repeat[repeat][record["paper_id"]] for record in records])
            for committee, value in committee_spearman(prediction, y[:, TARGETS.index(target)], committees).items():
                values[committee].append(value)
        per_committee[(model, target)] = {c: float(np.mean(v)) for c, v in values.items()}
    rows = []
    for target in TARGETS:
        base = per_committee[("handcrafted", target)]
        for model in MODELS:
            scores = per_committee[(model, target)]
            diff = [scores[c] - base[c] for c in sorted(base)]
            low, high = bootstrap_interval(diff, seed, bootstraps)
            rows.append(dict(model=model, target=target, mean_spearman=np.mean(list(scores.values())),
                             diff_vs_handcrafted=np.mean(diff), diff_low=low, diff_high=high,
                             committees_ahead=sum(d > 0 for d in diff), committees=len(diff)))
    committee_rows = [dict(model=m, target=t, committee=c, spearman=v)
                      for (m, t), scores in per_committee.items() for c, v in sorted(scores.items())]
    return rows, committee_rows


def run(args):
    records, committees, x_first, x_second, y, weights, input_bytes, metadata = load(args)
    alphas = [float(value) for value in args.alphas.split(",")]
    predictions, chosen = [], []
    for repeat in range(args.repeats):
        print(f"Repeat {repeat + 1}/{args.repeats}", flush=True)
        for fold, held in enumerate(balanced_group_folds(list(committees), args.folds, args.seed + repeat)):
            train = ~np.isin(committees, held)
            for target_index, target in enumerate(TARGETS):
                seed = args.seed + 1000 * repeat + 10 * fold + target_index
                outputs, weight = fold_predictions(x_first, x_second, y[:, target_index], weights, committees,
                                                   train, alphas, seed)
                chosen.append(dict(repeat=repeat, fold=fold, target=target, weight=weight))
                for model, values in outputs.items():
                    for record_index, value in zip(np.flatnonzero(~train), values):
                        predictions.append(dict(repeat=repeat, fold=fold, model=model, target=target,
                                                paper_id=records[record_index]["paper_id"],
                                                committee=committees[record_index],
                                                actual_centered=y[record_index, target_index],
                                                predicted_centered=float(value)))
    rows, committee_rows = summarize(predictions, records, y, committees, args.bootstraps, args.bootstrap_seed)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "predictions.csv", predictions, list(predictions[0]))
    write_csv(output / "weights.csv", chosen, list(chosen[0]))
    write_csv(output / "summary.csv", rows, list(rows[0]))
    write_csv(output / "committee_metrics.csv", committee_rows, list(committee_rows[0]))
    reproduced = check_against(args.check, predictions) if args.check else None
    meta = dict(input_sha256=hashlib.sha256(input_bytes).hexdigest(),
                eligible_paper_ids_sha256=hashlib.sha256(
                    "\n".join(record["paper_id"] for record in records).encode("utf-8")).hexdigest(),
                papers=len(records), committees=len(set(committees)), folds=args.folds, repeats=args.repeats,
                seed=args.seed, alphas=alphas, weight_grid=list(WEIGHTS), bootstraps=args.bootstraps,
                bootstrap_seed=args.bootstrap_seed, embeddings=metadata,
                max_difference_from_saved_run=reproduced,
                notes=["The nested weight is chosen per outer fold and target from inner committee-held-out "
                       "predictions on the training committees only.",
                       "Each model's predictions are divided by their spread over the papers ranked before blending."])
    (output / "run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    for row in rows:
        print(f"{row['target']:<20} {row['model']:<24} {row['mean_spearman']:.3f}  "
              f"{row['diff_vs_handcrafted']:+.3f} ({row['diff_low']:+.3f} to {row['diff_high']:+.3f})  "
              f"ahead {row['committees_ahead']}/{row['committees']}")
    if reproduced is not None:
        print(f"Largest difference from the saved run: {reproduced:.2e}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--embeddings", default="artifacts/embeddings/minilm.npz")
    parser.add_argument("--output", default="artifacts/baselines/blend")
    parser.add_argument("--check", default="artifacts/baselines/minilm/predictions.csv",
                        help="Saved baselines run whose two models should be reproduced ('' to skip)")
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--seed", type=int, default=20261026)
    parser.add_argument("--alphas", default="0.1,1,10,100,1000,10000")
    parser.add_argument("--bootstraps", type=int, default=10000)
    parser.add_argument("--bootstrap-seed", type=int, default=20261029)
    args = parser.parse_args()
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1):
        run(args)


if __name__ == "__main__":
    main()
