# Instructor-style review of PaperRanker

21 November 2026, updated 22 November 2026. A critical review of the project, its methodology and
the way the work was organised, written from the point of view of a course instructor. It is checked
against the EECE 490 lecture text (kept out of the repository since 4 December 2026) and against the course project
announcement (*EECE 490/690 Course Project, Fall 2026–2027*).

## Status on 2 December 2026

This review describes `main` as of 5 November 2026. Several deliverables it lists as missing were
added later. The review below is kept as written; this table says what changed since, checked
against the repository on 2 December 2026. "Still open" means no record in the repository addresses
it.

| Item in this review | Status on 2 December 2026 | Where it shows |
| --- | --- | --- |
| Flaw 1: decision inputs (minutes per paper, awards per committee, review capacity) | Still open: all still TO MEASURE | `docs/decision_case.md`, section 6 |
| Flaw 1: no record that the secretariat sees the third grade as the bottleneck | Still open | — |
| Flaw 1: policy baseline (third human only on disagreement) | Done 4 December: simulated on the 2026 three-chair panels. Two chairs alone 0.935 with the three-chair mean; a third reading on the 20% most disagreed papers adds +0.004 [-0.005, 0.012]; M4 as the trigger is no better (+0.001 [-0.009, 0.010]) | `docs/runs/2026-12-04-third-reading/README.md` |
| Flaw 1: framing around the solution | The decision case now says the evidence does not answer "can the model replace the third grade" and states the narrower question it does answer | `docs/decision_case.md`, section 1 |
| Flaw 2: the model does not read the papers | A fine-tuned text encoder (M4) that reads the body text was tested and is now the tool's ranking model when its weights are present; a padding guard flags padded papers. Padding still works: keywords in fresh sentences lift a paper about 35 percentile points under M4 | `docs/runs/2026-11-27-finetuned-encoder/README.md`; `docs/runs/2026-11-26-pooled-strategy/padding_guard.md` |
| Flaw 2: papers written by a language model | Still open: not tested | `docs/runs/2026-11-26-pooled-strategy/padding_guard.md`, "Limits" |
| Flaw 2: sentence labels must come from people | Still open: no human sentence labels recorded since | `docs/sentence_labels_review.md` |
| Flaw 3: the report prints a grade | Fixed: no grade by default; `--scale-position` shows a labelled rescaled rank | `WORK_LOG.md`, 26 Nov, "Placed grade hidden by default" |
| Flaw 3: panel benchmark with the deployed mapping and role weights | Still open: the panel benchmark is from the earlier study, now labelled not comparable | `docs/decision_case.md`, section 2.3 |
| Flaw 3: no rule for when the blend would be deployed | Done: rule R3 decided M3 against M1; the tool kept M1 for cost, then switched to M4 | `docs/runs/2026-11-26-pooled-strategy/README.md`; `docs/runs/2026-11-27-finetuned-encoder/README.md` |
| Flaw 4: the panel test covers the two-grader case | The decision case no longer claims the replacement question is answered. The marginal value of a third grade is still not measured | `docs/decision_case.md`, section 1 |
| Flaw 5: "as good as one human" is fragile | The earlier study's human comparison is labelled not comparable; the two-year study compares the model with one chair only for the award task (no difference clear of zero) | `docs/decision_case.md`, sections 2.2 and 2.3; `docs/runs/2026-11-26-pooled-strategy/awards.md` |
| Flaw 6: grader-offset correction adds complexity | The two-year study's label does not use it | `WORK_LOG.md`, 26 Nov, "Rules fixed before any modelling", "Labels" |
| Flaw 6: strictness flag marks every paper a strict grader touched | Still open: `grade.py` `human_flags` still flags each paper of a flagged grader | `grade.py` |
| Flaw 6: format penalties fitted to graders | Still open; without `artifacts/format/run.json` the tool omits format points and lists failed checks | README, "Quick start" |
| Flaw 7: no paired model-minus-length interval | Done: +0.145 [0.106, 0.192] (development) | `docs/runs/2026-11-26-pooled-strategy/development_results.json` |
| Flaw 7: no untouched test set | A final test of 6 committee families was set aside before any text was read and opened once on 26 Nov; it is now used, and the next conference is the next untouched test | `WORK_LOG.md`, 26 Nov, "Data after the rules", "Final test" |
| Flaw 7: margin of 0.05 chosen from what one conference can detect | Still open: the same reasoning stands | `docs/decision_case.md`, section 4, "Why a margin of 0.05" |
| Flaw 7: "no signal" statement on frozen embeddings | The phrase no longer appears in the README, the technical guide or the run records | — |
| Flaw 7: rank-range coverage never checked | Done: holds the human place for 85% [82, 88] of development papers, covering 60% of the committee | `docs/runs/2026-11-26-pooled-strategy/error_analysis.md` |
| Flaw 8: README says no paper text leaves the machine | Fixed: the README separates the local tool from earlier research checks that sent text to outside AI services | README, "Privacy and limits" |
| Flaw 8: no record of consent | The team states that the papers are anonymised and the delegates signed consent; no consent document is in the repository; permission for shadow mode is open | README, "Data provenance and visibility"; `docs/decision_case.md`, section 6 |
| Flaw 8: subgroups (second-language writers; countries across folds) | Still open: permanent members, length and text source are checked; second-language writers and country are not | `docs/runs/2026-11-26-pooled-strategy/error_analysis.md`; `WORK_LOG.md`, 26 Nov, "Second critique" |
| Flaw 9: hand-written ridge, folds and solver | The two-year study uses scikit-learn pipelines | `WORK_LOG.md`, 26 Nov, "Second critique" |
| Flaw 9: results in git-ignored folders | Fixed: run records committed | `docs/runs/` |
| Flaw 9: team copies drifted | Fixed: the behind copy was synced and its one new fix re-applied | `WORK_LOG.md`, "Local copy synced" |
| Flaw 9: thin section ground truth | Still open: no 2025 split was checked by a person | `WORK_LOG.md`, 26 Nov, "Second critique" |
| Flaw 9: no text-feature EDA against the target | Done: feature against score within committee, development part only | `docs/runs/2026-11-26-pooled-strategy/eda.json`, figure 07 |
| Flaw 9: no reference to the essay-scoring literature | Still open | — |
| Announcement: Dockerized API (Missing) | Done: `api.py` and a `Dockerfile`; the image was built and smoke-tested on 3 December 2026, and `.github/workflows/ci.yml` builds it and runs `scripts/docker_smoke.py` on every push | README, "The API"; `.github/workflows/ci.yml` |
| Announcement: final trained model (Missing) | Done for the ridge (`models/pooled_surface.json`, kept with LF line endings by `.gitattributes` so its hash is the same on every platform); the encoder's weights (568 MB) are kept outside git, with their hash and calibration in `models/encoder_m4.json` | `models/`; `docs/decision_case.md`, section 4 |
| Announcement: record of each member's contribution (Missing) | Partly done: `CONTRIBUTIONS.md` exists, but every name and owner is TO FILL | `CONTRIBUTIONS.md` |
| Announcement: experiment records and result tables (Partial) | Done for the study runs (JSON, CSV and figures; intermediate files stay in `artifacts/`), plus an end-to-end reliability run and a stress test of the 10-second limit, on synthetic papers | `docs/runs/`; `docs/runs/2026-12-02-reliability/` |
| Announcement: data provenance and visibility (Partial) | Provenance and visibility section and a synthetic sample added; conference permission still open | README, "Data provenance and visibility"; `sample/` |
| Announcement: README reproduces the main results (Partial) | Still partial, but checkable: `scripts/verify_results.py` recomputes every recorded mean and interval from the committed per-committee-year values within stated tolerances; `scripts/check_sample.py` ranks a synthetic committee and compares it with a committed expected result (`docs/expected/`). Rerunning the study itself still needs the private data | `docs/REPRODUCE.md`; README, "Start here" |
| Announcement: train/validation/test separation (Partial) | Done: family-held-out development folds and a one-time final test | `WORK_LOG.md`, 26 Nov, "Rules fixed before any modelling" |
| Announcement: why ML beats a simpler alternative (Partial) | The paired interval against length is reported for development; for the final test, M1 − B0 and M4 − B0 intervals were derived on 2 December from the recorded per-committee values. The policy baseline is still open | `docs/runs/2026-11-26-pooled-strategy/README.md`; `scripts/verify_results.py` |

**State reviewed:** `main` at `f9dff19` (5 November 2026), which includes the merged
`model-alternatives` branch.

**Limits of this review**

- `data/` and `artifacts/` were not on the reviewing machine. Code, docs and the recorded numbers
  were audited; nothing was rerun, so no result number here is independently verified.
- The project proposal is not in the repository.
- The grading standard is the project announcement, which is also not in the repository. The
  section "Check against the project announcement" goes through it requirement by requirement.
  Lecture references cite what the lectures teach.
- Which real-world constraint was approved at project review is not recorded in the repository.
  This review assumes the proposal's "under 10 seconds per paper on a CPU", quoted in the decision
  case.
- The BEYMUN 2025 study (`notebooks/PaperRanker_beymun2025_hrc.ipynb`) is committed without
  outputs, and its results are not written up anywhere in the repository, so it is not reviewed.
- `text_pipeline.py`, `format_rules.py`, the UI code and the tests were not read in detail.
- Three figures are the reviewer's own estimates, not project outputs. They are marked
  *(estimate)* and derived in the last section.

## Verdict

In the format of lecture C4.1 (approve / approve with changes / reject, one reason, one condition):

- **Approve with changes** as a study of how reliably position papers are graded.
- **Reject** as a grader replacement on the current evidence.
- **One reason:** the model is mostly a length meter, and the team's own padding test now shows it:
  100 words of filler raise a paper by 28 percentile points within its committee.
- **One condition that would change the vote:** a content-aware model that resists padding,
  frozen and then passing an untouched test.
- **Against the announcement:** four required deliverables are missing: a Dockerized API,
  committed experiment records, the trained model, and a record of each member's contribution.

Several things were done well: whole committees held out, penalties tuned inside the training
folds, paired intervals, negative results logged, and, since the first version of this review, the
CPU constraint measured, the padding test run and reported honestly, the blend re-tested with a
nested design, and two hypotheses for the next conference fixed in advance with a power statement.
The criticism below is about what the numbers can support.

## Major flaws

### 1. The problem was framed around the solution

- Every decision input except CPU time is still "TO MEASURE": minutes per paper, awards per
  committee, review capacity. The 146 chair-hours in the decision case is an illustration, about
  two hours per grader across 69 graders.
- Nothing records the secretariat saying that the third grade is the bottleneck.
- The obvious policy baseline is missing: two humans, with a third human only when the first two
  disagree. It needs no model.
- Course reference: C4.1 p.4 asks "What result would a simple baseline achieve?" The project
  answered that for the model, not for the policy.

### 2. The model does not read the papers

- Word count alone reaches 0.524. Fifteen counts reach 0.648. No feature sees an argument.
- The project's own error analysis says the largest misses are content failures that the features
  cannot show.
- The padding test (`scripts/padding_test.py`) confirms it. With the deployed model, 100 words of
  generic filler raise a paper by 28 percentile points, keyword stuffing by 47, and pasting the
  resolutions twice by 31. No manipulation ever lowered a rank. The blend resists by only about a
  quarter.
- LLM-written papers maximise exactly these features (length, vocabulary, treaty mentions). Nothing
  in the repository addresses that.
- The sentence-labelling work is the right response. Its labels must come from people: the 1,107
  Codex labels are AI annotation, as the work log itself says, not ground truth.
- Course reference: C7 notes p.41, "Is the metric suitable for the real application?"

### 3. The evaluated system is not the deployed system

- The panel benchmark puts the model on the replaced grader's own mean and spread
  (`benchmark.py:79`). That grader's scale will not exist once the grader is gone.
- Deployment instead forces ranks onto a normal curve with spread 11.1 (`grade.py`, function
  `place`).
- Within-committee label spread is about 7.4 and the model explains about half of the variance
  *(estimate)*. Its grades are therefore far more spread out than its information justifies.
- The README says the tool "never assigns an absolute grade", yet the report prints a grade.
- The conference weights graders by role (25/35/40, per the work log). The benchmark weights them
  equally.
- The best-evaluated model (the nested blend) is not the deployed one, and the repository does not
  state a rule for when it would be.

### 4. The decision case reads the panel test backwards

- With three graders and one held out as the reference, the test compares two humans against one
  human plus the model. That is 3,168 of the 3,420 comparisons.
- This is the two-grader case, which the decision case excludes as "not covered". The three-grader
  case it recommends is supported only by extrapolation.
- The marginal value of a third grade, human or model, over two humans was never measured.

### 5. "As good as one human" is fragile, and the bar is low

- The human figure is 0.607 under one inclusion rule and 0.648 in the rho-explorer notebook, which
  equals the model.
- On the 120-paper sample the model trailed a human: 0.556 against 0.647 (−0.090, interval −0.176
  to +0.001).
- Human errors are independent. The model makes the same error on every paper, and averaging does
  not cancel that.
- Graders agree at 0.30 on format, the one objective criterion, and there are no rubric
  descriptors on file. The grading process is the finding; the model imitates it.

### 6. The label machinery adds complexity without measured benefit

- The grader-offset correction barely changes ranks (agreement above 0.999 with raw means),
  because most committees share one panel. Re-weighting graders by consistency or by dais role also
  changed nothing (rank agreement 0.98 to 0.99). It is still presented as a headline feature.
- The strictness flag marks every paper a strict grader touched (`grade.py`, function
  `human_flags`). When the panel is shared, that is the whole committee.
- Format penalties were fitted to graders the project showed are unreliable. Guide rules they
  ignore (margins, third person) cost nothing. That predicts graders; it does not enforce the guide.
- "Text does not explain committee averages" (Spearman 0.02, 24 points) is a null result with an
  interval of roughly ±0.4. It cannot support "leniency".

### 7. Statistical reasoning

- Permutation p = 0.001 tests against zero skill. The relevant null is the length baseline, and
  the docs give no paired interval for that difference.
- The non-inferiority margin of 0.05 was chosen from what one conference can detect, after seeing
  2026. A margin should come from what loss is acceptable.
- There is no untouched test set. More than fifteen exploratory arms reused the same 24
  committees. A lockbox of committees could have been set aside on day one. Course reference: C6
  notes p.28, "Report final performance only once on the untouched test set."
- The nested blend (0.693 against 0.648, +0.045, interval +0.019 to +0.073) is the first
  alternative to clear the project's own comparison rule. The log rightly calls it optimistic,
  because blending and MiniLM were chosen after seeing these committees. The course map's
  statement that frozen embeddings "showed no signal" is now contradicted and should be corrected.
- The "likely rank range" is one RMSE with the other papers held fixed, and its coverage was never
  checked. A mid-ranked paper in a 30-paper committee spans roughly ranks 7 to 23 *(estimate)*.
- Good practice added since the first version: hypotheses H1 (topic type) and H2 (grade spread)
  are fixed for the next conference, with a classification procedure and a power statement. The
  analysis also correctly identifies regression to the mean when committees are selected on one
  model's errors.

### 8. Privacy, ethics and fairness

- The README still says that no paper text leaves the machine. The research sent original PDFs to
  Gemini in the first pilot, redacted text for hundreds of papers later, a review packet to Claude,
  and 1,107 sentences from 60 papers to Codex. The technical guide now says Gemini is not part of
  the project, but the README claim is still false for the research as run.
- There is no record of consent or approval from delegates, graders or the conference.
- Only P5 status was checked as a subgroup. Lexical diversity and word length may penalise
  second-language writers.
- Countries recur across folds, so country is not held out.
- Course reference: C1 p.50–54 (bias, privacy, accountability, fairness, transparency).

### 9. How the work was organised

- Effort went to a review app with dark mode, a ranking page and emblem matching (4 wrong emblems
  in 692), while the decision-critical checks stayed open for weeks.
- Scope followed a chain of requests, not a written analysis plan.
- The pipeline uses hand-written ridge, folds and a KKT solver instead of standard library tools.
  Each team member should be able to explain `fit_offsets`.
- All results sit in git-ignored folders; only the numbers quoted in the docs are visible.
- Team copies have drifted: at least one member's local `main` is 20 commits behind and holds 14
  staged files, 11 of which differ from `main`. Work done there risks being lost or overwriting
  newer work.
- Section ground truth is thin: 28 human-approved papers, a splitter tuned on the 16 corrections
  it is scored against, and Gemini as the judge. Sections feed only four word-count features.
- There is no text-feature EDA against the target (C3 p.46) and no reference to the automated
  essay scoring literature, where length dominance and gaming are long known.

## Check against the project announcement

The project follows Path A (application-oriented ML systems). Status of each requirement, as found
on `main` at `f9dff19`:

| Requirement | Status | Evidence |
| --- | --- | --- |
| Dockerized API | Missing | No Dockerfile or compose file. `grade_app.py` is a local server, not a container. |
| Final trained model | Missing | `artifacts/model/handcrafted.json` is ignored. It holds coefficients only and could be committed. |
| Record of each member's contribution | Missing | No such file. Commit history is the only trace. |
| Experiment records and result tables | Partial | Result tables are quoted in the docs and the work log. The run records and CSV files behind them are ignored. |
| Data provenance and visibility | Partial | Provenance is logged in detail, but no outsider can see or run any data. No permission statement. |
| README: reproduce the main results | Partial | Install and usage are covered. Reproduction needs the private data. |
| Train/validation/test separation | Partial | Nested committee-held-out validation is sound. There is no untouched test; the BEYMUN 2025 study may become one but has no written results. |
| Why ML beats a simpler alternative | Partial | Length and committee-mean baselines exist. The policy baseline (third human only on disagreement) does not. |
| Real-world constraint, evaluated | Met | CPU time measured: 95th percentile 0.50 s per paper, slowest 7.3 s, peak memory 1.1 GB. One laptop only. |
| Responsible ML, three items tied to evidence | Met | Interpretability (feature weights), fairness (P5 check) and misuse (padding test) have numbers. The README privacy claim is wrong. |
| Non-ML baseline, ML approach, error analysis | Met | Length baseline, ridge and boosted trees, subgroup and largest-error analysis. |
| Model complexity justified | Met | Ridge kept over trees and embeddings, with paired intervals. Needs a stated decision on the blend. |
| Functional interface | Met | The ranking page and the review app. |

What this means for the critique above:

- **The direction is confirmed.** The announcement's premise is to "defend whether the added
  complexity of ML is justified", and its grading philosophy says that feature count does not
  outweigh scientific honesty. Reporting that the model is easily gamed is exactly that honesty.
- **Ownership is graded.** "Every team member must be able to explain and defend the submitted
  work." The hand-written solver and the agent-written work log make this a real exposure in the
  question session.
- **Do not claim the graph bonus.** The grader–paper graph exists, but the offset correction built
  on it barely changes ranks, and the announcement requires a comparison with a non-graph baseline
  on the same information.
- **The foundation-model work counts.** The MiniLM, bge-m3, Qwen and Gemini comparisons are the
  systematic evaluation the announcement asks for. Present them as such, with the nested blend as
  the result.

### Poster versus delivered system

The poster image in the course folder promises LLM-based grading, a score out of 100, detailed
feedback, and MAE, F1 and Cohen's kappa as metrics. The delivered system ranks papers within a
committee, gives no content feedback, and reports Spearman correlation. A pivot is allowed, but the
final presentation must state it and give the evidence for it. That image has placeholder names and
four name slots against a team limit of three, so it may be a draft; check it against the poster
that was actually presented.

## Changes, in order

Items 1, 3, 4 and 5 can be done without the private data. The others need the machine that holds it.

1. Build the Dockerized API around `grade.py`.
2. Commit aggregate result tables and the trained model file. Correct the README privacy claim and
   the course map's "no signal" statement.
3. Add a small synthetic sample so a stranger can run the pipeline end to end, plus a data
   provenance and permission statement.
4. Write the record of each member's contribution.
5. Reconcile every team member's local copy with `main` before more work is done on it.
6. Add a repetition and boilerplate check, then rerun the padding test against it.
7. Decide between ridge and the nested blend, and write down the rule that made the decision.
8. Write up the BEYMUN 2025 results in aggregate, stating which choices were fixed before the
   results were seen.
9. Simulate the policy baselines on the 549 three-grade papers: two humans only, and a third human
   only on disagreement.
10. Re-run the panel benchmark with the deployed mapping and the role weights.
11. Report the paired model-minus-length interval, a drop-length ablation, and agreement by label
    tercile.
12. Check rank-range coverage on the out-of-fold predictions.
13. Get *t*, *k* and *B* from the secretariat.

## A better frame

Keep the project as a Path A grading-assist system with an API, but make the evidence-based
recommendation its centre. The system offers four tools, each with its own evidence:

- **Reliability report:** a mixed-effects model with paper and grader effects and a standard
  reliability coefficient, replacing the fixed pseudo-count.
- **Format by rule:** the checker replaces the human format mark, weighted by the guide.
- **Adaptive third grading:** allocate the third human by disagreement, evaluated offline.
- **Model as triage:** flag incomplete or outlier papers for attention; do not issue a grade until
  content-aware features pass the padding test.

This matches what the evidence shows and what the course asks for: a baseline, error costs,
capacity, and a recommendation on where ML is and is not justified.

## How the estimates were derived

- **Within-committee spread, about 7.4.** If predictions correlate *r* with the truth, the leftover
  error is the spread times √(1 − *r*²). The logged values are *r* = 0.685 and error 5.37, so the
  spread is 5.37 / √(1 − 0.685²) ≈ 7.4.
- **About half the variance explained.** *r*² = 0.685² ≈ 0.47.
- **Rank range 7 to 23 of 30.** One error is 5.4 / 7.4 ≈ 0.73 of a spread. Under a normal
  distribution, ±0.73 covers the 23rd to the 77th percentile, which is roughly ranks 7 to 23 in a
  committee of 30.

All three assume roughly normal scores within a committee and should be replaced by values computed
from the out-of-fold predictions.
