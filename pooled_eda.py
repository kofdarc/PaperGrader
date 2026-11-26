"""Exploratory data analysis of both conference years, on the development part only.

    python pooled_eda.py

Writes figures and a table of the numbers behind them to the run folder. The final-test
committees are never read here, so nothing learned from these plots can leak into the test.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from scipy.stats import spearmanr
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from pooled_eval import RUN_DIR, load, within_group

# One colour per year everywhere (colour follows the year, not the plot).
YEAR_COLOUR = {2025: "#2a78d6", 2026: "#eb6834"}
SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9"
DIVERGING = LinearSegmentedColormap.from_list("blue_red", ["#2a78d6", "#f0efec", "#e34948"])
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9, "text.color": INK,
    "axes.edgecolor": "#c3c2b7", "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "legend.frameon": False})


def short(committee_year):
    name = committee_year.split("|")[1]
    for old, new in (("United Nations Educational, Scientific & Cultural Organization", "UNESCO"),
                     ("United Nations ", "UN "), ("General Assembly", "GA"), ("Committee", "Cttee"),
                     ("Entity for Gender Equality and the Empowerment of Women", "Women"),
                     ("Economic & Social Commission for Western Asia", "ESCWA"),
                     ("Commission on Crime Prevention and Criminal Justice", "CCPCJ"),
                     ("International ", "Intl "), ("Organization", "Org."), ("Association", "Assoc.")):
        name = name.replace(old, new)
    return name[:40]


def save(figure, folder, name):
    figure.tight_layout()
    figure.savefig(folder / name, dpi=150)
    plt.close(figure)


def per_committee_spearman(feature, label, groups):
    values = []
    for group in np.unique(groups):
        mask = (groups == group) & ~np.isnan(feature)
        # A tolerance, not zero: word count with length removed is rounding noise, not a feature.
        if mask.sum() >= 5 and np.ptp(feature[mask]) > 1e-9 and np.ptp(label[mask]) > 0:
            values.append(spearmanr(feature[mask], label[mask])[0])
    return float(np.mean(values)) if values else None


def without_length(feature, length, groups):
    """What is left of a feature after a straight-line fit on word count inside each committee."""
    result = np.full(len(feature), np.nan)
    for group in np.unique(groups):
        mask = (groups == group) & ~np.isnan(feature)
        if mask.sum() >= 5 and np.ptp(length[mask]) > 0:
            slope, intercept = np.polyfit(length[mask], feature[mask], 1)
            result[mask] = feature[mask] - (slope * length[mask] + intercept)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--output", default=RUN_DIR)
    args = parser.parse_args()
    data = load(args.input)
    keep = data["part"] == "development"
    records = [r for r, k in zip(data["records"], keep) if k]
    year, group, family, label = (data[name][keep] for name in ("year", "group", "family", "label"))
    raw, centred, names = data["surface_raw"][keep], data["surface"][keep], data["names"]
    out = Path(args.output)
    figures = out / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    years = [2025, 2026]
    groups = sorted(np.unique(group), key=lambda g: (g[:4], -np.median(label[group == g])))
    report = dict(papers={str(y): int((year == y).sum()) for y in years},
                  committee_years={str(y): len({g for g in groups if g.startswith(str(y))}) for y in years})

    # 1. How many papers, and how the human scores are spread, per committee-year.
    figure, axis = plt.subplots(figsize=(9, 7.5))
    boxes = axis.boxplot([label[group == g] for g in groups], orientation="horizontal", patch_artist=True, widths=0.6,
                         medianprops=dict(color=INK, linewidth=1.2), flierprops=dict(markersize=3, markeredgecolor=MUTED),
                         whiskerprops=dict(color=MUTED), capprops=dict(color=MUTED))
    for box, g in zip(boxes["boxes"], groups):
        box.set(facecolor=YEAR_COLOUR[int(g[:4])], edgecolor=SURFACE, alpha=0.9)
    axis.set_yticks(range(1, len(groups) + 1), [f"{short(g)}  (n={int((group == g).sum())})" for g in groups], fontsize=7)
    axis.invert_yaxis()
    axis.set_xlabel("Human score out of 100")
    axis.set_title("Committees grade on very different scales (development committees)")
    axis.legend([plt.Rectangle((0, 0), 1, 1, color=YEAR_COLOUR[y]) for y in years], [str(y) for y in years],
                loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2)
    save(figure, figures, "01_scores_by_committee.png")
    spread = {g: float(np.std(label[group == g])) for g in groups}
    report["label"] = {str(y): dict(
        committee_median_min=round(min(float(np.median(label[group == g])) for g in groups if g.startswith(str(y))), 1),
        committee_median_max=round(max(float(np.median(label[group == g])) for g in groups if g.startswith(str(y))), 1),
        committee_spread_min=round(min(v for g, v in spread.items() if g.startswith(str(y))), 1),
        committee_spread_max=round(max(v for g, v in spread.items() if g.startswith(str(y))), 1),
        share_of_papers_with_a_tied_score=round(float(np.mean([
            (label[group == g] == value).sum() > 1 for g in groups if g.startswith(str(y)) for value in label[group == g]])), 3))
        for y in years}

    # 2. Text and section quality by year.
    words = np.array([r["body_words"] for r in records])
    figure, axis = plt.subplots(figsize=(7, 3.6))
    bins = np.linspace(np.percentile(words, 0.5), np.percentile(words, 99.5), 40)
    for y in years:
        axis.hist(words[year == y], bins=bins, histtype="step", linewidth=2, color=YEAR_COLOUR[y],
                  density=True, label=f"{y} (median {int(np.median(words[year == y]))} words)")
    axis.set_xlabel("Words in the paper body")
    axis.set_ylabel("Share of papers (density)")
    axis.set_title("Paper length by year")
    axis.legend()
    save(figure, figures, "02_length_by_year.png")
    z_length = within_group(words.astype(float), group, scale=True)
    report["text"] = {str(y): dict(
        median_words=int(np.median(words[year == y])),
        p5_words=int(np.percentile(words[year == y], 5)), p95_words=int(np.percentile(words[year == y], 95)),
        length_outliers_beyond_3_spreads=int((np.abs(z_length[year == y]) > 3).sum()),
        text_from_pdf=int(sum(r["source"] == "pdf" for r in records if r["year"] == y)),
        section_methods=dict(Counter(r["section_method"] for r in records if r["year"] == y)),
        share_sections_unresolved=round(float(np.mean([r["section_method"] == "ordered_unresolved"
                                                       for r in records if r["year"] == y])), 3),
        share_no_reference_list=round(float(np.mean([not r["sections"]["references"].strip()
                                                     for r in records if r["year"] == y])), 3),
        quality_flags=dict(Counter(f for r in records if r["year"] == y for f in r["quality_flags"])))
        for y in years}
    report["missing_feature_values"] = {name: int(np.isnan(raw[:, i]).sum()) for i, name in enumerate(names)
                                        if np.isnan(raw[:, i]).any()}

    # 3. Do the two years look alike? Difference in feature means, in pooled spreads.
    filled = SimpleImputer(strategy="median").fit_transform(raw)
    shift = (filled[year == 2025].mean(0) - filled[year == 2026].mean(0)) / filled.std(0)
    order = np.argsort(shift)
    figure, axis = plt.subplots(figsize=(7, 4.6))
    axis.barh([names[i] for i in order], shift[order], color=[YEAR_COLOUR[2025] if v > 0 else YEAR_COLOUR[2026] for v in shift[order]],
              height=0.6)
    axis.axvline(0, color="#c3c2b7", linewidth=1)
    axis.set_xlabel("Mean in 2025 minus mean in 2026, in spreads (blue: higher in 2025, orange: higher in 2026)")
    axis.set_title("How far apart the two years are, feature by feature")
    save(figure, figures, "03_year_shift_by_feature.png")
    report["year_shift_in_spreads"] = {names[i]: round(float(shift[i]), 2) for i in order}

    def year_auc(matrix):
        model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=2000))
        guess = cross_val_predict(model, matrix, year == 2026, groups=family, cv=GroupKFold(5), method="predict_proba")
        return round(float(roc_auc_score(year == 2026, guess[:, 1])), 3)
    report["can_a_classifier_tell_the_year"] = dict(
        note="Area under the ROC curve; 0.5 means the years cannot be told apart, 1.0 means always.",
        raw_features=year_auc(raw), features_centred_within_committee=year_auc(centred))

    # 4. PCA picture of the features by year (unsupervised, used only to look at the data).
    for matrix, name, title in ((raw, "04_pca_raw.png", "PCA of the raw features"),
                                (centred, "05_pca_centred.png", "PCA after centring within each committee")):
        standard = StandardScaler().fit_transform(SimpleImputer(strategy="median").fit_transform(matrix))
        pca = PCA(n_components=min(10, standard.shape[1])).fit(standard)
        points = pca.transform(standard)
        figure, axis = plt.subplots(figsize=(6, 4.6))
        for y in years:
            axis.scatter(points[year == y, 0], points[year == y, 1], s=14, color=YEAR_COLOUR[y], alpha=0.65,
                         edgecolor=SURFACE, linewidth=0.4, label=str(y))
        axis.set_xlabel(f"Component 1 ({pca.explained_variance_ratio_[0]:.0%} of the variance)")
        axis.set_ylabel(f"Component 2 ({pca.explained_variance_ratio_[1]:.0%})")
        axis.set_xlim(np.percentile(points[:, 0], [0.5, 99.5]) * 1.15)
        axis.set_ylim(np.percentile(points[:, 1], [0.5, 99.5]) * 1.15)
        axis.set_title(title)
        axis.legend()
        save(figure, figures, name)
        report[name[:-4]] = dict(
            variance_explained=[round(float(v), 3) for v in pca.explained_variance_ratio_[:5]],
            components_for_90_percent=int(np.searchsorted(np.cumsum(pca.explained_variance_ratio_), 0.9) + 1),
            largest_loadings_component_1={names[i]: round(float(pca.components_[0, i]), 2)
                                          for i in np.argsort(-np.abs(pca.components_[0]))[:5]})

    # 5. Which features repeat each other.
    correlation = np.corrcoef(SimpleImputer(strategy="median").fit_transform(centred), rowvar=False)
    figure, axis = plt.subplots(figsize=(7, 6))
    image = axis.imshow(correlation, cmap=DIVERGING, vmin=-1, vmax=1)
    axis.set_xticks(range(len(names)), names, rotation=60, ha="right", fontsize=7)
    axis.set_yticks(range(len(names)), names, fontsize=7)
    axis.grid(False)
    for i in range(len(names)):
        for j in range(len(names)):
            if abs(correlation[i, j]) >= 0.5 and i != j:
                axis.text(j, i, f"{correlation[i, j]:.1f}", ha="center", va="center", fontsize=6, color=INK)
    figure.colorbar(image, ax=axis, shrink=0.75, label="Correlation within committee")
    axis.set_title("Many features repeat paper length")
    save(figure, figures, "06_feature_correlation.png")
    length_index = names.index("word_count")
    report["correlation_with_word_count"] = {name: round(float(correlation[length_index, i]), 2)
                                             for i, name in enumerate(names) if i != length_index}

    # 6. Each feature against the human score, with and without the part explained by length.
    relation = {}
    for y in years:
        mask = year == y
        length = raw[mask, length_index]
        relation[y] = {name: (per_committee_spearman(raw[mask, i], label[mask], group[mask]),
                              per_committee_spearman(without_length(raw[mask, i], length, group[mask]), label[mask], group[mask]))
                       for i, name in enumerate(names)}
    order = sorted(names, key=lambda n: np.mean([relation[y][n][0] for y in years]))
    figure, axes = plt.subplots(1, 2, figsize=(10, 5), sharey=True)
    positions = np.arange(len(order))
    for axis, column, title in zip(axes, (0, 1), ("Feature against the human score", "After removing what length explains")):
        for offset, y in ((-0.2, 2025), (0.2, 2026)):
            axis.barh(positions + offset, [np.nan if relation[y][n][column] is None else relation[y][n][column]
                                           for n in order], height=0.36, color=YEAR_COLOUR[y], label=str(y))
        axis.axvline(0, color="#c3c2b7", linewidth=1)
        axis.set_yticks(positions, order, fontsize=8)
        axis.set_xlabel("Mean rank correlation within committee")
        axis.set_xlim(-0.2, 0.65)
        axis.set_title(title)
    axes[0].legend(loc="lower right")
    save(figure, figures, "07_feature_vs_score.png")
    def rounded(value):
        return None if value is None else round(value, 3)
    report["feature_vs_score"] = {str(y): {n: dict(raw=rounded(relation[y][n][0]), beyond_length=rounded(relation[y][n][1]))
                                           for n in reversed(order)} for y in years}

    # 7. Grader disagreement, which only 2026 can show.
    ranges = np.array([float(r["grader_range"]) for r in records if r["year"] == 2026 and r["grader_range"] != ""])
    graders = Counter(str(r["n_graders"]) for r in records if r["year"] == 2026)
    report["graders_2026"] = dict(papers_by_number_of_graders=dict(graders), median_gap_between_graders=float(np.median(ranges)),
                                  share_with_gap_of_28_or_more=round(float((ranges >= 28).mean()), 3))

    (out / "eda.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
