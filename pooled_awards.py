"""Award shortlist check: how often is the chairs' best paper in a method's top of the list?

    python pooled_awards.py

Measures only; no model, feature or tool changes. Development papers get out-of-fold predictions
from the study's folds (same seed, 10 repeats, averaged per paper) for B0 (length), M1 and M3.
A human ceiling comes from 2026 committees whose papers have at least three graders: each grader's
own order is scored against the best paper by the other graders' mean, and M1 and M3 are scored
against the same target on the same papers. The final test (already opened) gets the same numbers
from models fitted on all development papers, as a check only; pooled_eval.py final is never run.
Rules: artifacts/pooled/worklog_awards.md, written before the first run. Writes awards.json and
figures 14 and 15 to the run folder. Every output is aggregate.
"""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from pooled_data import CRITERIA, RUBRIC_MAX, RUBRIC_MAX_OVERRIDES, read_csv
from pooled_errors import INK, MUTED, plt  # also applies the run's figure style
from pooled_eval import RUN_DIR, cross_validate, family_interval, length_baseline, load, predict_models

TOP_K = [1, 3, 5, 8, 10]
SHARES = [0.1, 0.2, 0.3, 0.4, 0.5]
FIGURE_SHARES = [round(0.05 * i, 2) for i in range(1, 11)]
MIN_GRADERS, MIN_PAPERS = 3, 5
COLOUR = {"B0 length only": "#898781", "M1": "#2a78d6", "M3": "#eb6834", "one human": "#1baf7a"}


# ---------- pure functions ----------

def spec_label(spec):
    kind, value = spec
    return f"top {value}" if kind == "k" else f"top {round(100 * value)}%"


def shortlist_size(n, spec):
    """Papers in the shortlist: a fixed k, or a share of the committee rounded up to a whole paper."""
    kind, value = spec
    return int(value) if kind == "k" else max(1, math.ceil(round(value * n, 9)))


def hit(truth, score, k):
    """Chance that the scorer's top k holds a best paper (any paper tied for the highest truth).

    Ties in the scorer at the edge of the shortlist are broken at random, so the result is the
    probability of a hit, not a decision read from a tie.
    """
    truth = np.round(np.asarray(truth, dtype=float), 9)
    score = np.round(np.asarray(score, dtype=float), 9)
    n = len(truth)
    if k >= n:
        return 1.0
    best = truth == truth.max()
    cutoff = np.sort(score)[::-1][k - 1]
    above, tied = score > cutoff, score == cutoff
    if (best & above).any():
        return 1.0
    slots, t, b = k - int(above.sum()), int(tied.sum()), int((best & tied).sum())
    return 1.0 - math.comb(t - b, slots) / math.comb(t, slots)


def hits(truth, score, specs):
    """{spec label: hit} for one committee."""
    return {spec_label(s): hit(truth, score, shortlist_size(len(truth), s)) for s in specs}


def chance(n, specs, best=1):
    """Hit rate of a random order with `best` papers tied for best."""
    result = {}
    for s in specs:
        k = min(shortlist_size(n, s), n)
        result[spec_label(s)] = 1.0 - math.comb(n - best, k) / math.comb(n, k)
    return result


def usable_total(row, committee):
    """A grade row's total, or None if it is all zero or outside the rubric (as in pooled_data.join_2026)."""
    limits = RUBRIC_MAX_OVERRIDES.get(committee, RUBRIC_MAX)
    marks = [float(row[name] or 0) for name in CRITERIA]
    if not any(marks) or any(m < 0 or m > limit for m, limit in zip(marks, limits)):
        return None
    return sum(marks)


def grader_targets(marks, min_graders=MIN_GRADERS, min_papers=MIN_PAPERS):
    """Leave-one-grader-out targets for one committee.

    marks: {paper: {grader: total}}. Only papers with at least `min_graders` graders are used.
    Returns one entry per grader with at least `min_papers` such papers: the papers, the grader's
    own totals, and the mean of the other graders' totals on each paper.
    """
    papers = {p: g for p, g in marks.items() if len(g) >= min_graders}
    graders = sorted({grader for g in papers.values() for grader in g})
    result = []
    for grader in graders:
        own = sorted(p for p, g in papers.items() if grader in g)
        if len(own) < min_papers:
            continue
        result.append(dict(grader=grader, papers=own,
                           own=np.array([papers[p][grader] for p in own], dtype=float),
                           others=np.array([np.mean([v for k, v in papers[p].items() if k != grader]) for p in own])))
    return result


def ceiling_hits(targets, model_scores, specs):
    """Average over graders of {scorer: {spec: hit}}; scorers are 'one human' and each model.

    model_scores: {model: {paper: score}}.
    """
    collected = defaultdict(lambda: defaultdict(list))
    for entry in targets:
        scorers = {"one human": entry["own"],
                   **{m: np.array([s[p] for p in entry["papers"]]) for m, s in model_scores.items()}}
        for name, score in scorers.items():
            for label, value in hits(entry["others"], score, specs).items():
                collected[name][label].append(value)
    return {name: {label: float(np.mean(v)) for label, v in values.items()} for name, values in collected.items()}


# ---------- summaries ----------

def interval(per_group, family_of, label):
    groups = sorted(per_group)
    return family_interval([per_group[g][label] for g in groups], [family_of[g] for g in groups])


def table(per_arm, family_of, labels, pairs):
    """{arm: {label: interval}} plus paired differences {"A - B": {label: interval}}."""
    result = {arm: {label: interval(values, family_of, label) for label in labels} for arm, values in per_arm.items()}
    differences = {}
    for first, second in pairs:
        groups = sorted(per_arm[first])
        differences[f"{first} - {second}"] = {
            label: family_interval([per_arm[first][g][label] - per_arm[second][g][label] for g in groups],
                                   [family_of[g] for g in groups]) for label in labels}
    return dict(hit_rate=result, differences=differences)


def best_margins(truth, groups):
    """How clearly the best paper wins: ties for best, and the gap to the runner-up."""
    tied, gap_points, gap_sd = [], [], []
    for g in np.unique(groups):
        values = np.sort(np.round(truth[groups == g], 9))[::-1]
        tied.append(values[0] == values[1])
        gap_points.append(values[0] - values[1])
        gap_sd.append((values[0] - values[1]) / values.std())
    return dict(committee_years=len(tied), share_with_tie_for_best=round(float(np.mean(tied)), 3),
                median_gap_to_second_points=round(float(np.median(gap_points)), 2),
                median_gap_to_second_in_committee_sd=round(float(np.median(gap_sd)), 3),
                share_gap_under_quarter_sd=round(float(np.mean(np.array(gap_sd) < 0.25)), 3))


def recommend(entry, threshold=0.8):
    """R8: the smallest share whose lower bound reaches the threshold, or None."""
    for share in SHARES:
        label = spec_label(("share", share))
        if entry[label]["low"] >= threshold:
            return label
    return None


# ---------- data ----------

def grader_marks(grades_path, table_path, paper_index, groups):
    """{committee-year: {paper index: {grader: total}}} for 2026 papers kept in the study."""
    with open(table_path, encoding="utf-8", newline="") as handle:
        paper_of = {row["delegate_id"]: row["paper_id"] for row in csv.DictReader(handle) if row["year"] == "2026"}
    marks = defaultdict(lambda: defaultdict(dict))
    for row in read_csv(grades_path):
        index = paper_index.get(paper_of.get(row["delegate_id"]))
        if index is None:
            continue
        total = usable_total(row, row["committee"])
        if total is not None:
            marks[groups[index]][index][row["grader_id"]] = total
    return marks


# ---------- analysis ----------

def run_part(truth, groups, rows, scores, specs):
    """{arm: {committee-year: {spec: hit}}} for the rows of one part."""
    result = {}
    for arm, score in scores.items():
        result[arm] = {g: hits(truth[rows][groups[rows] == g], score[rows][groups[rows] == g], specs)
                       for g in np.unique(groups[rows])}
    return result


def run_ceiling(marks, committees, model_scores, specs):
    per_committee = {}
    graders = {}
    for g in committees:
        targets = grader_targets(marks.get(g, {}))
        if targets:
            per_committee[g] = ceiling_hits(targets, {m: {i: s[i] for e in targets for i in e["papers"]}
                                                      for m, s in model_scores.items()}, specs)
            graders[g] = len(targets)
    arms = list(next(iter(per_committee.values()))) if per_committee else []
    return {arm: {g: per_committee[g][arm] for g in per_committee} for arm in arms}, graders


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--embeddings", default="artifacts/pooled/minilm.npz")
    parser.add_argument("--grades", default="data/2026-db-export/grades_raw.csv")
    parser.add_argument("--output", default=RUN_DIR)
    parser.add_argument("--repeats", type=int, default=10)
    args = parser.parse_args()

    data = load(args.input, args.embeddings)
    if "both" not in data:
        raise SystemExit("MiniLM embeddings are needed for M3.")
    truth, groups, family = data["label"], data["group"], data["family"]
    family_of = dict(zip(groups, family))
    dev = np.flatnonzero(data["part"] == "development")
    test = np.flatnonzero(data["part"] == "final_test")

    folds, _, _ = cross_validate(data, dev, args.repeats, same_year=False, models=("M1", "M2"))
    scores = {"B0 length only": length_baseline(data).astype(float)}
    for model in ("M1", "M3"):
        scores[model] = np.full(len(truth), np.nan)
        scores[model][dev] = folds[model][:, dev].mean(axis=0)
    output, fitted = predict_models(data, dev, test, models=("M1", "M2"))
    for model in ("M1", "M3"):
        scores[model][test] = output[model]

    specs = [("k", k) for k in TOP_K] + [("share", s) for s in SHARES]
    labels = [spec_label(s) for s in specs]
    share_labels = [spec_label(("share", s)) for s in SHARES]
    figure_specs = [("share", s) for s in FIGURE_SHARES]
    pairs = [("M1", "B0 length only"), ("M3", "B0 length only"), ("M3", "M1")]
    paper_index = {r["paper_id"]: i for i, r in enumerate(data["records"])}
    marks = grader_marks(args.grades, Path(args.input) / "table.csv", paper_index, groups)

    report = dict(
        rules="artifacts/pooled/worklog_awards.md (written before the first run)",
        best_paper="highest human score in the committee-year; a shortlist holding any paper tied for best is a hit",
        scorer_ties="a method's ties at the edge of the shortlist count as the chance of a hit under random tie-breaking",
        intervals="95%, bootstrap over committee families, 2000 resamples, seed 20261126; differences paired",
        human_ceiling=f"2026 committees; papers with at least {MIN_GRADERS} usable grade rows; graders with at least "
                      f"{MIN_PAPERS} such papers; target = best by the mean of the other graders; average over "
                      "graders, then committees",
        final_test_note="already opened once; models fitted on all development papers; a check only, chooses nothing; "
                        "pooled_eval.py final not run",
        final_test_m1_alpha=fitted["M1"].best_params_["ridge__alpha"])

    curves = {}
    for part, rows in (("development", dev), ("final_test", test)):
        per_arm = run_part(truth, groups, rows, scores, specs)
        sizes = {g: int((groups[rows] == g).sum()) for g in np.unique(groups[rows])}
        best_counts = {g: int((np.round(truth[groups == g], 9) == np.round(truth[groups == g], 9).max()).sum())
                       for g in sizes}
        section = dict(committee_years=len(sizes), families=len({family_of[g] for g in sizes}),
                       papers=int(len(rows)), committee_size=dict(min=min(sizes.values()), max=max(sizes.values()),
                                                                  median=float(np.median(list(sizes.values())))),
                       chance={label: round(float(np.mean([chance(sizes[g], [s], best_counts[g])[label]
                                                           for g in sizes])), 3) for s, label in zip(specs, labels)},
                       best_paper_margin=best_margins(truth[rows], groups[rows]),
                       **table(per_arm, family_of, labels, pairs))
        committees_2026 = sorted(g for g in sizes if g.startswith("2026"))
        ceiling, graders = run_ceiling(marks, committees_2026, {m: scores[m] for m in ("M1", "M3")}, specs)
        section["human_ceiling"] = dict(
            committee_years=len(ceiling.get("one human", {})), graders_per_committee=graders and
            dict(min=min(graders.values()), max=max(graders.values())), graders_total=sum(graders.values()),
            **(table(ceiling, family_of, labels, [("M1", "one human"), ("M3", "one human"), ("M3", "M1")])
               if ceiling else {}))
        if part == "development":
            fig_arm = run_part(truth, groups, rows, scores, figure_specs)
            fig_ceiling, _ = run_ceiling(marks, committees_2026, {m: scores[m] for m in ("M1", "M3")}, figure_specs)
            curves = dict(models={arm: {spec_label(s): interval(v, family_of, spec_label(s)) for s in figure_specs}
                                  for arm, v in fig_arm.items()},
                          ceiling={arm: {spec_label(s): interval(v, family_of, spec_label(s)) for s in figure_specs}
                                   for arm, v in fig_ceiling.items()},
                          chance=[float(np.mean([chance(sizes[g], [s], best_counts[g])[spec_label(s)] for g in sizes]))
                                  for s in figure_specs])
        report[part] = section

    dev_section = report["development"]
    r7 = dev_section["differences"]["M3 - M1"]["top 20%"]
    chosen = "M3" if r7["low"] > 0 else "M1"
    r8 = recommend(dev_section["hit_rate"][chosen])
    report["decisions"] = dict(
        R7=dict(rule="M3 offered for an award shortlist only if hit@top-20% M3 - M1 (development) has an interval "
                     "entirely above zero", m3_minus_m1_top_20=r7, outcome=f"{chosen} " +
                ("is offered (M3 passes)" if chosen == "M3" else "stays (M3 does not pass)")),
        R8=dict(rule="smallest share of the committee at which the chosen arm's development hit rate has a lower "
                     "bound of at least 0.80, up to 50%", arm=chosen,
                lower_bounds={label: dev_section["hit_rate"][chosen][label]["low"] for label in share_labels},
                outcome=r8 or "none up to 50%: the tool cannot produce a useful award shortlist"))

    figures = Path(args.output) / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    report["figures"] = [draw_curves(curves, figures, r8), draw_ceiling(curves, figures)]
    path = Path(args.output) / "awards.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


# ---------- figures ----------

def label_ends(axis, ends, x):
    """Direct labels at the right end of each line, nudged apart so they do not overlap."""
    gap, top = 0.045, 1.0
    ends = sorted(ends, key=lambda e: e[1])
    placed = []
    for _, y, _ in ends:  # push up past the label below
        placed.append(max(y, placed[-1] + gap) if placed else y)
    limit = top
    for i in range(len(placed) - 1, -1, -1):  # then down, so nothing rises above the top
        placed[i] = min(placed[i], limit)
        limit = placed[i] - gap
    for (text, _, colour), y in zip(ends, placed):
        axis.text(x, y, text, color=colour, fontsize=8, va="center", ha="left")


def draw_curves(curves, folder, r8):
    xs = np.array(FIGURE_SHARES) * 100
    figure, axis = plt.subplots(figsize=(7.4, 4.6))
    ends = []
    lines = [(arm, curves["models"][arm]) for arm in ("B0 length only", "M1", "M3")]
    lines.append(("one human", curves["ceiling"]["one human"]))
    names = {"B0 length only": "Length only", "M1": "M1 (deployed)", "M3": "M3 (with MiniLM)",
             "one human": "One grader*"}
    for arm, entry in lines:
        means = [entry[spec_label(("share", s))]["mean"] for s in FIGURE_SHARES]
        style = "--" if arm == "one human" else "-"
        axis.plot(xs, means, style, color=COLOUR[arm], linewidth=1.3, marker="o", markersize=3, label=names[arm])
        if arm == "M1":
            axis.fill_between(xs, [entry[spec_label(("share", s))]["low"] for s in FIGURE_SHARES],
                              [entry[spec_label(("share", s))]["high"] for s in FIGURE_SHARES],
                              color=COLOUR[arm], alpha=0.10, linewidth=0)
        ends.append((names[arm], means[-1], COLOUR[arm]))
    axis.plot(xs, curves["chance"], ":", color="#c3c2b7", linewidth=1.1, label="Random order")
    ends.append(("Random order", curves["chance"][-1], MUTED))
    axis.axhline(0.8, color=INK, linewidth=0.6, linestyle=(0, (2, 3)))
    axis.text(4, 0.775, "0.80: R8 threshold", fontsize=7, color=MUTED)
    label_ends(axis, ends, xs[-1] + 1.2)
    axis.set_xlim(3, 62)
    axis.set_ylim(0, 1.02)
    axis.set_xticks(xs, [f"{x:.0f}%" for x in xs])
    axis.set_xlabel("Shortlist size, share of the committee (rounded up to a whole paper)")
    axis.set_ylabel("Share of committee-years with the best paper on the list")
    axis.set_title("How often the chairs' best paper makes the shortlist (development, 31 committee-years)")
    axis.legend(loc="lower right", bbox_to_anchor=(0.86, 0.0), fontsize=8)
    figure.text(0.01, 0.01, "Band: 95% interval for M1. *One grader against the other graders' best, 2026 committees "
                "only (a different target). R8: " + (r8 or "no share up to 50% reaches 0.80"),
                fontsize=7, color=MUTED)
    figure.tight_layout(rect=(0, 0.04, 1, 1))
    name = "14_shortlist_hit_rate.png"
    figure.savefig(folder / name, dpi=150)
    plt.close(figure)
    return name


def draw_ceiling(curves, folder):
    xs = np.array(FIGURE_SHARES) * 100
    figure, axis = plt.subplots(figsize=(7.4, 4.3))
    names = {"one human": "One grader", "M1": "M1 (deployed)", "M3": "M3 (with MiniLM)"}
    ends = []
    for arm in ("one human", "M1", "M3"):
        entry = curves["ceiling"][arm]
        means = [entry[spec_label(("share", s))]["mean"] for s in FIGURE_SHARES]
        axis.plot(xs, means, color=COLOUR[arm], linewidth=1.3, marker="o", markersize=3, label=names[arm])
        if arm == "one human":
            axis.fill_between(xs, [entry[spec_label(("share", s))]["low"] for s in FIGURE_SHARES],
                              [entry[spec_label(("share", s))]["high"] for s in FIGURE_SHARES],
                              color=COLOUR[arm], alpha=0.10, linewidth=0)
        ends.append((names[arm], means[-1], COLOUR[arm]))
    label_ends(axis, ends, xs[-1] + 1.2)
    axis.set_xlim(3, 62)
    axis.set_ylim(0, 1.02)
    axis.set_xticks(xs, [f"{x:.0f}%" for x in xs])
    axis.set_xlabel("Shortlist size, share of the grader's papers (rounded up)")
    axis.set_ylabel("Share with the other graders' best paper on the list")
    axis.set_title("Like for like: one grader against the models (2026 development committees)")
    axis.legend(loc="upper left", fontsize=8)
    figure.text(0.01, 0.01, "Target: best paper by the mean of the other graders. Band: 95% interval for one grader.",
                fontsize=7, color=MUTED)
    figure.tight_layout(rect=(0, 0.04, 1, 1))
    name = "15_human_vs_model_shortlist.png"
    figure.savefig(folder / name, dpi=150)
    plt.close(figure)
    return name


if __name__ == "__main__":
    main()
