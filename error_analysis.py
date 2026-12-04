"""Error and subgroup checks on the committee-held-out predictions of a baselines.py run.

A residual is the paper's grader-corrected label minus the model's prediction, both centred within its
committee and averaged over repeats: positive means the model under-rates the paper. For each subgroup the
mean residual gets a committee-bootstrap interval; an interval away from zero is a systematic bias. The
largest errors are listed by paper ID for reading by hand. No paper text is written.
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from baselines import read_jsonl, spearman, write_csv

SPECIAL_COMMITTEES = {"International Criminal Court", "Historical Crisis Committee",
                      "International Symposium of Global News Networks", "Union of European Football Association"}
P5 = {"China", "France", "Russia", "United Kingdom", "United States"}


def residuals(path, model, target):
    """Average each paper's out-of-fold prediction over repeats."""
    predicted, actual, committee = defaultdict(list), {}, {}
    with open(path, encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["model"] == model and row["target"] == target:
                predicted[row["paper_id"]].append(float(row["predicted_centered"]))
                actual[row["paper_id"]] = float(row["actual_centered"])
                committee[row["paper_id"]] = row["committee"]
    return {pid: dict(committee=committee[pid], actual=actual[pid], predicted=float(np.mean(values)),
                      residual=actual[pid] - float(np.mean(values))) for pid, values in predicted.items()}


def within_committee_tercile(values, committees):
    """Low, middle or high third of a value among the paper's own committee."""
    groups = defaultdict(list)
    for pid, committee in committees.items():
        groups[committee].append(pid)
    output = {}
    for pids in groups.values():
        ranks = np.argsort(np.argsort([values[p] for p in pids])) / max(len(pids) - 1, 1)
        for pid, rank in zip(pids, ranks):
            output[pid] = "low" if rank < 1 / 3 else ("middle" if rank < 2 / 3 else "high")
    return output


def subgroup_table(papers, attributes, seed, replicates=2000):
    """Mean residual, its committee-bootstrap interval, and mean absolute error for every subgroup."""
    rng = np.random.default_rng(seed)
    committees = sorted({p["committee"] for p in papers.values()})
    by_committee = defaultdict(list)
    for pid, paper in papers.items():
        by_committee[paper["committee"]].append(pid)
    draws = [rng.choice(len(committees), len(committees)) for _ in range(replicates)]
    rows = []
    for name, values in attributes.items():
        for level in sorted({v for v in values.values() if v is not None}, key=str):
            members = {pid for pid, v in values.items() if v == level and pid in papers}
            if len(members) < 5:
                continue
            residual = np.asarray([papers[p]["residual"] for p in members])
            boot = []
            for draw in draws:
                chosen = [p for i in draw for p in by_committee[committees[i]] if p in members]
                if chosen:
                    boot.append(np.mean([papers[p]["residual"] for p in chosen]))
            low, high = np.percentile(boot, [2.5, 97.5])
            spanned = {papers[p]["committee"] for p in members}
            # Residuals average zero within each committee, so a level holding whole committees, or only a
            # couple of committees, cannot show a bias.
            judged = len(spanned) >= 3 and any(set(by_committee[c]) - members for c in spanned)
            rows.append(dict(attribute=name, level=level, papers=len(members), committees=len(spanned),
                             mean_residual=float(residual.mean()), residual_low=float(low), residual_high=float(high),
                             mean_absolute_error=float(np.abs(residual).mean()),
                             judged=judged, biased=bool(judged and (low > 0 or high < 0))))
    return rows


def committee_table(papers):
    groups = defaultdict(list)
    for paper in papers.values():
        groups[paper["committee"]].append(paper)
    rows = []
    for committee, members in sorted(groups.items()):
        rows.append(dict(committee=committee, papers=len(members), special=committee in SPECIAL_COMMITTEES,
                         spearman=spearman([m["predicted"] for m in members], [m["actual"] for m in members]),
                         mean_absolute_error=float(np.mean([abs(m["residual"]) for m in members]))))
    return rows


def attributes_for(papers, candidates, grades, features, countries):
    committees = {pid: p["committee"] for pid, p in papers.items()}
    records = {r["paper_id"]: r for r in candidates}
    spread = {pid: max(v) - min(v) for pid, v in grades.items() if len(v) > 1}
    return {
        "section_method": {pid: records[pid]["section_method"] for pid in papers if pid in records},
        "grades_per_paper": {pid: records[pid]["n_grades"] for pid in papers if pid in records},
        "grader_disagreement": within_committee_tercile(
            {p: spread.get(p, 0.0) for p in papers}, {p: c for p, c in committees.items() if p in spread}),
        "length": within_committee_tercile({p: features[p] for p in papers if p in features},
                                           {p: c for p, c in committees.items() if p in features}),
        "country_group": {pid: ("P5" if countries[pid] in P5 else "other") if countries.get(pid) else None
                          for pid in papers},
    }


def write_report(output, model, target, overall, subgroups, committees, largest):
    lines = [f"# Error and subgroup checks: {model}, {target}", "",
             f"Committee-held-out predictions for {overall['papers']} papers in {overall['committees']} committees. "
             "A residual is the grader-corrected label minus the prediction, both centred within committee; "
             "positive means the model under-rates the paper. Intervals resample whole committees "
             "(2,000 draws). With many subgroups, about one in twenty intervals will miss zero by chance. A level "
             "covering only whole committees, or fewer than three, is not judged.", "",
             "| Attribute | Level | Papers | Mean residual | 95% interval | Mean absolute error |",
             "| --- | --- | ---: | ---: | --- | ---: |"]
    for r in subgroups:
        mark = " **(biased)**" if r["biased"] else ("" if r["judged"] else " (not judged)")
        lines.append(f"| {r['attribute']} | {r['level']} | {r['papers']} | {r['mean_residual']:+.2f}{mark} | "
                     f"{r['residual_low']:+.2f} to {r['residual_high']:+.2f} | {r['mean_absolute_error']:.2f} |")
    special = [r["spearman"] for r in committees if r["special"]]
    standard = [r["spearman"] for r in committees if not r["special"]]
    lines += ["", "## Committees", "",
              "Mean residuals are zero within every committee by construction, so committees are compared by "
              f"rank agreement. Special committees average a Spearman of {np.mean(special):.2f} "
              f"({len(special)} committees); standard committees average {np.mean(standard):.2f} ({len(standard)}).",
              "", "| Committee | Papers | Spearman | Mean absolute error |", "| --- | ---: | ---: | ---: |"]
    for r in sorted(committees, key=lambda r: r["spearman"]):
        lines.append(f"| {r['committee']}{' (special)' if r['special'] else ''} | {r['papers']} | "
                     f"{r['spearman']:.2f} | {r['mean_absolute_error']:.2f} |")
    lines += ["", "## Largest errors", "", "Read these papers by hand to see what the model misses.", "",
              "| Paper | Committee | Label (centred) | Prediction (centred) | Residual |", "| --- | --- | ---: | ---: | ---: |"]
    for r in largest:
        lines.append(f"| {r['paper_id']} | {r['committee']} | {r['actual']:+.1f} | {r['predicted']:+.1f} | "
                     f"{r['residual']:+.1f} |")
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="artifacts/baselines/minilm", help="A baselines.py output folder")
    parser.add_argument("--model", default="handcrafted")
    parser.add_argument("--target", default="total")
    parser.add_argument("--candidates", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--data", default="data")
    parser.add_argument("--countries", default="artifacts/format/coat_of_arms.csv",
                        help="coat_of_arms.py output with each paper's header country; optional")
    parser.add_argument("--largest", type=int, default=15)
    parser.add_argument("--output", default="artifacts/error_analysis")
    parser.add_argument("--seed", type=int, default=20261029)
    args = parser.parse_args()
    run = Path(args.run)
    papers = residuals(run / "predictions.csv", args.model, args.target)
    from paperranker import inspect, read_csv
    _, valid = inspect(read_csv(Path(args.data) / "grades.csv"), read_csv(Path(args.data) / "papers.csv"))
    grades = defaultdict(list)
    for row, values in valid:
        if any(values):
            grades[row["paper_id"]].append(sum(values))
    with open(run / "features.csv", encoding="utf-8", newline="") as stream:
        features = {r["paper_id"]: float(r["word_count"]) for r in csv.DictReader(stream)}
    countries = {}
    if Path(args.countries).is_file():
        with open(args.countries, encoding="utf-8", newline="") as stream:
            countries = {r["paper_id"]: r.get("country", "") for r in csv.DictReader(stream)}
    attributes = attributes_for(papers, read_jsonl(args.candidates), grades, features, countries)
    subgroups = subgroup_table(papers, attributes, args.seed)
    committees = committee_table(papers)
    largest = sorted(({"paper_id": p, **v} for p, v in papers.items()), key=lambda r: -abs(r["residual"]))
    largest = largest[:args.largest]
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "subgroups.csv", subgroups, list(subgroups[0]))
    write_csv(output / "committees.csv", committees, list(committees[0]))
    write_csv(output / "largest_errors.csv", largest, ["paper_id", "committee", "actual", "predicted", "residual"])
    overall = dict(papers=len(papers), committees=len({p["committee"] for p in papers.values()}))
    write_report(output, args.model, args.target, overall, subgroups, committees, largest)
    (output / "run.json").write_text(json.dumps(dict(vars(args), **overall), indent=2), encoding="utf-8")
    for r in subgroups:
        print(f"{r['attribute']:20s} {str(r['level']):22s} n={r['papers']:3d}  residual {r['mean_residual']:+.2f} "
              f"[{r['residual_low']:+.2f}, {r['residual_high']:+.2f}]  MAE {r['mean_absolute_error']:.2f}"
              + ("  BIASED" if r["biased"] else ""))


if __name__ == "__main__":
    main()
