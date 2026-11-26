"""Train and apply the final hand-crafted ridge model for within-committee paper ranking."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from baselines import TARGETS, center_by_group, choose_alpha, extract_features, fit_ridge, read_jsonl, write_csv

DIAGNOSTIC_TARGETS = ["crit5_format"]


def feature_matrix(records, names=None, rule=None):
    """With rule "pooled_surface" (models/pooled_surface.json), a failed section split leaves the section
    features missing and the body features come from the whole body text, as in pooled_eval.py."""
    if rule == "pooled_surface":
        from pooled_eval import surface_features
        rows = [surface_features(r) if "section_method" in r else extract_features(r) for r in records]
    else:
        rows = [extract_features(record) for record in records]
    names = names or list(rows[0])
    return np.asarray([[row[name] for name in names] for row in rows], dtype=float), names


def train(records, alphas, seed):
    committees = [record["committee"] for record in records]
    x, names = feature_matrix(records)
    x = center_by_group(x, committees)
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-12] = 1.0
    x = (x - mean) / scale
    labels = np.asarray([[record["targets"][t] for t in TARGETS] for record in records])
    y = center_by_group(labels, committees)
    weights = np.asarray([float(record.get("weight", 1.0)) for record in records])
    groups = np.asarray(committees)
    targets = {}
    for i, target in enumerate(TARGETS):
        # Penalty is chosen by committee-held-out validation, then refitted on every committee.
        alpha = choose_alpha(x, y[:, i], weights, groups, alphas, seed + i)
        targets[target] = dict(alpha=alpha, coefficients=fit_ridge(x, y[:, i], weights, alpha).tolist(),
                               diagnostic=target in DIAGNOSTIC_TARGETS)
    # The conference's corrected grade distribution, a default for placing ranks on a scale (see grade.py).
    return dict(features=names, feature_mean=mean.tolist(), feature_scale=scale.tolist(), targets=targets,
                label_mean=dict(zip(TARGETS, labels.mean(axis=0).tolist())),
                label_sd=dict(zip(TARGETS, labels.std(axis=0).tolist())),
                papers=len(records), committees=len(set(committees)), alphas=alphas, seed=seed)


def score(model, records):
    """Predict each paper's deviation from its committee batch; absolute grades are not predicted."""
    committees = [record["committee"] for record in records]
    sizes = {c: committees.count(c) for c in set(committees)}
    small = sorted(c for c, n in sizes.items() if n < 2)
    if small:
        raise ValueError(f"Scoring needs at least two papers per committee; too few in: {', '.join(small)}")
    x, _ = feature_matrix(records, model["features"], model.get("feature_rule"))
    if np.isnan(x).any():
        from pooled_eval import within_group  # centring that ignores missing values
        x = within_group(x, np.asarray(committees))
    else:
        x = center_by_group(x, committees)
    output = []
    predictions = {}
    for t, spec in model["targets"].items():
        # A target may carry its own imputation and scaling (fitted on its own training papers).
        impute = spec.get("feature_impute", model.get("feature_impute"))
        values = np.where(np.isnan(x), np.asarray(impute), x) if impute is not None else x
        mean = np.asarray(spec.get("feature_mean", model["feature_mean"]))
        scale = np.asarray(spec.get("feature_scale", model["feature_scale"]))
        # Deviations from the committee's mean prediction (no intercept: only positions matter).
        predictions[t] = center_by_group(((values - mean) / scale) @ np.asarray(spec["coefficients"]), committees)
    ranks = {}
    for committee in sizes:
        indices = [i for i, c in enumerate(committees) if c == committee]
        ranks.update(zip(indices, rankdata(-predictions["total"][indices], method="min").astype(int)))
    for i, record in enumerate(records):
        row = dict(paper_id=record["paper_id"], committee=committees[i], committee_papers=sizes[committees[i]],
                   total_rank=ranks[i])
        row.update({f"{t}_deviation": float(predictions[t][i]) for t in model["targets"]})
        output.append(row)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fit = commands.add_parser("train")
    fit.add_argument("--input", default="artifacts/dataset/candidates.jsonl")
    fit.add_argument("--output", default="artifacts/model/handcrafted.json")
    fit.add_argument("--alphas", default="0.1,1,10,100,1000,10000")
    fit.add_argument("--seed", type=int, default=20261029)
    apply = commands.add_parser("score")
    apply.add_argument("input", help="JSONL with paper_id, committee and sections, as in candidates.jsonl")
    apply.add_argument("--model", default="artifacts/model/handcrafted.json")
    apply.add_argument("--output", default="artifacts/model/scores.csv")
    args = parser.parse_args()
    if args.command == "train":
        data = Path(args.input).read_bytes()
        records = read_jsonl(args.input)
        from review_app import manual_check_reasons
        records = [r for r in records if not manual_check_reasons(r)]
        model = train(records, [float(a) for a in args.alphas.split(",")], args.seed)
        model.update(
            kind="handcrafted_ridge_within_committee", input_sha256=hashlib.sha256(data).hexdigest(),
            eligible_paper_ids_sha256=hashlib.sha256("\n".join(r["paper_id"] for r in records).encode()).hexdigest(),
            evaluation="artifacts/baselines/minilm (committee-held-out estimate for this procedure: model 'handcrafted')",
            notes=["Trained on every section-cleared paper; there is no held-out test set for this fitted model.",
                   "Predictions are deviations from the scored committee batch, not absolute grades.",
                   "Score whole committees at once: centering uses the papers supplied for each committee.",
                   "Format is a diagnostic target until fixed document-format rules exist.",
                   "Targets are provisional grader-corrected labels; most papers lack completed privacy approval."])
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(json.dumps(model, indent=2), encoding="utf-8")
        print(json.dumps({t: s["alpha"] for t, s in model["targets"].items()}, indent=2))
    else:
        model = json.loads(Path(args.model).read_text(encoding="utf-8"))
        rows = score(model, read_jsonl(args.input))
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        write_csv(args.output, rows, list(rows[0]))
        print(f"Scored {len(rows)} papers in {len({r['committee'] for r in rows})} committees -> {args.output}")


if __name__ == "__main__":
    main()
