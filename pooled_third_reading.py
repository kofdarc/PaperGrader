"""Third chair only on disagreement: the policy baseline that needs no model, on matched 2026 panels.

    python pooled_third_reading.py

Measures only; no model, feature, threshold or tool changes. Rules: WORK_LOG.md, 4 December 2026,
"Third chair only on disagreement: rules fixed before the first run", committed before this file existed.

Panels as on 1 December (pooled_chair_comparison.panels): one 2026 committee-year's exact set of three graders,
papers graded by exactly those three, at least 5 papers. Each chair in turn is the third reader C; the other two
are the first readers A and B. The target is the current practice's result, the mean of all three totals. A policy
scores every paper by the mean of A and B, and by the mean of A, B and C on the papers a trigger chooses for a
third reading: the chairs' own disagreement |A - B|, the gap between the two chairs' order and M4's, M1's or
length's order, or at random. Budgets are shares of the panel's papers. Triggers are compared at the same budget,
so each reads C on the same number of papers.

Writes third_reading.json to the run folder and prints it. Every output is aggregate: no paper, grader,
delegate or committee names or IDs, and no per-committee rows.
"""
import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from pooled_awards import grader_marks, hit, shortlist_size
from pooled_chair_comparison import LIST_SHARE, m1_scores, m4_scores, panels, percentile_rank
from pooled_eval import family_interval, length_baseline, load, spearman

RUN_DIR = "docs/runs/2026-12-04-third-reading"
BUDGETS = (0.1, 0.2, 0.3, 0.5)
PRIMARY = 0.2
DRAWS = 50
DRAW_SEED = 20261204
GAP_POINTS = 28            # README: "one paper in ten had graders 28 or more points apart"
TRIGGERS = ("disagreement", "M4", "M1", "length", "random")
METRICS = ("spearman", "hit_top_40")


# ---------- pure functions ----------

def third_count(n, budget):
    """Papers that get a third reading: the budget's share of the panel, rounded up to a whole paper."""
    return min(n, math.ceil(round(budget * n, 9)))


def choose(priority, k, tiebreak):
    """Indices of the k highest priorities; ties are ordered by `tiebreak` (one random draw)."""
    order = np.lexsort((tiebreak, -np.round(np.asarray(priority, dtype=float), 9)))
    return order[:k]


def policy(a, b, c, chosen):
    """Mean of A and B; mean of A, B and C on the chosen papers."""
    score = (a + b) / 2
    chosen = np.asarray(chosen, dtype=int)
    score[chosen] = (a[chosen] + b[chosen] + c[chosen]) / 3
    return score


def priorities(a, b, others):
    """How strongly each trigger asks for a third reading of each paper (higher first).

    others: {trigger name: score} for the model and length triggers, compared with the two chairs' order on the
    percentile-rank scale. The random trigger has equal priority everywhere, so the tie-break decides.
    """
    result = {"disagreement": np.abs(a - b), "random": np.zeros(len(a))}
    first_two = percentile_rank(a + b)
    for name, score in others.items():
        result[name] = np.abs(first_two - percentile_rank(score))
    return result


def outcomes(target, score, share=LIST_SHARE):
    return dict(spearman=spearman(np.asarray(target, float), np.asarray(score, float)),
                hit_top_40=hit(target, score, shortlist_size(len(target), ("share", share))))


def arm_name(trigger, budget):
    return f"{trigger} {round(100 * budget)}%"


def case(a, b, c, others, tiebreaks, budgets=BUDGETS, gap_points=GAP_POINTS):
    """Every arm's outcomes for one case (A, B first readers, C third), or None if the target is constant."""
    target = (a + b + c) / 3
    if np.ptp(target) == 0:
        return None
    n = len(a)
    arms = {"two chairs": outcomes(target, (a + b) / 2), "three chairs": outcomes(target, target)}
    gap = np.flatnonzero(np.abs(a - b) >= gap_points)
    arms[f"gap >= {gap_points}"] = outcomes(target, policy(a, b, c, gap))
    order = priorities(a, b, others)
    for budget in budgets:
        k = third_count(n, budget)
        for trigger, priority in order.items():
            draws = [outcomes(target, policy(a, b, c, choose(priority, k, t))) for t in tiebreaks]
            arms[arm_name(trigger, budget)] = {m: float(np.mean([d[m] for d in draws])) for m in METRICS}
    return dict(arms=arms, gap_readings=len(gap), papers=n)


def reading(interval):
    """The pre-specified reading of contrast T2 (M4 trigger minus disagreement trigger)."""
    if interval["low"] > 0:
        return "the model chooses third readings better than the chairs' disagreement"
    if interval["high"] < 0:
        return "the chairs' disagreement chooses better"
    return "no difference shown"


# ---------- summaries ----------

def per_committee(cases_by_committee, arm, metric):
    return {g: float(np.mean([c["arms"][arm][metric] for c in cases])) for g, cases in cases_by_committee.items()}


def summarise(cases_by_committee, family_of, arms, pairs):
    committees = sorted(cases_by_committee)
    families = [family_of[g] for g in committees]
    result = {arm: {m: family_interval([per_committee(cases_by_committee, arm, m)[g] for g in committees], families)
                    for m in METRICS} for arm in arms}
    differences, signs = {}, {}
    for first, second in pairs:
        name = f"{first} - {second}"
        differences[name], signs[name] = {}, {}
        for m in METRICS:
            x, y = per_committee(cases_by_committee, first, m), per_committee(cases_by_committee, second, m)
            gaps = np.array([x[g] - y[g] for g in committees])
            differences[name][m] = family_interval(gaps, families)
            signs[name][m] = dict(above=int((gaps > 1e-9).sum()), zero=int((np.abs(gaps) <= 1e-9).sum()),
                                  below=int((gaps < -1e-9).sum()))
    return dict(arms=result, differences=differences, committee_years_by_sign=signs)


def pairs_for(budget):
    at = lambda trigger: arm_name(trigger, budget)  # noqa: E731
    return [(at("disagreement"), "two chairs"), (at("M4"), at("disagreement")), (at("disagreement"), at("random")),
            (at("M1"), at("disagreement")), (at("length"), at("disagreement")), (at("M4"), at("random"))]


def run_part(marks, committees, others_by_paper, family_of):
    excluded, sizes, dropped = Counter(), [], 0
    cases = defaultdict(list)
    gap_readings = 0.0
    for g in committees:
        found, counts = panels(marks.get(g, {}))
        excluded.update(counts)
        for members, papers, totals in found:
            sizes.append(len(papers))
            others = {name: score[papers] for name, score in others_by_paper.items()}
            rng = np.random.default_rng([DRAW_SEED, len(sizes)])
            tiebreaks = [rng.random(len(papers)) for _ in range(DRAWS)]
            panel_gap = []
            for third in members:
                a, b = (totals[x] for x in members if x != third)
                result = case(a, b, totals[third], others, tiebreaks)
                if result is None:
                    dropped += 1
                    continue
                cases[g].append(result)
                panel_gap.append(result["gap_readings"])
            gap_readings += float(np.mean(panel_gap)) if panel_gap else 0.0
    cases = {g: c for g, c in cases.items() if c}
    eligible = int(sum(sizes))
    section = dict(
        eligibility=dict(eligible_papers=eligible, panels=len(sizes), committee_years=len(cases),
                         families=len({family_of[g] for g in cases}), left_out_papers=dict(excluded),
                         cases=sum(len(c) for c in cases.values()), cases_dropped_constant_target=dropped,
                         panel_size=dict(min=min(sizes), median=float(np.median(sizes)), max=max(sizes)) if sizes
                         else None),
        third_readings={**{f"{round(100 * b)}%": dict(
            readings=int(sum(third_count(n, b) for n in sizes)),
            share_of_papers=round(sum(third_count(n, b) for n in sizes) / eligible, 3) if eligible else None)
            for b in BUDGETS},
            f"gap >= {GAP_POINTS}": dict(readings_mean_over_which_chair_is_third=round(gap_readings, 1),
                                         share_of_papers=round(gap_readings / eligible, 3) if eligible else None)},
        readings_without_a_policy=dict(two_chairs=2 * eligible, three_chairs=3 * eligible))
    if not cases:
        return section
    arms = ["two chairs", f"gap >= {GAP_POINTS}", "three chairs",
            *(arm_name(t, b) for b in BUDGETS for t in TRIGGERS)]
    pairs = [pair for b in BUDGETS for pair in pairs_for(b)] + [(f"gap >= {GAP_POINTS}", "two chairs")]
    section.update(summarise(cases, family_of, arms, pairs))
    t1, t2, t3 = (section["differences"][f"{x} - {y}"]["spearman"] for x, y in pairs_for(PRIMARY)[:3])
    section["contrasts"] = dict(
        budget=PRIMARY,
        T1=dict(name="disagreement trigger - two chairs, Spearman (the policy baseline), reported", interval=t1),
        T2=dict(name="M4 trigger - disagreement trigger, Spearman (primary)", interval=t2, reading=reading(t2)),
        T3=dict(name="disagreement trigger - random trigger, Spearman, reported", interval=t3))
    return section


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
    others = {"M4": m4, "M1": m1_scores(data, development, test, fold_of),
              "length": length_baseline(data).astype(float)}
    paper_index = {r["paper_id"]: i for i, r in enumerate(data["records"])}
    marks = grader_marks(args.grades, Path(args.input) / "table.csv", paper_index, groups)

    report = dict(
        rules="WORK_LOG.md, 4 December 2026, 'Third chair only on disagreement: rules fixed before the first run'",
        design=dict(
            panel="as on 1 December: one 2026 committee-year's exact set of three graders, papers graded by exactly "
                  "those three, at least 5 papers; each chair in turn is the third reader",
            target="mean of all three chairs' totals (the current practice's result)",
            policy="mean of the first two chairs; mean of all three on the papers a trigger chooses",
            triggers=dict(disagreement="largest |A - B| in points",
                          M4="largest gap between the percentile ranks of A + B and of M4 within the panel",
                          M1="the same with M1", length="the same with body word count", random="random papers"),
            budgets=f"{', '.join(f'{round(100 * b)}%' for b in BUDGETS)} of the panel's papers, rounded up; "
                    f"primary {round(100 * PRIMARY)}%",
            gap_rule=f"a third reading when A and B are {GAP_POINTS} or more points apart (no budget)",
            ties=f"ties at the budget's edge broken at random, {DRAWS} draws per case (seed {DRAW_SEED}), the same "
                 "draws for every trigger",
            outcomes=dict(spearman="with the target over the panel's papers",
                          hit_top_40="target's best paper (any tied for best) in the policy's top 40%, rounded up; "
                                     "ties at the edge count as the chance of a hit"),
            intervals="cases averaged within committee-year, then over committee-years; 95% bootstrap over "
                      "committee families, 2,000 resamples, seed 20261126; differences paired",
            scores="M4: saved held-out fold scores (one repeat, one training run) and final-test scores; M1: refitted "
                   "on the same folds (pooled_chair_comparison.m1_scores)",
            final_test_note="already opened; a check only, chooses nothing"),
        limits=[
            "The target contains the third chair's grade, so every policy reaches 1.0 when every paper is read three "
            "times. Triggers at the same budget are compared fairly; the absolute level is not a measure of truth.",
            "The order in which the chairs graded is unknown; every choice of third chair is used in turn.",
            "No time was measured: minutes per reading (t) stay TO MEASURE, so no hours are given.",
            "Nobody followed this policy; it is a retrospective simulation on recorded grades."])
    for part, rows in (("development", development), ("final_test_2026", test)):
        committees = sorted({g for g in groups[rows] if g.startswith("2026")})
        report[part] = run_part(marks, committees, others, family_of)

    folder = Path(args.output)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "third_reading.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
