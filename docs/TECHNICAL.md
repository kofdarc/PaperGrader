# PaperGrader — technical guide

This is the full reference for every script. For an overview with screenshots, see the [project README](../README.md).

Local research pipeline for predicting MUN position-paper quality. Current milestone:
CSV validation, grader-offset estimation, provisional corrected labels, local
extraction and sectioning, and committee-held-out baseline evaluation.

## Review papers visually

Gemini is not part of PaperGrader. It was tried twice as an outside check (the split review in
[Gemini review instructions](../GEMINI_REVIEW.md) and the comparison below). No label, feature, model
or result the project relies on comes from it, and the proposal keeps papers local. The review app
no longer shows the saved Gemini suggestions.

```powershell
.\.venv\Scripts\python.exe review_app.py
```

Open http://127.0.0.1:8766. The local viewer shows original PDF pages alongside
the extracted sections, with issue filters and instructions for each paper.
Nothing is uploaded. See [the review checklist](../REVIEW_GUIDE.md).

Review decisions are saved in `artifacts/dataset/review_decisions.csv`. Saving
refreshes the dataset and training-ready subset. Use **Edit section text** to fix
OCR or move paragraphs between sections. Save the final edits and approvals
together; **Save & next pending** skips completed papers. Unfinished drafts resume
in the same browser. Checkboxes approve the exact saved text and section hashes.
Notes alone do not correct the extraction.

Edits live in ignored `artifacts/dataset/manual_corrections.json`, with previous
versions in `review_history.jsonl`. Extraction reruns reapply these corrections
while the original PDF/Word file hashes match, preserving their saved approvals.
Changing a source file requires checking the new version. Raw files are unchanged.

## Build the paper text dataset

```powershell
python text_pipeline.py --identity-key 'C:\path\outside\the\repo\key_papers.csv'
```

Use the existing private paper identity key; never copy it into this project.
The pipeline extracts Word body and table paragraphs in order, keeps footnotes,
excludes headers/footers, document properties and deleted tracked changes, and
falls back to PDF only when Word text is unusable. Word files must be `.docx`. The two
2026 papers submitted as legacy `.doc` (P0175, P0323) were converted once with LibreOffice;
the `.docx` copies are in `data/word/` and the originals in `artifacts/backups/legacy_doc/`. It freshly extracts PDFs for comparison and flags large
Word/PDF differences, empty/short/long text, broken characters, and missing sections.
PDF parser warnings are counted per paper rather than printed as a large log.

All processing is local. Redaction removes known delegate full names using the
external key, isolated eight-digit identifiers, emails, international phone patterns,
and labeled personal/school header lines. This is **not a guarantee of complete
anonymization**: unknown names, unlabeled schools, and contextual identifiers can
remain. No names or identity-key rows are copied into the generated manifest.
Original files and grades remain unchanged.

Outputs under ignored `artifacts/dataset/`:

- `candidates.jsonl` and `dataset.csv`: one row per paper, redacted text, provisional
  rubric sections, corrected targets, weights, and review state.
- Use `model_text` as the modeling input. It excludes detected sources and paper
  headers. The existing `text` column preserves the full redacted extraction.
- `model_text/Pxxxx.txt`: source-separated modeling input for each paper.
- `section_qa.csv` and `section_boundaries.csv`: boundary methods, source detection,
  ambiguity flags, and offsets into the original redacted text.
- `text/Pxxxx.txt`: redacted plain text for local inspection.
- `manifest.csv`: extraction source, quality flags, Word/PDF comparison, section
  diagnostics, source hashes, and redaction counts.
- `duplicate_texts.csv`: exact duplicate text hashes for research split review.
- `review_decisions.csv`: record privacy, section, and quality review with `yes`
  after checking the text. Decisions are tied to the exact redacted text hash.
  Existing decisions are never overwritten; a new `review_template.csv` is emitted
  on every run.
- `training_ready.jsonl`: only nonempty papers with no detected known identity and
  matching completed review decisions. This is initially empty; candidate records
  should not be described as fully anonymized or validated section labels.
- `summary.json`: counts, redaction categories, flags, and input hashes.

Section assignment enforces introduction, national, international, then resolutions.
A recognized references/sources heading ends the body. MLA-style terminal citation
runs provide a separately flagged fallback, not proof of MLA compliance. If no
bibliography boundary can be established, the paper is flagged `sources_unavailable`;
its modeling input may still contain citations and needs review.

Four substantive body paragraphs map directly to the four sections under this
conference's stated structure. For longer papers, an ordered partition uses content
cues and any explicit headings as hard constraints. Close alternative boundaries
are flagged. Merged paragraphs can fall back to sentence boundaries, also flagged.
The algorithm does not use four equal-length text chunks. Header material remains
`unassigned`. Out-of-order headings or conflicting anchors are reported without
reordering the original document. Review provisional boundaries before embeddings.
Make human corrections through the local reviewer so they are versioned and
reapplied on rerun. Editing output `.txt` files alone does not change the dataset.

Optional offline OCR for papers with no extractable text:

```powershell
python -m pip install -r requirements-text.txt
python text_pipeline.py --recover-ocr --identity-key 'C:\path\outside\the\repo\key_papers.csv'
```

This renders only the empty papers' PDFs locally and uses RapidOCR/ONNX Runtime.
The OCR result is redacted before being written, with `ocr_text_needs_review`
recorded. OCR line confidence is a recognition-engine score, not a calibrated
probability of correctness. Use `--ocr-empty` with a full build to run this fallback
automatically. `--refresh-sections` can recompute section assignments from the
existing redacted candidates without repeating extraction. Review decisions must
match both text and section hashes, so changed assignments invalidate old reviews.

## Final cohort and grade analytics

The active cohort contains **692 papers**, each with both a verified PDF and a
verified Word file, and **1,965 raw grade rows** from 69 graders across 24 committees.
The eight papers with only one verified format were removed from both working
tables. Their local files and the previous tables were archived under
`artifacts/backups/`; no cloud objects were deleted. `data/pdfs/` and `data/word/`
each now contain 692 files. Historical source exports and download reports are
retained for provenance and can include excluded IDs.

Open `notebooks/PaperGrader_grade_analytics.ipynb` in Google Colab and upload only
the final `data/grades.csv` when prompted. It also runs locally:

```powershell
python -m pip install -r requirements-analysis.txt
```

The notebook checks data quality and provides coverage, workload, total-score
distributions, rubric-normalized criterion usage, committee variation, paper
disagreement, and leave-one-grader-out peer agreement with bootstrap intervals.
Raw grades remain unchanged; invalid rows and the configurable all-zero exclusion
are documented in the notebook. It exports analysis tables to `artifacts/analytics/`
locally or `/content/papergrader_analytics/` in Colab. No paper text, storage paths,
identity keys, or credentials are required. The executed notebook includes analytic
outputs; treat its aggregated results as private research data when sharing it.

## Run

Python 3.10+:

```powershell
python -m pip install -r requirements.txt
python -m unittest -v
python papergrader.py prepare
python papergrader.py extract --pdf-dir data/pdfs
```

Input tables live in `data/grades.csv` and `data/papers.csv`. They are never modified.
`artifacts/prepared/` contains `issues.csv`, `labels.csv`, `grader_offsets.csv`, and
`summary.json`. Data and generated artifacts are ignored by Git. Keep the identity
key outside this project. Existing paper paths contain identifying information.

## Label assumptions

Each criterion is fitted separately as paper quality plus a constant grader offset.
Offsets sum to zero within each connected grading component of each committee.
Disconnected components are explicitly flagged: their qualities cannot be compared
as though grader effects had been identified across the whole committee.
These offsets describe disagreement relative to colleagues, not objective bias.

Default criterion maxima are 15,20,20,40,5; ICC uses 15,25,35,20,5, based on the
export audit. Confirm these against the rubric metadata before final experiments.
Nonfinite, out-of-range, inconsistent-total, and unmatched rows are excluded from
labels and reported. Duplicate paper/grader pairs stop preparation for review.
All-zero rows are excluded by default as provisional unfinished grades; run
`prepare --keep-zero` for sensitivity analysis. Raw data remain intact.

Corrected paper estimates shrink toward their component's paper mean with weight
`n / (n + prior_strength)`, default prior strength 1. This is a provisional fixed
pseudo-count, not a calibrated uncertainty estimate or an empirical Bayes model.
Labels are not clipped to rubric bounds. Format labels are retained for auditing;
the proposal's eventual model will score format using rules.

## Paper files and privacy

### Word source files

`data/papers.csv` now also contains `word_path`, exported with a read-only Render
query of the 820 existing mapped delegate IDs for 2026. The join was checked
against the existing PDF paths before merging; grades and paper IDs were unchanged.
The old table is backed up at `artifacts/papers-before-word.csv` and the path-only
query result is in `data/word_paths_export.csv`. Names and delegate IDs were not
added to either project table.

Use the same local R2 environment variables described below, then run:

```powershell
python download_papers.py --format word
```

This selects 700 Word files using at least two usable grades, saves them as
`data/word/Pxxxx.docx`, and writes separate `data/word_download_manifest.csv` and
`data/word_download_results.csv` files. DOCX downloads must contain a readable Word XML
document in an OOXML package. A legacy `.doc` is recorded as `legacy_doc_not_accepted`
rather than downloaded; in 2026 two such papers were converted by hand once. Filenames are pseudonymous, but document
contents still require privacy review. The current extraction command reads PDFs;
Word text extraction is a subsequent pipeline step.

### Selected private-bucket download

`python download_papers.py --manifest-only` builds `data/download_manifest.csv`
from provisional labels: at least two usable grades and a nonempty PDF path.
The current selection contains 700 papers. `n_grades` in this manifest is the raw
source count; selection uses the retained count in `labels.csv`.

The downloader uses R2's S3-compatible API. Object Read only tokens do not work
against the Cloudflare REST API: that mismatch can cause HTTP 401 or 403.
In Cloudflare's R2 dashboard, use an **Object Read only** token scoped to
`aubmunc-private`. Set its **Access Key ID** and **Secret Access Key** in the same
PowerShell session used to run the script (these are not the API token value):

```powershell
python -m pip install -r requirements.txt
$env:CLOUDFLARE_ACCOUNT_ID = 'YOUR_ACCOUNT_ID'
$env:R2_ACCESS_KEY_ID = Read-Host 'R2 Access Key ID'
$env:R2_SECRET_ACCESS_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'R2 Secret Access Key' -AsSecureString)).Password
python download_papers.py
```

`CLOUDFLARE_API_TOKEN` is no longer used. Optional temporary credentials also
require `R2_SESSION_TOKEN`. The bucket remains private. Requests stop on the first
authentication failure; check credentials, bucket scope, account, expiry, and
system clock. Run again after fixing access to resume existing verified files.
See [Cloudflare authentication guidance](https://developers.cloudflare.com/r2/api/tokens/).

Keep credential values out of chat and source files. The downloader requests only
manifest keys, validates the PDF header and page tree, saves anonymous filenames,
and records sizes and SHA-256 hashes in `data/download_results.csv`. It resumes
by verifying existing PDFs. No bucket configuration changes are required.

The PDFs are not included. Obtain them through the authorized storage export and
rename them outside this repo to the matching paper IDs, e.g. `P0010.pdf`, then
place them in `data/pdfs/`. Do not infer ID matches from arbitrary filenames.
Extraction accepts only those anonymous filenames and does not call an external
service. Empty text is flagged for OCR. Extracted text can still contain names:
anonymizing filenames does not anonymize the document. Review/redact body text
locally before training; automatic personal-name removal is not implemented.

## Baseline modeling

`baselines.py` evaluates three starting points: the committee mean, paper length,
and a small set of hand-crafted features such as section lengths, lexical
diversity, treaty and UN references, proposal wording, and bibliography size.
It also runs the two other baselines named in the proposal:

- `handcrafted_gbm` fits gradient-boosted trees on the same features. Tree depth
  (2 or 3) and the number of rounds (50 to 300) are chosen by inner
  committee-held-out validation.
- `total_reused` uses the predicted total as every criterion's estimate. It is
  rescaled on the training papers, which changes its error but not its ranks.

Add `--skip-proposal-baselines` for a faster run without them. With the settings of
`artifacts/baselines/minilm` (10 repeats, seed 20261026), the comparison is in
`artifacts/baselines/proposal_baselines/`. The paired differences below are
per-committee Spearman minus the ridge model's, with 95% committee-bootstrap
intervals:

| Criterion | Ridge | Boosted trees | Difference | Reused total | Difference |
| --- | ---: | ---: | --- | ---: | --- |
| Introduction | 0.409 | 0.427 | +0.018 (-0.017 to +0.052) | 0.349 | -0.060 (-0.122 to +0.005) |
| National | 0.516 | 0.495 | -0.021 (-0.054 to +0.012) | 0.479 | -0.037 (-0.075 to +0.001) |
| International | 0.506 | 0.499 | -0.007 (-0.029 to +0.015) | 0.469 | -0.037 (-0.081 to +0.009) |
| Resolutions | 0.681 | 0.672 | -0.009 (-0.023 to +0.005) | 0.652 | -0.029 (-0.061 to -0.000) |
| Format | 0.384 | 0.363 | -0.022 (-0.067 to +0.021) | 0.390 | +0.005 (-0.014 to +0.024) |
| Total | 0.648 | 0.639 | -0.009 (-0.027 to +0.010) | 0.648 | identical |

Boosted trees are no better than the ridge model, so ridge stays. The reused total
does nearly as well on every criterion. Graders' criterion marks mostly follow
their overall view of a paper, and the separate criterion models add only a little:
about 0.03 to 0.06, reliably only for resolutions.
It holds out whole committees, chooses the ridge penalty using only the training
committees, centers features within committee, and reports committee-level
Pearson and Spearman correlations, RMSE, bootstrap intervals, and a chance test
that permutes labels only within each committee.

Run the current section-cleared experiment with:

```powershell
.\.venv\Scripts\python.exe baselines.py
```

Section-cleared mode excludes only papers in the reviewer's **Needs manual
check** queue. It includes automatically redacted papers whose privacy checks
have not all been approved, so its results are provisional. Use
`--eligibility reviewed` for the smaller human-approved subset once enough
reviewed papers exist across committees. Outputs are written under
`artifacts/baselines/section_cleared/`; `run.json` records the exact input and
eligible-paper fingerprints.

## Next research milestones

1. Finish the small **Needs manual check** queue and continue targeted privacy
   review rather than manually rechecking every ordinary split.
2. Review the completed all-section and own-section embedding experiments, then
   validate targets and human agreement before selecting a more complex model.
3. Build fixed rules for the format criterion from the original files.
4. Refit targets excluding each held-out human before measuring human agreement;
   otherwise the human contributes to their own benchmark. Compare two humans
   plus model with three-human consensus using separate reference judgments.
5. Evaluate shrinkage/zero-grade sensitivity and disconnected components before
   selecting a representation. Fine-tune only after frozen features show signal.

The baseline outputs are provisional model results because most papers have
automatic redaction rather than completed privacy approval. The first frozen
embedding comparison is complete; human benchmarking remains pending.

## Frozen NLP experiment

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-nlp.txt
.\.venv\Scripts\python.exe embeddings.py
.\.venv\Scripts\python.exe baselines.py --embeddings artifacts/embeddings/minilm.npz --output artifacts/baselines/minilm --alphas 0.1,1,10,100,1000,10000
```

The encoder is `sentence-transformers/all-MiniLM-L6-v2`, pinned to a model
commit. Its weights download into ignored `artifacts/models/`; inference runs
locally on CPU and does not upload papers. Use `embeddings.py --offline` after
the first download to require cached model files.

Each of the four body sections is tokenized into nonoverlapping chunks below
the encoder limit. Chunk vectors are averaged with token-count weights and
normalized per section, then the four section vectors are concatenated. Empty
sections have zero vectors. References and headers are excluded from the encoder.
No encoder weights are trained on papers or labels.

The experiment compares committee mean, length, hand-crafted features, embeddings,
and embeddings plus hand-crafted features on the same eligible papers and folds.
All four section vectors are available for every prediction target. Ridge penalties
and feature scaling are fitted using training committees. Committee centering uses
the unlabeled held-out committee's feature distribution; this is a batch ranking
experiment, not a standalone absolute-grade predictor. Test targets are centered
only to evaluate within-committee deviations.

The `.npz` stores paper IDs, exact section-text hashes, encoder revision, pooling
settings, and package versions. Evaluation rejects missing or edited papers;
rerun `embeddings.py` to rebuild. Its artifact hash is recorded in `run.json`.
Format remains a diagnostic target until document rules are implemented. Results
remain provisional under the same review and label limitations as the baselines.
The first completed run and its interpretation are saved in
`artifacts/baselines/minilm/REPORT.md`; machine-readable results are in `summary.csv`
and `committee_metrics.csv` alongside predictions and fingerprints in `run.json`.

To compare each content criterion's own section against all four section embeddings:

```powershell
.\.venv\Scripts\python.exe baselines.py --embeddings artifacts/embeddings/minilm.npz --section-specific --output artifacts/baselines/minilm_sections --alphas 0.1,1,10,100,1000,10000
.\.venv\Scripts\python.exe -m scripts.report_section_experiment
```

This adds own-section embeddings alone and own-section embeddings with the same
hand-crafted features, for the four content criteria. Total and format have no
own-section variant. `target_feature_sets` in `run.json` records the exact columns
used for each criterion. The report includes paired committee bootstrap comparisons;
these are exploratory intervals without adjustment for multiple comparisons.
The completed run is in `artifacts/baselines/minilm_sections/REPORT.md`. The first
own-section experiment did not establish an improvement over hand-crafted features.

To test blending the hand-crafted and MiniLM + hand-crafted rankings:

```powershell
.\.venv\Scripts\python.exe blend.py
```

`blend.py` refits both ridge models on the same outer folds as `artifacts/baselines/minilm`
and checks that their predictions match that run. Within each outer fold, it chooses the blend
weight from inner committee-held-out predictions on the training committees only. Results go to
`artifacts/baselines/blend/`, with the chosen weights in `weights.csv`. Its `predictions.csv` can
be passed to `benchmark.py` and `awards.py` with `--models handcrafted,blend_nested`. Results are
in `docs/model_alternatives.md`.

## Label reliability and human agreement

```powershell
.\.venv\Scripts\python.exe reliability.py
```

This writes an aggregate report and audit tables under `artifacts/reliability/`
without changing source grades, prepared labels, candidates, or review decisions.
It recomputes current labels and compares no shrinkage, prior strengths 0.5 and 2,
including valid all-zero grades, and raw paper means against the current targets.
Input and eligible-cohort hashes are recorded in `run.json`.

Human agreement compares each grade with separate peer grades. The primary
summary requires two peers and scores each grader's ranking separately before
averaging graders within committees. A separate corrected-reference analysis
excludes all of the held-out grader's committee grades before refitting offsets.
Committee bootstrap intervals account for repeated assessments at the committee
level. These are reliability diagnostics; they are not a direct human-versus-model
benchmark or a model performance ceiling. The report explains coverage and limits.

## Final model

```powershell
.\.venv\Scripts\python.exe final_model.py train
.\.venv\Scripts\python.exe final_model.py score new_papers.jsonl --output artifacts/model/scores.csv
```

`train` fits the hand-crafted ridge model on every section-cleared paper and saves
`artifacts/model/handcrafted.json`. It stores feature names, scaling, one penalty
per criterion chosen by committee-held-out validation, coefficients, and input
fingerprints. It also stores the mean and spread of the 2026 grader-corrected
labels, the default conference distribution for `grade.py`. Its expected
performance is the committee-held-out estimate for the `handcrafted` model in
`artifacts/baselines/minilm/`, because the fitted model has no test set of its own.

`score` reads papers in the `candidates.jsonl` format: `paper_id`, `committee`, and
`sections`. It returns each paper's predicted deviation from its committee batch
for every criterion, plus its total-score rank within the committee. Score a whole
committee at once, because centering uses the papers supplied. A committee with
one paper is rejected. The model ranks papers; it does not predict absolute grades.
Format is a diagnostic target.

## Grading a committee

```powershell
.\.venv\Scripts\python.exe grade.py committee_folder
.\.venv\Scripts\python.exe grade.py committee_folder --grades dais.csv --output report.csv
.\.venv\Scripts\python.exe grade.py committee_folder --scale-position --mean 75 --sd 8
```

`grade.py` is the tool described in the proposal. You give it one committee's
papers, as files or a folder, and get each paper's standing, a confidence range
and review flags. A Word file and a PDF with the same name are one paper. Word files must be `.docx`; a
legacy `.doc` is refused with a request to resave it, so LibreOffice is not needed. Text and sections come from the same functions as
the training pipeline. On 60 training papers it reproduced the stored pipeline:
content predictions were within 0.06 points and the failed format checks were
identical. No paper text is written; `--output` saves ranks, check names and
flags only.

Since 28 November 2026 the overall rank comes from the fine-tuned encoder (M4) when
its tested weights are present, and from the ridge (M1) otherwise; criterion ranks
always come from the ridge. `encoder_rank.py` decides, `--ridge` forces the ridge,
`--encoder FOLDER` points at another weights folder, and the report's first line and
the CSV's `ranked_by` column say which model ranked and, on a fallback, why. See the
README's Quick start and `docs/runs/2026-11-27-finetuned-encoder/README.md`,
"Decision reversed".

Following proposal section 2.4, the model predicts each paper's position within its
committee, never an absolute grade. No 2026 grader marked in more than one
committee, so a committee's leniency cannot be told apart from its topic. Grader
offsets are removed within each committee when the labels are fitted. The report,
the CSV and the ranking page therefore show no grade. With `--scale-position` they
also show a **scale position**: the paper's rank placed on one grade distribution,
the normal quantile at its mid-rank, with the mean and spread set by `--mean` and
`--sd` (default: the mean and spread stored in the model). It is labelled "the rank
placed on the usual grade scale; not a predicted grade" in the report line, the
opening sentence, the page and the CSV column `scale_position_not_a_predicted_grade`.
It is a rescaled rank: it spreads the papers over the whole grade scale, more than
the model's information justifies, so it must not be read as a mark. Only the order
matters, so a committee should be graded whole; a single paper is rejected.

For each paper the report gives:

- its rank and a likely rank range: the ranks it could hold if its
  predicted total moved by one held-out typical error (5.4 points, from
  `artifacts/baselines/minilm/summary.csv`);
- its rank on each content criterion;
- format from the fixed rules: 5 minus the grader-fitted penalty of each failed
  rule, with each failed rule and its penalty listed, and the rules that could not
  be checked (page placement and the emblem need the PDF);
- any section or extraction problem that sent training papers to manual review;
- whether the emblem matches the header's country, using `emblem_bank.npz` from
  `coat_of_arms.py`. A mismatch is listed as a flag. The check is skipped when the
  bank is missing, and it needs the PDF.

With `--grades`, a CSV of the dais's grades (`paper` as the file name without its
extension, `grader_id`, and the five criteria), the report adds the proposal's flags:

- **strictness**: each grader's offset on the total, fitted within the committee
  as in the labels; papers marked by a grader whose offset is at least 9 points,
  the top tenth in 2026;
- **grader vs grader**: graders of one paper at least 28 points apart, the top
  tenth in 2026;
- **model vs consensus**: the model's position and the offset-corrected dais
  consensus at least two typical errors (10.8 points) apart.

If the graders form separate groups that share no papers, offsets and consensus are
not compared across groups. On the 2026 Commission on Crime Prevention and Criminal
Justice (28 papers, training data), ranks agreed with the corrected labels at a
Spearman of 0.55, and no flags were raised: the three graders' offsets were within
1.6 points.

## Format rules

```powershell
.\.venv\Scripts\python.exe format_rules.py
```

The checks follow the AUBMUNC 2026 Delegates' Position Paper Guide. They read the
original files locally: Word for declared fonts, sizes, spacing, margins, alignment,
header labels, endnote markers and references, and the PDF for what graders saw.
That includes whether the four sections end on page 1, where references start, a
top-right image, and named fonts. Only measurements and pass/fail values are saved
to `artifacts/format/checks.csv`; header text, names and IDs are not.

`format_points_fitted` is the format score. It starts at 5 and deducts a penalty
for each failed rule. The penalties were fitted to how graders actually marked
format within committees and are saved in `penalties.csv`. `format_points` is the
alternative with equal weight per guide area. `REPORT.md` compares both on
held-out committees. MLA style is not checked.

The top-right emblem is found from the rendered page with text blanked out, so
raster, tiled and vector emblems all count. To review the emblems, run:

```powershell
.\.venv\Scripts\python.exe scripts\fetch_emblem_references.py
.\.venv\Scripts\python.exe coat_of_arms.py
```

The first command downloads one official emblem per sovereign state into
`artifacts/emblem_references/`. It takes the coat of arms from Wikidata, or the
seal where no coat of arms is recorded, and fetches the image from Wikimedia
Commons. It saved 198 images; Turkey has no official coat of arms. Only public
images are fetched, and the sources are listed in `manifest.csv`.

`coat_of_arms.py` runs a pinned CLIP model locally on each emblem crop and does two
things:

- It classifies the crop as a coat of arms, flag, logo, page or photo. The "flag"
  predictions need review: in 2026 every one was an emblem in flag colours, and no
  paper used a flag.
- It reads the country from the header and checks whether the emblem belongs to it.
  Each emblem is compared with every other paper's emblem and with the references.
  When the most similar emblem belongs to another country, the paper is flagged.

Names given under a news outlet, club or representation label are kept as written.
They are compared only with other papers, never with country emblems. Results go to
`coat_of_arms.csv`. `emblem_bank.npz` holds the references plus the 2026 emblems
that matched their country, and `grade.py` uses it to check new papers. This is a
review aid, not a scored rule.

In 2026, 601 emblems matched their country and 22 were flagged. Another 27 had no
reference: mostly outlets, clubs and historical figures that appear only once. A
further 15 had no country label. All 22 flags were reviewed by eye:

- **Clearly wrong (4):** P0398 (Portugal) uses Spain's arms; P0113 (Ireland) uses
  the UK royal arms; P0254 (Iran) uses an army insignia; P0679 (Sudan) uses South
  Sudan's emblem.
- **Historical or unofficial (3):** Turkey P0766, Libya P0369 and Mexico P0514.
- **Bad crop (1):** P0745, where the box took in header text.
- **Valid variants (14):** greater or older versions of the right arms.

## Model-versus-human benchmark

```powershell
.\.venv\Scripts\python.exe benchmark.py
```

For every held-out grade with at least two other graders on the same paper, the
held-out human and the model are compared with the same reference: the mean of
those other graders. Model scores are the committee-held-out out-of-fold predictions
from `artifacts/baselines/minilm/predictions.csv`, averaged over repeats, so no grade
from the evaluated committee trained the model. Spearman is computed per grader on
their own papers, with the model on the same papers, then averaged within committee
and across committees. Model-minus-human differences are paired by committee and
bootstrapped over committees. Only ranks are compared, because predictions are
committee-centered. Outputs are written to `artifacts/benchmark/`.

The same run also tests panel replacement on papers with at least three graders.
One grader is held out as the reference. The remaining graders form a panel, which
is compared with the same panel after the model replaces one member. The model is
put on that member's own mean and spread in the committee. Results are in
`panel_summary.csv` and the report.

## Error and subgroup checks

```powershell
.\.venv\Scripts\python.exe error_analysis.py --run artifacts/baselines/minilm --model handcrafted
```

`error_analysis.py` reads the held-out predictions of a `baselines.py` run. A
paper's residual is its grader-corrected label minus the model's prediction, both
centred within its committee and averaged over repeats. A positive residual means
the model under-rates the paper. For each subgroup the script reports the mean
residual with a 95% interval made by resampling whole committees, and the mean
absolute error. The subgroups are:

- the section-splitting method;
- the number of grades per paper;
- grader disagreement and paper length, in thirds within each committee;
- P5 versus other countries, using the header countries from `coat_of_arms.py`.

Residuals average zero within every committee, so a level made only of whole
committees, or of fewer than three committees, is not judged. Committees are
compared by rank agreement instead. The largest errors are listed by paper ID for
reading by hand. Results are in `artifacts/error_analysis/`; no text is written.

Findings for the hand-crafted total, from 683 papers in 24 committees:

- **P5 delegations:** these papers are under-rated by 1.6 points (interval +0.4 to
  +2.8, 71 papers). Graders scored them higher than their measurable features
  predict. This could be quality the features miss, since MUN conferences often
  give P5 seats to experienced delegates, or grader favour toward major powers.
  This is the only subgroup whose interval excludes zero. About one in twenty
  intervals would miss zero by chance, so the result needs checking in the next
  cohort.
- **Section splitting:** papers split by cues (17) or after manual review (18) are
  over-rated by about 3 points and have larger errors: 6.8 and 5.7, against 4.2 for
  ordinary splits. Their intervals include zero.
- **No detectable bias** by paper length, number of grades or grader disagreement.
- **Committees:** rank agreement ranges from 0.46 (Sixth Committee, ECOSOC) to 0.84
  (IMO, First Committee). The four special committees average 0.63, and the 20
  standard committees average 0.66.
- **Largest errors:** almost all are papers the graders marked 20 to 33 points below
  their committee while the model rated them about average. In four of the five
  largest, at least one grader gave 0 for a whole criterion. Two of these were 0s
  for resolutions on papers with resolutions sections of about 200 words or more,
  and the graders also disagreed strongly. The graders saw a content problem that
  length and citation features cannot show.

## Award check

```powershell
.\.venv\Scripts\python.exe awards.py
```

Mean Spearman weighs every rank equally, but awards depend only on the top of each
committee. `awards.py` measures top-*k* agreement: the share of a reference's top *k*
papers that a scorer also places in its top *k*, for *k* = 1, 3 and 5. The shortlist
share uses the scorer's top 2*k* instead. Tied grades count as the expected overlap
under random tie-breaking. It uses the held-out predictions in
`artifacts/baselines/minilm/` and makes three comparisons:

- **held-out human:** one grader and the model against the mean of the other graders
  on that grader's papers, as in `benchmark.py`;
- **panel:** one grader as the reference, against the other graders, all human or with
  the model replacing one member;
- **consensus:** the model against the grader-corrected label over whole committees.

Results are in `artifacts/awards/`. For the deployed hand-crafted model, in 19
committees:

| *k* | Chance | Single human | Model | Model − human (95% interval) |
| ---: | ---: | ---: | ---: | --- |
| 1 | 0.04 | 0.19 | 0.18 | −0.01 (−0.18 to +0.16) |
| 3 | 0.12 | 0.36 | 0.39 | +0.03 (−0.10 to +0.13) |
| 5 | 0.18 | 0.45 | 0.47 | +0.02 (−0.05 to +0.08) |

The model picks a committee's top papers about as well as one human grader.
Replacing one grader of a panel with the model did not lower agreement at any *k*.
Humans rarely agree on the best paper themselves, so no single grade, human or model,
should choose an award. See section 2.2 of `docs/decision_case.md`.

## Ranking page

```powershell
.\.venv\Scripts\python.exe grade_app.py
```

Open http://127.0.0.1:8767 and add one committee's papers by dropping files,
choosing files or choosing a folder. Word and PDF files with the same name are
one paper. An optional setting accepts a dais grades CSV in the `grade.py --grades`
format. The page shows each paper's rank, likely rank range, criterion ranks, format
score (a dash when the fitted penalties are missing), the award reading list marker
and flags; it shows no grade. Started with `--scale-position`, it adds a "Scale
position" column and the grade scale's mean and spread as settings, with the same
"not a predicted grade" label as the command line. Select a row to
see the failed format rules, checks to make by hand and the emblem result. The
table can be saved as CSV.

The page uses `grade.py`, so the results match the command line. The server
listens on 127.0.0.1 only and checks the host, origin and a per-session token.
Uploaded files go to a temporary folder that is deleted when the batch is ranked or
fails, and again when the server stops. The response holds no paper text. The
emblem model is read from the local cache with `HF_HUB_OFFLINE=1`, so ranking makes
no network requests. Ranks hold only within one upload: upload a whole committee
at a time.

## Gemini comparison (outside test, not part of the project)

This was a one-off test of how an outside model ranks papers. Nothing from it is used in the
labels, features, models or tool, and it is not repeated: the proposal requires papers to stay local.

```powershell
.\.venv\Scripts\python.exe gemini_compare.py --committees 10 --per-committee 12 --seed 20261030
```

`gemini_compare.py` picks standard committees at random, then random
section-cleared papers from each. For each paper, Gemini checks the local section
split, using the same paragraph split and validation as `gemini_review.py`, and grades the four
content sections against the 2026 criterion maximums (15 / 20 / 20 / 40). No
official criterion descriptors are on file, so the rubric wording comes from the
criterion names. Gemini receives only the four body sections plus the committee,
topic and country. Within each committee, its rankings are compared with the model's
committee-held-out predictions and the grader-corrected labels, and, as in
`benchmark.py`, with a single held-out human against the other graders' mean.
Results go to `artifacts/gemini_compare/`.
Gemini's reasons are saved there, and the script does not print them. Requests use
the Gemini API key in `.env` and count against that account's quota.
