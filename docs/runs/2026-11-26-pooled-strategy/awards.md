# Award shortlist: can the tool find the best paper?

**Short answer: not as a "top 3", and no model change fixes that.** No method here, including one
human grader, reliably names the best paper or puts it in a top 3. The best paper usually wins by a
small margin. What the deployed model (M1) can honestly do is hand the chairs a **shortlist of the
top 40% of the committee**. On development that list held the best paper in 94% of committee-years,
with a lower bound of 0.84. On the 9 final-test committee-years it held it in 78% [0.33, 1.00]. At
every shortlist size M1 does about as well as one human grader judged the same way. The MiniLM blend
(M3) is not better at the top of the list.

Every number is in `awards.json`, made by `python pooled_awards.py`. The rules were written before
the first run (`artifacts/pooled/worklog_awards.md`). Intervals are 95%, from a bootstrap over
committee families, paired for differences. No model, feature or tool was changed.

## How it was measured

- **Best paper**: the highest human score in the committee-year. A **hit** means the method's
  shortlist holds it. If a method ties papers at the edge of the list, the hit counts as the chance
  of a hit under random tie-breaking.
- **Development**: 31 committee-years (23 families, 10 to 45 papers). Out-of-fold predictions from
  the study's folds, 10 repeats averaged per paper.
- **One grader**: 2026 development committees where papers have three graders (16 committee-years,
  48 graders). Each grader's own order is scored against the best paper by the other two graders'
  mean. This target differs from the one above, so the like-for-like table scores the models
  against it as well.

## Hit rate by shortlist size (development)

Shortlist size is a share of the committee, rounded up to a whole paper.

| Shortlist | Random | Length only | M1 (deployed) | M3 (with MiniLM) | One grader* |
| --- | ---: | --- | --- | --- | --- |
| top 10% | 0.12 | 0.37 [0.22, 0.52] | 0.61 [0.44, 0.78] | 0.68 [0.50, 0.85] | 0.45 [0.24, 0.66] |
| top 20% | 0.21 | 0.45 [0.31, 0.59] | 0.84 [0.72, 0.94] | 0.73 [0.58, 0.88] | 0.70 [0.51, 0.88] |
| top 30% | 0.31 | 0.61 [0.46, 0.76] | 0.87 [0.76, 0.97] | 0.90 [0.79, 1.00] | 0.86 [0.71, 0.98] |
| top 40% | 0.41 | 0.74 [0.59, 0.88] | 0.94 [0.84, 1.00] | 0.94 [0.84, 1.00] | 0.92 [0.83, 0.99] |
| top 50% | 0.51 | 0.87 [0.75, 0.97] | 0.94 [0.84, 1.00] | 0.94 [0.84, 1.00] | 0.94 [0.88, 1.00] |

\*Against the other graders' best, 16 committee-years of 2026 only.

With fixed sizes, M1 holds the best paper in its top 1 in 32% [0.16, 0.49] of committee-years, its
top 3 in 52% [0.35, 0.67] (length 35%), and its top 5 in 71% [0.56, 0.85]. M1 beats length at every
size up to 40%; at 20% the gain is +0.39 [0.24, 0.55]. See `figures/14_shortlist_hit_rate.png`.

**Like for like** (16 committees, other graders' best as target, `figures/15_human_vs_model_shortlist.png`):
at top 20%, one grader 0.70 [0.51, 0.88], M1 0.73 [0.54, 0.90], M3 0.67 [0.48, 0.86]. M1 minus one
grader: +0.03 [-0.18, 0.22]. At top 3: one grader 0.51, M1 0.40, M3 0.56. No difference between a
grader and either model has an interval clear of zero at any size.

## Decisions

- **R7 (M3 for awards?)**: M3 minus M1 at top 20% is -0.11 [-0.23, -0.01]. It is not above zero, so
  **M1 stays**. At 10% and 30% M3 is slightly ahead instead. A sign that flips between neighbouring
  sizes is noise from 31 committees, not a real difference either way.
- **R8 (shortlist size)**: the smallest share where M1's lower bound reaches 0.80 is **top 40%**
  (lower bounds 0.44, 0.72, 0.76, 0.84, 0.84 for 10% to 50%). Two development committee-years miss
  even at 50%: their best paper sits in the lower half of M1's order.

## Final-test check (9 committee-years, already opened, chooses nothing)

Models were fitted on all development papers. At top 40%: M1 0.78 [0.33, 1.00], length 0.78, M3
0.89 [0.57, 1.00]. At top 20%: M1 0.67 [0.29, 0.92], length 0.78, M3 0.61. Top 3: M1 0.44, length
0.44, M3 0.28. The 40% shortlist missed the best paper in 2 of 9 committees, and M1 was no better
than length here. On the three test committees with three or more graders, one grader reached 0.92
at top 20% against 0.75 for M1. The test is too small to settle anything, but it does not support a
stronger claim than "a long shortlist to read, not a pick".

## What this means for "fixing" award selection

The tool should stop showing a top 3 as if it were an award pick. At most, it can mark the top 40%
of a committee as "read these first for awards", and the chairs decide. A better model would not
change the picture much. Even one trained human finds the other graders' best paper in their own top 3
only half the time, because the best and second-best papers are usually close.

## Limits

- **31 development committee-years is few.** One committee moves a hit rate by about 3 points, and
  the intervals are wide.
- **The best paper is often decided by a small margin.** No development committee had a tie for
  best, but the median gap to the runner-up is 0.21 of the committee's spread (1.7 points), and in
  58% of committees it is under a quarter. On the final test the median gap is 0.10, with one tie.
- **The human ceiling is narrower.** It covers 2026 only and uses a target built from two graders,
  which is noisier than the full panel's mean.
- **Nothing here is confirmed on untouched data.** The final test was already opened, so the
  40% rule can only be confirmed at the next conference.
- Padding (see `padding.json`) applies here too: a shortlist built from counts can be gamed.
