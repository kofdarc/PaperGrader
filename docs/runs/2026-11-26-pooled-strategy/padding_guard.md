# Padding guard

The ranking model counts words and keywords, so a delegate can pad a paper and move up. On held-out
committees, 100 words of filler lift a paper 26 percentile points, keyword stuffing 47, the
resolutions pasted twice 25, the resolutions repeated in reworded form 24, ten fake references 12
(`padding.json`; the reworded number from the same padding-test code).

The padding guard is a **review flag**. It tells the chair "check this paper for padding" and says
why. It never changes a rank, a deviation or a grade. It is the project's unsupervised part
(lecture C5): it learns only from unmodified papers and never sees a padded one. Every number below
is in `padding_guard.json`. The rules were written in `WORK_LOG.md` before anything ran.

**Read every number with this in mind.** The padding here is the team's own synthetic attacks.
Nothing was tuned on them, but real padding, including text written by a language model, may look
different. A flag is a reason to look, not proof.

## What it looks at

Six signals per paper (a seventh, repetition by meaning, was tested and left out; see R6):

| Signal | What it measures | Fires when (tool, all 1,231 papers) |
|---|---|---|
| Repetition (words) | share of sentences with a near-copy in the same paper (word overlap at least 0.8) | any near-copy at all |
| Length | body words against the committee (robust z-score: median and MAD) | z above 2.02 |
| Resolutions share | resolutions' share of the body against the committee | z above 2.33 |
| Keyword density | treaty, UN-body and proposal words per 100 words against the committee | z above 2.50 |
| Generic sentences | share of sentences made mostly of common words (low mean IDF) | more than a third |
| Reference repetition | share of reference lines that repeat once digits are removed | more than half |

The thresholds are one shared upper quantile (97.7th) of each signal on unmodified papers, chosen
so that the six together flag 10% of them (9.7% on the training papers).

## What it catches

Five folds of whole committee families, 1,231 papers, 40 committee-years, 29 families. Each held-out
paper was checked as written and after each padding; committee statistics were recomputed with the
padded paper in place. 95% intervals resample whole families.

| At a 10% review budget | A, rules (kept) | B, density detector |
|---|---:|---:|
| Unmodified papers flagged (false flags) | 9.1% [7.0, 11.6] | 8.8% [6.7, 10.9] |
| 100 words of filler | 98.5% [97.8, 99.1] | 98.8% [98.2, 99.3] |
| 300 words of filler | 100% | 100% |
| Keyword stuffing | 100% | 100% |
| Resolutions pasted twice | 99.9% [99.8, 100] | 99.9% [99.8, 100] |
| Resolutions reworded twice | 98.7% [98.2, 99.3] | 98.7% [98.2, 99.3] |
| Ten fake references | 57.1% [52.6, 61.0] | 59.3% [56.0, 62.6] |
| Mean over the six | 92.4% [91.6, 93.0] | 92.8% [92.2, 93.4] |
| **Post-hoc, non-repeating (not pre-registered)** | | |
| 100 words of filler, every sentence different (gain +27.9) | **31.9% [27.4, 36.2]** | 31.2% [26.6, 36.0] |
| 100 words of keywords, every sentence different (gain +45.9) | 100% | 100% |

**Read the filler and keyword rows with care.** The test filler and keyword text repeat a sentence,
and that repetition is what the guard catches. A post-hoc test, added after these results were seen,
used distinct sentences instead (`padding_guard_posthoc.json`; same folds, thresholds and budget,
nothing changed). Non-repeating filler is flagged on only **31.9% [27.4, 36.2]** of papers, so about
**19.0 [17.8, 20.2]** of its 27.9 percentile points stay undetected. Non-repeating keyword stuffing is
still flagged on every paper, because keyword density catches it on its own.

![Detection per padding, rules against detector](figures/12_padding_detection.png)

Which signal does the work (figure 16): repeated sentences catch filler, stuffing and both kinds of
repeated resolutions; keyword density also catches every stuffed paper on its own; reference
repetition is the only signal that catches fake references. Generic sentences fire on at most 6% of
padded papers in the tool's six-signal rules (3% in the seven-signal rules of the figure). That
signal does not work as hoped.

![Which rule fires for which padding](figures/16_signals_fired.png)

## What it does not catch

- **Filler that does not repeat itself: the largest gap.** With distinct sentences (post-hoc test),
  100 words of filler are flagged on only 31.9% [27.4, 36.2] of papers, mostly by length (23%) and
  resolutions share (11%); generic sentences fire on 0.2%. About 19.0 [17.8, 20.2] of the 27.9
  percentile points gained stay undetected. Varied filler, such as text from a language model, mostly
  gets through.
- **Fake references, more than four times in ten.** The rule fires only when over half the reference
  lines repeat, so ten fake lines hide among ten or more real ones. What stays undetected is about
  5 of the 11.6 percentile points gained (4.95 [4.50, 5.47]: the gain times the share missed).
  Every other pre-registered padding leaves less than half a point undetected.
- **A deep paraphrase.** "Reworded twice" swaps 38 common words and reverses the sentence order. Most
  sentences stay near-copies, so word overlap still catches 98.7%. A rewrite of every sentence was
  not tested.
- **Padding that stays within the committee's range.** Length and keyword density are compared with
  the committee, so a paper padded up to the committee's longest is not unusual.

## The cost to chairs

About one unmodified paper in eleven is flagged (9.1%): roughly three papers in a 30-paper committee,
each needing a look. If real padding is rare, most flags will be false. A 5% budget halves that
(5.4% [3.5, 7.5]) but catches only 19.5% of fake references; a 20% budget (17.9% false flags)
catches 90.1%. The repeated-text paddings are caught at all three budgets.

## The two decisions

- **R5, rules or detector: rules.** The detector (distance to the 12th nearest unmodified paper,
  epsilon from the k-distance plot, figure 13) beat the rules by 0.4 points [-0.05, +0.9] on mean
  detection. The interval touches zero, so the simpler rules stay. At a 5% budget the detector would
  have won (+1.1 [+0.6, +1.7]); at 20% it was worse (-0.4 [-0.7, -0.0]). Neither budget was the
  decision budget.
- **R6, repetition by words or by meaning: words.** Adding the MiniLM signal lowered mean detection
  by 1.4 points [-2.1, -0.8]. It caught slightly more reworded papers (+0.7 [+0.3, +1.0]), but one
  more signal under the same budget raises every threshold, and fake-reference detection fell from
  57% to 48%. The tool therefore needs no PyTorch and no 90 MB model.

![k-distance plot](figures/13_k_distance.png)

## Speed

On the 819 papers of the 2026 committee folders, the guard adds 0.002 s per paper. The whole path
takes 0.29 s at the 95th percentile and 3.3 s for the slowest paper, against the 10-second limit
(`timing_with_guard.json`).

## Limits

- The attacks are synthetic and fixed; real padding may look different. Nothing was tuned on them,
  but they were known when the signals were chosen.
- Evaluated on all 1,231 papers with family-held-out folds. No human score was used, so there is no
  test of whether flagged papers are worse papers.
- The guard needs at least five graded papers in the committee; below that it is skipped and the
  report says so.
- It stores a table of 2,854 common words (each used in at least 20 papers) with their IDF, and six
  thresholds. No paper text and no IDs.
