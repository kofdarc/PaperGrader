# Decision case: costs, flag thresholds and pilot plan

Draft, 29 October 2026. This document links the model results to the decision the
AUBMUNC secretariat would actually make. Every result below comes from the committee-held-out
runs recorded in [WORK_LOG.md](../WORK_LOG.md). Quantities marked **TO MEASURE** are
not yet known, so they are kept as named parameters rather than guessed.

## 1. The decision

At each conference, every position paper is graded by two to four chairs, and each
committee's papers are ranked to grade them and to choose awards. The decision being
supported:

> For a paper that would normally receive a third human grade, can the model
> replace that third grade? Papers the model is unsure about, or where graders
> disagree, still go to a human.

The model is used **only for ranking within a committee**. Cross-committee leniency
cannot be identified from 2026 data: no grader marked in more than one committee, and
the text does not explain committee average grades (Spearman 0.02, permutation
p = 0.92). The model must never assign an absolute grade or compare papers across
committees.

## 2. What it is worth

### 2.1 Grading time

The 2026 cohort has 1,961 usable grades on 692 papers. 549 papers have at least
three grades (1,668 assessments), and the remaining 143 papers have about two each.

| Policy | Human grades needed | Saved vs 2026 |
| --- | ---: | ---: |
| 2026 practice | 1,961 | 0 |
| Model replaces one grader on papers with 3+ grades | 1,961 − 549 = 1,412 | 549 grades |
| As above, but flagged papers keep their third human (flag rate *f*) | 1,412 + 549·*f* | 549·(1 − *f*) grades |

Hours saved = 549 · (1 − *f*) · *t* / 60, where:

- *t* = **minutes a chair spends grading one paper — TO MEASURE.** Ask chairs from
  the 2026 conference, or time a sample of papers during the next one.
- *f* = share of those papers sent back to a third human by the flags (section 3).

For example, at *t* = 20 min and *f* = 0.2, the saving is about 146 chair-hours.
**This example illustrates the formula; it is not a measured value.** The final report
must replace it with the measured *t*.

This policy does **not** apply to the 143 papers that had only two graders. There,
the model would replace half of the human evidence. The panel analysis does not cover
that case, and it is excluded from the recommendation.

### 2.2 What a wrong ranking costs

Ranking errors do not all cost the same:

| Error | Consequence | Relative cost |
| --- | --- | --- |
| A deserving paper misses an award, or an undeserving one wins | Visible unfairness to a delegate; reputational cost to the conference | High |
| A paper's grade moves within the middle of the ranking | Small change to a grade that has limited consequences | Low |
| A paper is flagged for review that did not need it | One extra human grade (*t* minutes) | Low, and known |

Mean within-committee Spearman treats every rank equally, so it understates the cost
of errors at the top. The evaluation therefore adds an award-focused measure:

- **Top-*k* agreement** (`awards.py`, results in `artifacts/awards/REPORT.md`), from the
  existing out-of-fold predictions (`artifacts/baselines/minilm/predictions.csv`): for each
  held-out committee, the share of the reference top *k* papers that the model also places
  in its top *k* (*k* = number of awards per committee, **TO CONFIRM with the secretariat**;
  *k* = 1, 3 and 5 are reported). The same measure is computed for a single held-out human
  against the same reference, as in `benchmark.py`, so the model is judged against the
  human it would replace. Ties count as the expected overlap under random tie-breaking.

Results for the deployed hand-crafted model (19 committees, paired 95% committee-bootstrap
intervals):

| *k* | Chance | Single human | Model | Model − human | Panel with model − all-human panel |
| ---: | ---: | ---: | ---: | --- | --- |
| 1 | 0.04 | 0.19 | 0.18 | −0.01 (−0.18 to +0.16) | +0.02 (−0.06 to +0.09) |
| 3 | 0.12 | 0.36 | 0.39 | +0.03 (−0.10 to +0.13) | +0.06 (−0.00 to +0.12) |
| 5 | 0.18 | 0.45 | 0.47 | +0.02 (−0.05 to +0.08) | +0.02 (−0.03 to +0.06) |

- At the top of a committee the model agrees with the other graders as often as a single
  human does, and replacing one grader of a panel with the model did not lower top-*k*
  agreement at any *k*. Dropping that grader without a replacement did: −0.045 at *k* = 5
  (−0.085 to −0.006).
- Humans themselves rarely agree on the best paper. One grader picks the same best paper as
  the other graders' mean only 19% of the time, and finds 36% of their top 3. Any single
  grade, human or model, is a weak basis for an award.
- A length-only scorer is clearly worse than a human (−0.14 at *k* = 3, −0.27 to −0.02),
  so the measure can detect a poor scorer.
- At *k* = 1 the interval is too wide to decide anything: one best paper per committee
  gives 19 data points. The Stage 1 rule in section 4 cannot be met at *k* = 1 by one
  conference, even if the model is as good as a human.

On this evidence the model may be **one of three grades** in the ranking that feeds award
decisions. It must not choose awards on its own, and awards stay a dais decision.

### 2.3 Evidence that the replacement does not lose quality

All values are mean within-committee Spearman on held-out committees, with paired
95% committee-bootstrap intervals (19 committees with at least three graders).

| Comparison (total score) | Hand-crafted model (deployed) | Embeddings + hand-crafted |
| --- | --- | --- |
| One human vs other graders | 0.607 | 0.607 |
| Model vs the same other graders | 0.626 (+0.018, −0.025 to +0.066) | 0.665 (+0.057, +0.006 to +0.111) |
| Panel with one grader replaced by the model, minus all-human panel | −0.005 (−0.026 to +0.017) | +0.011 (−0.011 to +0.033) |

Interpretation, kept within the evidence:

- The deployed model ranks papers about as consistently with peer graders as a
  single human does. It is **not shown to be better**: its interval includes zero.
- Replacing one grader of a three-grader panel changed panel agreement by between
  −0.026 and +0.017. Losses larger than about 0.03 are unlikely on 2026 data.
- These comparisons are rankings only, on one conference, and the model was selected
  after exploratory runs on the same committees. Section 4 provides the untouched test.

Criterion level: human agreement is low for introduction (0.351) and format (0.300).
Per-criterion model ranks should be shown to chairs only as review aids, not as scores.

## 3. Flag thresholds

`grade.py` raises three flags. Their current thresholds are distribution cut-offs
from 2026, not decisions justified by cost:

| Flag | Current rule | Basis |
| --- | --- | --- |
| Strict/lenient grader | Grader offset on the total ≥ 9 points | Top tenth of 2026 offsets |
| Grader vs grader | A paper's graders ≥ 28 points apart | Top tenth of 2026 gaps |
| Model vs consensus | Model and corrected dais consensus ≥ 10.8 points apart | Twice the held-out typical error (5.4) |

### 3.1 Choose thresholds from review capacity, not percentiles

The same reasoning as in lecture C4.1 applies here: staff can only review a fixed
number of cases, so the threshold should follow from that capacity. Let *B* be the
number of extra human reviews a committee's dais can do before the grading deadline
(**TO MEASURE**: ask the secretariat). Rank papers by flag severity and send the top *B*
for review. The threshold is then wherever the *B*-th paper falls, and the flag rate
*f* in section 2.1 is *B* divided by the number of papers in the committee.

### 3.2 Measure whether flags find real problems (computable now, without new data)

A flag is only useful if flagged papers are more likely to have an unreliable grade.
This can be tested on the 549 papers with three or more grades, without leakage:

1. Hide one grader of each paper. Compute the flags and the consensus from the
   remaining graders only.
2. Count a flagged paper as a **real problem** when the hidden grade moves the
   paper's consensus by at least *d* points (report *d* = 5 and *d* = 10). The hidden grader
   plays the part of the extra review the flag would trigger.
3. Report, for each flag and threshold, **precision** (share of flagged papers that are real
   problems), **recall**, and the **base rate** (share of all papers that are real problems).
   A flag is worth its review cost only if its precision is clearly above the base rate.
4. Bootstrap by committee, as in `benchmark.py`.

For the strictness flag, also check **stability**. Split each grader's papers in half
at random, fit offsets on each half, and correlate the two estimates. If a 9-point
offset does not recur in the other half, the flag reflects noise, not a strict
grader. It should then be dropped or replaced by a shrunken estimate.

### 3.3 Decision rule after measurement

Keep a flag only if its precision exceeds the base rate with a committee-bootstrap
interval that excludes zero. Set its threshold so that the expected number of flagged
papers per committee does not exceed *B*. Drop flags that fail either test, and report
the failure as a result.

## 4. Pilot plan for the next conference

The pilot follows the course's guidance on testing: define success before collecting
data, test on data never used for model choice, and stage the risk.

### Stage 0: offline, now (2026 data)

- Compute top-*k* agreement (section 2.2, done) and flag precision and stability (section 3.2).
- Measure inference time and memory per paper on a CPU laptop, against the
  proposal's constraint of **under 10 seconds per paper of up to 1,500 words**. Done
  3 November with `scripts/time_grading.py` on an Intel Core Ultra 7 155H laptop, using one
  thread to approximate a weaker machine. Over 109 papers, the 95th percentile is 0.50 s
  for the deployed model and 0.82 s with MiniLM for the blend. The maximum is 7.3 s, for the one
  old `.doc` paper converted through LibreOffice. Sections repeated to 1,200 to 1,800 words
  add at most 0.8 s. Peak memory is 1.1 GB. CLIP loads once per run, in 18 s from a cold
  disk.
- Measure the misuse risk: the model's largest weights are on resolutions length, word
  count and lexical diversity. Pad held-out papers with filler or repeated keywords and
  report how far their ranks rise. Done 3 November with `scripts/padding_test.py`: **both
  models are easily gamed.** Adding 100 words of generic filler to the resolutions raises a
  paper by 28 percentile points within its committee with the deployed model, and by 21 with
  the blend. With 300 words, 85% of papers outside the top 3 enter it (62% with the blend).
  Keyword stuffing and pasting the resolutions twice work about as well; ten fake references
  add 10 to 13 points. No manipulation ever lowered a rank. The blend resists by about a
  quarter, because its MiniLM half barely changes when text is repeated, but its counts half
  does not resist. Consequences: the model must stay hidden from delegates and
  never grade alone; padded papers should be caught by the model-vs-consensus flag, and
  a repetition or boilerplate check is needed before any assisted use.
- **Freeze** the model, features, thresholds and success rules below in a tagged commit.
  Nothing changes after this point.

### Stage 1: shadow mode at the next conference (the untouched test set)

- Chairs grade exactly as in 2026 and do not see model outputs. The frozen model scores
  every paper in the background.
- Accept Word submissions as **`.docx` only** (PDF alongside). The submission guide and
  portal must say so; the tool refuses `.doc`, which was 2 of 692 papers in 2026.
- Add **anchor papers**: two or three papers graded by members of every dais. This is the
  only way to measure cross-committee leniency, which 2026 data cannot identify.
- Success rules, fixed before the conference:

| Measure | Success if |
| --- | --- |
| Model vs held-out human, minus human vs human (total, mean committee Spearman) | Lower bound of the 95% committee-bootstrap interval above −0.05 (non-inferiority) |
| Panel with model replacing one grader, minus all-human panel | Lower bound above −0.05 |
| Top-*k* agreement, model vs single human, *k* ≥ 3 | Lower bound of the difference above −0.10 |
| Flag precision | Above the base rate, interval excluding zero |
| CPU inference time | Under 10 seconds per paper, 95th percentile |
| Subgroup gap (for example by school type, computed locally and reported only in aggregate) | No group's mean rank residual beyond ±0.5 SD of residuals |

**Why a margin of 0.05:** with 19 committees, the 2026 paired intervals for the total had
half-widths of about 0.02 to 0.05. One conference of similar size can therefore rule
out losses of about 0.05, but not smaller ones. A tighter margin would need several
conferences, and the plan should say so rather than claim more precision.

**Stop rule:** if any success rule fails, the model is not used to replace graders. The
failure, and which rule caused it, is reported as the result.

**Secondary hypotheses (reported, not success rules).** In 2026 the six committees with the
lowest model rho (GA6, ECOSOC, UNICEF, CCPCJ, IMF, ESCWA) had narrower grade spreads (4.6
against 8.0 points), lower human agreement (0.54 against 0.64), and a model that trailed a
single human slightly (−0.05 against +0.05, p = 0.07). In them, resolutions length and
reference counts tracked the grade much less, and these carry the model's largest weights.
IMF, GA6 and ECOSOC, the economic and legal topics, were lower than their spread predicts.
These were found after looking, so 2026 cannot confirm them. The next conference tests:

- **H1, topic type.** The model-minus-human difference (as in `benchmark.py`, total) is lower
  in economic, financial or legal committees than in the others. Two cabinet members classify
  each committee from its topic title alone, before any paper is graded; disagreements count as
  "other". Test: difference in committee means, two-sided permutation over committees.
- **H2, grade spread.** Committees with a smaller spread of corrected totals have lower model
  rho and lower human rho. Test: Spearman across committees. If it holds, the tool warns the
  dais when a committee's grades are too close together to rank reliably.
- **Power.** With about 6 committees in one group and 18 in the other, only a difference
  of about 0.1 in rho is detectable, so a null result will not rule out a smaller gap.

A 2026 check on embeddings was dropped from this list. The MiniLM models gained most over ridge
in these six committees (+0.05 against −0.05 elsewhere). But ridge gained just as much in
the six committees where the embeddings did worst (+0.17). That is what selecting committees
on one model's errors produces, not evidence that embeddings read these topics better.

### Stage 2: assisted grading (only if Stage 1 passes)

- Randomly assign half of the committees with three or more graders per paper to the
  assisted policy: two humans plus the model, with a third human for flagged papers.
  The other half keep three humans.
- Measure actual chair-hours (*t* and *f* observed rather than assumed) and agreement on the
  anchor papers in both arms.
- Award decisions stay fully human in both arms. The model's top-*k* list is shown to chairs
  only as a cross-check.

## 5. When the system should not be used

- To set absolute grades, or to compare papers across committees.
- To choose award winners on its own.
- For committees with only two human graders per paper.
- For committees whose format or rubric differs from the training data (for example, the
  ICC rubric, news-outlet or role-based committees) until each is checked separately.
- If delegates are told which features the model rewards, because length-based features
  can be gamed (see the Stage 0 misuse test).
- In any year when the shadow-mode success rules have not been re-checked.

## 6. Open inputs

| Parameter | Needed for | Source |
| --- | --- | --- |
| *t*, minutes per paper per grader | Hours saved | Chairs' estimate now; timed sample at the next conference |
| *k*, awards per committee | Top-*k* agreement | Secretariat |
| *B*, extra reviews a dais can do | Flag thresholds | Secretariat and chairs |
| Grading deadline and dais size | Feasibility of *B* | Secretariat |
| Permission to run shadow mode and anchor papers | Stages 1 and 2 | Secretariat |
