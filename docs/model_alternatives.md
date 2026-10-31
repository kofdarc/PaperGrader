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

None establishes an improvement. The deployed model stays. A single human agrees with the other
graders at 0.607, so gains of a few hundredths are below what 24 committees can detect.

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
run on other committees. Gemini with the same rubric matched the ridge model, so model size matters.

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
