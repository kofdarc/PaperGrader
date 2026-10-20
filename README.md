# PaperGrader

Local research pipeline for predicting MUN position-paper quality. Current milestone:
CSV validation, identifiable grader-offset estimation, provisional corrected labels,
and local PDF extraction. No model has been trained or evaluated yet.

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

### Selected private-bucket download

`python download_papers.py --manifest-only` builds `data/download_manifest.csv`
from provisional labels: at least two usable grades and a nonempty PDF path.
The current selection contains 700 papers. `n_grades` in this manifest is the raw
source count; selection uses the retained count in `labels.csv`.

The connected Cloudflare MCP can access `aubmunc-private`, but its object response
is decoded as text and cannot safely preserve PDF bytes. No PDFs have been saved
through that connector. For binary-safe download, configure a private environment
variable `CLOUDFLARE_API_TOKEN` with object-read permission for this bucket and
`CLOUDFLARE_ACCOUNT_ID`, then run `python download_papers.py`.
Keep token values out of chat and source files. The downloader requests only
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

## Next research milestones

1. Acquire PDFs, review/redact identity content, check extraction quality, and add
   rubric-section segmentation. Preserve extraction failures in the manifest.
2. Implement length and handcrafted-feature baselines and local frozen embeddings.
3. Use repeated outer splits by whole committee, with hyperparameter tuning only
   in inner committee folds. Fit centering/transforms without held-out labels.
4. Report within-committee Spearman/Pearson correlations, committee bootstrap
   intervals and within-committee permutation tests. Avoid pooling raw scores
   across committees with different rubrics.
5. Refit targets excluding each held-out human before measuring human agreement;
   otherwise the human contributes to their own benchmark. Compare two humans
   plus model with three-human consensus using separate reference judgments.
6. Evaluate shrinkage/zero-grade sensitivity and disconnected components before
   selecting a representation. Fine-tune only after frozen features show signal.

Training and human benchmarking are deliberately pending actual paper text and a
reviewed evaluation design; provisional label files are not model results.
