<div align="center">

# 📄 PaperGrader

**Machine-assisted ranking and review of Model UN position papers**

Built on 692 real position papers and 1,965 human grades from AUBMUNC 2026.
Everything runs locally, so no paper text leaves the machine.

[How it works](#how-it-works) · [Screenshots](#the-review-workspace) · [Results](#results) · [Quick start](#quick-start) · [Technical guide](docs/TECHNICAL.md)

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
| 🧾 **Extracts and splits papers** | Reads Word and PDF files, then splits each paper into the four rubric sections plus sources. OCR is used for scanned papers. |
| 🔒 **Protects delegate privacy** | Redacts names, IDs, emails and phone numbers locally. File names are anonymised (`P0123`), and nothing is uploaded. |
| 👀 **Lets people review the result** | A local web app shows the original PDF beside the extracted sections, so a reviewer can correct and approve each split. |
| ⚖️ **Separates grader leniency from quality** | Fits paper quality plus a per-grader offset within each committee, so a harsh or lenient chair doesn't skew the labels. |
| 📐 **Checks format with fixed rules** | Checks fonts, margins, spacing, header fields, section placement on page 1 and the reference list against the conference guide. |
| 🛡️ **Matches emblems to countries** | A local CLIP model checks that the coat of arms on a paper belongs to the country in its header. |
| 🏅 **Grades a committee** | Ranks every paper, gives a likely rank range, and flags strict graders, graders who disagree, and model–dais disagreement. |

## How it works

```mermaid
flowchart LR
    A["Word + PDF<br/>position papers"] --> B["Extract text<br/>(OCR fallback)"]
    B --> C["Redact personal<br/>information"]
    C --> D["Split into rubric<br/>sections"]
    D --> E{{"Human review<br/>workspace"}}
    E --> F["Text features<br/>+ MiniLM embeddings"]
    G["Raw grades"] --> H["Grader-offset<br/>corrected labels"]
    H --> I
    F --> I["Ridge model<br/>(committee-held-out)"]
    A --> J["Format rules<br/>+ emblem check"]
    I --> K["grade.py<br/>committee report"]
    J --> K
```

1. **Text pipeline** (`text_pipeline.py`): extracts Word body text in reading order and
   compares it with the PDF. It flags mismatches, broken characters and missing sections,
   and splits each paper into *introduction → national → international → resolutions →
   sources*.
2. **Labels** (`papergrader.py prepare`): each criterion is modelled as paper quality plus
   a constant grader offset, estimated within each committee.
3. **Models** (`baselines.py`, `embeddings.py`): compares the committee mean, paper length,
   text features, boosted trees and frozen sentence embeddings. Every comparison
   holds out **whole committees**, so the model is always tested on committees it has
   never seen.
4. **Grading** (`grade.py`): scores a whole committee folder and writes a report with
   ranks, grades, format deductions and review flags.

## The review workspace

Automatic section splitting is never fully trusted. `review_app.py` serves a local
reviewer at `http://127.0.0.1:8766`. It puts the original paper beside the extracted
sections and lists exactly what needs checking.

<p align="center">
  <img src="docs/images/review-app.png" alt="PaperGrader review workspace: the paper queue on the left, the original PDF in the middle and the extracted sections with review guidance on the right" width="100%">
</p>
<p align="center"><sub>A paper in the <i>Needs manual check</i> queue. Two possible section splits scored almost the same, so a human decides.</sub></p>

<table>
<tr>
<td width="50%"><img src="docs/images/review-app-dark.png" alt="Dark mode, showing a paper whose Word and PDF versions differ"></td>
<td width="50%"><img src="docs/images/review-app-reviewed.png" alt="A fully reviewed paper showing its Resolutions section"></td>
</tr>
<tr>
<td><sub><b>Dark mode.</b> The Word and PDF versions of this paper differ, so the reviewer gets step-by-step instructions before approving.</sub></td>
<td><sub><b>Approved paper.</b> Approvals are tied to hashes of the exact text and sections, so any later change makes the paper need review again.</sub></td>
</tr>
</table>

Reviewers can filter the queue (ambiguous boundaries, unclear sources cutoff, extraction
issues, Gemini suggestions) and edit section text. Corrections are versioned and reapplied
automatically when the pipeline runs again.

> *The screenshots use invented countries and placeholder text, not real papers.*

## Results

All numbers are **committee-held-out**: the model never saw any paper from the committee
it is scored on. Agreement is measured as Spearman rank correlation within each committee.

<p align="center"><img src="docs/images/benchmark.png" alt="Bar chart: one human grader 0.607, text-feature model 0.626, embeddings plus text features 0.665" width="85%"></p>

When judged against the same peer graders, the deployed model ranks papers **about as
consistently as a single human grader does**. On panels with three graders, replacing one
grader with the model changed panel agreement by between −0.026 and +0.017.

<p align="center"><img src="docs/images/criteria.png" alt="Grouped bar chart of Spearman by criterion for ridge, boosted trees and reused total" width="85%"></p>

- **Resolutions** (0.68) and **total score** (0.65) are the easiest to rank; the
  **introduction** and **format** are the hardest. Human graders also agree least on these
  two criteria.
- Boosted trees are no better than ridge regression, so the simpler model stays.
- Reusing the predicted total for every criterion does nearly as well. Graders' criterion
  marks mostly follow their overall view of a paper.

### Other findings

- 🛡️ **Emblems:** of 2026 papers, 601 emblems matched their country and 22 were flagged.
  Four were clearly wrong, such as Spain's arms on a Portugal paper.
- 🌍 **P5 delegations** are under-rated by the model by about 1.6 points. This could be
  quality the features miss, or grader favour toward major powers. It needs checking on
  the next cohort.
- 🏛️ **Committees:** rank agreement ranges from 0.46 to 0.84 across the 24 committees.

See the [decision case](docs/decision_case.md) for costs, flag thresholds and the
proposed pilot.

## What the model looks at

The model uses 15 **text features** measured on the four body sections (section lengths,
vocabulary variety, treaty and UN mentions, proposal wording and reference-list size), plus
15 pass/fail **format checks**. Frozen sentence embeddings (1,536 numbers per paper) were
tested and not deployed. [`docs/FEATURES.md`](docs/FEATURES.md) defines every one of them.

## Quick start

Python 3.10+.

```bash
python -m pip install -r requirements-analysis.txt -r requirements-text.txt
```

```bash
python -m unittest -v
```

Grade one committee's papers (a folder of `.docx` and/or `.pdf` files). Training the model
needs the private 2026 dataset under `data/` and `artifacts/dataset/`:

```bash
python final_model.py train
```

```bash
python grade.py path/to/committee_folder --output report.csv
```

Open the review workspace on an existing dataset:

```bash
python review_app.py
```

For a guided tour of the whole project in charts, open
[`notebooks/PaperGrader_Visual_Workbook.ipynb`](notebooks/PaperGrader_Visual_Workbook.ipynb) in Google Colab
and choose **Runtime → Run all**. It needs no data or keys: Part A charts the real aggregate results, and
Part B rebuilds each method live on a simulated cohort. Rebuild it with `python scripts/build_visual_workbook.py --execute`.

Every step, including dataset building, OCR, embeddings, reliability and benchmarks, is
documented in the **[technical guide](docs/TECHNICAL.md)**.

## Repository map

| Path | Purpose |
| --- | --- |
| `text_pipeline.py`, `sectioning.py` | Extraction, redaction and rubric sectioning |
| `review_app.py`, `review_ui/` | Local review workspace |
| `papergrader.py` | Validates grades and fits grader-corrected labels |
| `baselines.py`, `embeddings.py` | Committee-held-out model comparisons |
| `final_model.py`, `grade.py` | Trains the final model and grades a committee |
| `format_rules.py`, `coat_of_arms.py` | Format rules and emblem matching |
| [`docs/FEATURES.md`](docs/FEATURES.md) | **Every feature the model uses, defined in plain words** |
| `reliability.py`, `benchmark.py`, `error_analysis.py` | Label reliability, model vs human benchmark, subgroup errors |
| `gemini_review.py` | Optional second-opinion review of section splits ([guide](GEMINI_REVIEW.md)) |
| `notebooks/` | Grade analytics notebook and the **visual workbook** (both run in Colab) |
| `docs/` | Technical guide, decision case, images |

## Privacy and limits

- Paper files, grades and generated artifacts are **ignored by Git**. The private identity
  key is kept outside the project.
- Redaction is automatic and **not a guarantee of complete anonymisation**. Papers go
  through human privacy review before they count as training-ready.
- Results come from **one conference (2026)**, and the model was chosen after exploratory
  runs on the same committees. An untouched next-cohort test is planned.
- The model ranks papers within a committee. It is a review aid for chairs, not a
  replacement for them, and it should not decide awards until top‑*k* agreement is measured.

<div align="center"><sub>Built for AUBMUNC</sub></div>
