# Reproducing the results

The papers and grades are private (`data/` and `artifacts/` are git-ignored), so an outside reviewer
cannot rerun the study itself. This page gives what can be checked from the repository alone (parts 1
and 2), the full rerun for someone who holds the data (part 3), and where each headline number comes
from (part 4). Python 3.12. Parts 1 and 2 need only the API's pinned requirements:

```bash
python -m pip install --no-deps -r requirements-api.txt
python -m pip install httpx==0.29.0
```

## 1. Verify the recorded results from the committed records

```bash
python scripts/verify_results.py
```

It runs no model and reads no paper. From the per-committee-year values committed in `docs/runs/`, it
recomputes every mean and every 95% interval with `pooled_eval.family_interval`, the function that wrote
them, and prints one row per check (check, recorded, recomputed, tolerance, status). It exits with status
1 if any check fails. `tests/test_verify_results.py` runs the same checks in the unit tests.

What it checks:

1. **Development comparison** (`development_committee_scores.csv` against `development_results.json`):
   B0, M1 and M3 means and intervals, M1 - B0 with its paired family-bootstrap interval, then every arm
   and every paired difference, overall and by year.
2. **Final test** (`final_test_results.json`, `per_committee_year`): B0, M1 and M3, and the recorded
   M3 - B0 and M3 - M1, overall and by year. It also prints two paired differences that no record holds,
   **M1 - B0** and **M4 - B0 on the final test** (M4 is the model the tool now ranks with), overall and by
   year, with the same `family_interval` and seed as the recorded differences. M4's values come from
   `final_test_confirmation.json` and B0's from `final_test_results.json`, after a check that both files
   list the same nine committee-years. They are summaries derived on 2 December 2026 from the recorded
   per-committee-year values, not a new run of the final test (no model is run and no test paper is read);
   like every recomputed value, their bounds carry the records' 4-decimal rounding (about 0.0001).
3. **Fine-tuned encoder (M4)**: the final-test confirmation (`final_test_confirmation.json`) is recomputed
   in full: M4's mean and interval and the paired M4 - M1, and the count of committee-years where M4 is
   ahead; its M1 values are checked to be the 26 November final test's. The development record
   (`results.json`) holds no per-committee values (they were left out on purpose, see
   `pooled_finetune.evaluate`), so its intervals **cannot** be recomputed; only the consistency of its
   means (M4 - M1 equals M4's mean minus M1's) is checked.
4. **Split integrity**: no committee family and no committee-year is in both the development part and the
   final test; 31 + 9 committee-years, 23 + 6 families and 960 + 271 papers add up to the 40, 29 and 1,231
   recorded in `models/pooled_surface.json`; the encoder runs used the same parts.
5. **Model identity**: the SHA-256 of `models/pooled_surface.json` against the hash quoted in
   `docs/decision_case.md`, and the encoder hash in `models/encoder_m4.json` against
   `final_test_confirmation.json`, `timing_with_encoder.json`, `README.md` and `docs/decision_case.md`.
   The ridge's quoted hash (`7c626d40...`) is the hash of the file **with CRLF line endings** (a Windows
   checkout); the file as stored in Git (LF) hashes to `a47cd351...`. The check accepts either line ending
   and prints both. `.gitattributes` now keeps `models/*.json` and `docs/expected/*.csv` as LF on every
   platform (`text eol=lf`), so a fresh checkout hashes to `a47cd351...` on Windows, macOS, Linux and in
   the Docker image, which is also what `GET /health` reports there.
6. **README against the records**: the results table and the quoted results of rules R2 to R4, the
   cross-year result and the encoder section, at their printed precision.

Tolerances, each from its cause:

| Tolerance | Applies to | Reason |
|---|---|---|
| 0.0001 | Means and interval bounds of per-committee-year values | The records store 4 decimals. A mean or a bootstrap percentile of inputs that are each off by at most 0.00005 is off by at most 0.00005, and the recorded result is itself rounded (another 0.00005). |
| 0.00015 | Paired differences of two recorded arms | Each per-committee difference of two 4-decimal values is off by at most 0.0001, plus 0.00005 for rounding the recorded result. |
| 0.0001 | The encoder's final-test M4 - M1 | M1 was read from the 4-decimal record when the confirmation was computed, so only M4's rounding and the result's remain. |
| printed precision | Numbers quoted in README.md | A value quoted to p decimals matches a 4-decimal record r when it is within 0.5 x 10^-p + 0.00005 of r, i.e. when it is a correct rounding of some value that rounds to r. |
| exact | Counts, names, hashes | |

No Monte Carlo allowance is needed. `pooled_eval.py` averages each committee-year over the ten repeats
first (`mean_scores`) and bootstraps those averages (`summarise` -> `family_interval`: 2,000 resamples of
whole families, `numpy.random.default_rng(20261126)`, families in sorted order). The committed values are
those averages, so the recomputation draws the same resamples; a gap beyond rounding would be a real
discrepancy.

## 2. Run the tool on the synthetic sample and compare with the expected result

```bash
python scripts/check_sample.py
```

It ranks the ten invented papers of `sample/2026/nine-seas-assembly` with the ridge forced, through
`grade.py` and through the API (`POST /rank`, FastAPI test client), compares both with
`docs/expected/nine-seas-assembly_ridge.csv`, prints the tool's ranks beside the baseline's (rank by body
word count, B0) and the order of the invented scores, and ends with `MATCH` or the list of differences
(exit status 1). The scores are invented: agreement on the sample shows that the code runs, not how well
the model ranks. See [`docs/expected/README.md`](expected/README.md).

With Docker, `python scripts/docker_smoke.py --build` builds the image, starts it, posts the same
committee to `/rank` and compares the answer with the same file. The image was first built and
smoke-tested on 3 December 2026; `.github/workflows/ci.yml` runs the same check on every push.

## 3. The full rerun (needs the private data)

The papers and grades are under `data/` on the team's machines; they are not in the repository or the
image. Who owns data collection is recorded in [`CONTRIBUTIONS.md`](../CONTRIBUTIONS.md) ("Data collection,
joining grades to files, exclusions, the delegates' consent and the anonymised papers"; the owner is still
marked TO FILL there). The commands are in the run READMEs:
[two-year study](runs/2026-11-26-pooled-strategy/README.md#how-to-reproduce) and
[fine-tuned encoder](runs/2026-11-27-finetuned-encoder/README.md#how-to-reproduce).

```bash
python pooled_data.py join       # grades + files, exclusions, final-test split
python pooled_data.py extract    # text and sections
python embeddings.py --input artifacts/pooled/papers.jsonl --output artifacts/pooled/minilm.npz
python pooled_eval.py development
python pooled_model.py train     # models/pooled_surface.json
```

`pooled_eval.py final` and `pooled_finetune.py confirm` refuse to run a second time (their output files
exist) and must not be rerun: the final test was opened once. The encoder (`pooled_finetune.py download`,
`train`, `pad`, `cputime`, `evaluate`, `train-final`) needs a CUDA GPU, PyTorch, transformers,
sentencepiece and protobuf (versions in the encoder run README; protobuf 7.36.2 was tested); GPU training is not bit-for-bit reproducible.

Settings, from the code:

| Setting | Value | Where |
|---|---|---|
| Final-test split | 20% of committee families (6 of 29), seed 20261126, redrawn with seed + 1 until each year has at least 2 test committee-years | `pooled_data.SPLIT_SEED`, `TEST_SHARE`, `draw_split` |
| Development folds | 5 family folds, `StratifiedGroupKFold` by year, shuffled, seed 20261126 + repeat, 10 repeats | `pooled_eval.cross_validate`, `--folds`, `--repeats` |
| Ridge penalty grid | 0.1, 1, 10, 100, 1,000, 10,000, 100,000, chosen inside the training families with `GroupKFold` (4 folds or fewer), mean squared error | `pooled_eval.ALPHAS`, `fit_ridge` |
| Intervals | 95% percentile bootstrap over committee families, 2,000 resamples, seed 20261126 | `pooled_eval.family_interval` |
| Encoder (M4) | seed 20261127, the five folds of the study's first repeat, settings recorded in `results.json` > `settings` | `pooled_finetune.py`, `results.json` |

## 4. Where each headline number comes from

| Number (README) | Record file > key | Written by | Input | Settings |
|---|---|---|---|---|
| Development B0 0.440 [0.377, 0.499], M1 0.585 [0.530, 0.637], M2 0.565 [0.509, 0.622], M3 0.617 [0.565, 0.668] | `docs/runs/2026-11-26-pooled-strategy/development_results.json` > `spearman` > arm > `all`; per committee-year in `development_committee_scores.csv` | `python pooled_eval.py development` | `artifacts/pooled/papers.jsonl` (960 development papers), `artifacts/pooled/minilm.npz` for M2 and M3 | 5 folds x 10 repeats, seed 20261126 + repeat; penalty grid above; bootstrap 2,000, seed 20261126 |
| Development M1 - B0 +0.145 [0.106, 0.192]; M3 - M1 +0.032 [0.007, 0.059]; R2, R3 (M2), R4 | `development_results.json` > `differences` > `R1 M1 pooled - B0`, `R3 M3 pooled - M1 pooled`, `R2 ...`, `R3 M2 ...`, `R4 ...` > `all` | the same command | the same | paired over committee-years, the same bootstrap |
| Final test B0 0.491 [0.383, 0.582], M1 0.607 [0.487, 0.704], M3 0.638 [0.537, 0.727] | `docs/runs/2026-11-26-pooled-strategy/final_test_results.json` > `spearman` > arm > `all`; per committee-year in `per_committee_year` | `python pooled_eval.py final --model M3` (once, 26 November 2026; refuses to rerun) | trained on the 960 development papers, scored on the 271 final-test papers of `artifacts/pooled/papers.jsonl` | ridge penalty chosen as above (`m1_alpha` 100 recorded); the same bootstrap |
| Final test M3 - B0 +0.147 [0.086, 0.209], M3 - M1 +0.031 [0.003, 0.066] | `final_test_results.json` > `differences` > `M3 - B0`, `M3 - M1` > `all` | the same | the same | the same |
| Final test M1 - B0 (no record holds it) | none; printed by `scripts/verify_results.py` as DERIVED, from `final_test_results.json` > `per_committee_year` > `M1` and `B0 length only` | `python scripts/verify_results.py` (derived on 2 December 2026; not a new run of the final test) | the committed record | paired over the nine committee-years; `pooled_eval.family_interval`, 2,000 resamples, seed 20261126 |
| Final test M4 - B0 (no record holds it) | none; printed by `scripts/verify_results.py` as DERIVED, from `final_test_confirmation.json` > `per_committee_year` > `M4` and `final_test_results.json` > `per_committee_year` > `B0 length only` | `python scripts/verify_results.py` (derived on 2 December 2026; not a new run of the final test) | the two committed records, checked to list the same nine committee-years | the same |
| Encoder development M4 0.648 [0.586, 0.703], M5 0.647 [0.591, 0.697], ridge 0.582 [0.526, 0.633], M4 - M1 +0.067 [0.021, 0.109] | `docs/runs/2026-11-27-finetuned-encoder/results.json` > `spearman` > M4 / M5 / M1 > `all`; `differences` > `M4 - M1` > `all` | `pooled_finetune.py train`, then `evaluate` | the 960 development papers; fold scores in `artifacts/finetune/fold0-4/` (not committed) | one repeat of the study's folds; `settings` in the same file (seed 20261127); bootstrap 2,000, seed 20261126 |
| Encoder final test M4 0.648 [0.507, 0.760] against 0.607 [0.487, 0.704], M4 - M1 +0.041 [-0.012, 0.070], 5 of 9 ahead | `final_test_confirmation.json` > `spearman` > M4 / M1 > `all`; `differences` > `M4 - M1` > `all`; `per_committee_year` | `pooled_finetune.py train-final`, then `confirm` (once, 28 November 2026; refuses to rerun) | the 271 final-test papers; M1 read from `final_test_results.json` | bootstrap 2,000, seed 20261126 |
| 1,231 papers, 40 committee-years, 29 families | `models/pooled_surface.json` > `papers`, `committee_years`, `families`; development part in `development_results.json`, final test in `final_test_results.json` | `python pooled_model.py train`; `pooled_eval.py` | `artifacts/pooled/papers.jsonl` | split seed 20261126 |
| Encoder weights SHA-256 `86f61840...` | `final_test_confirmation.json` > `model_sha256`; `models/encoder_m4.json` > `weights_sha256` | `pooled_finetune.py confirm` | `artifacts/finetune/final/model.safetensors` (not committed, 568 MB) | |
