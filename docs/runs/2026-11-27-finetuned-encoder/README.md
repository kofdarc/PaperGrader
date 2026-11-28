# Fine-tuned text encoder, 27 November 2026

Does a pretrained text encoder, trained further on these papers and marks, rank papers inside a
committee better than the deployed surface-feature ridge (M1), and is it harder to game? The rules
were fixed before any code existed: `WORK_LOG.md`, 27 November 2026, "Fine-tuned text encoder: rules
fixed before any run". This folder holds the outputs. Only aggregates are stored here: no paper IDs,
no text. The development results hold no per-committee scores; the final-test confirmation holds one
Spearman per committee-year, as the 26 November final test does.

- **M1:** the ridge on 15 surface features, recomputed on exactly the same folds, so every
  comparison is paired.
- **M4:** `microsoft/deberta-v3-small` (pinned revision `a59be8a`), fine-tuned with a pairwise loss
  inside each committee-year, body text cut at 1,024 tokens.
- **M5:** M1 and M4 averaged on a within-committee rank scale, half and half.

Development papers only: 960 papers, 31 committee-years, 23 families, five family folds of the
study's first repeat. The nine final-test committee-years were not read or scored during development.
Afterwards M4 alone was scored on them once, as a confirmation: see "Final-test confirmation (28
November 2026)" below.

## Answer

Both M4 and M5 pass decision rule R9: each is more accurate than M1, with an interval above zero,
and each is easier to game than M1 on none of the averages. The experiment did not change the tool;
on 28 November the team decided to rank with M4, with M1 as the fallback (see "Decision reversed").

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
was not fixed in advance. It was made afterwards, on these development results, in favour of M4 (one
model, much harder to pad); the reasons are in `WORK_LOG.md`, 28 November 2026.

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
Loading the model (a 568 MB weight file once fine-tuned; the pretrained download is about 290 MB) is
not included and happens once per session.

## Limits

- One seed and one repeat. A different seed could move M4 by a few hundredths.
- Papers longer than 1,024 tokens are cut at the end: 4 of 960.
- The final-test confirmation (below) covers M4 only; M5 was not scored on the final test.
- Using M4 in the tool would add PyTorch, a 568 MB weight file and code each team member must be able
  to explain.

## Final-test confirmation (28 November 2026)

The rules allowed one model to be scored once on the nine final-test committee-years, beside M1. M4
was chosen on the development results above. The rules were written and committed before the model
was trained: `WORK_LOG.md`, 28 November 2026, "Final-test confirmation of the fine-tuned encoder:
rules fixed before the run". Output: `final_test_confirmation.json`. M1's numbers are read from
`docs/runs/2026-11-26-pooled-strategy/final_test_results.json`, not recomputed.

**The model scored.** One M4 trained by the development procedure on all 960 development papers
(758 to fit, 202 in five held-aside families to choose the epoch), seed 20261127. It chose epoch 6,
the last allowed one; inner validation was flat over the last three epochs (0.744, 0.744, 0.745 for
epochs 4 to 6). Weight file SHA-256:
`86f6184096a17063e5bed8146f00ccddce76ffe7884c45bc9b961561f0199ab6`.

| Mean Spearman within committee-year, 95% family interval | All (9 c-y, 6 families) | 2025 (5 c-y) | 2026 (4 c-y) |
|---|---|---|---|
| M1, surface-feature ridge | 0.607 [0.487, 0.704] | 0.589 [0.430, 0.695] | 0.630 [0.507, 0.753] |
| M4, fine-tuned encoder | 0.648 [0.507, 0.760] | 0.613 [0.388, 0.762] | 0.692 [0.597, 0.806] |
| M4 - M1, paired | +0.041 [-0.012, 0.070] | +0.024 [-0.042, 0.077] | +0.062 [-0.005, 0.123] |

271 papers. Intervals: bootstrap over committee families, 2,000 resamples, seed 20261126, as in
`pooled_eval.py`.

| Committee-year | M1 | M4 | M4 ahead |
|---|---|---|---|
| 2025, Historical Supreme Soviet Council | 0.758 | 0.865 | yes |
| 2025, General Assembly Fourth Committee | 0.444 | 0.374 | no |
| 2025, General Assembly Sixth Committee | 0.417 | 0.403 | no |
| 2025, Human Rights Council I | 0.538 | 0.660 | yes |
| 2025, Human Rights Council II | 0.787 | 0.761 | no |
| 2026, Council of the European Union | 0.744 | 0.701 | no |
| 2026, International Criminal Court | 0.546 | 0.591 | yes |
| 2026, General Assembly Sixth Committee | 0.468 | 0.604 | yes |
| 2026, Human Rights Council | 0.763 | 0.873 | yes |

**Reading, under the rules written beforehand: confirmed, not clearly confirmed.** M4 - M1 is above
zero (+0.041), so the development gain has the same sign on the final test; its interval includes
zero (-0.012 to 0.070), so the final test does not show the gain is real on its own. M4 is ahead in 5
of the 9 committee-years. The gain is smaller than in development (+0.067 [0.021, 0.109]).

**Limits of this check.**

- Nine committee-years in six families: the interval is wide, and one or two committees move the mean.
- These committees were opened for M1 and M3 on 26 November, so this is a check, not a pristine test.
  The next conference is the untouched test.
- One training run with one seed. Fine-tuning varies from run to run, and this was not repeated.
- The scored model chose the last allowed epoch with inner validation flat, so it is not clear that
  six epochs was the best stopping point, or that more would not have changed it.
- Padding was not measured on the final-test papers (the rules said so). The padding results above
  are development papers only.

## Decision

*Reversed later the same day: the tool now ranks with M4, with M1 as the fallback. See "Decision
reversed (28 November 2026)" below. The first decision is kept here as it was written.*

The grading tool keeps M1, the ridge on 15 surface features. M4 is recorded as the recommended next
model, to be confirmed at the next conference. Reasons:

1. **The final-test gain is not settled.** It is positive but its interval includes zero (+0.041
   [-0.012, 0.070]); nine committee-years cannot settle it.
2. **One run, one seed.** Fine-tuning varies between runs, and this run was not repeated.
3. **The padding result is narrower than it looks.** M4's strongest result, resistance to padding
   (mean gain 5.4 [4.2, 6.6] against 31.2 [30.3, 32.1] percentile points; filler lowers a paper's rank
   instead of raising it), was measured on development papers only and against the team's own
   synthetic attacks. Keyword stuffing written as distinct sentences still lifts a paper by 35.0
   [32.5, 37.5] points.
4. **Shipping cost.** A 568 MB weight file that cannot go in git, PyTorch in the tool and in the Docker
   image, a GPU to retrain it, and weights no one can read (the ridge's 15 weights can be read).
5. **The course asks that the final level of model complexity be justified.** The evidence so far
   says "promising", not "proven".

**What would change it.** M4, frozen now (the weight file above, SHA-256
`86f6184096a17063e5bed8146f00ccddce76ffe7884c45bc9b961561f0199ab6`), is scored once at the next
conference beside M1 and beats it with a paired interval entirely above zero, and its padding gain,
measured on that conference's papers, stays lower than M1's.

**What the team gains regardless.** A measured answer to "is traditional machine learning enough for
text here?": the count-based model is a strong baseline; a fine-tuned text encoder is better on the
evidence so far and much harder to pad with filler; and the simple model stays deployed until that is
confirmed.

## Decision reversed (28 November 2026)

The decision above ("the grading tool keeps M1") was changed later the same day at the team's request.
The team asked "if we can make a better one why dont we?" and decided that the tool should rank with
M4, with M1 as an automatic fallback. The team also stated two facts that bear on using the papers at
all: the delegates' papers are anonymised, and the delegates signed consent to the use of their data.

**For the switch.**

- M4 is ahead wherever it has been measured: +0.067 [0.021, 0.109] in development and +0.041
  [-0.012, 0.070] on the one final-test confirmation, ahead in 5 of 9 final-test committee-years.
- It is much harder to pad with filler: filler lowers a paper's rank under M4 instead of raising it,
  and the mean gain over the eight manipulations is 5.4 against 31.2 percentile points for M1.
- It leans on length about half as much (the longest third over-ranked by 6.1 against 11.2 rank points).
- It is fast enough on a CPU (below), and the fallback keeps the tool working where M4 cannot run.

**Against it (the reasons for the first decision, which still hold).**

- The final-test interval includes zero: "better on the evidence so far", not proven.
- One training run with one seed; fine-tuning varies between runs.
- Keywords written as fresh sentences still lift a paper about 35 percentile points under M4, and the
  padding results come from development papers and the team's own attacks.
- Its weights cannot be read, and they live outside git (568 MB), so a machine without them ranks
  differently.

**How the tool uses M4 (`encoder_rank.py`).**

- **Exactly the tested file.** The tool uses `artifacts/finetune/final/model.safetensors` only if its
  SHA-256 is `86f6184096a17063e5bed8146f00ccddce76ffe7884c45bc9b961561f0199ab6`, the hash in
  `final_test_confirmation.json`. Nothing was retrained, fine-tuned, averaged or changed. A retrained
  file has another hash and no test behind it, so the tool falls back to M1 and says so.
- **Fallback.** The tool ranks with M1, exactly as before, when the ridge is asked for (`--ridge`,
  `PAPERGRADER_RIDGE_ONLY=1`), when the weights folder or its files are missing (default
  `artifacts/finetune/final`, or `--encoder` / `PAPERGRADER_ENCODER`), when PyTorch, transformers or
  sentencepiece are not installed, when the pinned tokenizer files are missing or changed, when the
  hash does not match, or when loading or scoring fails. A mismatching hash is not an error. Every
  output says which model ranked and why it fell back: the report's first line, the CSV's
  `ranked_by` and `ranked_by_note` columns, the ranking page, and the API's `/rank` and `/health`.
- **Inference.** On the CPU, one paper at a time, the body text of the four sections cut at 1,024
  tokens, through `pooled_finetune.py`'s own `load_model`, `tokenize`, `score` and `body_text`. The
  model is loaded once per run or per server, on the first committee, so a ridge-only run never
  imports PyTorch.
- **Criterion ranks** (introduction, national, international, resolutions) still come from M1's
  criterion targets: M4 predicts the total only.
- **The slim Docker image stays ridge-only** (no PyTorch, no weights). The API run locally with the
  weights present ranks with M4.

**Putting M4's scores on the tool's scale** (`models/encoder_m4.json`, written by
`pooled_finetune.py calibrate` from development rows only; the final test was not read). The tool's
likely rank range and model-versus-dais flag work in "deviations": distances from the committee
average in 2026 rubric points, compared with one typical error. M4's raw score has no unit, so it is
standardised within the committee and multiplied by one slope, fitted by least squares through the
origin on the development out-of-fold scores of the five folds: the human score's within-committee
z-score times the pooled 2026 within-committee spread (10.82 points, as `pooled_model.py` converts the
ridge), against M4's within-committee z-score.

| Number | Value |
|---|---|
| Slope | 7.11 points per within-committee standard deviation of the M4 score (0.657 in z units) |
| Typical error (within-committee RMSE of the total, 2026 points, averaged over the 20 development 2026 committee-years) | 7.52 points |
| The same measure for M1 on the same folds | 7.67 points (the tool's 7.7 for M1 is over all papers and 24 committee-years) |
| Award reading list, top 40% (rule R8's share, kept, not re-chosen): best paper on the list | M4 94% [84, 100] of 31 development committee-years; M1 on the same folds 94% [84, 100]; M4 - M1 = 0 (the same committee-years) |

The slope and the error come from the same out-of-fold scores (one fitted number). The award hit rate
uses `pooled_awards.run_part` and its family bootstrap (2,000 resamples, seed 20261126) on one repeat
of the folds; the tool's 94% [84, 100] for M1 is the mean over ten repeats. The lower bound, 0.84, is
at or above the 0.80 that R8 required of M1.

**CPU time with M4 through the real grading path** (`timing_with_encoder.json`):
all 819 papers in the 24 committee folders of 2026, the same
settings as the ridge's `timing_with_guard.json` (12 threads for the other stages, 6 PyTorch threads,
padding guard on, no emblem bank), every stage of `grade.py` with M4 ranking:

| Seconds per paper | Median | 95th percentile | Slowest |
|---|---|---|---|
| Whole path (read, split, format checks, ridge, guard, encoder) | 0.47 | 0.75 | 3.93 |
| The encoder's part (tokenize and one forward pass) | 0.31 | 0.47 | 0.98 |

Loading the model takes 5.9 s once per run or server, and checking the weight file's hash 0.6 s. Peak
memory with the model loaded: 1.52 GB (0.46 GB with the ridge alone). All well inside the 10-second
limit. The slowest papers are slow mostly because of reading their files (up to 3.1 s); the encoder
takes at most 0.98 s.
**How it was run:** the ordinary `.venv` lacks sentencepiece, which the tokenizer needs. For this
run only, sentencepiece 0.2.3 was borrowed from `.venv-gpu` by appending that environment's
site-packages at the end of the module search path, so every other package came from `.venv`.
Nothing was installed.

**Risks accepted.** The final-test interval includes zero; one seed; a model whose weights cannot be
read; weights outside git, so the tool's behaviour depends on the machine (every output says which
model ranked). **Still open:** repeated seeds; padding attacks written by someone else; the first
untouched test of M4 as the tool's model at the next conference (`docs/decision_case.md`, section 4);
the Docker build.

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

**The confirmed model.** Its weights (568 MB) are not in the repository. They are rebuilt with:

```
.venv-gpu/Scripts/python.exe pooled_finetune.py train-final   # one M4 on all 960 development papers, about 6 minutes
```

This writes `artifacts/finetune/final/` (`model.safetensors`, `result.json` with the chosen epoch and
the file's SHA-256). `pooled_finetune.py confirm` scored the final test with that model on 28
November; it refuses to run again because `final_test_confirmation.json` exists, and it must not be
rerun.

- **Environment:** `.venv-gpu`, a separate virtual environment with PyTorch built for CUDA (here
  torch 2.15.0+cu132, transformers 5.24.1, sentencepiece 0.2.3) and an NVIDIA GPU. It has no
  requirements file. The ordinary `.venv` (checked 28 November) has a CPU build of PyTorch (2.15.0+cpu)
  and transformers 5.24.1, which load the weights, but not sentencepiece, which the DeBERTa-v3
  tokenizer needs; without it the tool falls back to the ridge.
- **Not bit-for-bit reproducible.** Seeds are fixed, but GPU training is not deterministic, so a
  retrained model will differ slightly from the confirmed one and will have a different SHA-256. The
  frozen model for the next conference is the file with the hash above, kept outside git; a retrained
  copy is not that model.
