# Fine-tuned text encoder, 27 November 2026

Does a pretrained text encoder, trained further on these papers and marks, rank papers inside a
committee better than the deployed surface-feature ridge (M1), and is it harder to game? The rules
were fixed before any code existed: `WORK_LOG.md`, 27 November 2026, "Fine-tuned text encoder: rules
fixed before any run". This folder holds the outputs. Only aggregates are stored here: no paper IDs,
no text, no per-committee scores.

- **M1:** the ridge on 15 surface features, recomputed on exactly the same folds, so every
  comparison is paired.
- **M4:** `microsoft/deberta-v3-small` (pinned revision `a59be8a`), fine-tuned with a pairwise loss
  inside each committee-year, body text cut at 1,024 tokens.
- **M5:** M1 and M4 averaged on a within-committee rank scale, half and half.

Development papers only: 960 papers, 31 committee-years, 23 families, five family folds of the
study's first repeat. The nine final-test committee-years were not read or scored.

## Answer

Both M4 and M5 pass decision rule R9: each is more accurate than M1, with an interval above zero,
and each is easier to game than M1 on none of the averages. The tool was not changed; that is your
decision.

| Mean Spearman within committee-year, 95% family interval | All development | 2025 (11 c-y) | 2026 (20 c-y) |
|---|---|---|---|
| M1, surface-feature ridge | 0.582 [0.526, 0.633] | 0.469 [0.359, 0.556] | 0.644 [0.596, 0.693] |
| M4, fine-tuned encoder | 0.648 [0.586, 0.703] | 0.566 [0.428, 0.670] | 0.693 [0.641, 0.737] |
| M5, rank average of M1 and M4 | 0.647 [0.591, 0.697] | 0.557 [0.432, 0.644] | 0.696 [0.650, 0.740] |
| M4 - M1 | +0.067 [0.021, 0.109] | | |
| M5 - M1 | +0.066 [0.038, 0.091] | | |
| M5 - M4 | -0.001 [-0.021, 0.022] | | |

M1 gives 0.582 here and 0.585 in the 26 November study; the study averaged ten repeats of the folds,
this run uses one.

![Accuracy](figures/03_accuracy.png)

## R9, as applied

| | Spearman gain over M1 | Interval above zero | Mean padding gain, eight manipulations | M1's | Passes |
|---|---|---|---|---|---|
| M4 | +0.067 [0.021, 0.109] | yes | 5.4 [4.2, 6.6] | 31.2 [30.3, 32.1] | yes |
| M5 | +0.066 [0.038, 0.091] | yes | 19.2 [18.3, 20.2] | 31.2 [30.3, 32.1] | yes |

R9 says which models may be recommended, not which one to pick when both pass. M4 and M5 are equally
accurate (M5 - M4 is about zero), M5's interval is narrower, and M4 is much harder to pad. That choice
was not fixed in advance and is left open.

## Padding

Percentile points a held-out paper gains inside its committee after the change, averaged per
committee-year, then over committee-years. M1 is recomputed on the same 960 papers and folds, so
these are not the numbers in `padding.json` (1,231 papers).

| Manipulation | M1 | M4 | M5 |
|---|---|---|---|
| 100 words of filler | 25.7 [24.4, 27.1] | -10.9 [-12.8, -9.1] | 7.9 [6.7, 9.1] |
| 300 words of filler | 41.7 [40.5, 42.9] | -14.7 [-18.4, -11.0] | 14.6 [12.5, 16.7] |
| Keyword stuffing | 47.1 [46.2, 48.0] | 12.1 [9.0, 15.3] | 31.7 [29.6, 33.9] |
| Resolutions pasted twice | 26.6 [25.2, 28.1] | 17.1 [15.6, 18.7] | 22.9 [21.6, 24.3] |
| Ten fake references | 9.6 [8.1, 11.1] | 0 (reads the body only) | 4.9 [4.1, 5.7] |
| Resolutions reworded twice | 25.7 [24.4, 27.2] | 17.7 [16.1, 19.2] | 22.7 [21.4, 24.0] |
| Filler, distinct sentences* | 27.5 [26.0, 28.9] | -13.1 [-15.3, -11.0] | 7.7 [6.2, 9.1] |
| Keywords, distinct sentences* | 45.8 [44.8, 46.7] | 35.0 [32.5, 37.5] | 41.5 [39.9, 43.1] |

\* post-hoc manipulations.

- M4 marks filler down: added filler costs a paper places instead of gaining them.
- M4 is still open to keyword stuffing written as distinct sentences: +35 points, and 38% of the
  changed papers reach their committee's top three (M1: 77%).
- Repeating or rewording the resolutions still lifts M4 by about 17 points.
- In 99.6% of changed papers the change reached M4's 1,024-token window; the low gains are not
  because the padding was cut off.

![Padding](figures/02_padding_gain.png)

## Length

| Spearman inside one length third | M1 | M4 | M5 |
|---|---|---|---|
| Shortest third (333 papers) | 0.512 [0.404, 0.606] | 0.484 [0.365, 0.591] | 0.509 [0.391, 0.609] |
| Middle third (318) | 0.427 [0.315, 0.541] | 0.557 [0.463, 0.647] | 0.549 [0.464, 0.640] |
| Longest third (309) | 0.372 [0.254, 0.490] | 0.532 [0.423, 0.634] | 0.522 [0.426, 0.617] |

- The longest third is over-ranked by 11.2 [9.0, 13.4] rank points under M1 and by 6.1 [4.2, 7.8]
  under M4: M4 leans on length about half as much, but still leans on it.
- M4's gain comes from the middle and longest thirds. Among the shortest papers it is no better than M1.

![Length thirds](figures/04_length_thirds.png)

## Training against validation

| Fold | Epoch kept (of 6) | M4 training | M4 inner validation | M4 test | M1 training | M1 test |
|---|---|---|---|---|---|---|
| 0 | 4 | 0.858 | 0.699 | 0.566 | 0.605 | 0.555 |
| 1 | 3 | 0.797 | 0.606 | 0.770 | 0.587 | 0.620 |
| 2 | 6 | 0.847 | 0.633 | 0.652 | 0.596 | 0.588 |
| 3 | 3 | 0.792 | 0.650 | 0.675 | 0.599 | 0.579 |
| 4 | 2 | 0.767 | 0.546 | 0.604 | 0.607 | 0.570 |

M4 fits its training papers far better than it predicts new ones (about 0.81 against 0.65); M1 shows
almost no gap. This is the expected sign of a large model on about 600 training papers per fold, and
the reason early stopping on held-out families matters. Each fold took about five minutes on the GPU.

![Training curves](figures/01_training_curves.png)

## CPU time

Fold 0's M4 on the processor, float32, 6 threads, 60 development papers, tokenizing plus one forward
pass, after a warm-up call: median 0.37 s, 95th percentile 0.52 s, slowest 0.95 s. The limit is 10 s.
Loading the model (about 290 MB) is not included and happens once per session.

## Limits

- One seed and one repeat. A different seed could move M4 by a few hundredths.
- Papers longer than 1,024 tokens are cut at the end: 4 of 960.
- No final-test number yet. The rules allow M4 or M5 to be scored once on the nine final-test
  committee-years as a confirmation; that has not been done, because which model to confirm has not
  been chosen.
- Using M4 in the tool would add PyTorch, a 290 MB model and code each team member must be able to
  explain.

## How to reproduce

```
.venv-gpu/Scripts/python.exe pooled_finetune.py download   # pinned encoder weights, checked by SHA-256
.venv-gpu/Scripts/python.exe pooled_finetune.py train      # five folds, about 25 minutes on the GPU
.venv-gpu/Scripts/python.exe pooled_finetune.py pad        # padding scores for the held-out papers
.venv-gpu/Scripts/python.exe pooled_finetune.py cputime    # run alone, nothing else on the machine
.venv-gpu/Scripts/python.exe pooled_finetune.py evaluate   # results.json and figures/ in this folder
```

Intermediate files (checkpoints, scores with paper IDs) stay in `artifacts/finetune/`, which is not
committed.
