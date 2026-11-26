# Error analysis of the deployed model (M1)

M1 is the ridge on 15 surface features that the grading tool uses. This page describes where it
goes wrong. No model, feature or rule was changed. Every number is in `error_analysis.json`,
made by `python pooled_errors.py`. Intervals are 95%, from a bootstrap over committee families.

- **Development papers** (960, 31 committee-years): out-of-fold predictions from the study's folds,
  same seed, 10 repeats, averaged per paper.
- **Final-test papers** (271, 9 committee-years): M1 fitted on all development papers. The test was
  already opened once, so these numbers are reported apart and only as a check.
- **Rank error** of a paper: its predicted percentile rank in its committee minus its human
  percentile rank (0 = last, 100 = first). Positive means the model ranks it too high. A random
  order would miss by about 33 points on average.

The typical miss is 20.0 points [18.5, 21.4] on development and 20.1 [17.0, 24.4] on the final
test. It is larger in 2025 (22.4 [20.7, 24.7]) than in 2026 (18.5 [17.1, 20.1]).

## What matters

**1. The model still ranks papers of similar length, but its big errors follow length.**
Inside the shortest, middle and longest third of each committee, M1 scores Spearman 0.52 [0.41,
0.61], 0.44 [0.33, 0.55] and 0.38 [0.27, 0.49]. Length alone scores 0.33, 0.20 and 0.08 there. So
the model does use more than length. But the longest third is ranked too high by 11.1 points [8.9,
13.3] and the shortest third too low by 8.3 [6.2, 10.4]. Of the 20 most over-ranked papers, 15 are
in the longest third of their committee, 15 have many references and 15 have high lexical
diversity; all 20 have a human score in the bottom third. Of the 20 most under-ranked, 16 are in the
shortest third and none in the longest; 18 have a human score in the top third. The typical failure
is "long, many references, low human score" or "short, high human score".

**2. The committee matters more than the paper.** Per committee-year, Spearman runs from 0.12 to
0.85. Across the 40 committee-years, it is higher where human scores are more spread (rho 0.46
[0.14, 0.67]) and lower where many papers share a score (rho -0.43 [-0.65, -0.15]). It is higher in
2026 (mean 0.64) than in 2025 (0.51), but 2025 also has more ties, so year and ties cannot be told
apart here. Committee size shows no clear link (0.19 [-0.10, 0.44]). Forty points is few; read
these as hints.

**3. The big misses are not where the graders disagree.** On 2026 development papers, the size of
the miss does not track the gap between the highest and lowest grader (rho 0.01 [-0.06, 0.08]). Of
the 61 biggest misses (top tenth), 28% are in the third of papers with the widest grader gap, about
the 33% expected by chance. The mean miss is 17.9 points in that third and 17.5 in the third where
graders agree most. Two or three graders make no difference (18.1 against 18.7). The model's
failures are its own, not noise in the label.

**4. The "likely rank range" is honest but wide.** `grade.py` shows a range of one typical error
(7.7 points) either side. On development, the human place falls inside it for 85% of papers [82,
88], but the range covers 60% of the committee [57, 63], about 20 places in a committee of 31. The
final test gives the same picture: 85% [78, 89] inside, 60% wide.

**Awards.** In development, the model's top 3 holds the human best paper in 52% of committees [35,
67], against 35% for length alone (difference +0.16 [0.03, 0.32]; chance 11%). Its top 3 shares
0.40 [0.30, 0.49] of the human top 3, against 0.20 for length (+0.20 [0.10, 0.29]). On the final
test the model does no better than length at finding the best paper (44% against 44%, difference 0.00
[-0.27, 0.38]) and only slightly better on top-3 overlap (0.37 against 0.30, +0.07 [-0.08, 0.21]).

*Corrected reading, 26 November 2026 ([awards.md](awards.md)).* "No better than length" is too
blunt. A top 3 is the wrong test: one chair alone, checked against the other chairs, holds their
best paper in a top 3 only 51% of the time, so neither the model nor one chair can name a winner.
As a reading list the model works: its top 40% of a committee held the best paper in 94% [84, 100]
of development committee-years, against 74% for length. On the final test the top 40% held it in
7 of 9 committee-years, the same as length; nine committee-years neither confirm nor contradict the
development figure. The tool now marks that top 40% as an award reading list.

## Smaller checks

- **Residuals** (figures 10 and 11). The middle of the scale is unbiased. In the top tenth of
  predictions the humans score papers 0.27 z lower than predicted; in the bottom tenth also 0.27 z
  lower. The model is too generous to its top picks and not harsh enough at the bottom.
- **Section split.** Papers split by wording cues (67) miss by 22.4 [18.1, 26.3] against 19.8 [18.4,
  21.2] for paragraph order. The intervals overlap.
- **PDF text.** Only 10 development papers needed the PDF text. They miss by 35.2 [17.7, 48.4]. Too
  few to conclude anything, but nothing shows they are safe.
- **Permanent Security Council members** (103 papers, aggregate only). Ranked too low on average by
  7.1 points [3.2, 10.8]; mean miss 22.1 [18.0, 25.9] against 19.7 for the rest.

## When the tool should not be used

- **Not to pick award winners on its own.** Its top 3 misses the human best paper in about half
  of development committees (52% hit) and in more than half of the final-test committees (44% hit),
  where it did no better than length alone. Corrected reading ([awards.md](awards.md)): one chair
  alone does no better at a top 3 (51%), so no one can name the winner from a top 3. Use the top 40%
  of the committee as a reading list instead: it held the best paper in 94% [84, 100] of
  development committee-years. The final test, with nine committee-years, neither confirms nor
  contradicts this, and it cannot be confirmed on untouched data until the next conference. Awards
  remain the chairs' decision.
- **Not to read an exact rank.** The likely range spans 60% of the committee and still misses the
  human place for 15% of papers.
- **Not where delegates can pad.** 100 words of filler lift a paper by 26 percentile points [24,
  27]; about 100 words of keywords lift it by 47 [46, 48] and put 91% of papers outside the top 3
  into it (`padding.json`). Once delegates know the tool is used, its ranking is not safe.
- **Not to compare a long paper with a short one without reading both.** Long papers are ranked
  11 points too high and short ones 8 points too low on average; 15 of the 20 worst over-rankings are
  long papers with low human scores.
- **With care in committees with many tied scores or little spread.** Agreement falls as ties rise
  (rho -0.43) and as spread narrows (rho 0.46); the worst committee-year scored 0.12.
- **Not without a person checking papers whose text came from a PDF**, and papers of permanent
  Security Council members. The first group misses by 35 points on 10 papers; the second is ranked
  7 points too low on average.

## Limits of this analysis

- Development predictions are averaged over 10 repeats, so they are a little smoother than one fit.
- The deployed model was refitted on all 1,231 papers, including these. Its errors on these exact
  papers are smaller than shown; the numbers here describe a committee it has never seen.
- The 7.7-point typical error was itself estimated on these papers (2026 committees), so the
  development coverage is not fully independent. The final-test coverage agrees with it.
- Grader disagreement and number of graders exist for 2026 only.
- The final test has 9 committee-years in 6 families, so its intervals are wide.

Figures: `figures/08_committee_difficulty.png`, `09_subgroup_errors.png`,
`10_predicted_vs_human.png`, `11_error_vs_predicted.png`.
