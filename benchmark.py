"""Model-versus-human benchmark against common peer references with no held-out grader."""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from baselines import TARGETS, bootstrap_interval, read_jsonl, spearman, write_csv
from paperranker import inspect, read_csv
from reliability import human_references


def averaged_predictions(path, models):
    """Average each paper's out-of-fold committee-held-out prediction across repeats."""
    sums = defaultdict(lambda: [0.0, 0])
    with Path(path).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["model"] in models:
                entry = sums[(row["model"], row["target"], row["paper_id"])]
                entry[0] += float(row["predicted_centered"])
                entry[1] += 1
    return {key: total / count for key, (total, count) in sums.items()}


def grader_correlations(rows, reference, scores, minimum=3):
    """Spearman per committee grader on their own papers, averaged within committee."""
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[(row["committee"], row["grader_id"])].append(index)
    by_committee = defaultdict(lambda: defaultdict(list))
    for (committee, _), indices in groups.items():
        if len(indices) < minimum:
            continue
        ref = reference[indices]
        if np.std(ref) < 1e-12:
            continue
        values = {}
        for name, score in scores.items():
            values[name] = spearman(ref, score[indices]) if np.std(score[indices]) > 1e-12 else float("nan")
        # Pair the comparison: keep a grader only when every scorer is defined on the same papers.
        if all(np.isfinite(v) for v in values.values()):
            for name, value in values.items():
                by_committee[committee][name].append(value)
    return {committee: {name: float(np.mean(v)) for name, v in values.items()}
            for committee, values in by_committee.items()}


def panel_rows(records, eligible, predictions, model):
    """Hold out one reference grader; compare the other graders with one of them replaced by the model.

    The model replaces grader h on h's own scale: h's mean and standard deviation over the papers h
    graded in that committee, applied to the model's standardized predictions on the same papers.
    Only h's level and spread are kept; h's per-paper ordering is replaced. The reference grader's
    grades are never used except as the reference.
    """
    grades = defaultdict(dict)
    for row, values in records:
        if row["paper_id"] in eligible:
            grades[row["committee"]][(row["paper_id"], row["grader_id"])] = np.r_[values, sum(values)]
    rows = []
    for committee, table in sorted(grades.items()):
        by_paper, by_grader = defaultdict(list), defaultdict(list)
        for pid, gid in table:
            if all((model, t, pid) in predictions for t in TARGETS):
                by_paper[pid].append(gid)
                by_grader[gid].append(pid)
        replacement = {}
        for gid, pids in by_grader.items():
            if len(pids) < 3:
                continue
            human = np.asarray([table[(pid, gid)] for pid in pids])
            scores = np.asarray([[predictions[(model, t, pid)] for t in TARGETS] for pid in pids])
            spread = scores.std(axis=0)
            spread[spread < 1e-12] = np.inf
            mapped = human.mean(axis=0) + human.std(axis=0) * (scores - scores.mean(axis=0)) / spread
            replacement.update({(pid, gid): value for pid, value in zip(pids, mapped)})
        for pid, graders in sorted(by_paper.items()):
            if len(graders) < 3:
                continue
            for reference in sorted(graders):
                for replaced in sorted(set(graders) - {reference}):
                    if (pid, replaced) not in replacement:
                        continue
                    others = [table[(pid, g)] for g in graders if g not in (reference, replaced)]
                    rows.append(dict(paper_id=pid, committee=committee, grader_id=f"{reference}|{replaced}",
                                     panel_size=len(others) + 1, reference=table[(pid, reference)],
                                     fewer_humans=np.mean(others, axis=0),
                                     humans=np.mean(others + [table[(pid, replaced)]], axis=0),
                                     humans_with_model=np.mean(others + [replacement[(pid, replaced)]], axis=0)))
    return rows


def run(args):
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    models = args.models.split(",")
    grades = read_csv(Path(args.data) / "grades.csv")
    papers = read_csv(Path(args.data) / "papers.csv")
    _, valid = inspect(grades, papers)
    selected = [(r, v) for r, v in valid if any(v)]
    candidates = read_jsonl(args.candidates)
    from review_app import manual_check_reasons
    eligible = {r["paper_id"] for r in candidates if not manual_check_reasons(r)}
    predictions = averaged_predictions(args.predictions, models)
    missing = sorted({m for m in models} - {k[0] for k in predictions})
    if missing:
        raise SystemExit(f"No predictions for models: {', '.join(missing)}")
    comparisons, _ = human_references(selected)
    summary, committee_rows = [], []
    for reference in ["raw_peer", "refit_peer"]:
        rows = [r for r in comparisons if r["paper_id"] in eligible and r["peer_count"] >= args.min_peers
                and (reference == "raw_peer" or r["reference_components"] == 1)
                and all((m, "total", r["paper_id"]) in predictions for m in models)]
        for i, target in enumerate(TARGETS):
            truth = np.asarray([r[reference][i] for r in rows])
            scores = {"human": np.asarray([r["human"][i] for r in rows])}
            for model in models:
                scores[model] = np.asarray([predictions[(model, target, r["paper_id"])] for r in rows])
            per_committee = grader_correlations(rows, truth, scores)
            committees = sorted(per_committee)
            for committee in committees:
                committee_rows.append(dict(reference=reference, target=target, committee=committee,
                                           **per_committee[committee]))
            for j, name in enumerate(scores):
                values = [per_committee[c][name] for c in committees]
                low, high = bootstrap_interval(values, args.seed + 10 * i + j, 10000)
                result = dict(reference=reference, target=target, scorer=name, assessments=len(rows),
                              papers=len({r["paper_id"] for r in rows}), committees=len(committees),
                              mean_spearman=float(np.mean(values)) if values else float("nan"),
                              spearman_low=float(low), spearman_high=float(high))
                if name != "human":
                    # Paired difference: committees are the resampling unit, as in the model experiments.
                    diffs = [per_committee[c][name] - per_committee[c]["human"] for c in committees]
                    low, high = bootstrap_interval(diffs, args.seed + 10 * i + j + 5, 10000)
                    result.update(minus_human=float(np.mean(diffs)) if diffs else float("nan"),
                                  minus_human_low=float(low), minus_human_high=float(high),
                                  committees_model_ahead=int(sum(d > 0 for d in diffs)))
                summary.append(result)
    panels = []
    for k, model in enumerate(models):
        rows = panel_rows(selected, eligible, predictions, model)
        scorers = ["fewer_humans", "humans", "humans_with_model"]
        for i, target in enumerate(TARGETS):
            truth = np.asarray([r["reference"][i] for r in rows])
            per_committee = grader_correlations(rows, truth, {s: np.asarray([r[s][i] for r in rows]) for s in scorers})
            committees = sorted(per_committee)
            result = dict(model=model, target=target, assessments=len(rows),
                          papers=len({r["paper_id"] for r in rows}), committees=len(committees),
                          panels_of_two=sum(r["panel_size"] == 2 for r in rows))
            for name in scorers:
                result[name] = float(np.mean([per_committee[c][name] for c in committees]))
            for j, (left, right) in enumerate([("humans_with_model", "humans"), ("humans", "fewer_humans"),
                                               ("humans_with_model", "fewer_humans")]):
                diffs = [per_committee[c][left] - per_committee[c][right] for c in committees]
                low, high = bootstrap_interval(diffs, args.seed + 100 * k + 10 * i + j, 10000)
                name = f"{left}_minus_{right}"
                result.update({name: float(np.mean(diffs)), name + "_low": float(low), name + "_high": float(high)})
                if left == "humans_with_model" and right == "humans":
                    result["committees_model_ahead"] = int(sum(d > 0 for d in diffs))
            panels.append(result)
    write_csv(output / "panel_summary.csv", panels, list(panels[0]))
    fields = ["reference", "target", "scorer", "assessments", "papers", "committees", "mean_spearman",
              "spearman_low", "spearman_high", "minus_human", "minus_human_low", "minus_human_high",
              "committees_model_ahead"]
    write_csv(output / "summary.csv", summary, fields)
    write_csv(output / "committee_metrics.csv", committee_rows,
              ["reference", "target", "committee", "human"] + models)
    metadata = dict(models=models, min_peers=args.min_peers, seed=args.seed,
                    eligible_papers=len(eligible),
                    eligible_paper_ids_sha256=hashlib.sha256("\n".join(
                        r["paper_id"] for r in candidates if r["paper_id"] in eligible).encode()).hexdigest(),
                    inputs={str(p): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in
                            [Path(args.data) / "grades.csv", Path(args.data) / "papers.csv",
                             Path(args.candidates), Path(args.predictions)]},
                    notes=["Each assessment compares one held-out grade and the model with the same reference: "
                           "the mean of at least min_peers other graders on that paper.",
                           "The reference never includes the held-out grader; refit_peer also excludes all of "
                           "their committee grades from offset fitting.",
                           "Model predictions are committee-held-out out-of-fold predictions averaged over repeats; "
                           "no grade from the evaluated committee trained the model.",
                           "Spearman is computed per grader on the papers that grader scored, averaged within "
                           "committee, then committees equally. Model scores use the same papers per grader.",
                           "Rank agreement only: model predictions are committee-centered, so point errors are not comparable.",
                           "Intervals resample committees 10,000 times; exploratory and unadjusted."])
    (output / "run.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    write_report(output, summary, panels, models, args.min_peers)
    print(json.dumps([r for r in summary if r["target"] == "total"], indent=2))


def write_report(output, summary, panels, models, min_peers):
    primary = [r for r in summary if r["reference"] == "raw_peer"]
    first = primary[0]
    lines = ["# Model-versus-human benchmark", "",
             f"{first['assessments']} held-out human assessments of {first['papers']} section-cleared papers "
             f"in {first['committees']} committees. Each held-out grade and each model prediction is compared "
             f"with the same reference: the mean of at least {min_peers} other graders on that paper. "
             "Neither scorer contributes to the reference, and no grade from the evaluated committee trained the model.", "",
             "Spearman is calculated per grader on the papers they scored, with the model scored on the same "
             "papers against the same references; graders are averaged within committee, then committees equally. "
             "The difference column is model minus human, paired by committee and bootstrapped over committees.", ""]
    for model in models:
        lines += [f"## {model}", "",
                  "| Criterion | Human | Model | Model − human | 95% interval | Committees model ahead |",
                  "| --- | ---: | ---: | ---: | --- | ---: |"]
        for target in TARGETS:
            human = next(r for r in primary if r["target"] == target and r["scorer"] == "human")
            row = next(r for r in primary if r["target"] == target and r["scorer"] == model)
            lines.append(f"| {target} | {human['mean_spearman']:.3f} | {row['mean_spearman']:.3f} | "
                         f"{row['minus_human']:+.3f} | {row['minus_human_low']:+.3f} to {row['minus_human_high']:+.3f} | "
                         f"{row['committees_model_ahead']}/{row['committees']} |")
        lines.append("")
    lines += ["Sensitivity results with grader-excluded refitted references (`refit_peer`) are in summary.csv.", "",
              "## Panel replacement", "",
              "Papers need at least three graders. One grader is held out as the reference; the panel is the "
              "remaining graders. The model then replaces one panel member on that member's own mean and spread "
              "over their papers in the committee, so only the per-paper ordering changes. Every reference and "
              "replaced-grader choice is used. Spearman is computed per reference/replaced pair on at least three "
              "papers, averaged within committee, then committees equally. With three graders the panels are two "
              "humans versus one human plus the model; \"one fewer\" is the panel without the replaced grader.", ""]
    for model in models:
        first = next(r for r in panels if r["model"] == model)
        lines += [f"### {model}", "",
                  f"{first['assessments']} panel comparisons of {first['papers']} papers in {first['committees']} "
                  f"committees; {first['panels_of_two']} use two-member panels.", "",
                  "| Criterion | One fewer | Humans | Humans with model | With model − humans | 95% interval | Committees model ahead |",
                  "| --- | ---: | ---: | ---: | ---: | --- | ---: |"]
        for r in panels:
            if r["model"] == model:
                lines.append(f"| {r['target']} | {r['fewer_humans']:.3f} | {r['humans']:.3f} | "
                             f"{r['humans_with_model']:.3f} | {r['humans_with_model_minus_humans']:+.3f} | "
                             f"{r['humans_with_model_minus_humans_low']:+.3f} to "
                             f"{r['humans_with_model_minus_humans_high']:+.3f} | "
                             f"{r['committees_model_ahead']}/{r['committees']} |")
        lines.append("")
    lines += ["Gains from adding the replaced human or the model to the smaller panel are in panel_summary.csv.", "",
              "## Interpretation and limits", "",
              "This measures whether a model prediction ranks a grader's papers as consistently with the other "
              "graders as that grader does. It does not measure absolute-score accuracy: model predictions are "
              "centered within committee. The reference is a mean of only two or three noisy grades, which lowers "
              "both scorers' correlations. The model is trained on grader-corrected labels from other committees; "
              "humans read the full original paper, while the model sees the extracted body sections only. "
              "Format is a diagnostic target. Results remain provisional because most papers lack completed "
              "privacy approval, and the model configurations were chosen after earlier exploratory runs on "
              "these papers; a final independent evaluation is still required before generalization claims."]
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data")
    parser.add_argument("--candidates", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--predictions", default="artifacts/baselines/minilm/predictions.csv")
    parser.add_argument("--models", default="handcrafted,embeddings_handcrafted")
    parser.add_argument("--min-peers", type=int, default=2)
    parser.add_argument("--output", default="artifacts/benchmark")
    parser.add_argument("--seed", type=int, default=20261029)
    run(parser.parse_args())
