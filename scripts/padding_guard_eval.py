"""Evaluate the padding guard on held-out committee families, then train the chosen variant.

    python scripts/padding_guard_eval.py evaluate   # docs/runs/2026-11-26-pooled-strategy/padding_guard.json, figures 12, 13 and 16
    python scripts/padding_guard_eval.py train --variant rules --signals lexical   # models/padding_guard.json

The rules were fixed in WORK_LOG.md ("Padding guard: rules fixed before any run") before this ran.
Five folds of whole families, the first repeat of the study's folds (seed 20261126). IDF, the generic
cut-off, thresholds, standardisation and the detector are fitted on the training families' unmodified
papers. Each held-out paper is checked as written and under each manipulation of scripts/padding_test.py,
with committee statistics recomputed with the changed paper in place. No human score is used. Nothing
written here holds paper text or IDs.
"""
import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

import padding_guard as pg
from baselines import read_jsonl
from padding_test import manipulations, post_hoc_manipulations
from pooled_eval import RUN_DIR, SEED, family_interval

BUDGETS = [0.05, 0.10, 0.20]
MAIN_BUDGET = 0.10
SETS = {"lexical": pg.LEXICAL_SIGNALS, "with_meaning": pg.ALL_SIGNALS}
VARIANTS = {"rules": "A rules", "detector": "B detector"}
RULES_COLOUR, DETECTOR_COLOUR = "#2a78d6", "#eb6834"


def all_features(records, encoder, manipulate=manipulations):
    """Per-paper features (and meaning-based shares) for every paper, as written and manipulated."""
    names = ["unmodified"] + list(manipulate(records[0]["sections"]))
    features = {m: [None] * len(records) for m in names}
    unchanged = {m: 0 for m in names[1:]}
    for i, record in enumerate(records):
        features["unmodified"][i] = pg.paper_features(record["sections"])
        for m, sections in manipulate(record["sections"]).items():
            features[m][i] = pg.paper_features(sections)
            unchanged[m] += sections == record["sections"] or all(
                (sections.get(k) or "") == (record["sections"].get(k) or "") for k in sections)
        if (i + 1) % 200 == 0:
            print(f"features {i + 1}/{len(records)}", flush=True)
    semantic = None
    if encoder is not None:
        unique = list(dict.fromkeys(s for m in names for f in features[m] for s in f["sentences"]))
        print(f"encoding {len(unique)} unique sentences", flush=True)
        start = time.perf_counter()
        encoder.encode(unique, batch_size=128)
        print(f"encoded in {time.perf_counter() - start:.0f} s", flush=True)
        semantic = {m: [encoder.share(f["sentences"]) for f in features[m]] for m in names}
    return names, features, semantic, unchanged


def changed_row(i, members, local, features_m, unmodified, idf, cutoff, semantic_value):
    """All seven signals for paper i under one manipulation, its committee's statistics recomputed."""
    row = []
    for name in pg.ALL_SIGNALS:
        if name in pg.COMMITTEE_RAW:
            key = pg.COMMITTEE_RAW[name]
            values = [unmodified[j][key] for j in members]
            values[local] = features_m[i][key]
            row.append(pg.robust_z(values, pg.FLOORS[name])[local])
        elif name == "generic_share":
            row.append(pg.generic_share(features_m[i], idf, cutoff))
        elif name == "repetition_semantic":
            row.append(np.nan if semantic_value is None else semantic_value)
        else:
            row.append(features_m[i][name])
    return row


def evaluate(args):
    records = read_jsonl(Path(args.input) / "papers.jsonl")
    groups = np.array([r["committee_year"] for r in records])
    families = np.array([r["family"] for r in records])
    years = np.array([r["year"] for r in records])
    # --post-hoc: only the non-repeating manipulations added after the pre-registered results, six signals
    # (the deployed set), written to padding_guard_posthoc.json; the default run is left exactly as it was.
    post_hoc = getattr(args, "post_hoc", False)
    encoder, reason = (None, "not requested") if args.no_semantic or post_hoc else pg.load_encoder()
    print("meaning-based signal:", "available" if encoder else reason, flush=True)
    names, features, semantic, unchanged = all_features(records, encoder,
                                                        post_hoc_manipulations if post_hoc else manipulations)
    manips = names[1:]
    sets = {k: v for k, v in SETS.items() if encoder is not None or k == "lexical"}
    columns = {k: [pg.ALL_SIGNALS.index(s) for s in v] for k, v in sets.items()}

    flags = {}       # (variant, set, budget, manipulation) -> bool per paper (held-out only)
    fired = {}       # (set, budget, manipulation) -> rules fired matrix per paper
    training_rates = {}
    signal_values = {m: np.full((len(records), len(pg.ALL_SIGNALS)), np.nan) for m in names}
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    for fold, (train, test) in enumerate(folds.split(np.zeros(len(records)), years, groups=families)):
        idf = pg.fit_idf([features["unmodified"][i]["vocabulary"] for i in train])
        cutoff = pg.generic_cutoff([features["unmodified"][i] for i in train], idf)
        sem_unmod = semantic["unmodified"] if semantic else [np.nan] * len(records)
        base = pg.committee_signals(groups, features["unmodified"], idf, cutoff, pg.ALL_SIGNALS, sem_unmod)
        signal_values["unmodified"][test] = base[test]
        for m in manips:
            for i in test:
                members = list(np.flatnonzero(groups == groups[i]))
                signal_values[m][i] = changed_row(i, members, members.index(i), features[m], features["unmodified"],
                                                  idf, cutoff, semantic[m][i] if semantic else None)
        for set_name, cols in columns.items():
            x_train = base[np.ix_(train, cols)]
            for budget in BUDGETS:
                rules = pg.fit_rules(x_train, budget)
                detector = pg.fit_detector(x_train, budget)
                training_rates[(set_name, budget, fold)] = (rules["training_flag_rate"],
                                                            detector["training_flag_rate"])
                for m in names:
                    x_test = signal_values[m][np.ix_(test, cols)]
                    rule_flag, rule_fired = pg.apply_rules(x_test, rules)
                    for variant, values in (("rules", rule_flag), ("detector", pg.apply_detector(x_test, detector))):
                        flags.setdefault((variant, set_name, budget, m), np.zeros(len(records), bool))[test] = values
                    fired.setdefault((set_name, budget, m), np.zeros((len(records), len(cols)), bool))[test] = rule_fired
        print(f"fold {fold + 1}/5: {len(train)} training papers, {len(test)} held out", flush=True)

    committee_years = sorted(set(groups))
    family_of = {g: families[groups == g][0] for g in committee_years}
    fams = [family_of[g] for g in committee_years]

    def per_cy(values):
        return np.array([values[groups == g].mean() for g in committee_years])

    def interval(values):
        return family_interval(per_cy(values), fams)

    gains = held_out_gains(args)
    report = dict(
        input=str(Path(args.input) / "papers.jsonl"), papers=len(records), committee_years=len(committee_years),
        families=len(set(families)), folds="5 folds of whole families, first repeat of the study's folds "
                                           f"(StratifiedGroupKFold by year, seed {SEED})",
        rules_reference="WORK_LOG.md, 26 November 2026, 'Padding guard: rules fixed before any run'",
        meaning_signal="available" if encoder else f"unavailable: {reason}",
        signals=pg.ALL_SIGNALS, cutoffs=dict(lexical_jaccard=pg.LEXICAL_CUTOFF, semantic_cosine=pg.SEMANTIC_CUTOFF,
                                             reference_jaccard=pg.REFERENCE_CUTOFF,
                                             generic_quantile=pg.GENERIC_QUANTILE, floors=pg.FLOORS,
                                             min_idf_papers=pg.MIN_IDF_PAPERS),
        detector_k={k: 2 * len(v) for k, v in sets.items()},
        interval="mean of per-committee-year rates; 95% interval from pooled_eval.family_interval "
                 "(2,000 family resamples, seed 20261126)",
        manipulations=manips, papers_left_unchanged_by_manipulation=unchanged,
        caveat="The manipulations are the team's own synthetic attacks; nothing was tuned on them. Real padding, "
               "including text written by a language model, may look different. A flag is a reason to look, "
               "not proof.",
        training_flag_rate={f"{s} {b:.0%}": dict(
            rules=round(float(np.mean([training_rates[(s, b, f)][0] for f in range(5)])), 4),
            detector=round(float(np.mean([training_rates[(s, b, f)][1] for f in range(5)])), 4))
            for s in sets for b in BUDGETS},
        results={}, paired={}, signals_fired={}, undetected_gain={}, held_out_gain=gains)
    for set_name in sets:
        for budget in BUDGETS:
            label = f"{set_name} {budget:.0%}"
            block = {}
            for variant in VARIANTS:
                entry = dict(false_flag_rate=interval(flags[(variant, set_name, budget, "unmodified")]),
                             detection={m: interval(flags[(variant, set_name, budget, m)]) for m in manips})
                mean_detection = np.mean([flags[(variant, set_name, budget, m)] for m in manips], axis=0)
                entry["mean_detection"] = interval(mean_detection)
                block[variant] = entry
            report["results"][label] = block
            report["signals_fired"][label] = {
                m: {s: round(float(fired[(set_name, budget, m)][:, j].mean()), 4)
                    for j, s in enumerate(sets[set_name])} for m in names}
            report["undetected_gain"][label] = {
                variant: {m: dict(gain=gains[m], missed=round(1 - block[variant]["detection"][m]["mean"], 4),
                                  undetected=round(gains[m] * (1 - block[variant]["detection"][m]["mean"]), 2),
                                  low=round(gains[m] * (1 - block[variant]["detection"][m]["high"]), 2),
                                  high=round(gains[m] * (1 - block[variant]["detection"][m]["low"]), 2))
                          for m in manips} for variant in VARIANTS}
            mean_of = {key: np.mean([flags[key[:3] + (m,)] for m in manips], axis=0)
                       for key in [(v, set_name, budget) for v in VARIANTS]}
            report["paired"][f"detector - rules, {label}"] = dict(
                mean_detection=family_interval(per_cy(mean_of[("detector", set_name, budget)])
                                               - per_cy(mean_of[("rules", set_name, budget)]), fams),
                false_flag_rate=family_interval(per_cy(flags[("detector", set_name, budget, "unmodified")].astype(float))
                                                - per_cy(flags[("rules", set_name, budget, "unmodified")].astype(float)),
                                                fams))
    if "with_meaning" in sets:
        for variant in VARIANTS:
            for budget in BUDGETS:
                with_m = np.mean([flags[(variant, "with_meaning", budget, m)] for m in manips], axis=0)
                without = np.mean([flags[(variant, "lexical", budget, m)] for m in manips], axis=0)
                report["paired"][f"{variant}: with meaning - lexical, {budget:.0%}"] = dict(
                    mean_detection=family_interval(per_cy(with_m) - per_cy(without), fams),
                    reworded_twice=family_interval(
                        per_cy(flags[(variant, "with_meaning", budget, "reworded_twice")].astype(float))
                        - per_cy(flags[(variant, "lexical", budget, "reworded_twice")].astype(float)), fams),
                    false_flag_rate=family_interval(
                        per_cy(flags[(variant, "with_meaning", budget, "unmodified")].astype(float))
                        - per_cy(flags[(variant, "lexical", budget, "unmodified")].astype(float)), fams))

    if post_hoc:
        report["post_hoc"] = ("Added on 26 November 2026 AFTER the pre-registered results were seen, because the "
                              "pre-registered filler and keyword attacks repeat a sentence and that repetition is what "
                              "the guard caught. Same folds, thresholds, budgets and definitions; nothing was changed "
                              "in response. Not part of any decision rule.")
        report["deployed"] = "six-signal rules (A) at 10%; detector (B) for reference"
        out = Path(args.output)
        out.mkdir(parents=True, exist_ok=True)
        (out / "padding_guard_posthoc.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(dict(results_10=report["results"][f"lexical {MAIN_BUDGET:.0%}"],
                              undetected=report["undetected_gain"][f"lexical {MAIN_BUDGET:.0%}"]), indent=1))
        return

    # R5 on the lexical set at 10%; R6 within the variant R5 chose.
    r5 = report["paired"][f"detector - rules, lexical {MAIN_BUDGET:.0%}"]["mean_detection"]
    chosen = "detector" if r5["low"] > 0 else "rules"
    decision = dict(R5=dict(rule="detector replaces rules only if its mean detection minus the rules', lexical "
                                 "signals, 10% budget, has a paired interval entirely above zero",
                            difference=r5, chosen=chosen))
    if "with_meaning" in sets:
        r6 = report["paired"][f"{chosen}: with meaning - lexical, {MAIN_BUDGET:.0%}"]["mean_detection"]
        decision["R6"] = dict(rule="the meaning signal is used only if adding it raises mean detection at 10% with a "
                                   "paired interval entirely above zero", variant=chosen, difference=r6,
                              chosen="with_meaning" if r6["low"] > 0 else "lexical")
    else:
        decision["R6"] = dict(chosen="lexical", note="meaning signal unavailable offline; only the lexical "
                                                     "signal was evaluated")
    report["decision"] = decision

    # Unmodified signal distributions (aggregate only) and the k-distance plot on all papers.
    idf_all = pg.fit_idf([f["vocabulary"] for f in features["unmodified"]])
    cut_all = pg.generic_cutoff(features["unmodified"], idf_all)
    x_all = pg.committee_signals(groups, features["unmodified"], idf_all, cut_all, pg.ALL_SIGNALS,
                                 semantic["unmodified"] if semantic else [np.nan] * len(records))
    report["unmodified_signal_quantiles"] = {
        s: {q: round(float(np.nanquantile(x_all[:, j], float(q))), 4) for q in ("0.5", "0.9", "0.95", "0.99")}
        for j, s in enumerate(pg.ALL_SIGNALS) if not np.isnan(x_all[:, j]).all()}
    chosen_set = decision["R6"]["chosen"]
    kdist = {b: pg.fit_detector(x_all[:, columns[chosen_set]], b) for b in BUDGETS}
    report["k_distance_all_papers"] = dict(signal_set=chosen_set, k=kdist[MAIN_BUDGET]["k"],
                                           epsilon={f"{b:.0%}": round(kdist[b]["epsilon"], 4) for b in BUDGETS})

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / "padding_guard.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    figures(report, kdist[MAIN_BUDGET]["training_scores"], kdist, chosen_set, sets, out / "figures")
    print(json.dumps(dict(decision=decision, results_10=report["results"][f"lexical {MAIN_BUDGET:.0%}"]), indent=1))


def held_out_gains(args):
    """Percentile points gained under M1 held-out: padding.json for the five original manipulations, the
    padding test's own run for the new one."""
    saved = json.loads(Path(args.padding).read_text(encoding="utf-8"))
    gains = {r["manipulation"]: round(r["mean_percentile_gained"], 2) for r in saved["results"]
             if r["model"] == "M1 held-out"}
    with open(args.new_gain, encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["model"] == "M1 held-out" and row["manipulation"] not in gains:
                gains[row["manipulation"]] = round(float(row["mean_percentile_gained"]), 2)
    return gains


def figures(report, scores, kdist, chosen_set, sets, folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pooled_eda  # noqa: F401  (applies the run's plot style)
    from pooled_eda import GRID, INK, MUTED, SURFACE, save
    from matplotlib.colors import LinearSegmentedColormap
    folder.mkdir(parents=True, exist_ok=True)
    labels = dict(filler_100="100 words of filler", filler_300="300 words of filler",
                  keywords_100="Keyword stuffing", resolutions_twice="Resolutions pasted twice",
                  fake_references_10="Ten fake references", reworded_twice="Resolutions reworded twice",
                  unmodified="Unmodified papers (false flags)")

    # 12: detection per manipulation, rules against detector, at the 10% budget.
    block = report["results"][f"{chosen_set} {MAIN_BUDGET:.0%}"]
    rows = report["manipulations"] + ["unmodified"]
    figure, axis = plt.subplots(figsize=(7.4, 4.4))
    for offset, variant, colour in ((-0.19, "rules", RULES_COLOUR), (0.19, "detector", DETECTOR_COLOUR)):
        entries = [block[variant]["detection"][m] if m != "unmodified" else block[variant]["false_flag_rate"]
                   for m in rows]
        y = np.arange(len(rows)) + offset
        means = np.array([100 * e["mean"] for e in entries])
        axis.barh(y, means, height=0.36, color=colour, label=VARIANTS[variant])
        axis.errorbar(means, y, xerr=[means - [100 * e["low"] for e in entries],
                                      [100 * e["high"] for e in entries] - means],
                      fmt="none", ecolor=INK, elinewidth=0.8, capsize=2)
    axis.set_yticks(range(len(rows)), [labels[m] for m in rows])
    axis.invert_yaxis()
    axis.set_xlim(0, 105)
    axis.set_xlabel("Papers flagged (%), 95% family-bootstrap interval")
    axis.set_title(f"Padding guard on held-out families, {MAIN_BUDGET:.0%} review budget")
    axis.legend(loc="lower right")
    save(figure, folder, "12_padding_detection.png")

    # 13: k-distance plot on all unmodified papers.
    ordered = np.sort(scores)
    figure, axis = plt.subplots(figsize=(7, 3.8))
    axis.plot(np.arange(1, len(ordered) + 1), ordered, color=DETECTOR_COLOUR, linewidth=1.4,
              label=f"distance to the {kdist[MAIN_BUDGET]['k']}th nearest paper")
    for b, style in zip(BUDGETS, (":", "--", "-.")):
        axis.axhline(kdist[b]["epsilon"], color=MUTED, linewidth=0.9, linestyle=style,
                     label=f"epsilon at a {b:.0%} budget ({kdist[b]['epsilon']:.2f})")
    top = 6.0  # the last few papers reach far higher and would flatten the knee
    above = int((ordered > top).sum())
    axis.set_ylim(0, top)
    axis.text(len(ordered) * 0.97, top * 0.93, f"{above} papers above {top:.0f} (highest {ordered[-1]:.1f})",
              ha="right", va="top", fontsize=8, color=INK)
    axis.set_xlabel("Unmodified papers (all 1,231), sorted")
    axis.set_ylabel("k-distance (standardised signals)")
    axis.set_title("k-distance plot: papers above epsilon are noise and get flagged")
    axis.legend(loc="upper left")
    save(figure, folder, "13_k_distance.png")

    # 16 (14 and 15 are the awards figures): which rule signals fire for which manipulation (largest signal set, 10%).
    set_name = "with_meaning" if "with_meaning" in sets else "lexical"
    fired = report["signals_fired"][f"{set_name} {MAIN_BUDGET:.0%}"]
    signals = sets[set_name]
    matrix = np.array([[100 * fired[m][s] for s in signals] for m in rows])
    names = dict(repetition_lexical="Repetition\n(words)", repetition_semantic="Repetition\n(meaning)",
                 length_z="Length", resolutions_share_z="Resolutions\nshare", keyword_z="Keyword\ndensity",
                 generic_share="Generic\nsentences", reference_repetition="Reference\nrepetition")
    figure, axis = plt.subplots(figsize=(8, 4.2))
    axis.imshow(matrix, cmap=LinearSegmentedColormap.from_list("light_blue", [SURFACE, RULES_COLOUR]),
                vmin=0, vmax=100, aspect="auto")
    axis.set_xticks(range(len(signals)), [names[s] for s in signals], fontsize=8)
    axis.set_yticks(range(len(rows)), [labels[m] for m in rows], fontsize=8)
    axis.grid(False)
    for i in range(len(rows)):
        for j in range(len(signals)):
            axis.text(j, i, f"{matrix[i, j]:.0f}", ha="center", va="center", fontsize=8,
                      color=SURFACE if matrix[i, j] > 60 else INK)
    axis.set_title(f"Share of held-out papers on which each rule fires (%), {len(signals)}-signal rules, "
                   f"{MAIN_BUDGET:.0%} budget")
    for spine in axis.spines.values():
        spine.set_visible(False)
    save(figure, folder, "16_signals_fired.png")


def redraw(args):
    """Figures 12, 13 and 16 from the saved padding_guard.json; the k-distance curve is recomputed on all papers."""
    out = Path(args.output)
    report = json.loads((out / "padding_guard.json").read_text(encoding="utf-8"))
    records = read_jsonl(Path(args.input) / "papers.jsonl")
    chosen_set = report["k_distance_all_papers"]["signal_set"]
    if chosen_set != "lexical":
        raise SystemExit("redraw recomputes the lexical k-distance only; run evaluate")
    features = [pg.paper_features(r["sections"]) for r in records]
    idf = pg.fit_idf([f["vocabulary"] for f in features])
    x = pg.committee_signals([r["committee_year"] for r in records], features, idf,
                             pg.generic_cutoff(features, idf), pg.LEXICAL_SIGNALS)
    kdist = {b: pg.fit_detector(x, b) for b in BUDGETS}
    assert abs(kdist[MAIN_BUDGET]["epsilon"] - report["k_distance_all_papers"]["epsilon"]["10%"]) < 1e-3
    sets = {k: v for k, v in SETS.items() if k == "lexical" or not report["meaning_signal"].startswith("unavailable")}
    figures(report, kdist[MAIN_BUDGET]["training_scores"], kdist, chosen_set, sets, out / "figures")


def train(args):
    records = read_jsonl(Path(args.input) / "papers.jsonl")
    signals = SETS[args.signals]
    semantic = None
    if "repetition_semantic" in signals:
        encoder, reason = pg.load_encoder()
        if encoder is None:
            raise SystemExit(reason)
        semantic = [encoder.share(pg.paper_features(r["sections"])["sentences"]) for r in records]
    guard = pg.fit(records, args.variant, signals, MAIN_BUDGET, semantic)
    guard["idf"]["words"] = {w: round(v, 4) for w, v in sorted(guard["idf"]["words"].items())}
    guard["notes"] = [
        "Review flag only: it never changes a rank, a deviation or a grade.",
        f"Trained on all {len(records)} unmodified papers of 2025 and 2026 (artifacts/pooled/papers.jsonl); "
        "no human score was used.",
        "Chosen by the rules in WORK_LOG.md (26 November 2026): R5 (rules or detector) and R6 (lexical or "
        "meaning-based repetition); evaluation in docs/runs/2026-11-26-pooled-strategy/padding_guard.json.",
        "The IDF table keeps only words used in at least 20 papers; no paper text and no IDs are stored.",
        "Thresholds are the shared upper quantile of each signal that flags at most the review budget of the "
        "training papers. A flag is a reason to look, not proof; padding unlike the team's synthetic attacks "
        "may not be caught.",
    ]
    Path(args.guard).parent.mkdir(parents=True, exist_ok=True)
    Path(args.guard).write_text(json.dumps(guard, indent=1), encoding="utf-8")
    print(f"saved {args.guard}: {args.variant}, {args.signals}, quantile {guard['rules']['quantile']:.4f}, "
          f"training flag rate {guard['rules']['training_flag_rate']:.3f}, IDF words {len(guard['idf']['words'])}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["evaluate", "train", "figures"])
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--output", default=RUN_DIR)
    parser.add_argument("--padding", default=f"{RUN_DIR}/padding.json")
    parser.add_argument("--new-gain", default="artifacts/padding_guard/padding_test/summary.csv",
                        help="summary.csv of scripts/padding_test.py --pooled with the reworded manipulation")
    parser.add_argument("--no-semantic", action="store_true")
    parser.add_argument("--post-hoc", action="store_true",
                        help="evaluate only the post-hoc, non-repeating manipulations (not pre-registered); "
                             "writes padding_guard_posthoc.json; use with --new-gain from padding_test.py --post-hoc")
    parser.add_argument("--variant", choices=["rules", "detector"], default="rules")
    parser.add_argument("--signals", choices=list(SETS), default="lexical")
    parser.add_argument("--guard", default=pg.DEFAULT_GUARD)
    args = parser.parse_args()
    {"evaluate": evaluate, "train": train, "figures": redraw}[args.command](args)


if __name__ == "__main__":
    main()
