"""Recompute the headline comparison from the committed aggregate records, with the standard library only.

    python scripts/check_public_comparison.py

Anyone with a clone can run it: no private data, no model, no packages beyond Python itself. It reads three
committed files and recomputes what can be recomputed from them:

  - docs/runs/2026-11-27-finetuned-encoder/final_test_confirmation.json: M4 and M1 Spearman per final-test
    committee-year. Their means (overall, 2025, 2026), the paired difference M4 - M1, the count of
    committee-years where M4 is ahead, and the reading under the rule written before the run.
  - docs/runs/2026-11-26-pooled-strategy/final_test_results.json: the same M1 values (they must be the very
    numbers the confirmation read) and the length-only baseline's mean.
  - docs/runs/2026-11-26-pooled-strategy/awards.json: the award shortlist (top 40%) hit rates, turned back
    into whole counts of committee-years (for example 7 of 9), for M1 and for length, in development and on
    the final test.
  - docs/runs/2026-12-01-chair-comparison/chair_comparison.json: the matched comparison with the chairs.
    Its eligibility and workload counts add up, the one-chair and M4 reading-list rates are whole counts of
    cases (44 of 48), every paired reading-list difference equals its discordant cases' difference over
    the cases, and B1's readings (M4 and M1, development and final test) follow from the -0.05 margin.
  - docs/runs/2026-12-01-chair-comparison/workload_cadence.json: the 2026 grade log's counts add up
    (grade events = sum of papers times their chairs; gaps = events minus chair-committee-days).
  - docs/runs/2026-12-01-chair-comparison/boundary-result.json: the median and worst of the twelve recorded
    1,500-word timings, and that every text was longer than the model's token limit (so it was cut).

Every check is one of two kinds, and the output says which:
  - recomputed: a value derived again from lower-level committed records (a mean from per-committee values,
    a median from the timings, a difference from discordant counts). It can catch an error in the record.
  - quoted: a recorded result read as stored and looked for in README.md, docs/decision_case.md or the
    chair comparison's README. It catches a document that drifted from its record, not a wrong record.

What it cannot check, and says so: the 95% intervals (they need each committee-year's family and the
bootstrap; the records hold the result, not the family map), anything per paper, the development results
of M4 (stored as aggregates only), M4's shortlist on the final test (never measured), chair-hours saved
and reading minutes (never measured; docs/decision_case.md marks them TO MEASURE), and the timings
themselves (they need the weights; only their summary is re-derived).

Per-committee values are stored to 4 decimals, so a mean of them can differ from the stored mean by up to
0.0001; that is the tolerance. Exit code 0 when every check passes, 1 otherwise.
"""
import argparse
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from statistics import fmean, median

ROOT = Path(__file__).resolve().parent.parent
CONFIRMATION = "docs/runs/2026-11-27-finetuned-encoder/final_test_confirmation.json"
FINAL = "docs/runs/2026-11-26-pooled-strategy/final_test_results.json"
AWARDS = "docs/runs/2026-11-26-pooled-strategy/awards.json"
CHAIRS = "docs/runs/2026-12-01-chair-comparison/chair_comparison.json"
CADENCE = "docs/runs/2026-12-01-chair-comparison/workload_cadence.json"
BOUNDARY = "docs/runs/2026-12-01-chair-comparison/boundary-result.json"
README = "README.md"
DECISION = "docs/decision_case.md"
CHAIRS_README = "docs/runs/2026-12-01-chair-comparison/README.md"
ROUNDING = 0.00011     # two roundings to 4 decimals (per committee-year, then the stored mean)
WHOLE = 0.01           # a hit rate times its committee-years must land this close to a whole number
DISCORDANT = 0.1       # discordant counts are stored to 0.1 each, so their difference is off by up to 0.1
SPEED_TARGET = 10.0    # seconds per paper, the proposal's CPU target
SHORTLIST = "top 40%"
LENGTH = "B0 length only"
RECOMPUTED, QUOTED = "recomputed", "quoted"

NOT_CHECKED = [
    "95% intervals: they need each committee-year's family and the family bootstrap; only the results are committed.",
    "Anything per paper: per-paper scores and texts are private and not in the repository.",
    "M4's development results (+0.067 [0.021, 0.109] over M1): results.json stores aggregates only.",
    "M4's award shortlist on the final test: never measured (its 94% is development, one repeat of the folds).",
    "Chair-hours saved: never measured; docs/decision_case.md keeps them as TO MEASURE.",
    "Which committee-years the shortlist missed: awards.json stores rates, not per-committee hits.",
    "The chair comparison's intervals and per-case values: chair_comparison.json stores aggregates only.",
    "Hours of chair time: the chair comparison counts readings; minutes per reading were never measured.",
    "Reading minutes from the grade log: its gaps are times marks were logged, not reading time.",
    "The 1,500-word timings themselves: they need the tested weights; only their summary is re-derived.",
]


def load(root, name):
    return json.loads((Path(root) / name).read_text(encoding="utf-8"))


class Checks:
    """Collects named checks. A row is (name, passed, detail); `kind` says whether the value was recomputed
    from lower-level records or only quoted from a record into a document."""

    def __init__(self):
        self.rows = []
        self.kinds = {}

    def add(self, name, ok, detail, kind=RECOMPUTED):
        self.rows.append((name, bool(ok), detail))
        self.kinds[name] = kind

    def close(self, name, recomputed, recorded, tolerance=ROUNDING):
        self.add(name, abs(recomputed - recorded) <= tolerance,
                 f"recomputed {recomputed:.4f}, recorded {recorded:.4f}")

    def count(self, kind):
        return sum(self.kinds[name] == kind for name, _, _ in self.rows)

    @property
    def failed(self):
        return [row for row in self.rows if not row[1]]


def in_scope(groups, scope):
    return [g for g in groups if scope == "all" or g.startswith(scope)]


def three(value, sign=False):
    """A stored 4-decimal value to 3 decimals, half up as written by hand: 0.5065 -> 0.507. (Float formatting
    would give 0.506, because 0.5065 is held in binary as 0.50649999...)"""
    text = str(Decimal(str(value)).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP))
    if text == "-0.000":   # a stored -0.0, or a value that rounds to zero from below
        text = "0.000"
    return ("+" + text if sign and not text.startswith("-") else text)


def interval_text(entry, sign=False):
    """'0.648 [0.507, 0.760]', as README.md writes an interval."""
    return f"{three(entry['mean'], sign)} [{three(entry['low'])}, {three(entry['high'])}]"


def spearman_checks(checks, confirmation, final):
    per = confirmation["per_committee_year"]
    m4, m1 = per["M4"], per["M1"]
    groups = sorted(m4)
    checks.add("same committee-years for M4 and M1", sorted(m1) == groups, f"{len(groups)} committee-years")
    checks.add("M1 values are the ones in final_test_results.json", m1 == final["per_committee_year"]["M1"],
               "identical per committee-year" if m1 == final["per_committee_year"]["M1"] else "they differ")
    checks.add("test papers agree", confirmation["test_papers"] == final["test_papers"],
               f"{confirmation['test_papers']} and {final['test_papers']}")
    for scope in ("all", "2025", "2026"):
        chosen = in_scope(groups, scope)
        for model, values in (("M4", m4), ("M1", m1)):
            recorded = confirmation["spearman"][model][scope]
            checks.close(f"{model} mean Spearman, {scope} ({len(chosen)} c-y)", fmean(values[g] for g in chosen),
                         recorded["mean"])
            checks.add(f"{model} committee-years, {scope}", recorded["committee_years"] == len(chosen),
                       f"recomputed {len(chosen)}, recorded {recorded['committee_years']}")
        checks.close(f"M4 - M1 paired mean, {scope}", fmean(m4[g] - m1[g] for g in chosen),
                     confirmation["differences"]["M4 - M1"][scope]["mean"])
    length = final["per_committee_year"][LENGTH]
    checks.close("length-only baseline mean Spearman, all", fmean(length[g] for g in groups),
                 final["spearman"][LENGTH]["all"]["mean"])
    ahead = sum(m4[g] > m1[g] for g in groups)  # checked against README.md's claim in readme_checks
    paired = confirmation["differences"]["M4 - M1"]["all"]
    # The rule written before the run (pooled_finetune.confirmation_reading), restated here.
    reading = ("clearly confirmed" if paired["low"] > 0 else "confirmed" if paired["mean"] > 0
               else "not confirmed")
    checks.add("reading under the rule fixed before the run", reading == confirmation["reading"],
               f"recomputed '{reading}', recorded '{confirmation['reading']}'")
    return dict(ahead=ahead, committee_years=len(groups))


def whole_count(rate, n):
    count = rate * n
    return round(count), abs(count - round(count)) <= WHOLE


def shortlist_checks(checks, awards):
    counts = {}
    for part in ("development", "final_test"):
        n = awards[part]["committee_years"]
        for method in ("M1", LENGTH):
            entry = awards[part]["hit_rate"][method][SHORTLIST]
            count, whole = whole_count(entry["mean"], n)
            counts[(part, method)] = (count, n)
            checks.add(f"{method} {SHORTLIST} shortlist held the best paper, {part}", whole,
                       f"{count} of {n} committee-years (rate {entry['mean']:.4f})"
                       + ("" if whole else ", not a whole count: ties at the list's edge"))
    tied = awards["final_test"]["differences"][f"M1 - {LENGTH}"][SHORTLIST]
    checks.add(f"final test: M1 minus length at {SHORTLIST}", tied["mean"] == 0,
               f"recorded paired difference {tied['mean']:.3f} [{tied['low']:.3f}, {tied['high']:.3f}]")
    return counts


def chair_checks(checks, chairs):
    """Counts in the matched comparison with the chairs add up, and B1's reading follows its rule."""
    dev = chairs["development"]
    eligible, work = dev["eligibility"], dev["workload"]
    left_out = sum(eligible["left_out_papers"].values())
    checks.add("chair comparison: eligible + left out = 2026 development papers",
               eligible["eligible_papers"] + left_out == eligible["papers_in_2026_committee_years"],
               f"{eligible['eligible_papers']} + {left_out} = {eligible['papers_in_2026_committee_years']}")
    checks.add("chair comparison: three cases per panel", eligible["cases"]["part_b"] == 3 * eligible["panels"],
               f"{eligible['cases']['part_b']} cases, {eligible['panels']} panels")
    checks.add("chair comparison: two chairs read every paper twice",
               work["chair_readings_two_chairs"] == 2 * eligible["eligible_papers"]
               and work["chair_readings_one_chair_plus_model"] == eligible["eligible_papers"],
               f"{work['chair_readings_two_chairs']} and {work['chair_readings_one_chair_plus_model']} readings")
    cases = eligible["cases"]["part_a"]
    counts = {}
    for arm in ("one chair", "M4"):
        count, whole = whole_count(dev["part_a"]["arms"][arm]["hit_top_40"]["mean"], cases)
        counts[arm] = count
        checks.add(f"chair comparison: {arm} reading list held the other chairs' best paper", whole,
                   f"{count} of {cases} cases")
    checks.add("chair comparison: readings saved = two-chair readings - one-chair-plus-model readings",
               work["chair_readings_saved_by_the_proxy"]
               == work["chair_readings_two_chairs"] - work["chair_readings_one_chair_plus_model"],
               f"{work['chair_readings_saved_by_the_proxy']} saved")
    for split in ("development", "final_test_2026"):
        part_of = chairs[split]
        for part in ("part_a", "part_b"):
            for pair, entry in part_of[part]["reading_list_discordant_cases"].items():
                # Every committee-year has three cases, so the mean of committee-year means is the case mean,
                # and a paired difference in hit rate is (first hits only - second hits only) / cases.
                checks.add(f"chair comparison, {split}: '{pair}' reading-list difference from discordant cases",
                           abs((entry["first_hits_second_misses"] - entry["second_hits_first_misses"])
                               / entry["cases"] - part_of[part]["differences"][pair]["hit_top_40"]["mean"])
                           <= DISCORDANT / entry["cases"] + ROUNDING,
                           f"({entry['first_hits_second_misses']:g} - {entry['second_hits_first_misses']:g}) / "
                           f"{entry['cases']}, recorded {part_of[part]['differences'][pair]['hit_top_40']['mean']:.4f}")
        b1 = part_of["contrasts"]["B1"]
        for model, interval, recorded in (("M4", "interval", "reading"), ("M1", "m1_interval", "m1_reading")):
            reading = non_inferiority(b1[interval], b1["margin"])
            checks.add(f"chair comparison, {split}: B1 with {model} reading under the rule fixed before the run",
                       reading == b1[recorded], f"recomputed '{reading}', recorded '{b1[recorded]}'")
    return dict(cases=cases, counts=counts, eligible=eligible, work=work, b1=dev["contrasts"]["B1"],
                contrasts=dev["contrasts"], final_b1=chairs["final_test_2026"]["contrasts"]["B1"],
                discordant=dev["part_a"]["reading_list_discordant_cases"]["M4 - one chair"])


def non_inferiority(interval, margin):
    """The rule written before the run: above the margin, below it, or straddling it."""
    if interval["low"] > margin:
        return "non-inferior in this retrospective proxy"
    return "worse" if interval["high"] < margin else "inconclusive"


def cadence_checks(checks, cadence):
    """The 2026 grade log's counts add up. Gaps are timestamps of logged entries, never reading time."""
    by_chairs = {k: v for k, v in cadence["papers_by_number_of_chairs"].items() if k != "none"}
    events = sum(int(k) * v for k, v in by_chairs.items())
    checks.add("grade log: grade events = sum of papers times their number of chairs", events == cadence["entries"],
               " + ".join(f"{v}x{k}" for k, v in sorted(by_chairs.items())) + f" = {events}, recorded "
               f"{cadence['entries']}")
    papers = sum(cadence["papers_by_number_of_chairs"].values())
    checks.add("grade log: papers by number of chairs add up to the papers", papers == cadence["papers"],
               f"{papers}, recorded {cadence['papers']}")
    checks.add("grade log: one grade event per paper and chair",
               cadence["distinct_paper_chair_pairs"] == cadence["entries"], f"{cadence['entries']} events")
    gaps = cadence["entries"] - cadence["committee_days_by_grader"]
    checks.add("grade log: gaps = events - chair-committee-days (the first event of a day has no gap)",
               gaps == cadence["gaps"] and cadence["naive_timestamps"] == 0,
               f"{cadence['entries']} - {cadence['committee_days_by_grader']} = {gaps}, recorded {cadence['gaps']}")
    spacing = cadence["minutes_between_logged_grade_events"]
    checks.add("grade log: 10th percentile <= median <= 90th percentile",
               spacing["p10"] <= spacing["median"] <= spacing["p90"],
               f"{spacing['p10']:.2f} <= {spacing['median']:.2f} <= {spacing['p90']:.2f} minutes")


def boundary_checks(checks, boundary):
    """The 1,500-word timing's summary follows from its twelve timings, and every text was truncated."""
    seconds, tokens, limit = boundary["seconds"], boundary["full_tokens"], boundary["model_token_limit"]
    checks.add("1,500-word timing: one token count per timing", len(seconds) == len(tokens) > 0,
               f"{len(seconds)} timings, {len(tokens)} token counts")
    checks.close("1,500-word timing: median seconds", median(seconds), boundary["median_seconds"], tolerance=1e-9)
    checks.close("1,500-word timing: worst seconds", max(seconds), boundary["max_seconds"], tolerance=1e-9)
    cut = sum(t > limit for t in tokens)
    checks.add("1,500-word timing: every text longer than the model reads (truncated)", cut == len(tokens),
               f"{cut} of {len(tokens)} over {limit} tokens; {limit / max(tokens):.0%} to {limit / min(tokens):.0%} read")
    cold = boundary["model_load_seconds"] + boundary["median_seconds"]
    checks.add("1,500-word timing: a cold start (load + one paper) is over the 10 s target", cold > SPEED_TARGET,
               f"{boundary['model_load_seconds']:.2f} + {boundary['median_seconds']:.2f} = {cold:.2f} s; the "
               "documents must not claim the target holds cold")
    return dict(median=boundary["median_seconds"], worst=boundary["max_seconds"],
                load=boundary["model_load_seconds"])


def document_checks(checks, root, confirmation, final, counts, wins, chairs, cadence, boundary):
    """Each document quotes its records' values as stored. These checks read results; they recompute nothing."""
    texts = {name: " ".join((Path(root) / name).read_text(encoding="utf-8").split())
             for name in (README, DECISION, CHAIRS_README)}
    m1_final, m1_n = counts[("final_test", "M1")]
    contrasts = chairs["contrasts"]
    every = (README, DECISION, CHAIRS_README)
    claims = [
        ((README,), "M4 final-test Spearman", interval_text(confirmation["spearman"]["M4"]["all"])),
        ((README,), "M1 final-test Spearman", interval_text(confirmation["spearman"]["M1"]["all"])),
        ((README,), "length final-test Spearman", interval_text(final["spearman"][LENGTH]["all"])),
        ((README,), "M4 - M1 on the final test",
         interval_text(confirmation["differences"]["M4 - M1"]["all"], sign=True)),
        ((README,), "M4 ahead count", f"{wins['ahead']} of the {wins['committee_years']} committee-years"),
        ((README,), "final-test shortlist count", f"{m1_final} of {m1_n} held, the same as length"),
        ((README,), "chair comparison reading-list count",
         f"held the other chairs' best paper in {chairs['counts']['M4']} of {chairs['cases']} cases"),
        ((README,), "chair comparison readings",
         f"{chairs['work']['chair_readings_two_chairs']} under two chairs, "
         f"{chairs['work']['chair_readings_one_chair_plus_model']}"),
        (every, "B1, the primary contrast", interval_text(chairs["b1"]["interval"], sign=True)),
        (every, "B1 with M1", interval_text(chairs["b1"]["m1_interval"], sign=True)),
        (every, "B1 on the final test", interval_text(chairs["final_b1"]["interval"], sign=True)),
        (every, "A1 Spearman", interval_text(contrasts["A1"]["spearman"], sign=True)),
        (every, "B2", interval_text(contrasts["B2"]["spearman"], sign=True)),
        ((DECISION, CHAIRS_README), "A1 discordant cases",
         f"{chairs['discordant']['first_hits_second_misses']:g} / {chairs['discordant']['second_hits_first_misses']:g}"),
        (every, "grade events", f"{cadence['entries']:,} grade events"),
        (every, "chairs in the grade log", f"{cadence['distinct_chairs']} chairs"),
        (every, "median gap between logged grade events",
         f"{cadence['minutes_between_logged_grade_events']['median']:.2f} minutes"),
        (every, "1,500-word median", f"{boundary['median']:.2f} s"),
        (every, "1,500-word worst case", f"{boundary['worst']:.2f} s"),
        (every, "1,500-word model load", f"{boundary['load']:.2f} s"),
    ]
    for documents, name, claim in claims:
        for document in documents:
            checks.add(f"{document} quotes {name}", claim in texts[document], f"'{claim}'", kind=QUOTED)


def run(root=ROOT):
    confirmation, final, awards, chairs, cadence, boundary = (
        load(root, name) for name in (CONFIRMATION, FINAL, AWARDS, CHAIRS, CADENCE, BOUNDARY))
    checks = Checks()
    wins = spearman_checks(checks, confirmation, final)
    counts = shortlist_checks(checks, awards)
    chair_summary = chair_checks(checks, chairs)
    cadence_checks(checks, cadence)
    timing = boundary_checks(checks, boundary)
    document_checks(checks, root, confirmation, final, counts, wins, chair_summary, cadence, timing)
    return checks


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(ROOT), help="repository folder (default: this script's repository)")
    args = parser.parse_args(argv)
    checks = run(args.root)
    for name, ok, detail in checks.rows:
        print(f"{'ok  ' if ok else 'FAIL'}  [{checks.kinds[name]}] {name}: {detail}")
    print("\nNot checked here (and why):")
    for line in NOT_CHECKED:
        print(f"  - {line}")
    print(f"\n{checks.count(RECOMPUTED)} recomputed from lower-level records; {checks.count(QUOTED)} quoted "
          "(a recorded result found in a document as stored; the record itself is not re-derived).")
    passed = len(checks.rows) - len(checks.failed)
    print(f"\n{len(checks.rows)} checks: {passed} passed, {len(checks.failed)} failed.")
    return 1 if checks.failed else 0


if __name__ == "__main__":
    sys.exit(main())
