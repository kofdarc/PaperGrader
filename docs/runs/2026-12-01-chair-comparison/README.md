# Chairs against the model on matched 2026 panels (1 December 2026)

**Question.** On the same papers, judged by the same independent chairs, how does the tool's model
compare with one chair, and with the two-chair decision? This is the matched human comparison the
two-year study lacked, and a retrospective stand-in for the Stage 1 rule "panel with the model replacing
one grader, minus all-human panel" in [the decision case](../../decision_case.md#4-pilot-plan-for-the-next-conference).

**Short answer.** In 16 development committee-years of 2026 (473 papers, 48 matched cases):

- **Model against one chair** (judged by the other two chairs): M4 orders the papers a little more like
  the other two chairs than one chair does (Spearman 0.663 against 0.607, paired +0.055 [0.008, 0.109]).
  For the award reading list there is no difference: both top-40% lists hold the other chairs' best paper
  in 44 of 48 cases (0.917), and on the same cases each misses 3 where the other hits.
- **One chair plus the model against two chairs** (judged by a third, reserved chair, the primary
  contrast fixed in advance): +0.006 [-0.017, 0.031]. The lower bound is above the -0.05 margin, so
  the reading is **"non-inferior in this retrospective proxy"**. On the reading list both hold the
  reserved chair's best paper in 0.927 of cases, with 2 discordant cases each way.
- **Workload, in counts only.** The two-chair decision takes 946 chair readings of these 473 papers;
  the one-chair-plus-model proxy takes 473. **No hours are given**: minutes per reading were never
  measured. The award reading list is 196 of the 473 papers (41%). The 2026 grade log shows how the
  work is spread (703 papers, 1,980 grade events, 68 chairs) but not how long a reading takes; see
  [Workload and cadence](#workload-and-cadence-measured-from-the-2026-grade-log).

**What this is not.** It is not a test of a policy. No chair read papers in the model's order, no chair
saw a model score, nobody's reading time was measured, and no chair, delegate or secretariat member was
asked or observed for this check. It does not meet the Stage 1 rule, which needs the frozen model on an
untouched conference. It does not change the recommendation: the tool stays a second opinion that
replaces no grade.

Every comparison number is in [`chair_comparison.json`](chair_comparison.json), made by
`python pooled_chair_comparison.py` (about 20 seconds, local only, needs the private files). The rules
were written before the script existed: `WORK_LOG.md`, 1 December 2026, "Chairs against the model on
matched 2026 panels". Intervals are 95%, bootstrap over committee families (2,000 resamples, seed
20261126), paired for differences. Numbers here are the stored 4-decimal values rounded half up to 3
decimals. The output holds aggregates only: no paper, grader, delegate or committee names or IDs.

**Correction (1 December 2026).** The first run split some exact ties in the *one chair + model* and
*two chairs + model* orders: it rounded each rank to a percentile before adding them, so two papers with
the same rank sum could end up a hair apart. `assisted()` now adds the ranks first and divides once,
and `test_pooled_chair_comparison.py` has a regression test for it. Rerunning moved only the Spearman
values of the assisted arms, by at most 0.002: B1 went from +0.005 [-0.016, 0.029] to +0.006 [-0.017,
0.031] (final test +0.032 to +0.033). No reading-list rate, reading position or reading under a rule
changed. An independent reimplementation, written separately from the private data, gives the same
corrected B1 and A1 reading-list values, in development and on the final test.

## How it was matched

- **Eligible papers.** 2026 development papers in the study with exactly three usable grade rows (rows
  filtered as in the awards analysis). 473 of the 602; the other 129 had fewer than three and are left
  out. No development paper had four or more.
- **Panels.** The papers graded by one exact set of three chairs in one committee-year, at least 5
  papers. 16 panels, one per committee-year, 9 to 45 papers (median 28.5), 16 families.
- **Cases.** Each of the three chairs of a panel in turn: 48 cases. No case was dropped for a constant
  target.
- **Model scores, all held out.** M4 (the tool's ranking model): its saved scores from the five family
  folds, one training run. M1 (the fallback): refitted on the same five folds, checked fold by fold. The
  papers of a case were never in the training of the model that scored them. M1 here is the study's
  fold model, not the deployed file (which was refitted on all 1,231 papers).
- **Outcomes.** Spearman with the target; *reading-list hit*: the target's best paper is in the arm's
  top 40% (ties at the edge count as the chance of a hit); *reading position*: how many papers a reader
  following the arm's order reads, on average, before reaching the target's best paper (lower is
  better).
- **Fair, paired comparisons.** Every arm is scored on the same cases against the same target, and
  differences are paired case by case. For the reading list the JSON also stores the *discordant*
  cases (one arm's list holds the best paper and the other's does not); the paired difference in hit
  rate is their difference divided by 48, which the public checker recomputes.

## Part A: one chair against the model, judged by the same remaining chairs

Target: the mean of the panel's other two chairs.

| Arm (48 cases, 16 committee-years) | Spearman | Best paper on the top-40% list | Papers read to reach the best paper |
| --- | --- | --- | --- |
| One chair (own totals) | 0.607 [0.559, 0.655] | 0.917 [0.833, 0.990] | 5.3 [3.4, 7.5] |
| M4, the tool's model | 0.663 [0.618, 0.704] | 0.917 [0.813, 1.000] | 4.8 [3.3, 6.5] |
| M1, the fallback | 0.617 [0.559, 0.674] | 0.896 [0.750, 1.000] | 5.2 [3.4, 7.5] |
| Length only | 0.481 [0.413, 0.551] | 0.729 [0.542, 0.896] | 8.6 [6.1, 11.6] |
| Random order (expected) | 0 | 0.422 | 15.2 |

| Paired difference | Spearman | Top-40% hit | Papers read | Discordant hits (first / second) |
| --- | --- | --- | --- | --- |
| **A1** M4 − one chair | +0.055 [0.008, 0.109] | 0.000 [-0.104, 0.083] | -0.5 [-2.4, 1.3] | 3 / 3 |
| M1 − one chair | +0.010 [-0.043, 0.063] | -0.021 [-0.177, 0.083] | -0.1 [-2.4, 2.4] | 3 / 4 |
| M4 − M1 | +0.046 [-0.004, 0.095] | +0.021 [0.000, 0.063] | -0.4 [-1.5, 0.7] | 1 / 0 |
| M4 − length | +0.181 [0.114, 0.250] | +0.188 [0.063, 0.333] | -3.8 [-5.8, -2.1] | 10 / 1 |

- M4 is ahead of one chair on Spearman on average, but committee-years split 8 ahead and 8 behind;
  the mean gain comes from the size of the wins, not their number.
- **A1, the shortlist, is level**: 3 cases where M4's list holds the best paper and the chair's does
  not, and 3 the other way, so the paired difference is exactly 0. A top-40% list from either is about
  as useful to the chairs. A1 was fixed in advance as reported, with no rule.
- Length is clearly worse than both, as in every earlier comparison.

## Part B: the two-chair decision against model-assisted priority (retrospective proxy)

Target: the reserved chair's own totals, a label no arm uses. *One chair + model* is the equal-weight
average of one remaining chair's within-panel rank and the model's rank (no tuning), averaged over which
of the two remaining chairs is kept.

| Arm (48 cases) | Spearman | Best paper on the top-40% list | Papers read to reach the best paper |
| --- | --- | --- | --- |
| Two chairs (the status-quo proxy) | 0.607 [0.559, 0.655] | 0.927 [0.865, 0.979] | 5.7 [3.9, 7.5] |
| One chair + M4 | 0.613 [0.572, 0.657] | 0.927 [0.854, 0.990] | 5.2 [3.6, 6.9] |
| One chair + M1 | 0.593 [0.545, 0.644] | 0.865 [0.792, 0.938] | 5.4 [3.8, 7.2] |
| Two chairs + M4 | 0.648 [0.610, 0.687] | 0.896 [0.813, 0.958] | 4.7 [3.4, 6.1] |
| Two chairs + M1 | 0.633 [0.592, 0.676] | 0.875 [0.792, 0.938] | 5.0 [3.5, 6.6] |
| M4 alone | 0.580 [0.536, 0.621] | 0.917 [0.854, 0.979] | 5.0 [3.6, 6.8] |
| M1 alone | 0.541 [0.486, 0.597] | 0.875 [0.792, 0.938] | 5.6 [4.1, 7.2] |
| One chair alone | 0.524 [0.472, 0.577] | 0.841 [0.758, 0.922] | 6.7 [4.7, 8.8] |
| Random order (expected) | 0 | 0.462 | 14.4 |

| Paired difference (rule) | Spearman | Top-40% hit | Papers read | Discordant hits (first / second) |
| --- | --- | --- | --- | --- |
| **B1** one chair + M4 − two chairs (primary, margin -0.05) | **+0.006 [-0.017, 0.031]** | 0.000 [-0.042, 0.042] | -0.5 [-1.3, 0.2] | 2 / 2 |
| one chair + M1 − two chairs | -0.014 [-0.047, 0.019] | -0.063 [-0.125, 0.000] | -0.3 [-1.1, 0.6] | 1.8 / 4.8 |
| **B2** two chairs + M4 − two chairs | +0.041 [0.022, 0.062] | -0.031 [-0.104, 0.021] | -1.0 [-1.8, -0.3] | 1.5 / 3 |
| two chairs + M1 − two chairs | +0.026 [0.002, 0.053] | -0.052 [-0.115, 0.000] | -0.7 [-1.3, 0.0] | 1 / 3.5 |
| **B3** M4 alone − two chairs | -0.028 [-0.067, 0.015] | -0.010 [-0.083, 0.063] | -0.7 [-2.1, 0.7] | 2.5 / 3 |
| M1 alone − two chairs | -0.066 [-0.114, -0.017] | -0.052 [-0.135, 0.031] | -0.1 [-1.3, 1.2] | 3 / 5.5 |
| one chair − two chairs (what a second chair adds) | -0.083 [-0.105, -0.062] | -0.086 [-0.156, -0.026] | +1.0 [0.5, 1.6] | 0.9 / 5 |
| one chair + M4 − one chair (what M4 adds to one chair) | +0.090 [0.071, 0.108] | +0.086 [0.031, 0.154] | -1.6 [-2.3, -0.8] | 5.2 / 1.1 |

Fractional discordant counts come from ties at the list's edge, counted as the chance of a hit.

- **B1.** Replacing one of two chairs by M4 leaves agreement with an independent third chair where it
  was: +0.006, committee-years split 8 and 8, reading-list hits 2 against 2 discordant cases. The
  lower bound, -0.017, is above the -0.05 margin fixed in advance. With M1 instead of M4 the lower bound
  (-0.047) only just clears it, and the reading list loses 0.063 [-0.125, 0.000].
- **B2.** Adding M4 to two chairs raises agreement with the third chair (+0.041 [0.022, 0.062], 15 of 16
  committee-years ahead) and brings the best paper about one paper earlier in the reading order, but does
  not improve the reading list (-0.031 [-0.104, 0.021]).
- **B3.** M4 alone is close to two chairs but below on average (-0.028 [-0.067, 0.015]); M1 alone is
  clearly below (-0.066 [-0.114, -0.017]).
- M4 adds about as much to one chair (+0.090) as a second chair does (+0.083).

## Workload and cadence (measured from the 2026 grade log)

[`workload_cadence.json`](workload_cadence.json), made by `python workload_cadence.py >
docs/runs/2026-12-01-chair-comparison/workload_cadence.json` (needs the private grade export; prints
aggregates only). It matches an independent audit of the same log.

- **Who grades how much.** The 703 retained 2026 papers received 1,980 grade events (one per paper and
  chair) from 68 chairs: 538 papers had 3 chairs, 138 had 2, 21 had 4 and 6 had 1. A chair entered
  between 9 and 45 grades (median 28).
- **How the events are spaced.** Within the same chair, committee and Beirut calendar day there are
  1,798 gaps between consecutive grade events (1,980 events minus the 182 chair-committee-days, whose
  first event has no gap before it). Median 5.15 minutes; 10th to 90th percentile 1.23 to 33.17 minutes.
- **What the gaps are not.** They are the spacing of logged submission timestamps, not reading time. A
  short gap can be marks entered in a batch for papers read earlier; a long one can include breaks,
  debate or other work. So *t*, the minutes a reading takes, stays **TO MEASURE**, and no hours saved
  are claimed from this log.

## Speed and coverage at the proposal's 1,500-word limit

The team's proposal poster set local CPU inference under 10 s for papers of up to 1,500 words. It is a
proposal, not a requirement anyone approved. The 819 real 2026 papers timed earlier run well inside it
(longest 949 words). To check the limit itself, [`boundary-result.json`](boundary-result.json) times the
tested M4 weights on 12 synthetic 1,500-word texts (sample paragraphs repeated; 6 CPU threads; tokenizer,
truncation and forward pass, model inference only; the one-off timing script is not in the repository):

- **Warm** (model already loaded): median 1.12 s, worst 1.31 s per text. Inside the 10 s target.
- **Cold**: loading the model took 9.69 s on its own here (5.9 s in the earlier 819-paper run, under
  other machine conditions), so load plus the first paper is about 11 s, **over** the 10 s target. The
  target holds per paper once the model is loaded, which the tool and the API do once per run or server.
- **Truncation.** 1,500 words came to 1,675 to 1,716 tokens and M4 reads at most 1,024, so about 60%
  of such a paper is read and the rest is cut. Speed at 1,500 words does not mean the whole paper
  counts: the rank of a 1,500-word paper rests on its first ~60%.
- These are synthetic texts on one machine: latency only, nothing about ranking quality.

## What it means for the reading list and the chairs' workload

- **The reading list.** Whether it comes from one chair, two chairs or M4, the top 40% holds an
  independent chair's best paper in about 92% of cases; M1's list is a little lower (0.875 to 0.896).
  This agrees with the earlier award analysis (94% [84, 100] for M1 against the full-panel best) and
  with its warning: a 40% list is a list to read first, not a pick.
- **The reading order.** Following M4's order, a reader meets the target's best paper after about 5
  papers of a median panel of 28.5; one chair's order, about 5 to 7; length, about 9; a random order,
  about 15. These are positions in a list, not minutes.
- **Readings, not hours.** For these 473 papers: 946 chair readings under two chairs, 473 under one
  chair plus the model, and a 196-paper reading list. Turning readings into hours needs *t*, the minutes
  per reading, which is **TO MEASURE** (the grade log's 5.15-minute median gap is not *t*); so is *B*,
  the extra readings a dais can do.

## Final-test check (2026 test committee-years, already opened)

Only 2 committee-years (2 families, 64 eligible papers, 6 cases) have an exact three-chair panel; 21
papers had four or more usable rows, 15 had fewer than three and 1 was in a panel of fewer than 5.

| Final test (6 cases, 2 families) | Spearman | Best paper on the top-40% list |
| --- | --- | --- |
| A1 M4 − one chair | +0.061 [0.054, 0.068] | 0.000 (all 6 held by both) |
| **B1** one chair + M4 − two chairs | +0.033 [0.028, 0.038] | 0.000 (all 6 held by both) |
| B1 with M1 | +0.004 [-0.001, 0.009] | 0.000 |
| B2 two chairs + M4 − two chairs | +0.043 [0.036, 0.050] | 0.000 |
| B3 M4 alone − two chairs | +0.000 [-0.012, 0.013] | 0.000 |

One chair, two chairs, M4 and M1 each held the best paper on the top-40% list in all 6 cases (length in
5 of 6). A bootstrap over two families gives intervals that look narrow only because there are two
families to resample; they mean nothing. These numbers neither support nor weaken the development
result.

## Limits

- **16 committee-years.** One committee-year moves a rate by about 6 points.
- **One chair as the target (Part B)** is a noisy label; the two-chair target of Part A is less noisy
  but uses chairs the arms share a committee with.
- **M4 is one training run, scored on one repeat of the folds.** M1 is shown beside it.
- **No time, behaviour or stakeholder evidence.** Nothing here measures reading minutes, a real reading
  order, how chairs would use a model order, or whether chairs or the secretariat would accept the
  policy. The grade log gives timestamps, not reading time. The secretariat has not approved shadow mode.
- **2025 cannot be used:** it has no per-grader marks.
- **The final test was already opened** and covers 2 committee-years here.
