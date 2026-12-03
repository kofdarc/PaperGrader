# Pooled training strategy, 26 November 2026

Does a model trained on past conferences rank the position papers of an unseen committee better
than paper length alone? Both conference years (2025 and 2026) were pooled, a final test was set
aside before any text was read, and the rules were fixed in advance. The rules, the reasoning and
both critiques are in `WORK_LOG.md`, 26 November 2026. This folder holds the outputs.

## Answer

Yes, by about 0.15 Spearman, on both the development folds and the final test. Every number
comes with its 95% interval, a bootstrap over committee families. Quote the interval with the number.

| | Development (960 papers, 31 committee-years, 23 families) | Final test (271 papers, 9 committee-years, 6 families) |
|---|---|---|
| B0, length only | 0.440 [0.377, 0.499] | 0.491 [0.383, 0.582] |
| M1, ridge on 15 surface features | 0.585 [0.530, 0.637] | 0.607 [0.487, 0.704] |
| M3, M1 and MiniLM model averaged by rank | 0.617 [0.565, 0.668] | 0.638 [0.537, 0.727] |
| M1 - B0 | +0.145 [0.106, 0.192] | not reported |
| M3 - B0 | not reported | +0.147 [0.086, 0.209] |
| M3 - M1 | +0.032 [0.007, 0.059] | +0.031 [0.003, 0.066] |

The final test used M3, trained on all 960 development papers with a ridge penalty of 100. It was
opened once, and the script refuses a second run.

## Decision rules, as applied on development

- **R1, learning:** passed. M1 - B0 = +0.145 [0.106, 0.192].
- **R2, pooling:** both years kept. Pooled - same year only = +0.005 [-0.012, 0.018]. It is never
  below zero for either year.
- **R3, complexity:** M2 failed (-0.020 [-0.061, 0.025]). M3 passed (+0.032 [0.007, 0.059]), so M3 was chosen.
- **R4, target:** the z-score stays. Centred minus z = -0.001 [-0.005, 0.003].

## Deployed model

The grading tool keeps M1, not M3: M3's gain is small and uncertain, and it would add PyTorch and a
90 MB model. `python pooled_model.py train` refits the frozen M1 procedure on all 1,231 papers
(development and final test) and writes `models/pooled_surface.json`. `grade.py` and `grade_app.py`
use it by default; `--model` still accepts another file.

- **Total:** trained on both years. Penalty 100, the same as in all 50 development fits. Largest
  standardised coefficients (z per feature SD): lexical diversity +0.20, proposal mentions +0.16,
  resolutions words +0.16, reference words +0.15, word count +0.13.
- **Units:** `grade.py` reads deviations as points. The z-unit coefficients are multiplied by 11.25,
  the pooled within-committee spread of the 2026 totals; the factor is stored in the file.
- **Criterion ranks:** trained on the 703 papers from 2026 only, because 2025 has no criterion marks.
- **Typical error:** 7.7 points, the family-held-out within-committee RMSE of the total on 2026
  committees. It sets the likely rank range and the model-versus-dais flag.
- **Accuracy:** the estimates in the table above (M1 rows). The refitted model has no test set of its
  own.

| Check | Old 2026-only model | This model |
|---|---|---|
| CPU per paper, 95th percentile | 0.50 s (110 papers, with emblem check) | 0.32 s (819 papers, no emblem check) |
| 100 words of filler, percentile points gained | 28 | 26 [24, 27] |
| 300 words of filler | 45 | 41 [40, 42] |
| About 100 words of keyword stuffing | 47 | 47 [46, 48] |
| Resolutions pasted twice | 31 | 25 [24, 27] |
| Ten fake references | 13 | 12 [11, 12] |

Padding numbers are for family-held-out fits over all 1,231 papers. The deployed model gives the
same numbers within 0.4 points. Details are in `timing.json` and `padding.json`.

## Error analysis

M1's typical miss is 20 percentile points in a committee; its big misses follow length (long papers
too high, short too low), not grader disagreement. The likely rank range holds the human place for
85% of papers but spans 60% of the committee. Details and "when the tool should not be used": [error_analysis.md](error_analysis.md).

## Award reading list

Can the tool find a committee's best paper? Not as a top 3: M1's top 3 held the human best paper in
52% of development committee-years, and one chair's top 3, checked against the other chairs, in
51%. As a reading list it works: M1's top 40% of a committee held the best paper in 94% [84, 100]
of development committee-years, against 74% for length and 92% for one chair's top 40%. The 40% is
the smallest share whose lower bound reaches 0.80 (rule R8, fixed before the run); the MiniLM blend
was not better (R7), so M1 stays. On the 9 final-test committee-years the top 40% held it in 7, the
same as length; that neither confirms nor contradicts the development figure, and the rule can only
be confirmed at the next conference. `grade.py`, `grade_app.py` and the API now mark the top 40% as
an award reading list; ranks are unchanged, and awards remain the chairs' decision. Write-up:
[awards.md](awards.md); `awards.json`, made by `python pooled_awards.py`.

![Hit rate by shortlist size](figures/14_shortlist_hit_rate.png)

## Padding guard

A review flag for papers that look padded; it never changes a rank. Six signals per paper
(repeated sentences, length and resolutions share and keyword density against the committee, generic
sentences, repeated reference lines), thresholds learned from unmodified papers only, set to flag
10% of them. Rules fixed in `WORK_LOG.md` before the run. Five family folds over all 1,231 papers,
95% family-bootstrap intervals:

| At a 10% budget | Rules (in the tool) | Density detector |
|---|---:|---:|
| Unmodified papers flagged | 9.1% [7.0, 11.6] | 8.8% [6.7, 10.9] |
| 100 / 300 words of filler | 98.5% [97.8, 99.1] / 100% | 98.8% [98.2, 99.3] / 100% |
| Keyword stuffing | 100% | 100% |
| Resolutions pasted twice / reworded twice | 99.9% [99.8, 100] / 98.7% [98.2, 99.3] | 99.9% [99.8, 100] / 98.7% [98.2, 99.3] |
| Ten fake references | 57.1% [52.6, 61.0] | 59.3% [56.0, 62.6] |

- **R5:** rules kept. Detector minus rules on mean detection +0.004 [-0.0005, 0.009].
- **R6:** repetition by words, not by meaning. Adding MiniLM changed mean detection by -0.014
  [-0.021, -0.008], so the tool needs no PyTorch.
- **Still undetected:** filler is caught mainly because the test filler repeats a sentence. In a
  post-hoc test with distinct sentences (`padding_guard_posthoc.json`, not pre-registered), 100 words
  of filler were flagged on 31.9% [27.4, 36.2] of papers, leaving about 19.0 [17.8, 20.2] of 27.9
  points undetected; non-repeating keyword stuffing was still flagged on all. Of the pre-registered
  paddings, fake references leave about 5 of 11.6 points (4.95 [4.50, 5.47]); the others under half
  a point.
- **Cost:** the guard adds 0.002 s per paper; the whole path is 0.29 s at the 95th percentile
  (`timing_with_guard.json`).
- The paddings are the team's own synthetic attacks; real padding may look different. A flag is a
  reason to look, not proof. Write-up: [padding_guard.md](padding_guard.md).

## Where each course stage is

| Stage | What was done | Where |
|---|---|---|
| C1, framing | Claim, unit, metric and decision rules written before any modelling | `WORK_LOG.md`, "Rules fixed before any modelling" |
| C2, data preparation | One table for both years, alias table, exclusion log, final test set aside first | `pooled_data.py` |
| C3, EDA | Score spread, length, shift between years, feature correlations, feature against score | `pooled_eda.py`, `figures/`, `eda.json` |
| C4, supervised models | Length-only baseline, ridge on surface features, with scaling fitted on training committees only | `pooled_eval.py` |
| C5, unsupervised | PCA used to look at the two years (figures 04 and 05). Padding guard: per-signal rules against a DBSCAN-style density detector (k-distance plot, figure 13), both fitted on unmodified papers only; the rules were kept | `pooled_eda.py`, `padding_guard.py`, `scripts/padding_guard_eval.py` |
| C6, tuning and testing | Penalty chosen inside training families, family-held-out folds, paired intervals, final test opened once | `pooled_eval.py`, the two results files |
| C7, deep learning | Frozen MiniLM embeddings as transfer learning. No fine-tuning: about 1,230 papers is too few | `embeddings.py`, arms M2 and M3 |

![Feature against the human score, before and after removing length](figures/07_feature_vs_score.png)

## Files

| File | What it is |
|---|---|
| `eda.json` | Numbers behind the EDA figures, development part only |
| `figures/01_scores_by_committee.png` to `07_feature_vs_score.png` | EDA figures: score spread, length by year, year shift, PCA raw and centred, feature correlations, feature against score |
| `development_results.json` | All arms, both metrics, paired differences, 5 folds x 10 repeats |
| `development_committee_scores.csv` | Spearman per development committee-year for every arm |
| `final_test_results.json` | The one final-test run: B0, M1, M3, per committee-year and paired differences |
| `timing.json` | CPU time per paper for the deployed path with `models/pooled_surface.json`, 2026 committee folders |
| `padding.json` | Padding test against the deployed M1, held-out and as deployed, with the old numbers beside it |
| `padding_guard.json`, `padding_guard.md` | Padding guard evaluation (every number) and its plain-language write-up |
| `figures/12_padding_detection.png`, `13_k_distance.png`, `16_signals_fired.png` | Padding guard: detection per padding, the k-distance plot, which rule fires for which padding |
| `padding_guard_posthoc.json` | Post-hoc stress test (not pre-registered): filler and keyword padding with no repeated sentence |
| `timing_with_guard.json` | CPU time per paper with the padding guard on, same settings as `timing.json` |
| `awards.json`, `awards.md` | Award shortlist: hit rate for the best paper by shortlist size, one grader against the model, rules R7 and R8 |
| `figures/14_shortlist_hit_rate.png`, `15_human_vs_model_shortlist.png` | Award shortlist: hit rate by size; one grader against the models |

Intermediate files (the joined table, exclusion log with a reason per paper, extracted text,
MiniLM embeddings, split, logs) are in `artifacts/pooled/`. They are not part of the record.

## How to reproduce

```
python pooled_data.py join       # grades + files, exclusions, final-test split (seed 20261126)
python pooled_data.py extract    # text and sections, one automatic pipeline for both years
python embeddings.py --input artifacts/pooled/papers.jsonl --output artifacts/pooled/minilm.npz
python pooled_eda.py             # development part only
python pooled_eval.py development
python pooled_eval.py final --model M3   # refuses: already opened
python pooled_model.py train     # deployed model -> models/pooled_surface.json
python scripts/time_grading.py --committees data/2026-papers-by-committee --summary docs/runs/2026-11-26-pooled-strategy/timing.json
python scripts/padding_test.py --pooled artifacts/pooled/papers.jsonl --output artifacts/padding_pooled
# padding guard (the padding test now also runs "reworded_twice"; the five older rows are unchanged)
python scripts/padding_test.py --pooled artifacts/pooled/papers.jsonl --output artifacts/padding_guard/padding_test
python scripts/padding_guard_eval.py evaluate   # padding_guard.json, figures 12, 13, 16
python scripts/padding_guard_eval.py train --variant rules --signals lexical   # models/padding_guard.json
# post-hoc stress test (added after the results; not part of any decision rule)
python scripts/padding_test.py --pooled artifacts/pooled/papers.jsonl --post-hoc --output artifacts/padding_guard/padding_test_posthoc
python scripts/padding_guard_eval.py evaluate --post-hoc --new-gain artifacts/padding_guard/padding_test_posthoc/summary.csv
python scripts/time_grading.py --committees data/2026-papers-by-committee --padding-guard models/padding_guard.json --summary docs/runs/2026-11-26-pooled-strategy/timing_with_guard.json
```

Tests: `python -m unittest tests.test_pooled tests.test_padding_guard`.
