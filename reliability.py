"""Local label sensitivity and grader-excluded human agreement diagnostics."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from baselines import TARGETS, bootstrap_interval, metrics_by_committee, read_jsonl, write_csv
from paperranker import CRITERIA, DEFAULT_MAX, OVERRIDES, fit_offsets, inspect, read_csv


def fitted_labels(records, prior=1):
    groups = defaultdict(list)
    for row, values in records:
        groups[row["committee"]].append((row, values))
    labels, diagnostics = {}, []
    for committee, group in sorted(groups.items()):
        pids, gids, fitted, components, count = fit_offsets(group)
        counts = Counter(r["paper_id"] for r, _ in group)
        diagnostics.append(dict(committee=committee, papers=len(pids), graders=len(gids), components=count))
        for i, pid in enumerate(pids):
            peers = [j for j in range(len(pids)) if components[j] == components[i]]
            mean = fitted[peers].mean(axis=0)
            weight = counts[pid] / (counts[pid] + prior)
            values = mean + weight * (fitted[i] - mean)
            labels[pid] = dict(committee=committee, component=components[i],
                               components=count, n_grades=counts[pid], values=np.r_[values, values.sum()])
    return labels, diagnostics


def human_references(records):
    """Exclude every grade by the held-out grader within the committee before fitting."""
    groups = defaultdict(list)
    for row, values in records:
        groups[row["committee"]].append((row, values))
    comparisons, refits = [], []
    for committee, group in sorted(groups.items()):
        for grader in sorted({r["grader_id"] for r, _ in group}):
            peers = [(r, v) for r, v in group if r["grader_id"] != grader]
            held = [(r, v) for r, v in group if r["grader_id"] == grader]
            by_paper = defaultdict(list)
            for r, v in peers:
                by_paper[r["paper_id"]].append(v)
            corrected, diagnostics = fitted_labels(peers, prior=0) if peers else ({}, [])
            refits.append(dict(committee=committee, held_grader=grader, held_grades=len(held),
                               remaining_grades=len(peers), components=diagnostics[0]["components"] if diagnostics else 0))
            for r, values in held:
                pid = r["paper_id"]
                if pid not in by_paper:
                    continue
                raw = np.asarray(by_paper[pid]).mean(axis=0)
                comparisons.append(dict(paper_id=pid, committee=committee, grader_id=grader,
                                        peer_count=len(by_paper[pid]),
                                        reference_components=corrected[pid]["components"],
                                        human=np.r_[values, sum(values)],
                                        raw_peer=np.r_[raw, raw.sum()],
                                        refit_peer=corrected[pid]["values"]))
    return comparisons, refits


def summarize(rows, truth, prediction, label, seed, by_grader=False):
    output = []
    if by_grader:
        counts = Counter((r["committee"], r["grader_id"]) for r in rows)
        keep = [i for i, r in enumerate(rows) if counts[(r["committee"], r["grader_id"])] >= 3]
        rows, truth, prediction = [rows[i] for i in keep], truth[keep], prediction[keep]
        pairs = sorted({(r["committee"], r["grader_id"]) for r in rows})
        pair_ids = {p: str(i) for i, p in enumerate(pairs)}
        committee_lookup = {pair_ids[p]: p[0] for p in pairs}
        metric_input = [dict(r, committee=pair_ids[(r["committee"], r["grader_id"])]) for r in rows]
    else:
        metric_input = rows
    for i, target in enumerate(TARGETS):
        metrics = metrics_by_committee(metric_input, truth[:, i], prediction[:, i])
        if by_grader:
            grouped = defaultdict(list)
            for metric in metrics:
                grouped[committee_lookup[metric["committee"]]].append(metric)
            metrics = []
            for committee, values in grouped.items():
                metric = dict(committee=committee)
                for name in ["spearman", "pearson", "rmse"]:
                    finite = [v[name] for v in values if np.isfinite(v[name])]
                    metric[name] = float(np.mean(finite)) if finite else float("nan")
                metrics.append(metric)
        result = dict(analysis=label, target=target, assessments=len(rows),
                      aggregation="grader_then_committee" if by_grader else "committee_pooled",
                      papers=len({r["paper_id"] for r in rows}), committees=len(metrics))
        for name in ["spearman", "pearson", "rmse"]:
            values = [m[name] for m in metrics]
            finite = [v for v in values if np.isfinite(v)]
            result[name] = float(np.mean(finite)) if finite else float("nan")
            result[name + "_committees"] = len(finite)
            low, high = bootstrap_interval(values, seed + i, 10000)
            result[name + "_low"], result[name + "_high"] = float(low), float(high)
        output.append(result)
    return output


def run(args):
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    grades = read_csv(Path(args.data) / "grades.csv")
    papers = read_csv(Path(args.data) / "papers.csv")
    issues, valid = inspect(grades, papers)
    selected = [(r, v) for r, v in valid if any(v)]
    candidates = read_jsonl(args.candidates)
    from review_app import manual_check_reasons
    eligible = {r["paper_id"] for r in candidates if not manual_check_reasons(r)}
    base, diagnostics = fitted_labels(selected)
    scenarios = {}
    for name, rows, prior in [("no_shrinkage", selected, 0), ("prior_0_5", selected, .5),
                              ("prior_2", selected, 2), ("include_zero", valid, 1)]:
        scenarios[name] = fitted_labels(rows, prior)[0]
    by_paper = defaultdict(list)
    for r, v in selected:
        by_paper[r["paper_id"]].append(v)
    scenarios["raw_mean"] = {pid: dict(base[pid], values=np.r_[np.mean(v, axis=0), np.mean(v, axis=0).sum()])
                             for pid, v in by_paper.items()}
    sensitivity, changes = [], []
    for name, labels in scenarios.items():
        ids = sorted(eligible & base.keys() & labels.keys())
        rows = [dict(paper_id=pid, committee=base[pid]["committee"]) for pid in ids]
        a = np.asarray([base[pid]["values"] for pid in ids])
        b = np.asarray([labels[pid]["values"] for pid in ids])
        sensitivity += summarize(rows, a, b, name, args.seed)
        for pid, delta in zip(ids, b - a):
            changes.append(dict(scenario=name, paper_id=pid, committee=base[pid]["committee"],
                                **dict(zip(TARGETS, delta))))
    comparisons, refits = human_references(selected)
    comparisons = [r for r in comparisons if r["paper_id"] in eligible]
    agreement = []
    for minimum in [1, 2]:
        for reference in ["raw_peer", "refit_peer"]:
            rows = [r for r in comparisons if r["peer_count"] >= minimum
                    and (reference == "raw_peer" or r["reference_components"] == 1)]
            if rows:
                for by_grader in [False, True]:
                    agreement += summarize(rows, np.asarray([r[reference] for r in rows]),
                                           np.asarray([r["human"] for r in rows]),
                                           f"human_vs_{reference}_min{minimum}_peers", args.seed, by_grader)
    # Compare generated current labels with the saved modeling targets before interpretation.
    target_deltas = [max(abs(base[r["paper_id"]]["values"][i] - r["targets"][t]) for i, t in enumerate(TARGETS))
                     for r in candidates if r["paper_id"] in base]
    bounds = []
    for pid, label in base.items():
        maxima = np.r_[OVERRIDES.get(label["committee"], DEFAULT_MAX), 100]
        for target, value, maximum in zip(TARGETS, label["values"], maxima):
            if value < 0 or value > maximum:
                bounds.append(dict(paper_id=pid, committee=label["committee"], target=target,
                                   value=value, maximum=maximum))
    write_csv(output / "sensitivity.csv", sensitivity, list(sensitivity[0]))
    write_csv(output / "label_changes.csv", changes, ["scenario", "paper_id", "committee"] + TARGETS)
    write_csv(output / "human_agreement.csv", agreement, list(agreement[0]))
    write_csv(output / "refits.csv", refits, list(refits[0]))
    write_csv(output / "components.csv", diagnostics, list(diagnostics[0]))
    write_csv(output / "out_of_bounds.csv", bounds, ["paper_id", "committee", "target", "value", "maximum"])
    flat = []
    for r in comparisons:
        row = {k: v for k, v in r.items() if k not in ["human", "raw_peer", "refit_peer"]}
        for kind in ["human", "raw_peer", "refit_peer"]:
            row.update({f"{kind}_{t}": float(v) for t, v in zip(TARGETS, r[kind])})
        flat.append(row)
    write_csv(output / "human_references.csv", flat, list(flat[0]))
    metadata = dict(raw_grades=len(grades), valid_grades=len(valid), retained_grades=len(selected),
                    eligible_papers=len(eligible), labeled_papers=len(base),
                    eligible_paper_ids_sha256=hashlib.sha256("\n".join(
                        r["paper_id"] for r in candidates if r["paper_id"] in eligible).encode()).hexdigest(),
                    issues=dict(Counter(r["kind"] for r in issues)),
                    current_target_max_absolute_difference=max(target_deltas),
                    disconnected_committees=sum(r["components"] > 1 for r in diagnostics),
                    out_of_bounds_values=len(bounds), seed=args.seed,
                    inputs={str(p): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in
                            [Path(args.data) / "grades.csv", Path(args.data) / "papers.csv", Path(args.candidates)]},
                    notes=["All grades by a held-out grader within their committee are excluded before reference fitting.",
                           "Primary human comparisons require at least two peer grades; min1 is supplementary.",
                           "Corrected-reference comparisons exclude disconnected refits; raw-peer comparisons do not require a fit.",
                           "Human agreement is a reliability diagnostic, not a model ceiling or a fair human-versus-model benchmark.",
                           "Mean committee correlations pool held-out assessments; repeated papers are dependent. Bootstrap resamples committees.",
                           "grader_then_committee first scores each grader on at least three papers, then averages graders within committee and committees equally.",
                           "Offset gauges change when a grader is excluded; corrected-reference RMSE includes this reference shift.",
                           "Ten-thousand-resample intervals are exploratory, without multiple-comparison adjustment."])
    (output / "run.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    primary = [r for r in agreement if r["analysis"] == "human_vs_raw_peer_min2_peers"
               and r["aggregation"] == "grader_then_committee"]
    lines = ["# Label reliability and human agreement", "",
             f"Analyzed {len(selected)} retained grade rows and {len(eligible)} section-cleared papers. "
             f"There were {len(grades) - len(valid)} invalid rows and {len(valid) - len(selected)} all-zero rows excluded. "
             "Original inputs and saved targets were not changed.", "",
             f"Recomputed current labels match saved candidate targets with maximum difference "
             f"{metadata['current_target_max_absolute_difference']:.6g}. "
             f"Disconnected current committees: {metadata['disconnected_committees']}. "
             f"Corrected criterion/total values outside rubric bounds: {len(bounds)}.", "",
             "## Primary human agreement", "",
             "Each human grade is compared with the mean of at least two other valid human grades "
             "for that paper. Correlations are calculated separately for each grader within committee "
             "(at least three papers), averaged across graders, then across committees. This avoids "
             "mixing constant grader strictness into rank agreement. Intervals resample committees "
             "10,000 times; assessments of the same paper are not treated as independent bootstrap units.", "",
             "| Criterion | Mean Spearman | 95% interval | Assessments | Papers | Committees |",
             "| --- | ---: | --- | ---: | ---: | ---: |"]
    for r in primary:
        lines.append(f"| {r['target']} | {r['spearman']:.3f} | {r['spearman_low']:.3f} to "
                     f"{r['spearman_high']:.3f} | {r['assessments']} | {r['papers']} | {r['committees']} |")
    lines += ["", "The separate corrected-reference diagnostic removes every grade by the held-out "
              "grader within that committee before re-estimating offsets and paper qualities. No "
              "held-out grader score influences those references. Disconnected refits are excluded "
              "from corrected-reference agreement; all refits are audited in refits.csv. Min-one-peer "
              "analyses and pooled correlations are supplementary in human_agreement.csv. "
              "Corrected-reference errors include changes in the offset zero point when a grader is removed.", "",
              "## Label sensitivity", "",
              "Comparisons below measure agreement of alternative labels with the current labels, "
              "not prediction accuracy. Every scenario refits all relevant grader offsets. "
              "The current fixed shrinkage prior is 1; raw means do not correct grader offsets.", "",
              "| Alternative | Total rank agreement | Mean committee RMSE in points | Largest absolute total change |",
              "| --- | ---: | ---: | ---: |"]
    for r in sensitivity:
        if r["target"] == "total":
            maximum = max(abs(c["total"]) for c in changes if c["scenario"] == r["analysis"])
            lines.append(f"| {r['analysis']} | {r['spearman']:.5f} | {r['rmse']:.2f} | {maximum:.2f} |")
    lines += ["", "Within-committee rankings are stable across these tested choices, while absolute "
              "score values can change substantially for individual papers. Inspect label_changes.csv "
              "before making absolute-grade claims. Model training has not been repeated under these "
              "alternative targets.", "", "## Interpretation and limits", "",
              "Human agreement varies by criterion; total and resolutions agreement is stronger than "
              "introduction and format. These diagnostics do not identify which human is correct, "
              "measure an objective grading ceiling, or demonstrate that the model outperforms humans. "
              "The previous NLP evaluations used different references and paper coverage. A fair "
              "human-versus-model comparison still needs common independent reference judgments and "
              "leakage-free model training targets.", "",
              "The data support continuing local NLP experiments while retaining the simple baseline. "
              "Validate weak rubric criteria and review large label shifts before fine-tuning. "
              "Rubric maxima and the all-zero exclusion remain assumptions to confirm. "
              "Automatically redacted papers without completed privacy approval remain provisional. "
              "All intervals are exploratory and unadjusted for multiple comparisons."]
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(metadata, indent=2))
    print("TOTAL sensitivity:", json.dumps([r for r in sensitivity if r["target"] == "total"], indent=2))
    print("TOTAL human agreement:", json.dumps([r for r in agreement if r["target"] == "total"], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data")
    parser.add_argument("--candidates", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--output", default="artifacts/reliability")
    parser.add_argument("--seed", type=int, default=20261029)
    with threadpool_limits(limits=1):
        run(parser.parse_args())
