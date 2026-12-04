"""Award-focused check: do the model and a single human pick the same top papers as the other graders?

Mean within-committee Spearman weighs every rank equally, but awards depend only on the top of each
committee. Three comparisons use the committee-held-out predictions of a baselines.py run:

- held-out human: for each grader, the reference is the mean of the other graders on that grader's
  papers, as in benchmark.py; the grader and the model are scored against it on the same papers;
- panel: one grader is the reference and the panel is the rest, all human or with the model replacing
  one member, as in benchmark.panel_rows;
- consensus: the model against the grader-corrected label over each whole committee.

Top-k agreement is the share of the reference's top k papers that a scorer also places in its top k.
The shortlist share uses the scorer's top 2k instead. Tied grades count fractionally, as the expected
overlap if ties were broken at random, so a tie is never read as a decision. Chance is m/n for a
scorer's top m among n papers. Only total scores are used, since awards follow the total.
"""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from baselines import TARGETS, bootstrap_interval, read_jsonl, write_csv
from benchmark import averaged_predictions, panel_rows
from paperranker import inspect, read_csv
from reliability import human_references

TOTAL = TARGETS.index("total")


def top_weights(values, k):
    """Each item's chance of being in the top k when ties at the cut-off are broken at random."""
    values = np.round(np.asarray(values, dtype=float), 9)
    k = min(k, len(values))
    cutoff = np.sort(values)[::-1][k - 1]
    above, tied = values > cutoff, values == cutoff
    weights = above.astype(float)
    weights[tied] = (k - above.sum()) / tied.sum()
    return weights


def top_share(reference, score, k, m=None):
    """Expected share of the reference's top k that the scorer places in its top m (default k)."""
    return float(top_weights(reference, k) @ top_weights(score, m or k) / k)


def grouped_shares(rows, reference, scores, k, m=None):
    """Top-k share per (committee, grader) group, averaged within committee, with the chance level.

    A group needs at least 2m papers, so that the scorer's top m is a real selection, and a
    reference that is not constant.
    """
    m = m or k
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[(row["committee"], row["grader_id"])].append(index)
    by_committee = defaultdict(lambda: defaultdict(list))
    for (committee, _), indices in groups.items():
        if len(indices) < 2 * m or np.ptp(reference[indices]) < 1e-12:
            continue
        for name, score in scores.items():
            by_committee[committee][name].append(top_share(reference[indices], score[indices], k, m))
        by_committee[committee]["chance"].append(m / len(indices))
    return {committee: {name: float(np.mean(v)) for name, v in values.items()}
            for committee, values in by_committee.items()}


def summarise(per_committee, baseline, seed, **labels):
    """Mean share per scorer with committee-bootstrap intervals, and each scorer minus the baseline."""
    committees = sorted(per_committee)
    names = list(per_committee[committees[0]]) if committees else []
    rows = []
    for j, name in enumerate(names):
        values = [per_committee[c][name] for c in committees]
        low, high = bootstrap_interval(values, seed + j, 10000)
        row = dict(labels, scorer=name, committees=len(committees), share=float(np.mean(values)),
                   share_low=float(low), share_high=float(high),
                   minus_baseline=float("nan"), minus_baseline_low=float("nan"), minus_baseline_high=float("nan"),
                   committees_ahead="")
        if name not in (baseline, "chance"):
            diffs = [per_committee[c][name] - per_committee[c][baseline] for c in committees]
            low, high = bootstrap_interval(diffs, seed + j + 50, 10000)
            row.update(minus_baseline=float(np.mean(diffs)), minus_baseline_low=float(low),
                       minus_baseline_high=float(high), committees_ahead=int(sum(d > 1e-12 for d in diffs)))
        rows.append(row)
    return rows


def consensus_rows(path, eligible, models):
    """One row per paper: the centred label and each model's prediction averaged over repeats."""
    actual, committee = {}, {}
    with Path(path).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["target"] == "total" and row["paper_id"] in eligible:
                actual[row["paper_id"]] = float(row["actual_centered"])
                committee[row["paper_id"]] = row["committee"]
    predictions = averaged_predictions(path, models)
    pids = sorted(p for p in actual if all((m, "total", p) in predictions for m in models))
    rows = [dict(paper_id=p, committee=committee[p], grader_id="all") for p in pids]
    scores = {m: np.asarray([predictions[(m, "total", p)] for p in pids]) for m in models}
    return rows, np.asarray([actual[p] for p in pids]), scores


def run(args):
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    models = args.models.split(",")
    ks = [int(k) for k in args.ks.split(",")]
    _, valid = inspect(read_csv(Path(args.data) / "grades.csv"), read_csv(Path(args.data) / "papers.csv"))
    selected = [(r, v) for r, v in valid if any(v)]
    candidates = read_jsonl(args.candidates)
    from review_app import manual_check_reasons
    eligible = {r["paper_id"] for r in candidates if not manual_check_reasons(r)}
    predictions = averaged_predictions(args.predictions, models)

    comparisons, _ = human_references(selected)
    held = [r for r in comparisons if r["paper_id"] in eligible and r["peer_count"] >= args.min_peers
            and all((m, "total", r["paper_id"]) in predictions for m in models)]
    held_truth = np.asarray([r["raw_peer"][TOTAL] for r in held])
    held_scores = {"human": np.asarray([r["human"][TOTAL] for r in held]),
                   **{m: np.asarray([predictions[(m, "total", r["paper_id"])] for r in held]) for m in models}}
    panels = {m: panel_rows(selected, eligible, predictions, m) for m in models[:args.panel_models]}
    consensus, consensus_truth, consensus_scores = consensus_rows(args.predictions, eligible, models)

    summary, committee_rows = [], []

    def add(analysis, measure, k, per_committee, baseline, seed):
        summary.extend(summarise(per_committee, baseline, seed, analysis=analysis, measure=measure, k=k))
        for committee, values in sorted(per_committee.items()):
            committee_rows.extend(dict(analysis=analysis, measure=measure, k=k, committee=committee, scorer=name,
                                       share=value) for name, value in values.items())

    for i, k in enumerate(ks):
        for j, (measure, m) in enumerate([("agreement", k), ("shortlist", 2 * k)]):
            seed = args.seed + 1000 * i + 100 * j
            add("held_out_human", measure, k, grouped_shares(held, held_truth, held_scores, k, m), "human", seed)
            add("consensus", measure, k,
                grouped_shares(consensus, consensus_truth, consensus_scores, k, m), models[0], seed + 10)
        for p, (model, rows) in enumerate(panels.items()):
            truth = np.asarray([r["reference"][TOTAL] for r in rows])
            scores = {s: np.asarray([r[s][TOTAL] for r in rows]) for s in ["fewer_humans", "humans", "humans_with_model"]}
            add(f"panel_{model}", "agreement", k, grouped_shares(rows, truth, scores, k), "humans",
                args.seed + 1000 * i + 20 + p)

    fields = ["analysis", "measure", "k", "scorer", "committees", "share", "share_low", "share_high",
              "minus_baseline", "minus_baseline_low", "minus_baseline_high", "committees_ahead"]
    write_csv(output / "summary.csv", summary, fields)
    write_csv(output / "committee_metrics.csv", committee_rows, ["analysis", "measure", "k", "committee", "scorer", "share"])
    metadata = dict(vars(args), eligible_papers=len(eligible), held_out_assessments=len(held),
                    consensus_papers=len(consensus),
                    inputs={str(p): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in
                            [Path(args.data) / "grades.csv", Path(args.data) / "papers.csv",
                             Path(args.candidates), Path(args.predictions)]})
    (output / "run.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    write_report(output, summary, models, ks, len(held), len(consensus))
    for r in summary:
        if r["measure"] == "agreement":
            print(f"{r['analysis']:28s} k={r['k']}  {r['scorer']:24s} {r['share']:.3f} "
                  f"[{r['share_low']:.3f}, {r['share_high']:.3f}]  n={r['committees']}"
                  + (f"  diff {r['minus_baseline']:+.3f} [{r['minus_baseline_low']:+.3f}, "
                     f"{r['minus_baseline_high']:+.3f}]" if np.isfinite(r["minus_baseline"]) else ""))


def write_report(output, summary, models, ks, assessments, papers):
    def find(analysis, measure, k, scorer):
        return next((r for r in summary if (r["analysis"], r["measure"], r["k"], r["scorer"]) ==
                     (analysis, measure, k, scorer)), None)

    def cell(r, diff=False):
        if r is None:
            return "–"
        text = f"{r['share']:.2f} ({r['share_low']:.2f}–{r['share_high']:.2f})"
        if diff and np.isfinite(r["minus_baseline"]):
            text += f"; {r['minus_baseline']:+.2f} ({r['minus_baseline_low']:+.2f} to {r['minus_baseline_high']:+.2f})"
        return text

    lines = ["# Award-focused check: top-k agreement", "",
             "Awards depend on the top of each committee, which mean Spearman does not weigh more than the "
             "middle. Top-k agreement is the share of the reference's top k papers that a scorer also places "
             "in its top k; the shortlist share uses the scorer's top 2k. Ties count as the expected overlap "
             "under random tie-breaking. Shares are averaged within committee, then committees equally; "
             "intervals resample committees 10,000 times and are unadjusted. Model predictions are "
             "committee-held-out and averaged over repeats, so no grade from the evaluated committee trained "
             "the model. Each cell is the share (95% interval); model cells add the difference from the "
             "comparison scorer (95% interval).", ""]
    for measure, title in [("agreement", "top k"), ("shortlist", "top 2k")]:
        lines += [f"## Held-out human vs model: reference top k found in the scorer's {title}", "",
                  f"{assessments} held-out assessments. The reference is the mean of the other graders "
                  "(at least two) on the held-out grader's papers. A group needs at least twice as many "
                  "papers as the scorer's selection.", "",
                  "| k | Committees | Chance | Single human | " + " | ".join(f"{m} (minus human)" for m in models) + " |",
                  "| ---: | ---: | ---: | --- | " + " | ".join("---" for _ in models) + " |"]
        for k in ks:
            human = find("held_out_human", measure, k, "human")
            chance = find("held_out_human", measure, k, "chance")
            if human is None:
                continue
            lines.append(f"| {k} | {human['committees']} | {chance['share']:.2f} | {cell(human)} | "
                         + " | ".join(cell(find("held_out_human", measure, k, m), True) for m in models) + " |")
        lines.append("")
    panel_models = dict.fromkeys(r["analysis"][len("panel_"):] for r in summary if r["analysis"].startswith("panel_"))
    for model in panel_models:
        lines += [f"## Panel with one grader replaced by {model}", "",
                  "One grader is the reference and the panel is the remaining graders, all human or with the "
                  "model replacing one member on that member's own scale. Every reference and replaced-grader "
                  "choice is used.", "",
                  "| k | Committees | Chance | One fewer human | All-human panel | Panel with model (minus all-human) |",
                  "| ---: | ---: | ---: | --- | --- | --- |"]
        for k in ks:
            humans = find(f"panel_{model}", "agreement", k, "humans")
            if humans is None:
                continue
            lines.append(f"| {k} | {humans['committees']} | {find(f'panel_{model}', 'agreement', k, 'chance')['share']:.2f} | "
                         f"{cell(find(f'panel_{model}', 'agreement', k, 'fewer_humans'))} | {cell(humans)} | "
                         f"{cell(find(f'panel_{model}', 'agreement', k, 'humans_with_model'), True)} |")
        lines.append("")
    lines += ["## Model vs consensus label over whole committees", "",
              f"{papers} papers. The reference is the grader-corrected label the model was trained to predict, "
              f"over every section-cleared paper in the committee. Differences are from {models[0]}.", "",
              "| k | Measure | Committees | Chance | " + " | ".join(models) + " |",
              "| ---: | --- | ---: | ---: | " + " | ".join("---" for _ in models) + " |"]
    for k in ks:
        for measure in ["agreement", "shortlist"]:
            chance = find("consensus", measure, k, "chance")
            if chance is None:
                continue
            lines.append(f"| {k} | {'top k' if measure == 'agreement' else 'top 2k'} | {chance['committees']} | "
                         f"{chance['share']:.2f} | " + " | ".join(cell(find("consensus", measure, k, m), True)
                                                           for m in models) + " |")
    lines += ["", "## Limits", "",
              "References are means of two or three noisy grades, so even a perfect scorer would not reach 1. "
              "Top-k shares with small k rest on very few papers per committee and have wide intervals. The "
              "model was chosen after exploratory runs on these committees; the untouched test is the next "
              "conference."]
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data")
    parser.add_argument("--candidates", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--predictions", default="artifacts/baselines/minilm/predictions.csv")
    parser.add_argument("--models", default="handcrafted,embeddings_handcrafted,length",
                        help="Comma-separated; the first is the deployed model and the reference for differences")
    parser.add_argument("--panel-models", type=int, default=2, help="How many of --models get the panel analysis")
    parser.add_argument("--ks", default="1,3,5")
    parser.add_argument("--min-peers", type=int, default=2)
    parser.add_argument("--output", default="artifacts/awards")
    parser.add_argument("--seed", type=int, default=20261030)
    run(parser.parse_args())
