"""Evaluate ranking models on both conference years, and open the final test once.

    python pooled_eval.py development   # three evaluations on the development part
    python pooled_eval.py final --model M1   # refuses to run a second time

Every score is a rank agreement inside one committee-year, and every split keeps a whole committee
family on one side. The rules this file follows are in WORK_LOG.md, 26 November 2026.
"""
import argparse
import csv
import json
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata, spearmanr
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from baselines import SECTION_NAMES, extract_features, read_jsonl

ALPHAS = [0.1, 1, 10, 100, 1000, 10000, 100000]
SECTION_FEATURES = [f"words_{name}" for name in SECTION_NAMES] + ["proposal_mentions"]
SEED = 20261126
RUN_DIR = "docs/runs/2026-11-26-pooled-strategy"


# ---------- features and targets ----------

def surface_features(record):
    """The 15 existing surface features. Section features are missing when the split failed."""
    if record["section_method"] != "ordered_unresolved":
        return extract_features(record)
    whole = dict(record, sections=dict(introduction=record["body"], references=record["sections"]["references"]))
    values = extract_features(whole)
    values.update({name: np.nan for name in SECTION_FEATURES})
    return values


def within_group(values, groups, scale=False):
    """Subtract each group's mean (and divide by its spread). Missing values are ignored."""
    result = np.asarray(values, dtype=float).copy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # a column that is missing for a whole group
        for group in np.unique(groups):
            mask = groups == group
            result[mask] -= np.nan_to_num(np.nanmean(result[mask], axis=0))
            if scale:
                spread = np.nan_to_num(np.nanstd(result[mask], axis=0))
                result[mask] /= np.where(spread > 1e-12, spread, 1.0)
    return result


def rank_scale(prediction, groups):
    """Ranks within each group as z-scores, so two models can be averaged whatever their units."""
    result = np.zeros(len(prediction))
    for group in np.unique(groups):
        mask = groups == group
        result[mask] = rankdata(prediction[mask])
    return within_group(result, groups, scale=True)


def load(directory, embeddings_path=None):
    records = read_jsonl(Path(directory) / "papers.jsonl")
    rows = [surface_features(record) for record in records]
    names = list(rows[0])
    data = dict(
        records=records, names=names,
        year=np.array([r["year"] for r in records]),
        group=np.array([r["committee_year"] for r in records]),
        family=np.array([r["family"] for r in records]),
        part=np.array([r["part"] for r in records]),
        label=np.array([r["label"] for r in records]),
        surface_raw=np.array([[row[name] for name in names] for row in rows], dtype=float))
    data["surface"] = within_group(data["surface_raw"], data["group"])
    data["z"] = within_group(data["label"], data["group"], scale=True)
    data["centred"] = within_group(data["label"], data["group"])
    if embeddings_path and Path(embeddings_path).is_file():
        from embeddings import load_embeddings
        vectors, _ = load_embeddings(embeddings_path, records)
        vectors = vectors.astype(float).reshape(len(records), len(SECTION_NAMES), -1)
        vectors[np.linalg.norm(vectors, axis=2) < 1e-9] = np.nan  # a section with no text
        vectors = within_group(vectors.reshape(len(records), -1), data["group"])
        data["both"] = np.hstack([data["surface"], vectors])
    return data


# ---------- metrics ----------

def pairwise_agreement(truth, prediction):
    """Share of paper pairs ordered as the humans ordered them. Human ties are left out."""
    truth_gap = np.sign(truth[:, None] - truth[None, :])
    predicted_gap = np.sign(prediction[:, None] - prediction[None, :])
    upper = np.triu(truth_gap != 0, 1)
    if not upper.any():
        return np.nan
    return float(((truth_gap * predicted_gap)[upper] + 1).mean() / 2)


def spearman(truth, prediction):
    if np.ptp(prediction) == 0 or np.ptp(truth) == 0:
        return 0.0
    return float(spearmanr(truth, prediction)[0])


def group_scores(truth, prediction, groups, metric=spearman):
    """One score per committee-year, for the rows that have a prediction."""
    done = ~np.isnan(prediction)
    return {group: metric(truth[done & (groups == group)], prediction[done & (groups == group)])
            for group in np.unique(groups[done])}


def family_interval(values, families, seed=SEED, resamples=2000):
    """Mean and 95% interval, resampling whole families because their committees are related."""
    values, families = np.asarray(values, dtype=float), np.asarray(families)
    members = [np.flatnonzero(families == name) for name in np.unique(families)]
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(resamples):
        chosen = np.concatenate([members[i] for i in rng.integers(len(members), size=len(members))])
        means.append(values[chosen].mean())
    low, high = np.percentile(means, [2.5, 97.5])
    return dict(mean=round(float(values.mean()), 4), low=round(float(low), 4), high=round(float(high), 4),
                committee_years=len(values), families=len(members))


# ---------- models ----------

def fit_ridge(x, y, families):
    """Impute, scale and choose the penalty using training committees only."""
    steps = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler()),
                      ("ridge", Ridge())])
    folds = GroupKFold(n_splits=min(4, len(np.unique(families))))
    search = GridSearchCV(steps, {"ridge__alpha": ALPHAS}, cv=folds, scoring="neg_mean_squared_error", n_jobs=-1)
    return search.fit(x, y, groups=families)


def predict_models(data, train, test, target="z", models=("M1", "M2")):
    """Fit on `train` rows, predict `test` rows. Returns {model: prediction} plus the fitted M1."""
    output, fitted = {}, {}
    for model, key in (("M1", "surface"), ("M2", "both")):
        if model in models and key in data:
            fitted[model] = fit_ridge(data[key][train], data[target][train], data["family"][train])
            output[model] = fitted[model].predict(data[key][test])
    if "M1" in output and "M2" in output:
        groups = data["group"][test]
        output["M3"] = (rank_scale(output["M1"], groups) + rank_scale(output["M2"], groups)) / 2
    return output, fitted


def length_baseline(data):
    return data["surface_raw"][:, data["names"].index("word_count")]


# ---------- the three evaluations ----------

def cross_validate(data, rows, repeats, same_year, target="z", models=("M1", "M2"), folds=5):
    """Family-held-out folds. With same_year, each test committee is predicted from its own year only.

    folds is 5 in the study; fewer is only for a tiny input such as the synthetic sample."""
    predictions = defaultdict(lambda: np.full((repeats, len(data["label"])), np.nan))
    train_scores, alphas = [], []
    for repeat in range(repeats):
        splitter = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=SEED + repeat)
        for train, test in splitter.split(rows, data["year"][rows], groups=data["family"][rows]):
            train, test = rows[train], rows[test]
            years = np.unique(data["year"][test]) if same_year else [None]
            for year in years:
                fit_rows = train if year is None else train[data["year"][train] == year]
                test_rows = test if year is None else test[data["year"][test] == year]
                output, fitted = predict_models(data, fit_rows, test_rows, target, models)
                for model, values in output.items():
                    predictions[model][repeat, test_rows] = values
                if "M1" in fitted and year is None:
                    alphas.append(fitted["M1"].best_params_["ridge__alpha"])
                    inside = group_scores(data["label"][fit_rows], fitted["M1"].predict(data["surface"][fit_rows]),
                                          data["group"][fit_rows])
                    train_scores.append(float(np.mean(list(inside.values()))))
    return predictions, train_scores, alphas


def cross_year(data, rows, target="z", models=("M1", "M2")):
    """Train on one year, test on the other. A test committee's own family is left out of training."""
    predictions = defaultdict(lambda: np.full(len(data["label"]), np.nan))
    for test_year in np.unique(data["year"][rows]):
        other = rows[data["year"][rows] != test_year]
        test_all = rows[data["year"][rows] == test_year]
        shared = set(data["family"][other])
        plain = test_all[~np.isin(data["family"][test_all], list(shared))]
        batches = [(other, plain)] if len(plain) else []
        for name in sorted(set(data["family"][test_all]) & shared):
            batches.append((other[data["family"][other] != name], test_all[data["family"][test_all] == name]))
        for fit_rows, test_rows in batches:
            output, _ = predict_models(data, fit_rows, test_rows, target, models)
            for model, values in output.items():
                predictions[model][test_rows] = values
    return dict(predictions)


def mean_scores(data, predictions, metric=spearman):
    """Average each committee-year's score over the repeats. predictions: (repeats, papers) or (papers,)."""
    predictions = np.atleast_2d(predictions)
    per_repeat = [group_scores(data["label"], row, data["group"], metric) for row in predictions]
    return {group: float(np.mean([scores[group] for scores in per_repeat])) for group in per_repeat[0]}


def summarise(data, scores, groups):
    """Interval for one {committee-year: score} dict, overall and by year."""
    family_of = dict(zip(data["group"], data["family"]))
    result = {}
    for label, chosen in (("all", groups), ("2025", [g for g in groups if g.startswith("2025")]),
                          ("2026", [g for g in groups if g.startswith("2026")])):
        if chosen:
            result[label] = family_interval([scores[g] for g in chosen], [family_of[g] for g in chosen])
    return result


def difference(data, first, second, groups):
    return summarise(data, {g: first[g] - second[g] for g in groups}, groups)


def development(args):
    data = load(args.input, args.embeddings)
    rows = np.flatnonzero(data["part"] == "development")
    groups = sorted(set(data["group"][rows]))
    models = ("M1", "M2") if "both" in data else ("M1",)
    scores, pairs = {}, {}

    length = np.where(data["part"] == "development", length_baseline(data), np.nan)
    scores["B0 length only"] = mean_scores(data, length)
    pairs["B0 length only"] = mean_scores(data, length, pairwise_agreement)

    pooled, train_scores, alphas = cross_validate(data, rows, args.repeats, same_year=False, models=models,
                                                  folds=args.folds)
    same, _, _ = cross_validate(data, rows, args.repeats, same_year=True, models=models, folds=args.folds)
    other = cross_year(data, rows, models=models)
    centred, _, _ = cross_validate(data, rows, args.repeats, same_year=False, target="centred", models=("M1",),
                                   folds=args.folds)
    for model in pooled:
        scores[f"{model} pooled"] = mean_scores(data, pooled[model])
        pairs[f"{model} pooled"] = mean_scores(data, pooled[model], pairwise_agreement)
        scores[f"{model} same year only"] = mean_scores(data, same[model])
        scores[f"{model} other year only"] = mean_scores(data, other[model])
    scores["M1 pooled, centred target"] = mean_scores(data, centred["M1"])

    report = dict(
        papers=int(len(rows)), committee_years=len(groups), families=len(set(data["family"][rows])),
        papers_by_year={str(y): int((data["year"][rows] == y).sum()) for y in np.unique(data["year"][rows])},
        repeats=args.repeats, folds=args.folds, alphas=ALPHAS,
        chosen_alpha_counts={str(a): alphas.count(a) for a in sorted(set(alphas))},
        spearman={name: summarise(data, values, groups) for name, values in scores.items()},
        pairwise_agreement={name: summarise(data, values, groups) for name, values in pairs.items()},
        m1_training_spearman=round(float(np.mean(train_scores)), 4),
        differences={})
    compare = [("R1 M1 pooled - B0", "M1 pooled", "B0 length only"),
               ("R2 M1 pooled - M1 same year only", "M1 pooled", "M1 same year only"),
               ("M1 pooled - M1 other year only", "M1 pooled", "M1 other year only"),
               ("M1 other year only - B0", "M1 other year only", "B0 length only"),
               ("R4 M1 centred target - M1 z target", "M1 pooled, centred target", "M1 pooled")]
    if "M2 pooled" in scores:
        compare += [("R3 M2 pooled - M1 pooled", "M2 pooled", "M1 pooled"),
                    ("R3 M3 pooled - M1 pooled", "M3 pooled", "M1 pooled"),
                    ("M2 pooled - M2 same year only", "M2 pooled", "M2 same year only"),
                    ("M3 other year only - M1 other year only", "M3 other year only", "M1 other year only")]
    for label, first, second in compare:
        report["differences"][label] = difference(data, scores[first], scores[second], groups)

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / "development_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    sizes = {g: int(((data["group"] == g)).sum()) for g in groups}
    # The csv module quotes arm names that contain a comma ("M1 pooled, centred target").
    with open(out / "development_committee_scores.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["committee_year", "papers", *scores])
        writer.writerows([g, sizes[g], *(f"{scores[name][g]:.4f}" for name in scores)] for g in groups)
    print(json.dumps(report, indent=2))


def final(args):
    out = Path(args.output)
    marker = out / "final_test_results.json"
    if marker.exists():
        raise SystemExit(f"The final test was already opened: {marker}. It is reported once.")
    data = load(args.input, args.embeddings)
    train = np.flatnonzero(data["part"] == "development")
    test = np.flatnonzero(data["part"] == "final_test")
    groups = sorted(set(data["group"][test]))
    models = ("M1", "M2") if args.model in ("M2", "M3") else ("M1",)
    output, fitted = predict_models(data, train, test, models=models)
    scores = {}
    length = np.where(data["part"] == "final_test", length_baseline(data), np.nan)
    scores["B0 length only"] = mean_scores(data, length)
    for model in dict.fromkeys(["M1", args.model]):
        values = np.full(len(data["label"]), np.nan)
        values[test] = output[model]
        scores[model] = mean_scores(data, values)
    report = dict(chosen_model=args.model, training_papers=int(len(train)), test_papers=int(len(test)),
                  test_committee_years=groups, m1_alpha=fitted["M1"].best_params_["ridge__alpha"],
                  spearman={name: summarise(data, values, groups) for name, values in scores.items()},
                  per_committee_year={name: {g: round(v, 4) for g, v in values.items()}
                                      for name, values in scores.items()},
                  differences={f"{args.model} - B0": difference(data, scores[args.model], scores["B0 length only"],
                                                                groups)})
    if args.model != "M1":
        report["differences"][f"{args.model} - M1"] = difference(data, scores[args.model], scores["M1"], groups)
    marker.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["development", "final"])
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--embeddings", default="artifacts/pooled/minilm.npz")
    parser.add_argument("--output", default=RUN_DIR)
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--folds", type=int, default=5,
                        help="Family folds for development (the study uses 5; fewer only for the synthetic sample)")
    parser.add_argument("--model", choices=["M1", "M2", "M3"], default="M1")
    args = parser.parse_args()
    development(args) if args.command == "development" else final(args)


if __name__ == "__main__":
    main()
