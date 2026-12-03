# Decision case: recommendation, costs, flag thresholds and pilot plan

> **Who should use it:** the chairs of one committee, as a second opinion that orders their own
> committee's papers for attention; every paper is still read and graded by them, and awards stay theirs.
> **Under which conditions:** a whole committee at once, delegates who do not know what the tool
> rewards, a person checking flagged, PDF-text and permanent-member papers, and an output that says
> which model ranked. **Withdrawn when:** the frozen model, scored once at the next conference, does
> not beat paper length with an interval entirely above zero (see "Condition that would change the
> decision" and section 4, "Stop rule").

Revised 26 November 2026 (first draft 29 October 2026); the fine-tuned encoder (M4) added 28 November
2026 as a candidate, and later that day made the tool's ranking model, with the ridge (M1) as the
fallback. On 1 December 2026 a matched comparison with the chairs themselves was added (section
2.4), a retrospective proxy on 2026 panels. The verdict is unchanged. This document links the model
results to the decision the AUBMUNC secretariat would actually make.

**Where the numbers come from.** The first draft rested on an earlier study: 692 papers from 2026
only, on a prepared dataset (reviewed section splits, grader-corrected labels) that is not in this
repository. This revision rests on the two-year study of 26 November 2026: 1,231 papers from 2025 and
2026, one automatic pipeline, whole committee families held out. Every new number below comes from the
files in [docs/runs/2026-11-26-pooled-strategy/](runs/2026-11-26-pooled-strategy/README.md)
(`development_results.json`, `final_test_results.json`, `error_analysis.json`, `padding.json`,
`timing.json`). A number that still comes from the earlier study is marked **(earlier study, not
comparable)**: its papers, labels and test design differ, so it cannot be set beside the new ones.
Quantities marked **TO MEASURE** are not known yet and are kept as named parameters, not guessed.

Agreement is the Spearman rank correlation between the model's order and the human score inside each
committee-year, averaged over committee-years. Brackets are 95% intervals from a bootstrap over
committee families.

## Recommendation

**Approve with changes.**

- **What is approved.** The tool may be used as a **second opinion**. It ranks with the fine-tuned
  text encoder (M4, the exact weight file scored on the final test, checked by its SHA-256) when that
  file is on the machine, and with the ridge on 15 surface features (M1, `models/pooled_surface.json`)
  otherwise; every output says which model ranked and, on a fallback, why. Criterion ranks always
  come from the ridge. The tool orders each committee's papers for the chairs' attention,
  shows a likely rank range, lists failed format checks and unreadable files, and flags papers where it
  and the dais disagree, so the chairs look at those papers again. It also marks the top 40% of each
  committee as an **award reading list**: the papers the chairs read first for awards. Every paper is
  still read and graded by the chairs, and the dais's grades are the grades. The tool's report, CSV and
  ranking page show no grade; a rank placed on the usual grade scale is shown only when asked for
  (`--scale-position`) and is labelled as not a predicted grade.
- **What is not approved.** Replacing a human grade, setting any grade, choosing award winners or
  treating the model's top 3 as an award pick, comparing papers across committees, ranking a single
  paper, or any use that delegates know about in advance.
- **Reason.** On committees it never saw, the ridge orders papers clearly better than paper length
  alone: +0.145 [0.106, 0.192] Spearman in development (0.585 against 0.440), and the final test agrees
  (M1 0.607 [0.487, 0.704] against 0.491 [0.383, 0.582] for length). The encoder is better on the
  evidence so far: +0.067 [0.021, 0.109] over the ridge in development, and +0.041 [-0.012, 0.070] on
  the one final-test confirmation, an interval that includes zero, from one training run. That is
  enough to direct the chairs' attention, but not enough to stand in for them, because of the evidence
  against it:
  - **It can be gamed, less with the encoder but still.** With the encoder (development papers, the
    team's own attacks): filler lowers a paper's rank (100 words: -10.9 [-12.8, -9.1] percentile
    points), but keyword stuffing written as distinct sentences still lifts it 35.0 [32.5, 37.5] and
    repeating the resolutions 17.1 [15.6, 18.7]; the mean gain over eight manipulations is 5.4 [4.2,
    6.6] against the ridge's 31.2 [30.3, 32.1] on the same papers. With the ridge (the fallback):
    100 words of generic filler lift a paper by 25.5 percentile points [24.3,
    26.7] in its committee; about 100 words of keyword stuffing lift it by 47.3 [46.7, 47.9] and move
    91% of the papers outside the top 3 into it. No manipulation ever lowered a rank. A padding guard
    now flags such papers for the chairs (`padding_guard.json`, held-out families, 10% review budget):
    98.5% [97.8, 99.1] of papers with 100 words of filler, all papers with keyword stuffing, 99.9% with
    the resolutions pasted twice, but only 57.1% [52.6, 61.0] with ten fake references, at the cost
    of flagging 9.1% [7.0, 11.6] of unmodified papers. It flags; it does not undo the rank gain. The
    filler and keyword rates rest on the test text repeating a sentence: in a post-hoc test with
    distinct sentences (`padding_guard_posthoc.json`), filler was flagged on only 31.9% [27.4, 36.2]
    of papers, leaving about 19.0 [17.8, 20.2] of its 27.9 percentile points undetected.
  - **Its ranks are loose.** For the ridge, the likely rank range holds the human place for 85% of papers [82, 88],
    but to do so it covers 60% of the committee [57, 63], about 20 places in a committee of 31. The
    typical miss is 20.0 percentile points [18.5, 21.4]; a random order misses by about 33.
  - **It cannot name an award winner, and neither can one chair alone.** The ridge's top 3 held the
    human best paper in 52% of development committee-years [35, 67]; one chair's top 3, checked against
    the other chairs, in 51% [32, 71]. It can cut the award reading: the ridge's top 40% of a committee
    held the best paper in 94% [84, 100] of development committee-years (length 74%, one chair 92%),
    and the encoder's top 40%, on its own out-of-fold scores (one repeat of the folds), also 94% [84,
    100] (`models/encoder_m4.json`). The final
    test, with nine committee-years (7 of 9 held, the same as length), neither confirms nor
    contradicts this, and it cannot be confirmed on untouched data until the next conference
    (`awards.md`). Awards remain the chairs' decision.
  - **It favours long papers.** Under the ridge, the longest third of each committee is ranked 11.1
    percentile points too high [8.9, 13.3] and the shortest third 8.3 too low [6.2, 10.4]; the encoder
    over-ranks the longest third about half as much (6.1 [4.2, 7.8] against 11.2 [9.0, 13.4] rank
    points on the same development folds). Of the 20 most over-ranked
    papers, 15 are long and all 20 have a human score in the bottom third.
- **Condition that would change the decision.** If the frozen model, scored once on the next
  conference (section 4), does not beat length with an interval entirely above zero, the decision
  becomes **reject**: a second opinion that is no better than counting words is not worth the chairs'
  attention.
- **The ranking model: the fine-tuned text encoder (M4), with the ridge as fallback.** A pretrained
  encoder (`microsoft/deberta-v3-small`) trained further on these papers with a pairwise loss inside
  each committee-year ([run folder](runs/2026-11-27-finetuned-encoder/README.md)). In development it
  beat M1 by +0.067 [0.021, 0.109] (0.648 against 0.582 on the same folds) and was much harder to pad:
  mean gain over eight manipulations 5.4 [4.2, 6.6] percentile points against 31.2 [30.3, 32.1], with
  filler lowering a paper's rank instead of raising it; keyword stuffing in distinct sentences still
  lifted it by 35.0 [32.5, 37.5]. Scored once on the final test, it gave 0.648 [0.507, 0.760] against
  M1's 0.607 [0.487, 0.704], a paired difference of +0.041 [-0.012, 0.070]: positive, but the interval
  includes zero. It is one training run with one seed, its padding result rests on development papers
  and the team's own attacks, its weights cannot be read, and it adds a 568 MB weight file kept outside
  git, PyTorch, and a GPU for retraining. The first decision on 28 November kept M1 for these reasons.
  It was reversed the same day when the team asked for the tool to use the more accurate model (the
  work log keeps the team's own words). For the switch: M4 is ahead wherever it was measured, filler
  lowers a paper's rank under it instead of raising it, it leans on length about half as much, and it
  is fast enough on a CPU. Against it: the reasons above, which still hold. The tool now ranks with M4 when the tested file (SHA-256
  `86f6184096a17063e5bed8146f00ccddce76ffe7884c45bc9b961561f0199ab6`) is present, and falls back to M1
  when it is missing, changed, or cannot be loaded (`encoder_rank.py`; the reasons on both sides are in
  the [run folder](runs/2026-11-27-finetuned-encoder/README.md#decision-reversed-28-november-2026)).
  What still restricts its use: the restriction on use where delegates know what the tool rewards
  stays, because keywords in fresh sentences still lift a paper about 35 percentile points under M4;
  the final-test gain is not settled; and the next conference is the first untouched test of M4 as the
  tool's model (section 4).

## 1. The decision

At each conference, every position paper is graded by two to four chairs, and each committee's papers
are ranked to grade them and to choose awards. The first draft asked:

> For a paper that would normally receive a third human grade, can the model replace that third
> grade? Papers the model is unsure about, or where graders disagree, still go to a human.

**Today's evidence does not answer that question.** The two-year study compares the model with paper
length, not with a single human grader, because 2025 has one published score per paper and no
per-grader marks. Since 1 December 2026 there is a matched model-versus-chair comparison on the 2026
panels with three chairs (section 2.4): replacing one of two chairs by the model left agreement with a
third, reserved chair unchanged (+0.006 [-0.017, 0.031]). It is a retrospective proxy on 16
committee-years: no chair read in the model's order, no time was measured, and it uses the model
scored on held-out folds, not the frozen model on an untouched conference. It points the same way as
the earlier study (section 2.3) but does not answer the question either. The question the evidence
does support is narrower:

> Does the model order an unseen committee's papers well enough to tell the chairs where to look
> first and which papers to read again?

The answer is yes, within the limits in the Recommendation. Replacing a grader stays the question for
the next conference (section 4, Stage 1).

The model is used **only for ranking within a committee**. Centring within the committee removes the
difference between the years (a classifier tells 2025 from 2026 papers apart from raw features, AUC
0.86, but not after centring, 0.34; `eda.json`), and committee leniency cannot be separated from topic.
The model must never assign an absolute grade or compare papers across committees.

## 2. What it is worth

### 2.1 Grading time

The saving only exists if the model replaces a human grade, which this revision does **not**
recommend yet. The formula is kept so that Stage 2 can use it:

Hours saved = *N*<sub>3</sub> · (1 − *f*) · *t* / 60, where:

- *N*<sub>3</sub> = **papers that would get a third human grade at the conference — TO MEASURE** for
  the next conference. For scale: of the 602 development papers from 2026, 473 had three usable grades,
  126 had two and 3 had one (`error_analysis.json`). Across all 703 retained 2026 papers (development
  and final test), the grade log holds 1,980 grade events by 68 chairs: 538 papers with three chairs,
  21 with four, 138 with two and 6 with one; a chair entered 9 to 45 grades, median 28
  ([`workload_cadence.json`](runs/2026-12-01-chair-comparison/workload_cadence.json), measured). The
  earlier study counted 549 papers with three or more grades out of 692 and 1,961 grades in all
  **(earlier study, not comparable)**.
- *t* = **minutes a chair spends grading one paper — TO MEASURE.** Ask chairs from the 2026
  conference, or time a sample of papers during the next one. The grade log does not give *t*:
  consecutive grade events by one chair in one committee on one day are a median of 5.15 minutes apart
  (10th to 90th percentile 1.23 to 33.17, 1,798 gaps), but those are the times marks were logged. A short
  gap can be marks entered in a batch for papers read earlier, a long one can hold breaks or debate, so
  the spacing is neither a lower nor an upper bound on reading time.
- *f* = share of those papers sent back to a third human by the flags (section 3).

The first draft gave an example: *t* = 20 min and *f* = 0.2 with 549 papers gives about 146
chair-hours. **That example only illustrates the formula; it is not a measured value**, and its 549 is
from the earlier study.

The policy would not apply to papers with only two graders. There, the model would replace half of the
human evidence, and no analysis covers that case.

What can be counted without *t*: on the 473 development papers of 2026 with exactly three chairs,
a two-chair decision takes 946 chair readings and one chair plus the model 473 (section 2.4). That is
*N* times one reading, not hours, and it assumes the replacement this revision does not recommend.

### 2.2 What a wrong ranking costs

Ranking errors do not all cost the same:

| Error | Consequence | Relative cost |
| --- | --- | --- |
| A deserving paper misses an award, or an undeserving one wins | Visible unfairness to a delegate; reputational cost to the conference | High |
| A long, weak paper is placed high, or a short, strong one low | The chairs' attention goes to the wrong papers; harmful only if the order is trusted | Medium |
| A paper's place moves within the middle of the ranking | Small change with limited consequences | Low |
| A paper is flagged for review that did not need it | One extra reading (*t* minutes) | Low, and known |

Mean within-committee Spearman treats every rank equally, so it understates errors at the top. The
two-year study therefore also reports awards measures (`error_analysis.json`, committee-years with at
least six papers):

| Measure | Model (M1) | Length only | Model − length | Chance |
| --- | ---: | ---: | --- | ---: |
| Development: human best paper in the model's top 3 | 0.52 | 0.35 | +0.16 [0.03, 0.32] | 0.11 |
| Development: share of the human top 3 in the model's top 3 | 0.40 | 0.20 | +0.20 [0.10, 0.29] | 0.11 |
| Final test: human best paper in the model's top 3 | 0.44 | 0.44 | 0.00 [-0.27, 0.38] | 0.12 |
| Final test: share of the human top 3 in the model's top 3 | 0.37 | 0.30 | +0.07 [-0.08, 0.21] | 0.12 |

- In development the model finds the best papers more often than length. On the final test it does
  not: nine committee-years give intervals too wide to separate the two, and the point estimate for the
  best paper is no gain at all.
- Even in development the top 3 misses the human best paper in about half of the committees.
- A later analysis with rules fixed in advance (`docs/runs/2026-11-26-pooled-strategy/awards.md`)
  sized the list instead. One chair alone does no better at a top 3: 51% [32, 71] against the other
  chairs' best. The model's top 40% held the best paper in 94% [84, 100] of development
  committee-years (length 74% [59, 88]), the smallest share whose lower bound reaches 0.80 (rule R8).
  The MiniLM blend was not better at the top of the list (R7), so M1 stays. On the final test the
  top 40% held it in 7 of 9 committee-years, the same as length; nine committee-years neither confirm
  nor contradict the development figure.
- On this evidence the model must not choose award winners. It may mark its top 40% as a reading list
  for the chairs, who decide. Awards stay a dais decision.

**Earlier study (not comparable): model against a single human.** For the deployed model of that
study, on 19 committees, top-*k* agreement with the other graders' mean was 0.18, 0.39 and 0.47 at
*k* = 1, 3 and 5, against 0.19, 0.36 and 0.45 for a single held-out human; replacing one grader of a
panel with the model did not lower top-*k* agreement. One grader picked the same best paper as the
other graders only 19% of the time. The two-year study's counterpart covers only the 2026
committees with three graders per paper, because 2025 has no per-grader marks (`awards.md`, above);
section 2.4 runs it on matched panels, where M4's top 40% and one chair's each held the other chairs'
best paper in 44 of 48 cases. *k*, the number of awards per committee, is still **TO CONFIRM with the
secretariat**. The conference's grading-system document (not in this repository) sets the five rubric
criteria and counts the position paper as 20% of the SG award; that award is a separate decision made
later, and the reading list is only an order for the chairs' reading, not an input to it.

### 2.3 Evidence on ranking quality

**Two-year study.** Mean within-committee Spearman on held-out committee families:

| | Development (960 papers, 31 committee-years, 23 families) | Final test (271 papers, 9 committee-years, 6 families) |
| --- | --- | --- |
| B0, paper length only | 0.440 [0.377, 0.499] | 0.491 [0.383, 0.582] |
| M1, ridge on 15 surface features (the tool's fallback) | 0.585 [0.530, 0.637] | 0.607 [0.487, 0.704] |
| M3, M1 and MiniLM averaged by rank (the study's chosen model) | 0.617 [0.565, 0.668] | 0.638 [0.537, 0.727] |
| Model − length | M1: +0.145 [0.106, 0.192] | M3: +0.147 [0.086, 0.209] |
| M3 − M1 | +0.032 [0.007, 0.059] | +0.031 [0.003, 0.066] |

- The model beats length in development, and the final test agrees. On the final test the results
  file reports the difference for M3 only. Derived on 2 December 2026 from the recorded
  per-committee-year values by `scripts/verify_results.py` (the same paired family bootstrap and seed;
  no model run, no test paper read, so not a new opening of the final test): M1 − B0 = +0.116 [0.021,
  0.199], and for the encoder M4 − B0 = +0.157 [0.064, 0.224]. By year, M1 − B0 is +0.156 [0.037,
  0.235] in 2025 and +0.066 [-0.066, 0.209] in 2026, an interval that includes zero.
- What the model learns carries across years: M1 trained only on the other year beats length by
  +0.134 [0.098, 0.176], and scores 0.574 against 0.580 for a same-year model. Pooling both years does
  no harm and gives no clear gain (+0.005 [-0.012, 0.018]).
- The tool never used M3: M3's gain is small and uncertain, came entirely from the 2026 committees
  on the final test, and needs PyTorch and a 90 MB model. The tool ranked with M1 until 28 November and
  now ranks with M4, with M1 as the fallback (Recommendation).
- The committee matters more than the paper: per committee-year, Spearman runs from 0.12 to 0.85. It is
  higher where human scores are more spread (rho 0.46 [0.14, 0.67]) and lower where many papers share a
  score (rho -0.43 [-0.65, -0.15]).
- The model's big misses are not where graders disagree (rho 0.01 [-0.06, 0.08] between the size of
  the miss and the grader gap, 2026 development papers). Its failures are its own, mostly length.
- The final test is **now used**. The 2026 test committees were also seen in the earlier experiments
  that chose the 15 features, so the test was untouched by this study, not pristine.

**Earlier study (not comparable): model against a single human.** On 19 committees with at least three
graders, one human against the other graders scored 0.607; the deployed model of that study against
the same graders scored 0.626 (+0.018, −0.025 to +0.066); replacing one grader of a three-grader panel
with the model changed panel agreement by −0.005 (−0.026 to +0.017). Human agreement per criterion was
lowest for introduction (0.351) and format (0.300). Until the matched check of section 2.4 these were
the only model-versus-human results, and they come from a different model, dataset and label. The two-year study cannot repeat them on 2025;
the matched 2026 check in section 2.4 is the closest it comes.

### 2.4 Matched comparison with the chairs (1 December 2026, retrospective proxy)

Rules fixed before the first run (`WORK_LOG.md`, 1 December 2026); every number is in
[`chair_comparison.json`](runs/2026-12-01-chair-comparison/chair_comparison.json), explained in the
[run folder](runs/2026-12-01-chair-comparison/README.md). Only 2026 can be used (2025 has no per-grader
marks). Matched cases: development papers graded by exactly three chairs, grouped by their panel of three
(473 papers, 16 committee-years, 16 families); each chair in turn gives one case (48). Model scores are
held out: M4's saved fold scores (one training run) and M1 refitted on the same folds.

| Comparison, on the same papers | Target | Spearman | Best paper on the top-40% list |
| --- | --- | --- | --- |
| One chair | Other two chairs | 0.607 [0.559, 0.655] | 0.917 (44 of 48) |
| M4 (the tool's model) | Other two chairs | 0.663 [0.618, 0.704] | 0.917 (44 of 48) |
| A1: M4 − one chair, paired | | +0.055 [0.008, 0.109] | 0.000 [-0.104, 0.083]; 3 / 3 discordant |
| Two chairs | Reserved third chair | 0.607 [0.559, 0.655] | 0.927 |
| One chair + M4 (equal-weight rank average) | Reserved third chair | 0.613 [0.572, 0.657] | 0.927 |
| B1: one chair + M4 − two chairs (primary, margin -0.05) | | +0.006 [-0.017, 0.031] | 0.000 [-0.042, 0.042]; 2 / 2 discordant |
| B2: two chairs + M4 − two chairs | | +0.041 [0.022, 0.062] | -0.031 [-0.104, 0.021] |
| B3: M4 alone − two chairs | | -0.028 [-0.067, 0.015] | -0.010 [-0.083, 0.063] |
| Same primary contrast with M1 | | -0.014 [-0.047, 0.019] | -0.063 [-0.125, 0.000] |
| Final test, B1 (2 committee-years, 6 cases) | | +0.033 [0.028, 0.038] | 0.000 (all 6 held) |

Every comparison is paired on the same cases and judged by the same chair or chairs. "3 / 3
discordant" means 3 cases where M4's list held the best paper and the chair's did not, and 3 the other
way; the paired difference in hit rate is exactly their difference over 48. The final-test row rests on
two families, so its narrow interval means nothing. The first run split some exact rank ties in the
assisted arms; the corrected run, confirmed by an independent reimplementation, moved B1 from +0.005
to +0.006 and changed no reading-list result or reading.

- **Reading of the primary contrast, fixed in advance:** the lower bound (-0.017) is above -0.05, so
  replacing one of two chairs by M4 is "non-inferior in this retrospective proxy". With M1 the lower
  bound (-0.047) only just clears the margin, and its reading list loses 0.063.
- **Reading list and reading order.** Each arm's top 40% holds an independent chair's best paper in
  about 92% of cases; following M4's order, that paper is reached after about 5 papers of a median panel
  of 28.5 (one chair's order 5 to 7, length 9, a random order 15). Positions in a list, not minutes.
- **Workload counts.** 946 chair readings under two chairs against 473 under one chair plus the model,
  for these papers; a 196-paper reading list. No hours: *t* is TO MEASURE, and the grade log's spacing
  of logged entries (section 2.1) is not *t*.
- **Why it does not change the recommendation.** It is retrospective: no chair read papers in the
  model's order or saw a model score, so it says nothing about how chairs would behave with one. One
  chair as the target is a noisy label. 16 committee-years give intervals about ±0.02 to ±0.05 wide. The
  final test has only 2 such committee-years. Stage 1 (section 4) remains the test that can allow
  replacing a grade; until then the tool replaces none.

## 3. Flag thresholds

`grade.py` raises three flags when the dais's grades are supplied:

| Flag | Current rule | Basis |
| --- | --- | --- |
| Strict/lenient grader | Grader offset on the total ≥ 9 points | Top tenth of 2026 offsets **(earlier study, not comparable)**; not re-derived |
| Grader vs grader | A paper's graders ≥ 28 points apart | Top tenth of 2026 gaps **(earlier study, not comparable)**; not re-derived |
| Model vs consensus | Model and dais consensus ≥ about 15.5 points apart | Twice the typical error of 7.75 points stored in the model: the family-held-out within-committee error on 2026 committees (`error_analysis.json`). The earlier study used 2 × 5.4 = 10.8 **(earlier study, not comparable)** |

Two findings bear on these flags. Because the model's big misses follow length and not grader
disagreement, a model-versus-consensus flag will often point at a long, weak paper or a short, strong
one, that is, at the model's error rather than the dais's. That is still useful as "read this paper
again", but it is not evidence that the dais erred. And the likely rank range that `grade.py` shows,
one typical error either side, covers 60% of a committee.

### 3.1 Choose thresholds from review capacity, not percentiles

The same reasoning as in lecture C4.1 applies: staff can only review a fixed number of cases, so the
threshold should follow from that capacity. Let *B* be the number of extra readings a committee's dais
can do before the grading deadline (**TO MEASURE**: ask the secretariat). Rank papers by flag severity
and send the top *B* for review. The threshold is then wherever the *B*-th paper falls, and the flag
rate *f* in section 2.1 is *B* divided by the number of papers in the committee.

### 3.2 Measure whether flags find real problems (computable from the 2026 grades, not done)

A flag is only useful if flagged papers are more likely to have an unreliable grade. This can be tested
on the 2026 papers with three usable grades (473 of the 602 development papers, plus those in the final
test), without leakage:

1. Hide one grader of each paper. Compute the flags and the consensus from the remaining graders only.
2. Count a flagged paper as a **real problem** when the hidden grade moves the paper's consensus by at
   least *d* points (report *d* = 5 and *d* = 10). The hidden grader plays the part of the extra review
   the flag would trigger.
3. Report, for each flag and threshold, **precision** (share of flagged papers that are real problems),
   **recall**, and the **base rate** (share of all papers that are real problems). A flag is worth its
   review cost only if its precision is clearly above the base rate.
4. Bootstrap by committee family, as in `pooled_eval.py`.

For the strictness flag, also check **stability**: split each grader's papers in half at random, fit
offsets on each half, and correlate the two estimates. If a 9-point offset does not recur in the other
half, the flag reflects noise, not a strict grader, and should be dropped or replaced by a shrunken
estimate. 2025 cannot be used for either test, because it has no per-grader marks.

### 3.3 Decision rule after measurement

Keep a flag only if its precision exceeds the base rate with a committee-bootstrap interval that
excludes zero. Set its threshold so that the expected number of flagged papers per committee does not
exceed *B*. Drop flags that fail either test, and report the failure as a result.

## 4. Pilot plan for the next conference

The pilot follows the course's guidance on testing: define success before collecting data, test on
data never used for model choice, and stage the risk.

**The final test is used.** It was opened once with M3 on 26 November 2026, and the tool's M1 was then
refitted on all 1,231 papers, final test included. Any number from those papers now describes a model
that has seen them or a test that has been read. **The next conference is the next untouched test.**
Nothing may be tuned on it before it is scored.

### Stage 0: offline, now (2025 and 2026 data)

Done:

- **Ranking against length** and **awards measures**: section 2.
- **CPU time**, against the team's proposal poster, which targets local CPU inference under 10 seconds
  for papers of up to 1,500 words (a proposal, not a requirement anyone approved): over 819 papers in the
  24 committee folders of 2026, the deployed path takes a median of 0.15 s, 0.32 s at the 95th
  percentile and 3.5 s at most, with 0.46 GB peak memory (`timing.json`). The emblem check was not
  timed, because its reference bank is not on the machine used. The earlier figure, 0.50 s at the 95th
  percentile with the emblem check, is **(earlier study, not comparable)**: different model, machine
  and stages. With the encoder ranking, see
  `runs/2026-11-27-finetuned-encoder/timing_with_encoder.json`: over the same 819 papers, a median of
  0.47 s, 0.75 s at the 95th percentile and 3.9 s at most per paper, with the model loaded once (5.9 s)
  and 1.52 GB peak memory. Those papers are at most 949 words. At the 1,500-word limit itself
  ([`boundary-result.json`](runs/2026-12-01-chair-comparison/boundary-result.json): 12 synthetic texts,
  M4 inference only, one machine): 1.12 s median and 1.31 s at worst once the model is loaded; loading
  took 9.69 s, so a cold start for one paper is about 11 s, over the target; and every text, 1,675 to
  1,716 tokens long, was cut at M4's 1,024, so about 60% of a 1,500-word paper is read. Fast is not the
  same as read in full.
- **Misuse (padding)**, on the ridge (M1) over 1,231 papers (`padding.json`): 100 words of filler
  +25.5 percentile points [24.3, 26.7]; 300 words of filler +40.7 [39.5, 41.8]; about 100 words of
  keyword stuffing +47.3 [46.7, 47.9]; the resolutions pasted twice +24.9 [23.5, 26.3]; ten fake
  references +11.5 [10.7, 12.2]. No manipulation lowered any paper's rank. Training on two years did
  not fix padding. Consequences: the model must stay hidden from delegates and never grade alone, and
  a repetition or boilerplate check is needed before any assisted use.
- **A model that reads the text (M4, fine-tuned encoder)**, on development papers only (960 papers,
  same folds as M1, `runs/2026-11-27-finetuned-encoder/results.json`): mean padding gain 5.4 [4.2,
  6.6] percentile points against M1's 31.2 [30.3, 32.1] on the same papers; 100 words of filler
  -10.9 [-12.8, -9.1] (a loss); keyword stuffing in distinct sentences +35.0 [32.5, 37.5]; resolutions
  pasted twice +17.1 [15.6, 18.7]. It is now the tool's ranking model when its weights are present,
  and it was tested only against the team's own synthetic attacks.
- **Padding guard** (`padding_guard.json`, `padding_guard.md`), a review flag that never changes a
  rank, fitted on unmodified papers only and checked on held-out families at a 10% review budget.
  It flags 9.1% [7.0, 11.6] of unmodified papers. Detection: filler 100 words 98.5% [97.8, 99.1],
  filler 300 words 100%, keyword stuffing 100%, resolutions pasted twice 99.9% [99.8, 100], resolutions
  repeated with reworded sentences 98.7% [98.2, 99.3], ten fake references 57.1% [52.6, 61.0]. What
  still cannot be caught, largest first: filler that does not repeat a sentence (post-hoc test, added
  after these results: flagged on 31.9% [27.4, 36.2], about 19.0 [17.8, 20.2] of its 27.9 percentile
  points undetected; non-repeating keyword stuffing is still flagged on all papers); 4.95 [4.50, 5.47]
  of the 11.6 percentile points that fake references gain; a full rewrite of repeated text, which was
  not tested; and any padding unlike the team's own synthetic attacks, including text written by a
  language model. A density-based detector (DBSCAN noise rule) did no better than plain per-signal
  rules (+0.004 [-0.0005, 0.009]), and repetition by meaning (MiniLM) lowered detection
  (-0.014 [-0.021, -0.008]), so the tool uses the rules with word-overlap repetition. CPU cost:
  0.002 s per paper (`timing_with_guard.json`).

- **Matched comparison with the chairs** (section 2.4, 1 December 2026): on 16 development
  committee-years of 2026, one chair plus M4 against two chairs, judged by a reserved third chair,
  +0.006 [-0.017, 0.031]; M4 against one chair, judged by the other two, +0.055 [0.008, 0.109] in
  Spearman and level on the reading list (3 against 3 discordant cases). A retrospective proxy: it does
  not replace the Stage 1 rules.
- **Grading workload and cadence** (section 2.1, measured from the 2026 grade log): 1,980 grade events
  on 703 papers by 68 chairs; logged events a median of 5.15 minutes apart, which is not reading time.

Not done:

- Flag precision and stability (section 3.2).
- Whether padding-guard flags pick out papers that humans graded lower (no human score was used).

**Freeze before the conference.** Fix the following in a tagged commit, and change nothing after it:

| What is frozen | Value |
| --- | --- |
| Model files | The ranking model: M4, `artifacts/finetune/final/model.safetensors` (568 MB, kept outside git), SHA-256 `86f6184096a17063e5bed8146f00ccddce76ffe7884c45bc9b961561f0199ab6`, with its calibration `models/encoder_m4.json`; the tool refuses any other weight file. The fallback and criterion model: M1, `models/pooled_surface.json`, SHA-256 `a47cd351c8ab525cae72c2dabd5095d0620322bb28de575bdf1d00b611854f53`, the file with LF line endings as stored in Git, which `GET /health` reports on macOS, Linux and in the Docker image (`.gitattributes` keeps `models/*.json` as LF everywhere). The value quoted here until 2 December 2026, `7c626d40...d281`, was the hash of a Windows checkout with CRLF line endings: the same model. At scoring time, check both hashes again and check that every output says it was ranked by M4; a different hash, or a run that fell back to M1, means the M4 test does not count for that committee. A retrained M4 is not this model (GPU training is not bit-for-bit reproducible); if the file is lost, the M4 test does not count. |
| Text pipeline | Word text first, PDF text when the Word text is under 50 words, then the automatic section split, as in `grade.py`. Whole committees only. |
| Label | 2026 rule: the mean of the graders' totals (sum of the five criteria, before penalties), dropping all-zero grade rows; papers the audit rejected are excluded. |
| Metric | Spearman between the model's order and the label inside each committee-year, averaged with every committee-year counting once; 95% interval from a bootstrap over committee families, 2,000 resamples, as in `pooled_eval.py`. |
| Comparison | Both frozen models against B0, paper length (word count of the body), on the same papers: the differences M4 − B0 and M1 − B0 with their paired family-bootstrap intervals, and M4 − M1. |
| Decision rule | Keep the second-opinion use if the tool's model minus B0 (M4 − B0, or M1 − B0 if the tool fell back) has an interval entirely above zero; otherwise reject (see Recommendation). Report whatever the result is. |
| Secondary measures (reported, not rules) | Human best paper in the top 3 and top-3 overlap, both against length; coverage and width of the likely rank range; signed error in the longest and shortest thirds. |
| M1 beside M4 (scored, not shown to chairs) | M1 is scored on every committee with the same pipeline, label and metric (`grade.py --ridge`). |
| Rule for keeping M4 (proposed 28 November 2026, after the switch; to be confirmed by the team before the freeze) | The switch counts as confirmed only if M4 − M1 has a paired interval entirely above zero, M4 − B0 has an interval entirely above zero, and M4's mean padding gain over the same manipulations, on that conference's papers, is below M1's. If M4 − M1 is zero or negative, the tool goes back to M1. Report whatever the result is. |

### Stage 1: shadow mode at the next conference (the untouched test)

- Chairs grade exactly as in 2026 and do not see model outputs. The frozen model scores every
  committee in the background, once.
- Accept Word submissions as **`.docx` only** (PDF alongside). The submission guide and portal must say
  so; the tool refuses `.doc`, which was 2 of 692 papers in 2026 **(earlier study, not comparable)**.
- Add **anchor papers**: two or three papers graded by members of every dais. This is the only way to
  measure cross-committee leniency, which neither year can identify.
- Keep the per-grader marks, as the conference app recorded them in 2026. They make it possible to
  test, for the first time with the frozen model, whether it can replace a grader.
- Success rules, fixed before the conference:

| Measure | Success if |
| --- | --- |
| Frozen model minus length (total, mean committee Spearman) | Lower bound of the 95% family-bootstrap interval above 0 (the decision rule above) |
| Frozen M4 minus frozen M1, and M4's padding gain against M1's | The rule for keeping M4 above; decides only which model the tool uses, not whether the pilot continues |
| Model vs held-out human, minus human vs human (total) | Lower bound above −0.05 (non-inferiority); needed before Stage 2 |
| Panel with the model replacing one grader, minus all-human panel | Lower bound above −0.05; needed before Stage 2 |
| Human best paper in the model's top 3, minus length | Reported only; no award use whatever it shows |
| Human best paper on the award reading list (top 40%), with length's top 40% beside it | Reported only; the first untouched check of the 94% [84, 100] development figure (the same for M4 and M1) |
| Flag precision | Above the base rate, interval excluding zero |
| CPU inference time | Under 10 seconds per paper, 95th percentile |
| Subgroup gap (for example by school type, computed locally and reported only in aggregate) | No group's mean rank error beyond ±0.5 SD of errors |

**Why a margin of 0.05:** the development interval for M1 − B0 had a half-width of about 0.04 over 31
committee-years, and the final-test interval for M3 − B0 about 0.06 over 9. A conference of about 24
committees, as in 2026, can therefore rule out losses of about 0.05, but not smaller ones. A tighter
margin would need several conferences, and the plan should say so rather than claim more precision.

**Stop rule:** if the first rule fails, the tool is withdrawn. If any other rule fails, the model is not
used to replace graders. The failure, and which rule caused it, is reported as the result.

**Secondary hypotheses (reported, not success rules).**

- **H1, topic type** **(earlier study, not comparable)**. In 2026 the six committees with the lowest
  model rho had narrower grade spreads (4.6 against 8.0 points), lower human agreement (0.54 against
  0.64) and a model that trailed a single human slightly (−0.05 against +0.05, p = 0.07); the economic
  and legal committees were lower than their spread predicts. These were found after looking. Test at
  the next conference: the model-minus-length difference is lower in economic, financial or legal
  committees than in the others. Two cabinet members classify each committee from its topic title
  alone, before any paper is graded; disagreements count as "other". Two-sided permutation over
  committees.
- **H2, grade spread and ties.** The two-year study supports this one: across 40 committee-years,
  agreement is higher where human scores are more spread (rho 0.46 [0.14, 0.67]) and lower where many
  papers share a score (rho -0.43 [-0.65, -0.15]); year and ties cannot be told apart. Test: Spearman
  across committees at the next conference. If it holds, the tool warns the dais when a committee's
  grades are too close together to rank reliably.
- **Power.** With about 6 committees in one group and 18 in the other, only a difference of about 0.1
  in rho is detectable, so a null result will not rule out a smaller gap.

### Stage 2: assisted grading (only if every Stage 1 rule passes)

- Randomly assign half of the committees with three or more graders per paper to the assisted policy:
  two humans plus the model, with a third human for flagged papers. The other half keep three humans.
- Measure actual chair-hours (*t* and *f* observed rather than assumed) and agreement on the anchor
  papers in both arms.
- Award decisions stay fully human in both arms. The model's award reading list (its top 40%) is
  shown to chairs only as a list of papers to read first, not as a pick.
- A padding or repetition check must be in place first, because delegates may learn that a model is
  used. The padding guard is that check for repeated text and stuffed keywords; it misses many fake
  reference lists and varied filler, so it does not make delegate-aware use safe. M4, now the tool's
  ranking model, removes most of the gain from filler but not from keywords in fresh sentences, so
  the guard stays in either case. The guard was fitted and measured on the ridge's padding results.

## 5. When the system should not be used

- To set absolute grades, or to compare papers across committees.
- To choose award winners: the ridge's top 3 holds the human best paper in 52% of development
  committee-years, about as often as one chair alone (51%). The top 40%, marked as the award reading
  list, held the best paper in 94% [84, 100] of development committee-years, for the ridge and for
  the encoder alike; the final test, with nine committee-years, neither confirms nor contradicts this
  for the ridge, and was not measured for the encoder. Papers that could not be graded are
  not on the list and must be read anyway.
- To read an exact rank: the likely range covers 60% of a committee and still misses the human place
  for 15% of papers.
- Where delegates know it is used, or know what it rewards. With the encoder, filler lowers a rank,
  but keywords written as fresh sentences still lift a paper about 35 percentile points and repeating
  the resolutions about 17 (development papers, the team's own attacks); with the ridge (fallback),
  filler and keyword stuffing lift papers sharply. The padding guard flags repeated text and stuffed
  keywords for review but leaves ranks as they are, misses 68% of papers with non-repeating filler and
  43% with ten fake references, and was tested only on synthetic padding.
- To compare a long paper with a short one without reading both: the ridge ranks long papers about
  11 points too high and short ones about 8 points too low; the encoder leans on length about half as
  much, but still leans on it.
- On a machine whose outputs do not say "ranked by M4" when M4 was intended: the weights live outside
  git, and without them the tool ranks with the ridge.
- Without a person checking papers whose text came from the PDF (10 development papers missed by 35
  points [18, 48]; too few to judge) and papers of permanent Security Council members (ranked 7.1
  points too low on average [3.2, 10.8]).
- With care in committees with many tied scores or little spread; the worst committee-year scored 0.12.
- On a single paper, or on papers from different committees together.
- For committees whose format or rubric differs from the training data (for example news-outlet or
  role-based committees) until each is checked separately.
- In any year when the shadow-mode rules have not been re-checked with the frozen model.

## 6. Open inputs

| Parameter | Needed for | Source | Status |
| --- | --- | --- | --- |
| *t*, minutes per paper per grader | Hours saved | Chairs' estimate now; timed sample at the next conference | TO MEASURE (the grade log's 5.15-minute median gap between logged entries is not *t*) |
| *N*<sub>3</sub>, papers that would get a third grade | Hours saved | Next conference's grading plan | TO MEASURE |
| *k*, awards per committee | Awards measures | Secretariat | TO MEASURE |
| *B*, extra readings a dais can do | Flag thresholds | Secretariat and chairs | TO MEASURE |
| Grading deadline and dais size | Feasibility of *B* | Secretariat | TO MEASURE |
| Whether the published 2025 scores include penalties | Meaning of the 2025 label | Secretariat | Open |
| Use of the papers and grades | All stages | The team | The team states that the delegates' papers are anonymised and that the delegates signed consent to the use of their data |
| Permission to run shadow mode and anchor papers at the next conference | Stages 1 and 2 | Secretariat | Open |
| How chairs would use a model reading order, and whether they accept it | Any assisted use | Chairs and secretariat, at the next conference | Not collected: the repository records no chair or secretariat member being asked or observed |
