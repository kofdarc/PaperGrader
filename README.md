<div align="center">

# 📄 PaperGrader

**Machine-assisted ranking and review of Model UN position papers**

Trained on 1,231 graded position papers from two conference years (2025 and 2026).
The grading tool and its API run locally and send nothing out. Earlier research checks did send
paper text to outside AI services; see [Privacy](#privacy-and-limits).

[How it works](#how-it-works) · [Results](#results) · [When not to use it](#when-not-to-use-it) · [Quick start](#quick-start) · [API](#the-api) · [Technical guide](docs/TECHNICAL.md)

</div>

---

## The problem

At a Model UN conference, two to four chairs grade every position paper on a five-part
rubric: **introduction, national position, international action, proposed resolutions
and format**. That adds up to a lot of reading, and graders don't always agree. In 2026,
one paper in ten had graders 28 or more points apart.

PaperGrader asks a narrow, testable question:

> **Can a model replace the *third* human grade on a paper, while sending the papers it
> is unsure about, or that graders disagree on, back to a person?**

It never assigns an absolute grade, and it never compares papers across committees. It
ranks papers **within one committee** and raises flags for a human to check.

## What it does

| Feature | What it does |
| --- | --- |
| 🧾 **Extracts and splits papers** | Reads Word and PDF files (Word first, the PDF as a fallback), then splits each paper into the four rubric sections plus sources. A damaged file is reported, and the paper is graded from its other file. |
| 🗂️ **Builds one table for two years** | Joins the 2025 and 2026 grades to their files, logs a reason for every excluded paper, and sets the final test aside before any text is read (`pooled_data.py`). |
| 📊 **Compares models fairly** | Length-only baseline, ridge on 15 surface features, and MiniLM embeddings, all scored inside unseen committee families with 95% intervals (`pooled_eval.py`). |
| 📐 **Checks format with fixed rules** | Checks fonts, margins, spacing, header fields, section placement on page 1 and the reference list against the conference guide. |
| 🏅 **Ranks a committee** | Ranks every paper, gives a likely rank range, lists failed format checks, and flags strict graders, graders who disagree, and model–dais disagreement. |
| 🔌 **Serves the ranking as an API** | `api.py` (FastAPI) takes one committee's files and returns the ranking as JSON. A `Dockerfile` packages it. |
| 👀 **Lets people review splits** | A local web app shows the original PDF beside the extracted sections (used for the earlier 2026-only dataset). |
| 🛡️ **Matches emblems to countries** | A local CLIP model checks that the coat of arms on a paper belongs to the country in its header (needs a reference bank that is not in the repository). |

## How it works

```mermaid
flowchart LR
    A["Grades + Word/PDF files<br/>2025 and 2026 (private)"] --> B["pooled_data.py join<br/>exclusions, final test set aside"]
    B --> C["pooled_data.py extract<br/>text and sections"]
    C --> D["pooled_eda.py<br/>development part only"]
    C --> E["pooled_eval.py<br/>B0, M1, M2, M3 on family-held-out folds"]
    E --> F["Final test<br/>opened once"]
    C --> G["pooled_model.py train<br/>M1 on all papers"]
    G --> H[("models/pooled_surface.json")]
    E --> P["pooled_errors.py<br/>error analysis"]
    H --> I["grade.py<br/>read, split, format checks, rank"]
    I --> J["grade_app.py<br/>local page"]
    I --> K["api.py<br/>HTTP API, Docker"]
```

The code is split by job:

1. **Data processing** (`pooled_data.py`, `text_pipeline.py`, `sectioning.py`): joins grades to
   files, extracts text in reading order, compares the Word and PDF text, and splits each paper
   into *introduction → national → international → resolutions → sources*.
2. **Model logic** (`pooled_eval.py` for the features and procedure, `pooled_model.py` to train,
   `final_model.py` to score): 15 surface features centred within the committee, the label as a
   z-score within the committee, ridge regression with the penalty chosen inside the training folds.
3. **Evaluation** (`pooled_eval.py`, `pooled_eda.py`, `pooled_errors.py`): every comparison holds
   out **whole committee families**, so the model is always scored on committees it has never seen.
4. **Serving** (`grade.py`, `grade_app.py`, `api.py`): grades one committee from its files and
   reports ranks, likely rank ranges, format checks and review flags.

## Results

### Two-year study (26 November 2026)

The question: does a model trained on past committees rank the papers of an unseen committee
better than paper length alone? 1,231 papers (528 from 2025, 703 from 2026) in 40
committee-years and 29 committee families. Six families (271 papers, 9 committee-years) were set
aside as the final test before any text was read; the other 960 papers were used for development.
The decision rules were written before any modelling.

Agreement is the Spearman rank correlation inside each committee-year, averaged. Each number has
its 95% interval from a bootstrap over committee families. Quote the interval with the number.

| | Development (960 papers, 31 committee-years, 23 families) | Final test (271 papers, 9 committee-years, 6 families) |
| --- | --- | --- |
| B0, paper length only | 0.440 [0.377, 0.499] | 0.491 [0.383, 0.582] |
| M1, ridge on 15 surface features | 0.585 [0.530, 0.636] | 0.607 [0.487, 0.704] |
| M2, ridge on MiniLM embeddings and features | 0.565 [0.509, 0.622] | not run |
| M3, M1 and MiniLM averaged by rank | 0.617 [0.565, 0.668] | 0.638 [0.537, 0.727] |
| Model minus length | M1: +0.145 [0.106, 0.192] | M3: +0.147 [0.086, 0.209] |
| M3 minus M1 | +0.032 [0.007, 0.059] | +0.031 [0.003, 0.066] |

The final test was run once, with M3 trained on all 960 development papers. The script refuses a
second run.

**Decision rules, applied on development:**

- **R1, is learning worth it?** Passed. M1 beats length by +0.145 [0.106, 0.192].
- **R2, pool the two years?** Yes. Pooled minus same-year-only is +0.005 [-0.012, 0.018]: no harm,
  and no clear gain.
- **R3, is more complexity worth it?** M2 failed (-0.020 [-0.061, 0.025]). M3 passed (+0.032
  [0.007, 0.059]) and was the study's chosen model. On the final test its gain over M1 held only
  just (+0.031 [0.003, 0.066]) and came entirely from the 2026 committees.
- **R4, label as z-score or centred?** No difference (-0.001 [-0.005, 0.003]), so the z-score stays.

**Across years.** M1 trained only on the other year still beats length by +0.134 [0.098, 0.176]
(0.574 against 0.580 for a same-year model). What the model learns carries from one conference
year to the next.

**What the tool uses.** The grading tool and the API use M1, not M3. M3's gain is small and
uncertain, and it would add PyTorch and a 90 MB model. M1 was refitted on all 1,231 papers and
saved as `models/pooled_surface.json`. Its accuracy is the M1 row above; the refitted model has no
test set of its own.

**Speed.** Over 819 papers in the 24 committee folders of 2026, grading takes a median of 0.15 s
per paper, 0.32 s at the 95th percentile and 3.5 s at most, against a limit of 10 s on a CPU (without
the emblem check). Through the API it is about 0.24 s per paper, upload included; see [The API](#the-api).

**Honest limits of these results:**

- **Padding still works.** On the deployed model, 100 words of filler raise a paper by 25.5
  percentile points [24.3, 26.7] in its committee, and about 100 words of keyword stuffing by 47.3
  [46.7, 47.9]. Keyword stuffing moves 91% of the papers outside the top 3 into it. The features
  count words and keywords without reading them.
- **The likely rank range is wide.** It holds the human place for 85% of papers [82, 88] but covers
  60% of the committee [57, 63], about 20 places in a committee of 31.
- **Awards: no better than length on the final test.** The model's top 3 held the human best paper
  in 44% of final-test committees, the same as length alone (difference 0.00 [-0.27, 0.38]). In
  development it did better (52% against 35%, +0.16 [0.03, 0.32]).
- **The typical miss is 20 percentile points** in a committee (development 20.0 [18.5, 21.4], final
  test 20.1 [17.0, 24.4]). A random order misses by about 33. Long papers are ranked too high and
  short ones too low.
- **The test is small and now used.** Nine committee-years in six families give wide intervals, and
  any later change to the model has no untouched test until the next conference. The 2026 test
  committees were seen in earlier experiments that chose the 15 features.

All outputs, figures and the commands are in
[docs/runs/2026-11-26-pooled-strategy/](docs/runs/2026-11-26-pooled-strategy/README.md); the error
analysis is in [error_analysis.md](docs/runs/2026-11-26-pooled-strategy/error_analysis.md); the
reasoning and both critiques are in `WORK_LOG.md`, 26 November 2026.

### Earlier results: 2026-only study on a prepared dataset (not comparable)

> These results come from an earlier study on 692 papers and 1,965 human grades from 2026 only,
> prepared by hand (reviewed section splits, grader-corrected labels). That dataset is not in this
> repository and cannot be rebuilt from its data. The papers, labels and test design differ from
> the two-year study, so these numbers cannot be compared with the ones above.

All numbers are **committee-held-out**: the model never saw any paper from the committee
it is scored on. Agreement is measured as Spearman rank correlation within each committee.

<p align="center"><img src="docs/images/benchmark.png" alt="Bar chart: one human grader 0.607, hand-crafted model 0.626, embeddings plus hand-crafted 0.665" width="85%"></p>

When judged against the same peer graders, the model of that study ranked papers **about as
consistently as a single human grader does**. On panels with three graders, replacing one
grader with the model changed panel agreement by between −0.026 and +0.017.

<p align="center"><img src="docs/images/criteria.png" alt="Grouped bar chart of Spearman by criterion for ridge, boosted trees and reused total" width="85%"></p>

- **Resolutions** (0.68) and **total score** (0.65) were the easiest to rank; the
  **introduction** and **format** the hardest. Human graders also agree least on these
  two criteria.
- Boosted trees were no better than ridge regression, so the simpler model stayed.
- Reusing the predicted total for every criterion did nearly as well. Graders' criterion
  marks mostly follow their overall view of a paper.
- 🛡️ **Emblems:** of 2026 papers, 601 emblems matched their country and 22 were flagged.
  Four were clearly wrong.
- 🔀 **Blend:** averaging the hand-crafted and MiniLM + hand-crafted rankings reached 0.693 on the
  total. See [model alternatives](docs/model_alternatives.md).
- The [decision case](docs/decision_case.md) (costs, flag thresholds, proposed pilot) was written
  for that study and predates the two-year results.

## When not to use it

From the [error analysis](docs/runs/2026-11-26-pooled-strategy/error_analysis.md) of the deployed model:

- **Not to pick award winners on its own.** Its top 3 missed the human best paper in about half of
  development committees and in more than half of the final-test committees, where it did no
  better than length.
- **Not to read an exact rank.** The likely range covers 60% of the committee and still misses the
  human place for 15% of papers.
- **Not where delegates can pad.** Once delegates know the tool is used, filler and keyword
  stuffing lift papers sharply, so its ranking is not safe.
- **Not to compare a long paper with a short one without reading both.** Long papers are ranked
  about 11 points too high and short ones about 8 points too low on average.
- **With care in committees with many tied scores or little spread.** Agreement falls as ties rise
  and as spread narrows; the worst committee-year scored 0.12.
- **Not without a person checking papers whose text came from a PDF**, and papers of permanent
  Security Council members, which are ranked about 7 points too low on average.
- **Never on a single paper, or on papers from different committees together.** The model only
  ranks papers against the others sent with them.

The dais remains the final grader.

## Quick start

Python 3.12 (the version tested). Create a virtual environment first.

**Run the tests.** The whole suite needs the analysis, text and API requirements, plus `httpx`
for the API tests:

```bash
python -m pip install -r requirements-nlp.txt -r requirements-text.txt
python -m pip install --no-deps -r requirements-api.txt
python -m pip install httpx==0.29.0
python -m unittest
```

**Grade one committee** (a folder of `.docx` and/or `.pdf` files; `paper.docx` and `paper.pdf`
are one paper) with the model in the repository:

```bash
python grade.py path/to/committee_folder --output report.csv
python grade_app.py        # the same, as a local page at http://127.0.0.1:8767
```

Without the fitted format penalties (`artifacts/format/run.json`, not in the repository), format
points are left out and the failed checks are still listed. Without the emblem bank, the emblem
check is skipped.

**Reproduce the two-year study.** This needs the private data under `data/` (see
[Data provenance](#data-provenance-and-visibility)):

```bash
python pooled_data.py join       # grades + files, exclusions, final-test split (seed 20261126)
python pooled_data.py extract    # text and sections, one automatic pipeline for both years
python embeddings.py --input artifacts/pooled/papers.jsonl --output artifacts/pooled/minilm.npz
python pooled_eda.py             # EDA on the development part only
python pooled_eval.py development
python pooled_eval.py final --model M3   # refuses: the final test was already opened
python pooled_model.py train     # deployed model -> models/pooled_surface.json
python pooled_errors.py          # error analysis -> docs/runs/2026-11-26-pooled-strategy/
```

The full list, with timing and padding, is in the
[run README](docs/runs/2026-11-26-pooled-strategy/README.md#how-to-reproduce). Every older step
(OCR, reliability, benchmarks) is in the **[technical guide](docs/TECHNICAL.md)**.

## The API

`api.py` serves the ranking over HTTP. It holds no model logic: it saves the upload to a temporary
folder, calls `grade.assess` and returns its answer. The docs page at `/docs` lists every field.

- `GET /health`: the model, the papers and committee-years it was trained on, the API version, and
  whether format points are available.
- `POST /rank`: one committee's papers as `.docx` and/or `.pdf` files in the form field `files`.
  Returns, for each ranked paper, its rank, its deviation from the committee average (in rubric
  points), its likely rank range, criterion ranks, failed and unchecked format checks, and review
  flags; then the papers that could not be graded, with the reason. Fewer than two gradable papers
  gives a 422 with the reason. Other file types give 415; a file over 20 MB gives 413.

**Without Docker:**

```bash
python -m pip install --no-deps -r requirements-api.txt
uvicorn api:app --host 127.0.0.1 --port 8000 --no-access-log
```

**With Docker:**

```bash
docker build -t papergrader-api .
docker run --rm -p 127.0.0.1:8000:8000 papergrader-api
```

> The Docker image has **not been built yet**: Docker was not available on the machine where the
> `Dockerfile` was written. The same files and pinned requirements were run outside Docker, in a
> fresh environment, and both endpoints answered correctly. Building and running the image is still
> to do.

**Call it:**

```bash
curl http://127.0.0.1:8000/health
curl -F "files=@committee/paper1.docx" -F "files=@committee/paper1.pdf" \
     -F "files=@committee/paper2.docx" -F "files=@committee/paper3.pdf" \
     http://127.0.0.1:8000/rank
```

On Windows PowerShell, use `curl.exe` with the same arguments.

A paper's Word and PDF files are paired only when their names match exactly apart from the
extension. This project's own labelled copy of the papers names them `name (12).pdf` and
`name (12) word.docx`; files named like that count as two papers unless the Word file is renamed first.

**Speed through the API.** Run from a fresh environment with only `requirements-api.txt`, on two
real 2026 committees (Word and PDF for every paper, renamed to pair): 32 papers in 7.7 s and 57
papers in 13.9 s from sending to answer, about 0.24 s per paper, upload included. The ranks and
deviations were identical to calling `grade.assess` directly. One machine (12-thread desktop CPU),
two committees, no emblem check.

Uploaded files are deleted when the request ends, the service logs only counts and timings, and
it makes no outbound calls. It has no login: keep it on `127.0.0.1` or behind your own access
control.

## Data provenance and visibility

- **Where the data came from.** 2026: every grader's criterion marks and each paper's audit status
  from the conference app's database export, and the papers' Word and PDF files from the app's file
  storage. 2025: one published position-paper score per delegation from the conference app's
  records (no per-grader or per-criterion marks; a zero means the paper was disqualified), and the
  paper files stored by the app. Both years ran through the same conference app.
- **Private and git-ignored.** Papers and grades are student work with names, delegate IDs and
  countries in them. They live under `data/` and the derived files under `artifacts/`; both folders
  are ignored by Git and are not in this repository or the Docker image.
- **Permission.** Permission from the conference to use the papers and grades for this project is
  **to be confirmed by the team**. This repository does not claim that it exists.
- **What an outside reader can reproduce:** the unit tests (on synthetic papers), the API and the
  grading tool on their own papers, and the trained model, which is in `models/pooled_surface.json`
  (numbers and feature names only, no text). The code of every step of the study can be read.
- **What an outside reader cannot reproduce:** the study's numbers, figures and the model training,
  which all need the private papers and grades. The recorded outputs are in
  `docs/runs/2026-11-26-pooled-strategy/`. The earlier 2026-only prepared dataset is not available
  at all.

## Repository map

| Path | Purpose |
| --- | --- |
| `pooled_data.py` | Joins both years' grades to their files, logs exclusions, sets the final test aside, extracts text |
| `pooled_eda.py` | Exploratory analysis on the development part only |
| `pooled_eval.py` | Surface features, the ridge procedure, family-held-out evaluation, the one-time final test |
| `pooled_model.py` | Trains the deployed model (M1 on all papers) |
| `pooled_errors.py` | Error analysis of the deployed model |
| `models/` | `pooled_surface.json`, the trained model the tool and API use |
| `grade.py`, `final_model.py` | Grades one committee; applies a saved model |
| `api.py`, `Dockerfile`, `requirements-api.txt` | HTTP API for the ranking and its container |
| `grade_app.py`, `grade_ui/` | Local ranking page for one committee's papers |
| `text_pipeline.py`, `sectioning.py` | Extraction, redaction and rubric sectioning |
| `format_rules.py`, `coat_of_arms.py` | Format rules and emblem matching |
| `review_app.py`, `review_ui/` | Local review workspace for section splits |
| `papergrader.py` | Validates grades and fits grader-corrected labels |
| `baselines.py`, `embeddings.py` | Feature extraction and the earlier committee-held-out comparisons; MiniLM embeddings |
| `reliability.py`, `benchmark.py`, `error_analysis.py`, `awards.py`, `blend.py` | Analyses of the earlier 2026-only study |
| `scripts/` | Timing, padding test, samples and one-off checks |
| `test_*.py` | Unit tests on synthetic data (`test_api.py` for the API) |
| Automated outside checks | One-off checks of section splits and grades by outside AI services, **not part of the tool** (see [Privacy](#privacy-and-limits)) |
| `notebooks/` | Grade analytics notebook (runs in Colab) |
| `docs/` | Technical guide, run records, decision case, images |
| `WORK_LOG.md` | Every decision, result and critique, in order |
| `CONTRIBUTIONS.md` | Who did what, and the use of AI assistants |

## Privacy and limits

- **The deployed tool and the API run locally and send nothing out.** `api.py` makes no network
  calls, and uploaded files are deleted after grading. `grade.py` and `grade_app.py` send no paper
  text anywhere. One exception to "no network at all": when the optional emblem bank is present,
  `grade.py` run from the command line may download the CLIP model weights once from Hugging Face
  if they are not cached; `grade_app.py` forbids that download.
- **Earlier research checks did send paper text to outside AI services.** Gemini received original
  PDFs and extracted sections, later redacted paragraphs (`gemini_review.py`), and the body sections
  of sampled papers (`gemini_compare.py`). The sections of 20 papers were pasted into Claude to get
  reference labels. Codex read 1,107 sampled sentences to classify them. The AI coding agents that
  wrote and ran much of the code are cloud services too, so file content they opened during
  development went to their providers. `WORK_LOG.md` and [docs/TECHNICAL.md](docs/TECHNICAL.md)
  record each case. None of these checks is part of the tool.
- Redaction is automatic and **not a guarantee of complete anonymisation**.
- The model ranks papers within a committee. It is a review aid for chairs, not a replacement for
  them, and it must not choose awards on its own.
- The features can be gamed by padding, so delegates must not know what the model rewards.
- The meaning of the 2025 score (whether it includes penalties) is not confirmed with the
  conference secretariat.

<div align="center"><sub>Built for AUBMUNC</sub></div>
