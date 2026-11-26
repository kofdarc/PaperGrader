"""Error analysis of the deployed model (M1, ridge on 15 surface features), description only.

    python pooled_errors.py

Development papers get out-of-fold M1 predictions from the study's folds (same seed, 10 repeats,
averaged per paper). Final-test papers get predictions from M1 fitted on all development papers;
the test was already opened, so its errors are reported separately and labelled. Nothing here
trains a new model, adds a feature or changes a rule, and pooled_eval.py final is never run.

A paper's error is its predicted percentile rank inside its committee-year minus its human
percentile rank (0 = last, 100 = first). Positive means the model ranks the paper too high.
Writes error_analysis.json and figures 08 to 11 to the run folder. Every output is aggregate.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import rankdata, spearmanr

from pooled_eval import (RUN_DIR, SEED, cross_validate, family_interval, group_scores, length_baseline, load,
                         mean_scores, predict_models, spearman)

YEAR_COLOUR = {2025: "#2a78d6", 2026: "#eb6834"}
SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9"
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9, "text.color": INK,
    "axes.edgecolor": "#c3c2b7", "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "legend.frameon": False})

PERMANENT_FIVE = {"China", "France", "Russia", "Russian Federation", "United Kingdom", "United States"}
PROFILE_FEATURES = {"length": "word_count", "references": "reference_entries", "proposals": "proposal_mentions",
                    "lexical diversity": "lexical_diversity", "resolutions section": "words_resolutions"}
MISSES = 20


# ---------- pure functions ----------

def percentile_ranks(values, groups):
    """Rank inside each group as a percentile: 0 for the lowest, 100 for the highest, ties averaged.

    Missing values stay missing and are left out of their group's ranking.
    """
    values, groups = np.asarray(values, dtype=float), np.asarray(groups)
    result = np.full(len(values), np.nan)
    for group in np.unique(groups):
        mask = (groups == group) & ~np.isnan(values)
        n = mask.sum()
        if n == 1:
            result[mask] = 50.0
        elif n > 1:
            result[mask] = 100 * (rankdata(values[mask]) - 1) / (n - 1)
    return result


def rank_error(prediction, truth, groups):
    """Predicted percentile rank minus human percentile rank, inside each group."""
    return percentile_ranks(prediction, groups) - percentile_ranks(truth, groups)


def terciles(values, groups):
    """0, 1 or 2 for the lower, middle or upper third of each group by value (ties share a rank)."""
    values, groups = np.asarray(values, dtype=float), np.asarray(groups)
    result = np.full(len(values), -1)
    for group in np.unique(groups):
        mask = (groups == group) & ~np.isnan(values)
        n = mask.sum()
        if n:
            result[mask] = np.minimum(np.floor(3 * (rankdata(values[mask]) - 1) / n), 2).astype(int)
    return result


def human_rank_bounds(truth):
    """Best and worst place (1 = first) a paper holds among its tied human scores."""
    truth = np.asarray(truth, dtype=float)
    above = np.array([(truth > t).sum() for t in truth])
    tied = np.array([(truth == t).sum() for t in truth])
    return above + 1, above + tied


def coverage(best, worst, human_best, human_worst, size):
    """Whether the human place falls inside the likely range, and the range's width as a share of the committee.

    A paper tied with others counts as covered when any of its tied places is inside the range.
    """
    best, worst = np.asarray(best), np.asarray(worst)
    inside = (best <= np.asarray(human_worst)) & (worst >= np.asarray(human_best))
    return inside, (worst - best + 1) / size


def level(percentile):
    """'low', 'mid' or 'high' for a within-committee percentile; thirds of the 0-100 scale."""
    if np.isnan(percentile):
        return "missing"
    return "low" if percentile < 100 / 3 else "high" if percentile > 200 / 3 else "mid"


# ---------- summaries ----------

def paper_interval(values, families, seed=SEED):
    """Mean over papers with a 95% interval that resamples whole families."""
    values, families = np.asarray(values, dtype=float), np.asarray(families)
    keep = ~np.isnan(values)
    result = family_interval(values[keep], families[keep], seed=seed)
    result["papers"] = result.pop("committee_years")
    return result


def family_correlation(x, y, families, seed=SEED, resamples=2000):
    """Spearman correlation across committee-years, with a 95% interval resampling whole families."""
    x, y, families = (np.asarray(v) for v in (x, y, families))
    members = [np.flatnonzero(families == name) for name in np.unique(families)]
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(resamples):
        chosen = np.concatenate([members[i] for i in rng.integers(len(members), size=len(members))])
        if np.ptp(x[chosen]) > 0 and np.ptp(y[chosen]) > 0:
            draws.append(spearmanr(x[chosen], y[chosen])[0])
    low, high = np.nanpercentile(draws, [2.5, 97.5])
    return dict(rho=round(float(spearmanr(x, y)[0]), 3), low=round(float(low), 3), high=round(float(high), 3),
                points=int(len(x)), families=len(members))


def committee_interval(scores, family_of):
    """family_interval over a {committee-year: value} dict."""
    groups = sorted(scores)
    return family_interval([scores[g] for g in groups], [family_of[g] for g in groups])


def tie_share(labels):
    labels = np.asarray(labels)
    return float(np.mean([(labels == value).sum() > 1 for value in labels]))


def within_cell_spearman(truth, prediction, groups, cells, cell, minimum=4):
    """Spearman inside each committee-year restricted to one cell (for example one length third)."""
    scores = {}
    for group in np.unique(groups):
        mask = (groups == group) & (cells == cell)
        if mask.sum() >= minimum and np.ptp(truth[mask]) > 0:
            scores[group] = spearman(truth[mask], prediction[mask])
    return scores


def award_scores(truth, prediction, groups):
    """Per committee-year: does the top 3 hold the human top 1, and the top-3 overlap (awards.top_share)."""
    from awards import top_share
    result = {}
    for group in np.unique(groups):
        mask = groups == group
        if mask.sum() >= 6:
            result[group] = dict(top1_in_top3=top_share(truth[mask], prediction[mask], 1, 3),
                                 top3_overlap=top_share(truth[mask], prediction[mask], 3, 3),
                                 chance_top1_in_top3=3 / mask.sum(), chance_top3_overlap=3 / mask.sum())
    return result


def coverage_by_committee(truth, deviations, groups, error):
    """Likely rank range from grade.likely_ranks (imported read-only) against the human place."""
    from grade import likely_ranks
    inside, width = np.zeros(len(truth), bool), np.zeros(len(truth))
    for group in np.unique(groups):
        rows = np.flatnonzero(groups == group)
        best, worst = likely_ranks(deviations[rows], error)
        human_best, human_worst = human_rank_bounds(truth[rows])
        inside[rows], width[rows] = coverage(best, worst, human_best, human_worst, len(rows))
    return inside, width


# ---------- figures ----------

def save(figure, folder, name):
    figure.tight_layout()
    figure.savefig(folder / name, dpi=150)
    plt.close(figure)


def year_legend(axis, extra=(), **kwargs):
    handles = [plt.Line2D([], [], marker="o", linestyle="", color=YEAR_COLOUR[y], markersize=5) for y in (2025, 2026)]
    axis.legend(handles + [h for h, _ in extra], ["2025", "2026"] + [t for _, t in extra], **kwargs)


# ---------- analysis ----------

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--model", default="models/pooled_surface.json")
    parser.add_argument("--output", default=RUN_DIR)
    parser.add_argument("--repeats", type=int, default=10)
    args = parser.parse_args()

    data = load(args.input)  # no embeddings: only M1 is analysed
    records, names = data["records"], data["names"]
    group, family, year, label = data["group"], data["family"], data["year"], data["label"]
    family_of = dict(zip(group, family))
    with open(Path(args.input) / "table.csv", encoding="utf-8", newline="") as handle:
        country = {row["paper_id"]: row["country"] for row in csv.DictReader(handle)}
    saved = json.loads(Path(args.model).read_text(encoding="utf-8"))
    points_per_z, typical_error = saved["targets"]["total"]["points_per_z"], saved["typical_error"]["total"]

    dev = np.flatnonzero(data["part"] == "development")
    test = np.flatnonzero(data["part"] == "final_test")
    folds, _, _ = cross_validate(data, dev, args.repeats, same_year=False, models=("M1",))
    per_repeat = folds["M1"]
    prediction = np.full(len(label), np.nan)
    prediction[dev] = per_repeat[:, dev].mean(axis=0)
    output, fitted = predict_models(data, dev, test, models=("M1",))
    prediction[test] = output["M1"]
    length = length_baseline(data)
    error = rank_error(prediction, label, group)
    is_dev = data["part"] == "development"

    report = dict(
        model="M1, ridge on 15 surface features (the deployed model)",
        error_definition="predicted percentile rank minus human percentile rank inside the committee-year; "
                         "0 = last, 100 = first, ties averaged; positive = model ranks the paper too high",
        chance_mean_absolute_error="about 33 percentile points for a random order",
        intervals="95%, bootstrap over committee families, 2000 resamples, seed 20261126",
        development=dict(papers=int(len(dev)), committee_years=len(set(group[dev])), families=len(set(family[dev])),
                         predictions=f"out-of-fold, 5 family folds x {args.repeats} repeats, averaged per paper"),
        final_test=dict(papers=int(len(test)), committee_years=len(set(group[test])), families=len(set(family[test])),
                        predictions="M1 fitted on all development papers (test already opened once; "
                                    "pooled_eval.py final not run, its results file unchanged)",
                        m1_alpha=fitted["M1"].best_params_["ridge__alpha"]))

    # ---- headline accuracy, for orientation ----
    dev_scores = mean_scores(data, np.where(is_dev[None, :], per_repeat, np.nan))
    test_scores = group_scores(label, np.where(~is_dev, prediction, np.nan), group)
    report["spearman"] = dict(development_mean_of_repeats=committee_interval(dev_scores, family_of),
                              final_test=committee_interval(test_scores, family_of))
    report["mean_absolute_rank_error"] = dict(
        development=paper_interval(np.abs(error[dev]), family[dev]),
        final_test=paper_interval(np.abs(error[test]), family[test]),
        development_by_year={str(y): paper_interval(np.abs(error[dev][year[dev] == y]), family[dev][year[dev] == y])
                             for y in (2025, 2026)})

    # ---- 1. what makes a committee hard ----
    scores = {**dev_scores, **test_scores}
    groups = sorted(scores)
    size = np.array([(group == g).sum() for g in groups])
    spread = np.array([label[group == g].std() for g in groups])
    ties = np.array([tie_share(label[group == g]) for g in groups])
    years = np.array([int(g[:4]) for g in groups])
    rho = np.array([scores[g] for g in groups])
    fams = np.array([family_of[g] for g in groups])
    in_dev = np.array([g in dev_scores for g in groups])
    report["committee_difficulty"] = dict(
        note="Spearman of each committee-year against its traits. 40 points (31 development, 9 final test) in 29 "
             "families, so read these as hints, not findings.",
        spearman_range=dict(min=round(float(rho.min()), 3), max=round(float(rho.max()), 3)),
        all_40={trait: family_correlation(values, rho, fams) for trait, values in
                (("committee size", size), ("spread of human scores (SD)", spread),
                 ("share of tied scores", ties), ("year (2026 = higher)", years))},
        development_31={trait: family_correlation(values[in_dev], rho[in_dev], fams[in_dev]) for trait, values in
                        (("committee size", size), ("spread of human scores (SD)", spread),
                         ("share of tied scores", ties), ("year (2026 = higher)", years))},
        mean_spearman_by_year={str(y): round(float(rho[years == y].mean()), 3) for y in (2025, 2026)})

    # ---- 2. subgroups (development) ----
    abs_dev = np.abs(error)
    words = np.array([r["body_words"] for r in records], dtype=float)
    third = terciles(np.where(is_dev, words, np.nan), np.where(is_dev, group, "none"))
    third_names = ["shortest third", "middle third", "longest third"]
    subgroups = {}
    subgroups["length thirds within committee"] = {
        third_names[t]: dict(
            m1_spearman_within_third=committee_interval(within_cell_spearman(label[dev], prediction[dev], group[dev],
                                                                             third[dev], t), family_of),
            length_only_spearman_within_third=committee_interval(within_cell_spearman(label[dev], length[dev],
                                                                                      group[dev], third[dev], t), family_of),
            mean_absolute_rank_error=paper_interval(abs_dev[dev][third[dev] == t], family[dev][third[dev] == t]),
            mean_signed_rank_error=paper_interval(error[dev][third[dev] == t], family[dev][third[dev] == t]))
        for t in range(3)}
    for title, key, values in (("section method", "section_method", ("ordered_paragraphs", "ordered_cues")),
                               ("text source", "source", ("word", "pdf"))):
        field = np.array([r[key] for r in records])
        subgroups[title] = {v: dict(mean_absolute_rank_error=paper_interval(abs_dev[dev][field[dev] == v],
                                                                            family[dev][field[dev] == v]),
                                    mean_signed_rank_error=paper_interval(error[dev][field[dev] == v],
                                                                          family[dev][field[dev] == v]))
                            for v in values}
    p5 = np.array([country.get(r["paper_id"], "") in PERMANENT_FIVE for r in records])
    subgroups["Security Council permanent five (aggregate only)"] = {
        name: dict(mean_absolute_rank_error=paper_interval(abs_dev[dev][mask[dev]], family[dev][mask[dev]]),
                   mean_signed_rank_error=paper_interval(error[dev][mask[dev]], family[dev][mask[dev]]))
        for name, mask in (("permanent five", p5), ("all other delegations", ~p5))}

    # 2026 only: grader disagreement and number of graders.
    rows26 = dev[year[dev] == 2026]
    gap = np.array([float(r["grader_range"]) if r["grader_range"] != "" else np.nan for r in records])
    graders = np.array([str(r["n_graders"]) for r in records])
    gap_third = np.full(len(label), -1)
    gap_third[rows26] = terciles(gap[rows26], np.zeros(len(rows26)))
    cut = [float(np.nanpercentile(gap[rows26], q)) for q in (100 / 3, 200 / 3)]
    big = np.abs(error[rows26]) >= np.percentile(np.abs(error[rows26]), 90)
    usable = ~np.isnan(gap[rows26])
    subgroups["2026 grader disagreement thirds (gap between highest and lowest grader)"] = {
        f"{['lowest', 'middle', 'highest'][t]} third": dict(
            mean_absolute_rank_error=paper_interval(abs_dev[rows26][gap_third[rows26] == t],
                                                    family[rows26][gap_third[rows26] == t]),
            median_gap_points=float(np.median(gap[rows26][gap_third[rows26] == t])))
        for t in range(3)}
    subgroups["2026 number of graders"] = {
        n: dict(mean_absolute_rank_error=paper_interval(abs_dev[rows26][graders[rows26] == n],
                                                        family[rows26][graders[rows26] == n]))
        for n in sorted(set(graders[rows26]))}
    report["subgroups_development"] = subgroups
    report["big_misses_and_grader_disagreement_2026"] = dict(
        note="Development papers from 2026 with a grader gap. A big miss is the top tenth of absolute rank error.",
        papers=int(usable.sum()), tercile_cut_points=[round(c, 1) for c in cut],
        spearman_abs_error_vs_grader_gap=family_correlation(gap[rows26][usable], np.abs(error[rows26])[usable],
                                                            family[rows26][usable]),
        big_misses=int(big[usable].sum()),
        share_of_big_misses_in_highest_gap_third=round(float((gap_third[rows26][usable & big] == 2).mean()), 3),
        share_of_big_misses_in_lowest_gap_third=round(float((gap_third[rows26][usable & big] == 0).mean()), 3),
        median_gap_big_misses=float(np.median(gap[rows26][usable & big])),
        median_gap_other_papers=float(np.median(gap[rows26][usable & ~big])))

    # ---- 3. largest misses, by feature profile only ----
    profile_pct = {name: percentile_ranks(np.where(is_dev, data["surface_raw"][:, names.index(feature)], np.nan),
                                          group) for name, feature in PROFILE_FEATURES.items()}
    human_pct = percentile_ranks(np.where(is_dev, label, np.nan), group)
    order = dev[np.argsort(error[dev])]
    misses = {"over-ranked (model too high)": order[::-1][:MISSES], "under-ranked (model too low)": order[:MISSES]}
    report["largest_misses_development"] = {}
    for title, rows in misses.items():
        levels = {name: [level(profile_pct[name][i]) for i in rows] for name in PROFILE_FEATURES}
        combos = Counter(f"{levels['length'][j]} length, {levels['references'][j]} references, "
                         f"{levels['proposals'][j]} proposals" for j in range(len(rows)))
        report["largest_misses_development"][title] = dict(
            papers=int(len(rows)), mean_rank_error=round(float(error[rows].mean()), 1),
            human_score_level=dict(Counter(level(human_pct[i]) for i in rows)),
            by_year={str(y): int((year[rows] == y).sum()) for y in (2025, 2026)},
            feature_levels={name: dict(Counter(v)) for name, v in levels.items()},
            most_common_profiles=dict(combos.most_common(5)),
            text_source=dict(Counter(records[i]["source"] for i in rows)),
            section_method=dict(Counter(records[i]["section_method"] for i in rows)),
            mean_grader_gap_2026=None if not (year[rows] == 2026).any() else
            round(float(np.nanmean(gap[rows][year[rows] == 2026])), 1))
    report["largest_misses_development"]["note"] = (
        "Levels are thirds of the paper's own committee-year (low < 33rd percentile, high > 67th). "
        "No text, IDs or countries.")

    # ---- 4. likely rank range coverage ----
    report["rank_range_coverage"] = dict(
        note=f"grade.likely_ranks with the stored typical error ({typical_error:.2f} points) on predictions in points "
             f"(z x {points_per_z:.4f}). A tied human score counts as covered when any of its tied places is inside.")
    for part, rows in (("development", dev), ("final_test", test)):
        inside, width = coverage_by_committee(label[rows], prediction[rows] * points_per_z, group[rows], typical_error)
        sizes = np.array([(group[rows] == g).sum() for g in group[rows]])
        report["rank_range_coverage"][part] = dict(
            share_inside=paper_interval(inside.astype(float), family[rows]),
            mean_width_share_of_committee=paper_interval(width, family[rows]),
            mean_width_places=round(float((width * sizes).mean()), 1),
            by_year={str(y): dict(share_inside=round(float(inside[year[rows] == y].mean()), 3),
                                  mean_width_share=round(float(width[year[rows] == y].mean()), 3))
                     for y in (2025, 2026) if (year[rows] == y).any()})

    # ---- 5. awards ----
    report["awards"] = dict(note="awards.top_share: ties at the cut-off count fractionally. Committee-years "
                                 "with at least 6 papers; chance is 3 / committee size.")
    for part, rows in (("development", dev), ("final_test", test)):
        model_award = award_scores(label[rows], prediction[rows], group[rows])
        length_award = award_scores(label[rows], length[rows], group[rows])
        result = {}
        for measure in ("top1_in_top3", "top3_overlap"):
            result[measure] = dict(
                m1=committee_interval({g: v[measure] for g, v in model_award.items()}, family_of),
                length_only=committee_interval({g: v[measure] for g, v in length_award.items()}, family_of),
                m1_minus_length=committee_interval({g: model_award[g][measure] - length_award[g][measure]
                                                    for g in model_award}, family_of),
                chance=round(float(np.mean([v[f"chance_{measure}"] for v in model_award.values()])), 3))
        report["awards"][part] = result

    # ---- figures ----
    figures = Path(args.output) / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    figure, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
    for axis, values, xlabel in zip(axes, (spread, size, ties),
                                    ("Spread of human scores (SD, points)", "Papers in the committee-year",
                                     "Share of papers with a tied score")):
        for y in (2025, 2026):
            for mask, face in ((in_dev, YEAR_COLOUR[y]), (~in_dev, SURFACE)):
                chosen = mask & (years == y)
                axis.scatter(values[chosen], rho[chosen], s=28, facecolor=face, edgecolor=YEAR_COLOUR[y],
                             linewidth=1.0)
        axis.set_xlabel(xlabel)
    axes[0].set_ylabel("M1 Spearman in the committee-year")
    axes[0].set_title("What makes a committee hard to rank (40 committee-years)")
    year_legend(axes[2], extra=[(plt.Line2D([], [], marker="o", linestyle="", markerfacecolor=SURFACE,
                                            markeredgecolor=MUTED, markersize=5), "final test (hollow)")],
                loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=3, fontsize=8)
    save(figure, figures, "08_committee_difficulty.png")

    rows_plot = []
    for name, entry in subgroups["length thirds within committee"].items():
        rows_plot.append((f"Length: {name}", entry["mean_absolute_rank_error"], INK))
    for title, prefix in (("section method", "Sections: "), ("text source", "Text from ")):
        for name, entry in subgroups[title].items():
            name = {"word": "Word file", "pdf": "PDF file"}.get(name, name.replace("_", " "))
            rows_plot.append((f"{prefix}{name}", entry["mean_absolute_rank_error"], INK))
    for name, entry in subgroups["Security Council permanent five (aggregate only)"].items():
        rows_plot.append((name.capitalize(), entry["mean_absolute_rank_error"], INK))
    for name, entry in subgroups["2026 grader disagreement thirds (gap between highest and lowest grader)"].items():
        rows_plot.append((f"Grader gap: {name}", entry["mean_absolute_rank_error"], YEAR_COLOUR[2026]))
    for name, entry in subgroups["2026 number of graders"].items():
        if entry["mean_absolute_rank_error"]["papers"] >= 10:
            rows_plot.append((f"{name} graders", entry["mean_absolute_rank_error"], YEAR_COLOUR[2026]))
    figure, axis = plt.subplots(figsize=(7.5, 5.2))
    positions = np.arange(len(rows_plot))[::-1]
    for position, (text, entry, colour) in zip(positions, rows_plot):
        axis.plot([entry["low"], entry["high"]], [position, position], color=colour, linewidth=1.2)
        axis.plot(entry["mean"], position, "o", color=colour, markersize=4.5)
        axis.text(entry["high"] + 0.6, position, f"n={entry['papers']}", va="center", fontsize=7, color=MUTED)
    overall = report["mean_absolute_rank_error"]["development"]["mean"]
    axis.axvline(overall, color="#c3c2b7", linewidth=1, linestyle="--")
    axis.set_yticks(positions, [text for text, _, _ in rows_plot], fontsize=8)
    axis.set_xlabel("Mean absolute rank error, percentile points (dashed: all development papers)")
    axis.set_title("Where the model's rank errors are larger (development papers)")
    axis.legend([plt.Line2D([], [], color=INK, marker="o", markersize=4), plt.Line2D([], [], color=YEAR_COLOUR[2026],
                                                                                         marker="o", markersize=4)],
                ["both years", "2026 only"], loc="lower right", fontsize=8)
    low = min(e["low"] for _, e, _ in rows_plot)
    high = max(e["high"] for _, e, _ in rows_plot)
    axis.set_xlim(low - 2, high + 5)
    save(figure, figures, "09_subgroup_errors.png")

    z = data["z"]
    figure, axis = plt.subplots(figsize=(6, 4.6))
    for y in (2025, 2026):
        mask = is_dev & (year == y)
        axis.scatter(prediction[mask], z[mask], s=10, color=YEAR_COLOUR[y], alpha=0.55, edgecolor=SURFACE,
                     linewidth=0.3, label=str(y))
    span = np.array([-3.2, 3.2])
    axis.plot(span, span, color="#c3c2b7", linewidth=1)
    axis.set_xlim(np.nanmin(prediction[dev]) - 0.15, np.nanmax(prediction[dev]) + 0.15)
    axis.set_ylim(np.nanmin(z[dev]) - 0.2, np.nanmax(z[dev]) + 0.2)
    axis.set_xlabel("Predicted standing (z-score within committee, out of fold)")
    axis.set_ylabel("Human score (z-score within committee)")
    axis.set_title("Predicted against human standing (development); grey line: equal")
    axis.legend(loc="upper left")
    save(figure, figures, "10_predicted_vs_human.png")

    residual = z - prediction
    figure, axis = plt.subplots(figsize=(6, 4.6))
    for y in (2025, 2026):
        mask = is_dev & (year == y)
        axis.scatter(prediction[mask], residual[mask], s=10, color=YEAR_COLOUR[y], alpha=0.55, edgecolor=SURFACE,
                     linewidth=0.3, label=str(y))
    edges = np.nanpercentile(prediction[dev], np.linspace(0, 100, 11))
    bins = np.clip(np.digitize(prediction[dev], edges[1:-1]), 0, 9)
    centres = [prediction[dev][bins == b].mean() for b in range(10)]
    means = [residual[dev][bins == b].mean() for b in range(10)]
    axis.plot(centres, means, color=INK, linewidth=1.4, marker="o", markersize=3, label="mean per tenth")
    axis.axhline(0, color="#c3c2b7", linewidth=1)
    axis.set_xlim(np.nanmin(prediction[dev]) - 0.15, np.nanmax(prediction[dev]) + 0.15)
    axis.set_ylim(np.nanmin(residual[dev]) - 0.2, np.nanmax(residual[dev]) + 0.2)
    axis.set_xlabel("Predicted standing (z-score within committee, out of fold)")
    axis.set_ylabel("Human minus predicted (z-score)")
    axis.set_title("Residuals against prediction (development)")
    axis.legend(loc="lower left", fontsize=8)
    save(figure, figures, "11_error_vs_predicted.png")
    report["residuals_development"] = dict(
        mean_residual_by_prediction_tenth=[round(float(m), 3) for m in means],
        residual_sd_by_prediction_tenth=[round(float(residual[dev][bins == b].std()), 3) for b in range(10)],
        prediction_sd=round(float(np.nanstd(prediction[dev])), 3),
        spearman_prediction_vs_human_z_pooled=round(float(spearmanr(prediction[dev], z[dev])[0]), 3))
    report["figures"] = ["08_committee_difficulty.png", "09_subgroup_errors.png", "10_predicted_vs_human.png",
                         "11_error_vs_predicted.png"]

    path = Path(args.output) / "error_analysis.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
