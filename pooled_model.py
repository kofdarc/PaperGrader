"""Train the deployable ranking model on both conference years: M1 of the 26 November 2026 study.

    python pooled_model.py train     # all 1,231 papers -> models/pooled_surface.json
    python pooled_model.py show      # penalty, largest standardised coefficients, notes

The procedure is frozen: the 15 surface features centred within the committee-year, the label as a
z-score within the committee-year, median imputation, scaling and ridge with the penalty chosen by
family-grouped folds (pooled_eval.fit_ridge). Nothing is added or tuned here. The saved file holds
numbers, feature names and notes only, in the format final_model.score and grade.py read.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

from baselines import TARGETS, read_jsonl
from pooled_data import CRITERIA, RUBRIC_MAX, RUBRIC_MAX_OVERRIDES, read_csv
from pooled_eval import SEED, fit_ridge, surface_features, within_group

OUTPUT = "models/pooled_surface.json"
CRITERION_TARGETS = dict(zip(CRITERIA, TARGETS[:5]))  # intro -> crit1_intro, ... format -> crit5_format
POINTS_YEAR = 2026


def prepare(records):
    """Features and targets as pooled_eval.load builds them, from records instead of a folder."""
    rows = [surface_features(record) for record in records]
    names = list(rows[0])
    data = dict(names=names,
                year=np.array([r["year"] for r in records]),
                group=np.array([r["committee_year"] for r in records]),
                family=np.array([r["family"] for r in records]),
                label=np.array([r["label"] for r in records], dtype=float),
                surface_raw=np.array([[row[name] for name in names] for row in rows], dtype=float))
    data["surface"] = within_group(data["surface_raw"], data["group"])
    data["z"] = within_group(data["label"], data["group"], scale=True)
    data["centred"] = within_group(data["label"], data["group"])
    return data


def criterion_means(grades_path):
    """delegate id -> mean mark per criterion, with the row filters of pooled_data.join_2026."""
    per_paper = defaultdict(list)
    for entry in read_csv(grades_path):
        limits = RUBRIC_MAX_OVERRIDES.get(entry["committee"], RUBRIC_MAX)
        marks = [float(entry[name] or 0) for name in CRITERIA]
        if not any(marks) or any(m < 0 or m > limit for m, limit in zip(marks, limits)):
            continue  # all-zero rows are unfinished grading; out-of-range rows break the rubric
        per_paper[entry["delegate_id"]].append(marks)
    return {d: dict(zip(CRITERIA, np.mean(rows, axis=0).tolist())) for d, rows in per_paper.items()}


def pooled_spread(values, groups):
    """Within-committee spread pooled over committees (population form, as within_group uses)."""
    return float(np.sqrt(np.mean(within_group(values, groups) ** 2)))


def export(search, points):
    """The fitted pipeline as plain numbers. Coefficients are multiplied by `points` (deviation units)."""
    steps = search.best_estimator_.named_steps
    return dict(alpha=float(search.best_params_["ridge__alpha"]),
                feature_impute=steps["impute"].statistics_.tolist(),
                feature_mean=steps["scale"].mean_.tolist(), feature_scale=steps["scale"].scale_.tolist(),
                coefficients=(steps["ridge"].coef_ * points).tolist(),
                standardised_coefficients_z=steps["ridge"].coef_.tolist(), points_per_z=points)


def held_out_error(data, rows, points):
    """Typical within-committee error of the total in points: family-held-out folds (first repeat of the
    study's folds, now over all papers), RMSE inside each committee-year of `rows`, averaged."""
    prediction = np.full(len(data["label"]), np.nan)
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    for train, test in folds.split(data["surface"], data["year"], groups=data["family"]):
        fitted = fit_ridge(data["surface"][train], data["z"][train], data["family"][train])
        prediction[test] = fitted.predict(data["surface"][test])
    errors = []
    for group in np.unique(data["group"][rows]):
        mask = data["group"] == group
        gap = within_group(prediction[mask] * points, np.zeros(mask.sum())) - data["centred"][mask]
        errors.append(float(np.sqrt(np.mean(gap ** 2))))
    return float(np.mean(errors)), len(errors)


def train(records, criteria=None, error=True):
    """Fit the total on every record and, given {record index: {criterion: mark}}, the criteria on those
    records only. Returns the JSON-ready model and the fitted scikit-learn searches."""
    data = prepare(records)
    points_rows = np.flatnonzero(data["year"] == POINTS_YEAR)
    if not len(points_rows):
        points_rows = np.arange(len(records))
    points = pooled_spread(data["label"][points_rows], data["group"][points_rows])
    searches = {"total": fit_ridge(data["surface"], data["z"], data["family"])}
    first = export(searches["total"], points)
    targets = {"total": dict(alpha=first["alpha"], coefficients=first["coefficients"],
                             standardised_coefficients_z=first["standardised_coefficients_z"],
                             points_per_z=points, diagnostic=False, papers=len(records),
                             years=sorted({int(y) for y in data["year"]}))}
    label_mean = {"total": float(data["label"][points_rows].mean())}
    label_sd = {"total": float(data["label"][points_rows].std())}
    if criteria:
        rows = np.array(sorted(criteria))
        groups = data["group"][rows]
        for criterion, target in CRITERION_TARGETS.items():
            marks = np.array([criteria[i][criterion] for i in rows])
            spread = pooled_spread(marks, groups)
            searches[target] = fit_ridge(data["surface"][rows], within_group(marks, groups, scale=True),
                                         data["family"][rows])
            targets[target] = dict(export(searches[target], spread), diagnostic=target == "crit5_format",
                                   papers=len(rows), years=sorted({int(y) for y in data["year"][rows]}))
            label_mean[target], label_sd[target] = float(marks.mean()), float(marks.std())
    model = dict(kind="pooled_surface_ridge_within_committee", feature_rule="pooled_surface",
                 features=data["names"], feature_impute=first["feature_impute"],
                 feature_mean=first["feature_mean"], feature_scale=first["feature_scale"], targets=targets,
                 label_mean=label_mean, label_sd=label_sd, papers=len(records),
                 committee_years=len(set(data["group"])), families=len(set(data["family"])),
                 alphas_searched=[0.1, 1, 10, 100, 1000, 10000, 100000], seed=SEED)
    if error:
        value, committees = held_out_error(data, points_rows, points)
        model["typical_error"] = dict(total=value, committee_years=committees)
    return model, searches


def train_command(args):
    records = read_jsonl(Path(args.input) / "papers.jsonl")
    table = {row["paper_id"]: row["delegate_id"] for row in read_csv(Path(args.input) / "table.csv")}
    means = criterion_means(Path(args.data) / "2026-db-export" / "grades_raw.csv")
    criteria = {i: means[table[r["paper_id"]]] for i, r in enumerate(records) if r["year"] == POINTS_YEAR}
    # The criterion means must add up to the label the study used.
    gaps = [abs(sum(criteria[i].values()) - records[i]["label"]) for i in criteria]
    if max(gaps) > 1e-6:
        raise SystemExit(f"Criterion means do not add up to the label (largest gap {max(gaps):.3g})")
    model, _ = train(records, criteria)
    model["notes"] = [
        "M1 of the 26 November 2026 study, refitted on all 1,231 papers (development and final test; "
        "evaluation is finished). Estimates of its accuracy are in docs/runs/2026-11-26-pooled-strategy/.",
        "The total is trained on both years (528 papers from 2025, 703 from 2026) with the label as a z-score "
        "within each committee-year.",
        f"Deviations are in 2026 rubric points: total coefficients are the z-unit ridge coefficients times "
        f"{model['targets']['total']['points_per_z']:.4f}, the pooled within-committee spread of the 2026 totals.",
        "The criterion targets (crit1 to crit5) are trained on the 703 2026 papers only, because 2025 has no "
        "criterion marks: per-paper criterion means with the same row filters as pooled_data.join_2026, each "
        "z-scored within committee and converted back with its own pooled 2026 spread. They only order the "
        "criterion ranks in grade.py; the overall rank comes from the total.",
        "Format (crit5) is a diagnostic target; the format grade comes from the fixed rules.",
        "label_mean and label_sd are the mean and spread of the 2026 per-paper means (no grader-offset "
        "correction), the default distribution grade.py places ranks on.",
        "typical_error.total: family-held-out within-committee RMSE of the total in 2026 points (first repeat "
        "of the study's folds, run over all papers, averaged over 2026 committee-years). grade.py uses it for "
        "the likely rank range and the model-versus-dais flag.",
        "Score whole committees at once: centring uses the papers supplied for each committee.",
        "The intercept is dropped: features are centred per committee, so it shifts every paper equally.",
    ]
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(model, indent=2), encoding="utf-8")
    show(model)


def show(model):
    total = model["targets"]["total"]
    order = np.argsort(-np.abs(total["standardised_coefficients_z"]))
    print(f"Penalty {total['alpha']}; points per z {total['points_per_z']:.4f}; "
          f"typical error {model.get('typical_error', {}).get('total', float('nan')):.3f} points")
    for i in order[:5]:
        print(f"  {model['features'][i]:<22} {total['standardised_coefficients_z'][i]:+.4f} z per SD")
    print({t: s["alpha"] for t, s in model["targets"].items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["train", "show"])
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--data", default="data")
    parser.add_argument("--output", default=OUTPUT)
    args = parser.parse_args()
    if args.command == "train":
        train_command(args)
    else:
        show(json.loads(Path(args.output).read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
