# Alternatives to the hand-crafted ridge model

29–30 October 2026. Exploratory: every run below used the same 2026 committees as model selection,
so none of it is a clean test. Full reports are written beside each run under `artifacts/` (ignored by
git); the commands below rebuild them.

Unless stated, runs use the 683 section-cleared papers, 24 committees, five committee-held-out folds
repeated ten times (seed 20261026) and ridge penalties 0.1 to 10000, exactly as
`artifacts/baselines/minilm`. Differences are paired by committee against the deployed hand-crafted
model, with 10,000 committee bootstrap resamples (seed 20261029).

## Summary, total score

| Alternative | Total Spearman | Minus hand-crafted (0.648) |
| --- | ---: | --- |
| MiniLM embeddings + hand-crafted | 0.664 | +0.016 (-0.028 to +0.060) |
| bge-m3 embeddings + hand-crafted | 0.638 | -0.009 (-0.059 to +0.032) |
| Endnote features + hand-crafted | 0.656 | +0.008 (-0.005 to +0.021) |
| Qwen2.5-3B zero-shot rubric grader | IMF only, content 0.225 | -0.322 on content (-0.663 to +0.033) |
| Blend of hand-crafted and MiniLM + hand-crafted rankings, weight chosen in the training folds (3 November) | 0.693 | +0.045 (+0.019 to +0.073) |

Of the single models, none establishes an improvement. A single human agrees with the other
graders at 0.607, so gains of a few hundredths are below what 24 committees can detect. The nested
blend is the one exception; see the last section.

## bge-m3 embeddings

`BAAI/bge-m3` at revision 5617a9f61b028005a4858fdac845db406aefb181 (568M parameters, 8,192 tokens):
every section fits in one pass, unlike MiniLM's 256-token chunks. Alone it scores 0.626 on the total,
and loses reliably on resolutions (0.617 vs 0.681). Combined with hand-crafted features it is 0.026
below MiniLM + hand-crafted (-0.062 to +0.009).

```powershell
.\.venv\Scripts\python.exe embeddings.py --model BAAI/bge-m3 --revision 5617a9f61b028005a4858fdac845db406aefb181 --output artifacts/embeddings/bge_m3.npz --threads 16 --batch-size 8
.\.venv\Scripts\python.exe baselines.py --embeddings artifacts/embeddings/bge_m3.npz --output artifacts/baselines/bge_m3 --alphas 0.1,1,10,100,1000,10000 --skip-proposal-baselines
```

## Zero-shot small language model

`slm_grade.py` runs Qwen/Qwen2.5-3B-Instruct (revision aa8e72537993ba99e69dfaafa59ed015b17504d1)
locally with the `gemini_compare.py` rubric wording, one prompt per section. The score is the
probability-weighted 1–9 rating, rescaled to the criterion maximum. It takes about 24 s per paper on
CPU, so it was run on one committee: the International Monetary Fund (46 papers, three graders who
each graded every paper; paper-bootstrap intervals).

| Content total | Against corrected labels | Against the other two graders |
| --- | ---: | ---: |
| One human | | 0.566 |
| Hand-crafted ridge | 0.547 | 0.535 |
| Qwen2.5-3B | 0.225 | 0.214 (-0.353 vs human, -0.673 to -0.044) |

Its scores are compressed (median 82.8/95) and weakest on introduction and international. It was not
run on other committees. In a one-off outside test, which is not part of the project, Gemini with the
same rubric matched the ridge model, so model size matters.

```powershell
.\.venv\Scripts\python.exe slm_grade.py --committee "International Monetary Fund"
.\.venv\Scripts\python.exe -m scripts.slm_one_committee
```

## Endnote placement

Text extraction keeps note text but drops the reference marks. `citations.py` reads the marks from
the Word files (Word note references and typed superscript numbers) and assigns each body sentence
to its section by matching the extracted section text, leaving splits and redactions unchanged.
563 of 690 Word papers have marks (median 9). Thirteen features: notes per section, cited-sentence
share per section, and the cited share of factual national and international sentences (the guide's
endnote-per-action rule).

| Target | Hand-crafted | + endnote features |
| --- | ---: | --- |
| National | 0.516 | 0.528 (+0.012, -0.005 to +0.029) |
| International | 0.506 | 0.521 (+0.015, -0.013 to +0.043) |
| Total | 0.648 | 0.656 (+0.008, -0.005 to +0.021) |

Alone they rank above chance on every target (0.383 on the total, permutation p <= 0.002), but mark
counts correlate about 0.5 with the existing reference-length features.

```powershell
.\.venv\Scripts\python.exe citations.py
.\.venv\Scripts\python.exe baselines.py --citations artifacts/citations/features.csv --output artifacts/baselines/citations --alphas 0.1,1,10,100,1000,10000 --skip-proposal-baselines
```

## Narrow checklist questions (pilot)

`slm_extract.py` asks the same Qwen2.5-3B six narrow questions from the guide-based checklist on 20
random International Monetary Fund papers (seed 20261030), instead of a grade. Each counted item
must come with a quote sharing at least 75% of its words with the section, and duplicates count
once. The questions are introduction stance, national actions, international actions,
recommendations, and how many recommendations include oversight or a risk with a response.

The reference labels came from Claude (claude.ai) using a fixed prompt with the same definitions, not
from a person, so this measures agreement with a stronger model.

| Question | Reference mean | Qwen mean | Exact | Within one | Spearman |
| --- | ---: | ---: | ---: | ---: | ---: |
| Introduction stance (0/1) | 0.60 | 0.04 | accuracy 0.45 | | 0.34 |
| National actions | 3.50 | 3.85 | 0.55 | 0.70 | 0.64 |
| International actions | 2.60 | 4.30 | 0.25 | 0.60 | 0.14 |
| Recommendations | 4.30 | 5.70 | 0.25 | 0.60 | 0.21 |
| With oversight | 2.10 | 0.70 | 0.25 | 0.50 | 0.35 |
| With risk | 2.35 | 0.20 | 0.10 | 0.35 | 0.23 |

Only national actions is usable. Qwen overcounts international actions and recommendations. It
lists named organisations and already-taken measures, for example three "recommendations" for a
paper whose solutions section only lists past national policy. It also rarely grants oversight or
risk. The stance question answered No on almost every paper. A reworded question ("does this
introduction say what the country supports, believes, proposes or is committed to") reached
accuracy 0.70 and Spearman 0.58. Always answering Yes scores 0.60, and the wording was chosen on
these same 20 papers, so the gain is small and optimistic.

```powershell
.\.venv\Scripts\python.exe slm_extract.py run --offline
.\.venv\Scripts\python.exe slm_extract.py compare --labels artifacts/slm_extract/labels.csv
```

## Quote-backed binary rubric features

The four features measure explicit position, concrete national action, concrete international
action, and an actionable future recommendation with a responsible actor and implementation method.
The local SLM returns one supporting quote or `NONE`. Code checks that a quote appears contiguously
in the section after case and whitespace normalization. Human review is still needed to establish
whether the quote supports the criterion. Empty sections and unverified replies are recorded
separately from `NONE` and encoded as 0.5 for this experiment.

Run both commands on the same reviewed input. Use `--offline` on extraction when the model is
already cached. The default evaluation requires five committees with at least three papers per
committee for meaningful rank metrics. For a three- or four-committee pilot, set `--folds 3`.

```sh
python slm_features.py --padding
python baselines.py --input artifacts/dataset/training_ready.jsonl --eligibility reviewed \
  --slm-features artifacts/slm_features/features.jsonl --skip-proposal-baselines \
  --output artifacts/baselines/slm_features
```

`summary.csv` compares the 15-feature ridge, the four-feature SLM ridge, and the combined ridge.
`slm_comparison.csv` reports paired changes in Spearman and RMSE on the same held-out committees.
Positive Spearman and negative RMSE changes favor the alternative. Constant predictions produce
undefined Spearman, so check the paired committee count alongside each result.
`slm_padding.csv` shows how far a paper moves when generic filler is appended to its resolutions,
using held-out models from the first repeat. Extraction writes quote evidence and prints status
counts per feature. Keep these artifacts with the reviewed dataset. Human yes/no judgments are
needed to measure extraction accuracy separately from grade prediction.

## Nested blend (3 November)

The rho notebook found that averaging the two models' rankings 50/50 beat either alone, but the
blend was tried after seeing these committees. `blend.py` repeats it with the weight chosen inside
each outer fold. The two ridge models are refitted in four inner committee folds of the training
committees. The weight (0 to 1 in steps of 0.1) with the best inner mean committee Spearman is kept
and applied to the held-out committees. Each model's predictions are divided by their spread before
blending. The outer predictions of both models match `artifacts/baselines/minilm` to 3e-14, so the
comparison is paired. A test checks that changing held-out labels changes neither the weight nor any
prediction.

| Criterion | Hand-crafted | MiniLM + hand-crafted | Equal blend | Nested blend, minus hand-crafted |
| --- | ---: | ---: | ---: | --- |
| Introduction | 0.409 | 0.377 | 0.427 | 0.418, +0.009 (-0.020 to +0.037) |
| National | 0.516 | 0.494 | 0.551 | 0.548, +0.032 (+0.010 to +0.053) |
| International | 0.506 | 0.512 | 0.553 | 0.550, +0.043 (+0.007 to +0.080) |
| Resolutions | 0.681 | 0.678 | 0.717 | 0.715, +0.033 (+0.012 to +0.057) |
| Format (diagnostic) | 0.384 | 0.290 | 0.383 | 0.377, -0.007 (-0.023 to +0.009) |
| Total | 0.648 | 0.664 | 0.698 | 0.693, +0.045 (+0.019 to +0.073), ahead in 19 of 24 |

The chosen weights centre near 0.5 on the total (median 0.5, range 0.3 to 0.7). Introduction and
format lean toward the hand-crafted model (medians 0.3 and 0.2). Nesting costs little: the nested
blend is within 0.01 of the fixed equal blend on every criterion.

Against the human benchmark (549 papers, 19 committees, mean of at least two other graders):

- **One held-out human vs the model:** total 0.685 against 0.607, +0.078 (+0.037 to +0.122). The
  deployed model was +0.018 (-0.025 to +0.066).
- **Panel replacement:** replacing one grader with the blend changed panel agreement by +0.018
  (-0.004 to +0.038), against -0.005 for the deployed model.
- **Top 3:** 0.44 against 0.36 for one human, +0.08 (-0.01 to +0.16).

Why both models are needed: one ridge fit on 15 counts plus 1,536 embedding dimensions shares a
single penalty, which shrinks one of the two signals. Averaging two separately tuned models avoids
this.

Limits: nesting removes the optimism of choosing the weight, but not of choosing to blend, or of
choosing MiniLM. Both were decided after seeing these committees. The clean test is the next
conference. Deploying it would add MiniLM inference to `grade.py`, so the CPU timing in Stage 0
must include it.

```powershell
.\.venv\Scripts\python.exe blend.py
.\.venv\Scripts\python.exe benchmark.py --predictions artifacts/baselines/blend/predictions.csv --models handcrafted,blend_nested --output artifacts/benchmark/blend
.\.venv\Scripts\python.exe awards.py --predictions artifacts/baselines/blend/predictions.csv --models handcrafted,blend_nested --output artifacts/awards/blend
```
