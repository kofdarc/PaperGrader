"""Chairs against the model on matched 2026 panels: one chair, two chairs and the model on the same papers.

    python pooled_chair_comparison.py

Measures only; no model, feature, threshold or tool changes. Rules: WORK_LOG.md, 1 December 2026,
"Chairs against the model on matched 2026 panels", written before the first run.

A panel is one committee-year's exact set of three graders, with the papers graded by exactly those three
(at least 5). Part A scores each chair's own order, M4 (the tool's ranking model), M1 (the fallback) and
length against the mean of the same panel's other two chairs. Part B holds each chair in reserve as the
target and compares the other two chairs' decision with one chair plus the model (a retrospective proxy for
a policy, not the policy). Model scores are held out: M4's saved fold scores and M1 refitted on the same
family folds for development; M4's saved final-test scores and M1 fitted on development for the final test.

Writes chair_comparison.json to the run folder and prints it. Every output is aggregate: no paper, grader,
delegate or committee names or IDs, and no per-committee rows.
"""
import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata
from sklearn.model_selection import StratifiedGroupKFold

from pooled_awards import grader_marks, hit, shortlist_size
from pooled_eval import SEED, family_interval, fit_ridge, length_baseline, load, spearman

RUN_DIR = "docs/runs/2026-12-01-chair-comparison"
M4_FOLDS = "artifacts/finetune/fold{}/scores.csv"
M4_FINAL = "artifacts/finetune/final/final_test_scores.csv"
FOLDS = 5
PANEL_GRADERS = 3
MIN_PAPERS = 5
LIST_SHARE = 0.4           # the tool's award reading list: top 40%, rounded up
MARGIN = -0.05             # the Stage 1 non-inferiority margin in docs/decision_case.md
METRICS = ("spearman", "hit_top_40", "reading_position", "reading_share")
MODELS = ("M4", "M1")


# ---------- pure functions ----------

def percentile_rank(values):
    """Average ranks scaled to (0, 1]; a higher value is a better paper."""
    values = np.asarray(values, dtype=float)
    return rankdata(values) / len(values)


def assisted(first, second):
    """Equal-weight average of two orders on the percentile-rank scale (no tuning).

    The rank sums are divided once, after adding, so papers with equal rank sums get exactly equal scores.
    Dividing each percentile first can round equal sums apart (0.4 + 0.8 is not 0.6 + 0.6 in floating point).
    """
    first, second = np.asarray(first, dtype=float), np.asarray(second, dtype=float)
    return (rankdata(first) + rankdata(second)) / (2 * len(first))


def reading_position(truth, score):
    """Expected position at which a reader following `score` (best first) meets a best paper of `truth`.

    Ties in `score` are read in random order: with t papers tied at the best-placed best paper's score, b of
    them best, the first best paper is expected at (t + 1) / (b + 1) inside the tie.
    """
    truth = np.round(np.asarray(truth, dtype=float), 9)
    score = np.round(np.asarray(score, dtype=float), 9)
    best = truth == truth.max()
    top = score[best].max()
    above = int((score > top).sum())
    tied, tied_best = int((score == top).sum()), int((best & (score == top)).sum())
    return above + (tied + 1) / (tied_best + 1)


def outcomes(truth, score, share=LIST_SHARE):
    """The four outcomes of one arm on one case."""
    n = len(truth)
    position = reading_position(truth, score)
    return dict(spearman=spearman(np.asarray(truth, float), np.asarray(score, float)),
                hit_top_40=hit(truth, score, shortlist_size(n, ("share", share))),
                reading_position=position, reading_share=position / n)


def random_outcomes(truth, share=LIST_SHARE):
    """Expected outcomes of a random order."""
    truth = np.round(np.asarray(truth, dtype=float), 9)
    n, best = len(truth), int((truth == truth.max()).sum())
    k = min(shortlist_size(n, ("share", share)), n)
    position = (n + 1) / (best + 1)
    return dict(spearman=0.0, hit_top_40=1.0 - math.comb(n - best, k) / math.comb(n, k),
                reading_position=position, reading_share=position / n)


def average(entries):
    """Mean of several outcome dicts (one per kept chair)."""
    return {key: float(np.mean([e[key] for e in entries])) for key in entries[0]}


def panels(papers, graders=PANEL_GRADERS, min_papers=MIN_PAPERS):
    """Group one committee-year's papers by their exact set of graders.

    papers: {paper: {grader: total}}. Returns (panels, counts): panels is a list of
    (graders tuple, sorted papers, {grader: np.array of totals in paper order}) for sets of exactly
    `graders` with at least `min_papers` papers; counts says what was left out and why.
    """
    counts = Counter()
    by_set = defaultdict(list)
    for paper, marks in papers.items():
        if len(marks) == graders:
            by_set[tuple(sorted(marks))].append(paper)
        else:
            counts["fewer graders" if len(marks) < graders else "more graders"] += 1
    result = []
    for members, chosen in sorted(by_set.items()):
        if len(chosen) < min_papers:
            counts["panel too small"] += len(chosen)
            continue
        chosen = sorted(chosen)
        result.append((members, chosen, {g: np.array([papers[p][g] for p in chosen], dtype=float)
                                         for g in members}))
    return result, counts


def part_a(totals, members, model_scores, length):
    """Each chair against the model, judged by the panel's other two chairs. One dict per kept case."""
    cases = []
    for chair in members:
        others = [g for g in members if g != chair]
        target = np.mean([totals[g] for g in others], axis=0)
        if np.ptp(target) == 0:
            continue
        arms = {"one chair": outcomes(target, totals[chair]), "length": outcomes(target, length),
                "random": random_outcomes(target)}
        arms.update({m: outcomes(target, s) for m, s in model_scores.items()})
        cases.append(arms)
    return cases


def part_b(totals, members, model_scores):
    """Each chair held in reserve as the target; the other two chairs, alone, together or with a model."""
    cases = []
    for reserved in members:
        target = totals[reserved]
        if np.ptp(target) == 0:
            continue
        kept = [totals[g] for g in members if g != reserved]
        both = np.mean(kept, axis=0)
        arms = {"two chairs": outcomes(target, both),
                "one chair": average([outcomes(target, k) for k in kept]),
                "random": random_outcomes(target)}
        for model, score in model_scores.items():
            arms[model] = outcomes(target, score)
            arms[f"one chair + {model}"] = average([outcomes(target, assisted(k, score)) for k in kept])
            arms[f"two chairs + {model}"] = outcomes(target, assisted(both, score))
        cases.append(arms)
    return cases


def reading(interval, margin=MARGIN):
    """The pre-specified reading of contrast B1."""
    if interval["low"] > margin:
        return "non-inferior in this retrospective proxy"
    if interval["high"] < margin:
        return "worse"
    return "inconclusive"


# ---------- summaries ----------

def per_committee(cases_by_committee, arm, metric):
    """{committee-year: mean over its cases} for one arm and outcome."""
    return {g: float(np.mean([c[arm][metric] for c in cases])) for g, cases in cases_by_committee.items()}


def summarise(cases_by_committee, family_of, arms, pairs):
    committees = sorted(cases_by_committee)
    families = [family_of[g] for g in committees]
    result = {arm: {m: family_interval([per_committee(cases_by_committee, arm, m)[g] for g in committees], families)
                    for m in METRICS} for arm in arms}
    differences, signs, discordant = {}, {}, {}
    for first, second in pairs:
        name = f"{first} - {second}"
        differences[name], signs[name] = {}, {}
        for m in METRICS:
            a, b = per_committee(cases_by_committee, first, m), per_committee(cases_by_committee, second, m)
            gaps = np.array([a[g] - b[g] for g in committees])
            differences[name][m] = family_interval(gaps, families)
            signs[name][m] = dict(above=int((gaps > 1e-9).sum()), zero=int((np.abs(gaps) <= 1e-9).sum()),
                                  below=int((gaps < -1e-9).sum()))
        flat = [c for g in committees for c in cases_by_committee[g]]
        discordant[name] = dict(
            cases=len(flat),
            first_hits_second_misses=round(sum(c[first]["hit_top_40"] * (1 - c[second]["hit_top_40"]) for c in flat), 1),
            second_hits_first_misses=round(sum(c[second]["hit_top_40"] * (1 - c[first]["hit_top_40"]) for c in flat), 1))
    return dict(arms=result, differences=differences, committee_years_by_sign=signs,
                reading_list_discordant_cases=discordant)


def run_part(marks, committees, model_scores, length, family_of):
    """Eligibility counts, workload counts and parts A and B for one set of 2026 committee-years."""
    excluded, sizes = Counter(), []
    cases_a, cases_b = defaultdict(list), defaultdict(list)
    eligible_papers, dropped_constant = 0, Counter()
    for g in committees:
        found, counts = panels(marks.get(g, {}))
        excluded.update(counts)
        for members, papers, totals in found:
            sizes.append(len(papers))
            eligible_papers += len(papers)
            scores = {m: s[papers] for m, s in model_scores.items()}
            a = part_a(totals, members, scores, length[papers])
            b = part_b(totals, members, scores)
            dropped_constant["part A"] += PANEL_GRADERS - len(a)
            dropped_constant["part B"] += PANEL_GRADERS - len(b)
            cases_a[g].extend(a)
            cases_b[g].extend(b)
    cases_a = {g: c for g, c in cases_a.items() if c}
    cases_b = {g: c for g, c in cases_b.items() if c}
    lists = [shortlist_size(n, ("share", LIST_SHARE)) for n in sizes]
    section = dict(
        eligibility=dict(
            papers_in_2026_committee_years=int(sum(len(marks.get(g, {})) for g in committees)),
            eligible_papers=eligible_papers, panels=len(sizes),
            committee_years=len(cases_b), families=len({family_of[g] for g in cases_b}),
            left_out_papers=dict(excluded),
            cases_dropped_constant_target=dict(dropped_constant),
            cases=dict(part_a=sum(len(c) for c in cases_a.values()), part_b=sum(len(c) for c in cases_b.values())),
            panel_size=dict(min=min(sizes), median=float(np.median(sizes)), max=max(sizes)) if sizes else None),
        workload=dict(
            reading_list_papers_total=int(sum(lists)),
            reading_list_share_of_eligible=round(sum(lists) / eligible_papers, 3) if eligible_papers else None,
            chair_readings_two_chairs=2 * eligible_papers,
            chair_readings_one_chair_plus_model=eligible_papers,
            chair_readings_saved_by_the_proxy=eligible_papers,
            hours="not computed: minutes per reading (t) are not measured; see docs/decision_case.md, TO MEASURE"))
    if not cases_b:
        return section
    arms_a = ["one chair", *MODELS, "length", "random"]
    pairs_a = [("M4", "one chair"), ("M1", "one chair"), ("M4", "M1"), ("one chair", "length"), ("M4", "length"),
               ("one chair", "random"), ("M4", "random")]
    arms_b = ["two chairs", "one chair", *MODELS, *(f"one chair + {m}" for m in MODELS),
              *(f"two chairs + {m}" for m in MODELS), "random"]
    pairs_b = [("one chair + M4", "two chairs"), ("one chair + M1", "two chairs"), ("two chairs + M4", "two chairs"),
               ("two chairs + M1", "two chairs"), ("M4", "two chairs"), ("M1", "two chairs"),
               ("one chair", "two chairs"), ("one chair + M4", "one chair")]
    section["part_a"] = summarise(cases_a, family_of, arms_a, pairs_a)
    section["part_b"] = summarise(cases_b, family_of, arms_b, pairs_b)
    b1 = section["part_b"]["differences"]["one chair + M4 - two chairs"]["spearman"]
    b1_m1 = section["part_b"]["differences"]["one chair + M1 - two chairs"]["spearman"]
    section["contrasts"] = dict(
        A1=dict(name="M4 - one chair (Part A), reported, no rule",
                hit_top_40=section["part_a"]["differences"]["M4 - one chair"]["hit_top_40"],
                spearman=section["part_a"]["differences"]["M4 - one chair"]["spearman"]),
        B1=dict(name="one chair + M4 - two chairs, Spearman with the reserved chair (primary)", margin=MARGIN,
                interval=b1, reading=reading(b1), m1_interval=b1_m1, m1_reading=reading(b1_m1),
                note="a retrospective proxy; it does not meet the Stage 1 rule, which needs the frozen model "
                     "on an untouched conference"),
        B2=dict(name="two chairs + M4 - two chairs", spearman=section["part_b"]["differences"]
                ["two chairs + M4 - two chairs"]["spearman"]),
        B3=dict(name="M4 - two chairs", spearman=section["part_b"]["differences"]["M4 - two chairs"]["spearman"]))
    return section


# ---------- data ----------

def m4_scores(data, development, test):
    """M4's saved held-out scores: the five development folds and the final test. Also each paper's fold."""
    index = {r["paper_id"]: i for i, r in enumerate(data["records"])}
    score, fold_of = np.full(len(index), np.nan), np.full(len(index), -1)
    for fold in range(FOLDS):
        with open(M4_FOLDS.format(fold), encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                score[index[row["paper_id"]]], fold_of[index[row["paper_id"]]] = float(row["m4_score"]), int(row["fold"])
    with open(M4_FINAL, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            score[index[row["paper_id"]]] = float(row["m4_score"])
    if np.isnan(score[development]).any() or np.isnan(score[test]).any():
        raise SystemExit("Some papers have no saved M4 score.")
    return score, fold_of


def m1_scores(data, development, test, fold_of):
    """M1 refitted on M4's five family folds (the study's first repeat), and fitted on development for the test."""
    score = np.full(len(data["label"]), np.nan)
    splitter = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED)
    for fold, (train, held) in enumerate(splitter.split(development, data["year"][development],
                                                         groups=data["family"][development])):
        train, held = development[train], development[held]
        if not (fold_of[held] == fold).all():
            raise SystemExit("M1's folds differ from the folds M4 was scored on.")
        fitted = fit_ridge(data["surface"][train], data["z"][train], data["family"][train])
        score[held] = fitted.predict(data["surface"][held])
    fitted = fit_ridge(data["surface"][development], data["z"][development], data["family"][development])
    score[test] = fitted.predict(data["surface"][test])
    return score


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default="artifacts/pooled")
    parser.add_argument("--grades", default="data/2026-db-export/grades_raw.csv")
    parser.add_argument("--output", default=RUN_DIR)
    args = parser.parse_args()

    data = load(args.input)
    groups, family = data["group"], data["family"]
    family_of = dict(zip(groups, family))
    development = np.flatnonzero(data["part"] == "development")
    test = np.flatnonzero(data["part"] == "final_test")
    m4, fold_of = m4_scores(data, development, test)
    model_scores = {"M4": m4, "M1": m1_scores(data, development, test, fold_of)}
    length = length_baseline(data).astype(float)
    paper_index = {r["paper_id"]: i for i, r in enumerate(data["records"])}
    marks = grader_marks(args.grades, Path(args.input) / "table.csv", paper_index, groups)

    report = dict(
        rules="WORK_LOG.md, 1 December 2026, 'Chairs against the model on matched 2026 panels: rules fixed "
              "before the first run'",
        design=dict(
            panel=f"one 2026 committee-year's exact set of {PANEL_GRADERS} graders, papers graded by exactly those "
                  f"{PANEL_GRADERS} (usable rows as in pooled_awards.usable_total), at least {MIN_PAPERS} papers",
            part_a="each chair's own order, M4, M1 and length, against the mean of the panel's other two chairs",
            part_b="each chair held in reserve as the target; two chairs = mean of the other two; one chair + model = "
                   "equal-weight percentile-rank average, averaged over which chair is kept; a retrospective proxy, "
                   "not an observed policy: no chair saw a model score or read in the model's order",
            outcomes=dict(spearman="with the target over the panel's papers; 0 when either is constant",
                          hit_top_40="target's best paper (any tied for best) in the arm's top 40%, rounded up; "
                                     "ties at the edge count as the chance of a hit",
                          reading_position="expected papers read, in the arm's order with random tie-breaking, "
                                           "until the first target-best paper is reached (lower is better)",
                          reading_share="reading_position divided by the panel's papers (lower is better)"),
            intervals="cases averaged within committee-year, then over committee-years; 95% bootstrap over "
                      "committee families, 2,000 resamples, seed 20261126; differences paired",
            discordant="case-level expected counts for the reading-list hit (fractional when ties are broken at random)",
            scores=dict(M4="saved held-out scores: artifacts/finetune/fold0-4/scores.csv (development, one repeat, one "
                           "training run), artifacts/finetune/final/final_test_scores.csv (final test)",
                        M1="refitted on the same five family folds (development); fitted on all development papers "
                           "(final test); not the deployed file, which was refitted on all 1,231 papers"),
            final_test_note="already opened; a check only, chooses nothing"),
        missing_evidence=[
            "No chair time was measured: minutes per reading (t), readings a dais can add (B) and awards per "
            "committee (k) stay TO MEASURE.",
            "No chair read papers in the model's order and no stakeholder was observed or interviewed for this "
            "analysis; Part B is a retrospective proxy for a policy, not a trial of it.",
            "The secretariat has not approved shadow mode or any policy change.",
            "2025 has no per-grader marks, so only 2026 committee-years can be used."])
    for part, rows in (("development", development), ("final_test_2026", test)):
        committees = sorted({g for g in groups[rows] if g.startswith("2026")})
        report[part] = run_part(marks, committees, model_scores, length, family_of)

    folder = Path(args.output)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "chair_comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
