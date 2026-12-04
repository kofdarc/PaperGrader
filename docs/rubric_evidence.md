# Rubric evidence

Where the evidence for each of the 13 rubric criteria is recorded, written for a reviewer. Written 2
December 2026. **This page adds no result.** Every number below is copied from a committed file or
from the printed output of `scripts/verify_results.py`, and the source (with the JSON key, the section
or the check name) is named beside it. Where the records do not hold what a
criterion asks for, the section says so under "Not shown".

How to read the references:

- **Run 1** is [`docs/runs/2026-11-26-pooled-strategy/`](runs/2026-11-26-pooled-strategy/README.md):
  the two-year study (ridge M1, length B0, MiniLM arms M2 and M3), error analysis, padding, padding
  guard, awards, timing.
- **Run 2** is [`docs/runs/2026-11-27-finetuned-encoder/`](runs/2026-11-27-finetuned-encoder/README.md):
  the fine-tuned encoder (M4), its blend with the ridge (M5), and the one final-test confirmation.
- **Run 3** is [`docs/runs/2026-12-02-reliability/`](runs/2026-12-02-reliability/reliability.md): the
  end-to-end reliability check and the stress test of the 10-second limit, both on synthetic papers,
  2 December 2026.
- **verify** is the output of `python scripts/verify_results.py` (method and tolerances in
  [`docs/REPRODUCE.md`](REPRODUCE.md)), cited by its section number and check name. Values it labels
  DERIVED are summaries of committed per-committee-year values, not new runs.
- **WL** is `WORK_LOG.md`, cited by section title and line number (lines up to 3251, before the 2
  December entry).
- **DC** is [`docs/decision_case.md`](decision_case.md), cited by section.
- "Earlier study" means the 2026-only study on a prepared dataset (692 papers), described in
  [`docs/TECHNICAL.md`](TECHNICAL.md). Its numbers are **not comparable** with the two-year study:
  other papers, labels and test design.

Agreement is the Spearman rank correlation between the model's order and the human score inside each
committee-year, averaged with every committee-year counting once. Brackets are 95% intervals from a
bootstrap over committee families (2,000 resamples, seed 20261126). Quote the interval with the
number.

| # | Criterion | Primary record |
| --- | --- | --- |
| 1 | [User and problem](#1-user-and-problem) | DC sections 1 and 2; WL "What was checked" (l. 1704) |
| 2 | [Definition of success](#2-definition-of-success) | WL "Rules fixed before any modelling" (l. 1786); DC section 4 |
| 3 | [Current alternative](#3-current-alternative) | Run 1 `development_results.json`, `awards.md` |
| 4 | [ML design decision](#4-ml-design-decision) | Run 1 `development_results.json`; Run 2 README |
| 5 | [Data and test validity](#5-data-and-test-validity) | WL "Rules fixed before any modelling", "Data after the rules" (l. 1880) |
| 6 | [Measured user outcome](#6-measured-user-outcome) | Run 1 `final_test_results.json`; Run 2 `final_test_confirmation.json` |
| 7 | [Failure analysis](#7-failure-analysis) | Run 1 `error_analysis.md`, `padding_guard.md` |
| 8 | [Approved constraint](#8-approved-constraint) | Run 3 `stress_timing.md`; Run 1 `timing.json`; Run 2 `timing_with_encoder.json` |
| 9 | [Responsible ML](#9-responsible-ml) | README "Privacy and limits"; Run 1 `padding_guard.md` |
| 10 | [Working application](#10-working-application) | `docs/expected/`; `scripts/check_sample.py` |
| 11 | [End-to-end reliability](#11-end-to-end-reliability) | Run 3 `reliability.md`, `reliability.json` |
| 12 | [Recommendation and depth](#12-recommendation-and-depth) | DC "Recommendation"; Run 2 README "Decision reversed" |
| 13 | [Independent reproduction](#13-independent-reproduction) | `docs/REPRODUCE.md`; `scripts/verify_results.py` |

---

## 1. User and problem

**Claim.** At each AUBMUNC conference, two to four chairs grade every position paper of their
committee on a five-part rubric, and the papers are ranked within the committee to grade them and to
choose awards. Graders often disagree. The secretariat decides whether a tool may help. PaperRanker
ranks the papers of one committee as a second opinion for the chairs.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: names a user and a task | Users: the chairs (dais) of each committee, who grade the papers and choose awards; the secretariat, which decides on use. Task: rank one committee's papers so the chairs know where to look first and which papers to read again. | DC opening paragraph and section 1; README "The problem" |
| 3: one real case traced through the current workflow; the decision and its consequence | **No single case is traced in the records.** The decision is named (grade each paper; choose awards) and the cost of each kind of error is ranked (a deserving paper missing an award: high; a long weak paper placed high: medium; a middle-rank swap: low; an unneeded review: low and known). Per-committee results exist (for example the nine final-test committee-years, M1 and length side by side), but they describe the tool's outcome per committee, not how one paper went through grading and what followed. | DC section 2.2 (error table); Run 1 `final_test_results.json` key `per_committee_year`; Run 1 `development_committee_scores.csv` |
| 5: records establish who faces the problem, how often, and what the current process costs | **Who and how many.** 2026: 819 delegates submitted a paper; the raw export holds 739 graded papers, of which 25 are in a test committee, leaving 714 in 24 committees (WL "What was checked", l. 1711-1713). 2025: 593 graded delegations in 16 committees, one published score each, no per-grader marks (WL "The 2025 data", l. 1633-1636). Earlier study (2026 only): 692 papers, 1,965 raw grade rows, 24 committees, 69 graders (WL l. 69; `docs/TECHNICAL.md` l. 114). | see the cells |
| | **Grades per paper.** Of the 602 development papers from 2026: 473 had three usable grades, 126 had two, 3 had one. The earlier study counted 549 of 692 papers with three or more grades (earlier study, not comparable). | Run 1 `eda.json` key `graders_2026.papers_by_number_of_graders`; DC section 2.1 |
| | **How often graders disagree.** One paper in ten had graders 28 or more points apart (2026 raw export). On the 2026 development papers the share is 0.075, and the median gap between highest and lowest grader is 13.0 points. | WL l. 1716 and README "The problem"; Run 1 `eda.json` keys `graders_2026.share_with_gap_of_28_or_more`, `graders_2026.median_gap_between_graders` |
| | **How often one chair finds the best paper.** One chair's top 3, checked against the other two chairs' best paper, held it in 51% [32, 71] of 16 committee-years (2026, 48 graders). Earlier study (not comparable): one grader picked the same best paper as the other graders 19% of the time. | Run 1 `awards.md` "Like for like"; WL "Award shortlist: results" (l. 2755-2762); DC section 2.2 |
| | **How well one grader agrees with the others (earlier study, not comparable).** Mean Spearman of one grader against the other graders: 0.607 [0.563, 0.654] on the total; 0.300 on format and 0.351 on the introduction. 1,668 assessments of 549 papers in 19 committees. | WL "Label reliability and human agreement" (l. 321-326) |
| | **Cost in counted units.** The 2026 earlier-study selection holds 1,965 grade rows for 692 papers, each row one chair's grading of one paper. The time per grading is **TO MEASURE** (DC section 6: *t*, minutes per paper per grader). The 146 chair-hours in DC section 2.1 is an illustration of the formula, not a measured value. | WL l. 69; DC sections 2.1 and 6 |

**Not shown.**

- **No real case is traced through the current workflow.** No committed file follows one paper (or
  one committee) from submission through the chairs' grades, a disagreement, the decision taken and
  its consequence. The team must add one; the private data holds the material, the repository does
  not.
- Minutes per paper (*t*), papers that would get a third grade (*N*<sub>3</sub>), awards per
  committee (*k*) and review capacity (*B*) are all TO MEASURE (DC section 6). Only the secretariat
  and the chairs can supply them.
- No record shows the secretariat saying that grading load or disagreement is a problem for them
  (`docs/instructor_review.md`, flaw 1).
- The share of papers with four grades is not reported in the two-year records (the 2026 development
  counts stop at three).
- No published evidence (for example from the essay-scoring literature) is cited
  (`docs/instructor_review.md`, flaw 9).
- The two disagreement figures above come from different sets of papers (the whole 2026 export
  against the 2026 development papers); neither is wrong, but they are not the same number.

---

## 2. Definition of success

**Claim.** The metric is within-committee Spearman against the human score, because the tool's
output is an order within one committee. The acceptance conditions were written before each
experiment as decision rules (R1 to R9), plus the proposal's CPU limit and the pilot's success rules
for the next conference.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: names a metric | Main metric: mean within-committee Spearman. Second metric: pairwise order agreement. | WL "Rules fixed before any modelling", "Unit and metric" (l. 1794-1801) |
| 3: how the metric reflects a user outcome, and why errors differ | The chairs use the tool to decide where to look first and which papers to read again, so the order inside a committee is what matters. Errors at the top cost more (awards), so award measures are reported beside Spearman, which treats every rank equally. | DC section 1 (the narrower question); DC section 2.2 (error table and "Mean within-committee Spearman treats every rank equally") |
| 5: an observable acceptance condition, justified from the workflow, and what would make the tool worth using | "A second opinion that is no better than counting words is not worth the chairs' attention": the tool is kept only if its model minus length has an interval entirely above zero. The conditions below were fixed before each run. | DC "Recommendation", "Condition that would change the decision"; DC section 4, freeze table "Decision rule" |

**The acceptance conditions, when they were fixed, and the recorded result.**

| Condition | Fixed where and when | Result | Met? |
| --- | --- | --- | --- |
| R1: M1 kept only if M1 − B0 has an interval entirely above zero (development) | WL "Rules fixed before any modelling", 26 Nov 2026, before any text was extracted. Committed together with the results (`33f368d`); the log is the only proof of the order (WL l. 1788-1789). | +0.145 [0.106, 0.192] (Run 1 `development_results.json`, `differences."R1 M1 pooled - B0".all`) | Yes |
| R2: both years used unless pooled − same-year has an interval entirely below zero for either year | same | +0.005 [-0.012, 0.018]; 2025 +0.001 [-0.045, 0.028]; 2026 +0.008 [-0.004, 0.018] (WL "Development results", l. 1911-1912) | Both years kept (no harm shown; no clear gain) |
| R3: M2 or M3 replaces M1 only if its interval against M1 is entirely above zero | same | M2 − M1 −0.020 [-0.061, 0.025]; M3 − M1 +0.032 [0.007, 0.059] (Run 1 README) | M2 no; M3 yes (the tool still kept M1: see criterion 4) |
| R4: the centred target replaces the z-score only if better with an interval entirely above zero | same | −0.001 [-0.005, 0.003] (Run 1 README) | z-score kept |
| R5, R6: padding guard rules kept unless the detector (R5), or the meaning signal (R6), raises mean detection at a 10% budget with an interval above zero | WL "Padding guard: rules fixed before any run", 26 Nov 2026 (l. 2419). Committed with the results (`8153166`). | R5 +0.004 [-0.0005, 0.009]; R6 −0.014 [-0.021, -0.008] (Run 1 `padding_guard.md`) | Rules kept, word-overlap repetition |
| R7: M3 offered for awards only if its top-20% hit rate minus M1's is above zero | WL "Award shortlist: rules fixed before any run", 26 Nov 2026 (l. 2673). Committed with the results (`8153166`). | −0.11 [-0.23, -0.01] (Run 1 `awards.md`) | M1 stays |
| R8: shortlist = smallest share whose development hit rate has a lower bound of at least 0.80; if none up to 50%, the tool cannot make a useful award shortlist | same | Top 40%: 0.94 [0.84, 1.00] (Run 1 `awards.md`) | Yes, at 40% |
| R9: M4 or M5 recommended only if its Spearman minus M1's has an interval entirely above zero and its mean padding gain is not higher than M1's | WL "Fine-tuned text encoder: rules fixed before any run", 27 Nov 2026 (l. 2889); committed before the run (`149cca1`) | M4 +0.067 [0.021, 0.109], padding 5.4 against 31.2; M5 +0.066 [0.038, 0.091], padding 19.2 (Run 2 README "R9, as applied") | Both pass |
| Confirmation reading: "confirmed" if M4 − M1 on the final test is above zero, "clearly confirmed" if its interval is entirely above zero | WL "Final-test confirmation ... rules fixed before the run", 28 Nov 2026 (l. 3003); committed before training (`879525e`) | +0.041 [-0.012, 0.070] (Run 2 `final_test_confirmation.json`, `differences."M4 - M1".all`) | Confirmed, not clearly confirmed |
| CPU time under 10 seconds per paper | The proposal (quoted in DC section 4, Stage 0). Approval at project review is not recorded (see criterion 8). | Ridge path 0.32 s at the 95th percentile, 3.5 s at most (Run 1 `timing.json`); encoder path 0.75 s and 3.93 s (Run 2 `timing_with_encoder.json`) | Yes |
| Pilot success rules (frozen model minus length above zero; non-inferiority against a human with margin 0.05; flag precision; CPU; subgroup gap) | DC section 4, Stage 1 table, "fixed before the conference" (first draft 29 Oct 2026, revised 26 and 28 Nov 2026) | Not measured: they apply at the next conference | Not yet known |

**Not shown.**

- No acceptance condition is stated in the chairs' own units (minutes saved, extra readings within
  the dais's capacity *B*). The inputs are TO MEASURE (DC section 6).
- The 0.05 non-inferiority margin was chosen from what one conference can detect, not from what loss
  is acceptable (DC section 4, "Why a margin of 0.05"; `docs/instructor_review.md`, flaw 7).
- The "rule for keeping M4" in the DC freeze table was proposed on 28 November **after** the switch
  to M4 and is marked "to be confirmed by the team before the freeze". It is not a pre-fixed rule.
- The pilot's success rules have no result yet.

---

## 3. Current alternative

**Claim.** The current practice is that every paper is read and graded by two to four chairs. The
evaluation has two stand-ins for it: paper length (B0) as the non-ML alternative on the same papers,
folds and metric, and one chair's own order, judged against the other chairs, for the award task.
The model beats length; it is about as good as one chair at finding the best paper.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: runs a simple baseline | B0: rank by body word count, longer is better. Development 0.440 [0.377, 0.499]; final test 0.491 [0.383, 0.582]. | WL "Rules fixed before any modelling", "Models"; Run 1 README "Answer" |
| 3: credible simple baseline and ML approach on the same eligible cases and metric | All arms are scored on the same 960 development papers, the same five family folds repeated ten times, and the same metric; differences are paired. M1 − B0 = +0.145 [0.106, 0.192]. Pairwise order agreement: M1 0.721 [0.699, 0.741], B0 0.659 [0.635, 0.680]. On the final test (271 papers): B0 0.491, M1 0.607 [0.487, 0.704], M3 − B0 = +0.147 [0.086, 0.209]. | Run 1 `development_results.json` keys `differences."R1 M1 pooled - B0".all`, `pairwise_agreement`; `final_test_results.json` |
| 5: the current practice or a justified substitute, implemented fairly | **One chair as the comparison** (award task, 16 committee-years of 2026 with three graders, 48 graders): each chair's own order is scored against the other two chairs' best paper, and M1 and M3 against the same target on the same papers. Top 20%: one chair 0.70 [0.51, 0.88], M1 0.73 [0.54, 0.90]; M1 minus one chair +0.03 [-0.18, 0.22]. Top 3: one chair 0.51, M1 0.40, M3 0.56. No difference has an interval clear of zero at any size. | Run 1 `awards.md` "Like for like"; `awards.json` key `development.human_ceiling` |
| | **Earlier study (not comparable): model against one human on the total.** One human against the other graders 0.607; that study's model 0.626 (+0.018, −0.025 to +0.066), 19 committees. Different model, data and label. | WL "Model-versus-human benchmark" (l. 354-361); DC section 2.3 |
| | **Fairness checks recorded.** Same eligible papers and folds for every arm (paired intervals). Penalty chosen inside the training families only (100 in all 50 development fits). Scaling fitted on training committees only. M1 recomputed on exactly M4's folds, so M4 − M1 is paired. M4's settings were fixed in advance and not tuned; only the epoch was chosen, on families held aside inside training. | WL l. 1830, l. 1848-1849; Run 1 `development_results.json` key `chosen_alpha_counts`; Run 2 README (M1 recomputed); WL "Fine-tuned text encoder: rules fixed before any run" (l. 2911-2915) |
| | **What information each arm sees.** B0: the body word count. M1: 15 surface features of the paper's text, centred within its committee. M2 and M3 add frozen MiniLM section embeddings. M4: the body text (four sections, no reference list), cut at 1,024 tokens. No arm sees any grade from the committee it ranks. The chairs read the whole paper, format and references included. | WL "Rules fixed before any modelling", "Text and features" and "Models"; `models/encoder_m4.json` key `input` |
| | **Policy baseline: a third chair only on disagreement** (2026, 473 papers with exactly three chairs, 16 committee-years, rules committed before the run). Two chairs alone agree with the three-chair mean at 0.935 [0.922, 0.946]. A third reading on the 20% the two disagree on most adds +0.004 [-0.005, 0.012]; choosing that 20% by M4 instead adds +0.001 [-0.009, 0.010] over disagreement (no difference shown); disagreement is not shown to beat a random choice at any budget. The third grade moves a committee's order very little, whoever picks the papers. | `docs/runs/2026-12-04-third-reading/README.md`, `third_reading.json`; WL 4 December, "Third chair only on disagreement" |
| | **Other-year control.** M1 trained only on the other conference year: 0.574 against 0.580 for a same-year model; other-year M1 − B0 = +0.134 [0.098, 0.176]. | Run 1 `development_results.json` keys `spearman."M1 other year only"`, `differences."M1 other year only - B0"` |

**Not shown.**

- The policy alternative "two chairs, and a third only when the first two disagree" was simulated on 4
  December 2026, after this page was first written (see the row above); it is a retrospective
  simulation on recorded grades, not an observed policy, and its target contains the first two
  chairs' grades.
- In the two-year study the human comparison covers only the award task in 2026. A single chair
  against the label on the full Spearman cannot be computed for 2025 (one published score per paper)
  and was not run for 2026 (DC section 1).
- No check that unequal effort explains the difference beyond the points above: B0 has nothing to
  tune; whether a stronger non-ML rule (for example length plus reference count) would close the gap
  was not tested.
- The cost of the human alternative (minutes per reading) is TO MEASURE, so effort is not compared.

---

## 4. ML design decision

**Claim.** Each consequential choice was settled by a paired comparison on the same held-out
families, with the rule written first: learning against length (R1), pooling the years (R2), extra
complexity (R3, R9), the target (R4), the padding-guard design (R5, R6) and the award list (R7, R8).
The simplest adequate design on the evidence was the ridge (M1); the tool now ranks with the
fine-tuned encoder (M4) by the team's decision, with the ridge as fallback.

| Comparison | What it isolates | Result | Where |
| --- | --- | --- | --- |
| R1: M1 against B0 | What the 15 features add to length | +0.145 [0.106, 0.192] | Run 1 `development_results.json` |
| R2: pooled against same-year | What the second year adds | +0.005 [-0.012, 0.018] | WL l. 1911 |
| Cross-year: other-year M1 against B0 and against same-year M1 | Whether what is learned carries to another year | +0.134 [0.098, 0.176]; 0.574 against 0.580 | Run 1 `development_results.json` |
| R3: M2 and M3 against M1 | What frozen MiniLM embeddings add | M2 −0.020 [-0.061, 0.025]; M3 +0.032 [0.007, 0.059] (final test +0.031 [0.003, 0.066], all from 2026) | Run 1 README; WL "Second critique" |
| R4: centred against z-scored label | Whether z-scoring amplifies noise | −0.001 [-0.005, 0.003] | Run 1 README |
| R9: M4 and M5 against M1, same folds | What fine-tuning a text encoder adds, in accuracy and in resistance to padding | M4 +0.067 [0.021, 0.109], mean padding gain 5.4 [4.2, 6.6] against 31.2 [30.3, 32.1]; M5 +0.066 [0.038, 0.091], 19.2; M5 − M4 −0.001 [-0.021, 0.022] | Run 2 README "Answer", "R9, as applied" |
| Length thirds, M4 against M1 | Whether the encoder leans less on length | Longest third over-ranked 6.1 [4.2, 7.8] against 11.2 [9.0, 13.4] rank points; inside the longest third 0.532 against 0.372 | Run 2 README "Length" |
| Final-test confirmation, M4 against M1 | Whether the development gain holds on the nine final-test committee-years | +0.041 [-0.012, 0.070]; ahead in 5 of 9 | Run 2 `final_test_confirmation.json` |
| R5, R6 (padding guard) | Density detector against plain rules; repetition by meaning against by words | +0.004 [-0.0005, 0.009]; −0.014 [-0.021, -0.008] | Run 1 `padding_guard.md` |
| R7 (awards) | Whether M3 is better at the top of the list | −0.11 [-0.23, -0.01] | Run 1 `awards.md` |

**The reasons recorded for the model the tool uses.**

- **M1 over M3 (26 November).** M3 passed R3, but the tool kept M1: M3's gain is small and uncertain,
  came entirely from the 2026 committees on the final test, and would add PyTorch and a 90 MB model
  (Run 1 README "Deployed model"; DC section 2.3; WL "Second critique", l. 1974-1976).
- **M1 over M4, first decision (28 November).** Five reasons: the final-test interval includes zero;
  one training run with one seed; the padding result rests on development papers and the team's own
  attacks (keywords in distinct sentences still +35.0 [32.5, 37.5]); shipping cost (a 568 MB weight
  file outside git, PyTorch, a GPU to retrain, weights no one can read); the course asks that the
  final complexity be justified (Run 2 README "Decision").
- **M4 with M1 as fallback (28 November, the same day).** The team asked to use the more accurate
  model. For: ahead wherever measured; filler lowers a rank instead of raising it; leans on length
  about half as much; fast enough on a CPU. Against: the reasons above, which "still hold" (Run 2
  README "Decision reversed").
- **The cost side, measured.** Encoder path 0.75 s per paper at the 95th percentile against 0.32 s for
  the ridge path; 5.9 s to load once; peak memory 1.52 GB against 0.46 GB (Run 2
  `timing_with_encoder.json`; Run 1 `timing.json`). The weights are 568 MB and not in git; the default Docker
  image stays ridge-only; an encoder image with the weights mounted at run time exists (README "The API").

**Not shown.**

- **The records do not show that M4 is the simplest adequate design.** On the one check outside
  development its gain over M1 has an interval that includes zero, from one training run. The records
  label it "better on the evidence so far", not proven (README; Run 2 README). By the records, the
  simplest adequate design is M1; the switch to M4 is a team decision with a hash-checked fallback.
- Which features matter beyond length is not isolated: drop-one-family ablations and correlations
  after removing length were proposed and never run (WL "What the feature weights can and cannot
  show", l. 1587-1590).
- No repeated seeds for M4 (Run 2 README "Limits").
- The choice of M4 over M5 after R9 was made after seeing the development results, not by a
  pre-fixed rule (Run 2 README "R9, as applied").
- No M4 − B0 difference exists for development (Run 2 `results.json` holds no per-committee values).
  On the final test it was derived on 2 December from the records: +0.1566 [+0.0638, +0.2239]
  (verify section 2, DERIVED); see criterion 6.

---

## 5. Data and test validity

**Claim.** Both years go through one automatic pipeline, with each excluded paper logged. Committees
are grouped into families, and the final test (six families) was drawn before any text was read and
opened once. Selection happens inside training folds. The main leakage risks were named in advance;
some were checked directly, others are stated as limits.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: data source and split | 2026: grader criterion marks and audit status from the conference app's database export; Word and PDF files from its storage. 2025: one published score per delegation, and the stored papers. Split: committee families; final test of 6 families (9 committee-years, 271 papers); development 23 families (31 committee-years, 960 papers). | README "Data provenance and visibility"; WL "Data after the rules" (l. 1885-1890) |
| 3: data preparation and labels traced | **Labels.** 2026: the mean of the graders' totals (sum of the five criteria, before penalties), all-zero grade rows dropped, no grader-offset correction. 2025: the published position-paper score. Target: the z-score within the committee-year. A 2025 zero means disqualified (confirmed by the team). | WL "Rules fixed before any modelling", "Labels" (l. 1803-1812); WL l. 2089-2092 |
| | **Exclusions, each with a reason.** 2025: 49 zero scores, 16 grades with no paper, 16 papers with no grade. 2026: 25 test-committee papers, 7 audit rejections, 2 with no usable grade row, 1 with no file, 1 with too little text. Kept: 528 (2025) + 703 (2026) = 1,231 papers, 40 committee-years, 29 families. | WL "Data after the rules" (l. 1885-1888); per-paper log `artifacts/pooled/exclusions.csv` (private, not committed) |
| | **Text.** Word first, PDF if the Word text is under 50 words, then the automatic section splitter. No hand corrections. 18 papers needed the PDF text. | WL l. 1826-1828, l. 1891 |
| | **Separation by the correct unit.** Families group the same committee in both years and the I and II sessions of one committee. Final test about one fifth of the families, seed 20261126, first draw, before any text was read. Development: five folds of whole families, repeated ten times; the ridge penalty is chosen by folds inside the training families; scaling fitted on training committees. M4: early stopping on one fifth of the training families, test families play no part. | WL l. 1841-1849; WL l. 2914-2915 |
| | **One-time final test.** Opened once with M3 on 26 November; `pooled_eval.py final` refuses a second run. The M4 confirmation was scored once; `pooled_finetune.py confirm` refuses to run again. | README "Results"; Run 2 README "How to reproduce" |
| 5: main leakage or selection risk checked directly | **Split integrity, checked from the records.** No committee family and no committee-year is in both the development part and the final test; 960 + 271 papers, 31 + 9 committee-years and 23 + 6 families add up to the 1,231, 40 and 29 of the saved model; the encoder's development and final-test data are the study's same parts (960, 31, 23; 271, 9, 6, the same nine names). All PASS. | verify section 4, "Split integrity" |
| | **Year shift.** A classifier tells the years apart from raw features (AUC 0.855) but not after centring within the committee (0.338): checked. | Run 1 `eda.json` key `can_a_classifier_tell_the_year` |
| | **Committee leniency.** The label is z-scored within the committee; M4's pairwise loss never forms a pair across committees. The z-score against centring was tested (R4). | WL l. 1809-1812, l. 2908-2910 |
| | **The final test was not changed by later work.** Hash checks of `final_test_results.json` before and after the error analysis, the sample work and the padding guard. | WL l. 2167-2168, l. 2406-2410, l. 2537-2539 |
| | **Order of rules and results.** R9 and the confirmation rules were committed before their runs (`149cca1`, `879525e`). R1 to R8 were committed together with their results; for R1 to R4 the log says it is the only proof of the order (WL l. 1788-1789). The code for M4's `train-final` and `confirm` was committed 16 seconds after the final model finished training and about 20 seconds before `confirm` wrote its scores. | `git log`; WL l. 3080-3083 |
| | **Calibration of M4 used development out-of-fold scores only;** the final test was not read. | Run 2 README "Putting M4's scores on the tool's scale" |
| | **Stated, not removable.** The 2026 final-test committees were seen in the earlier experiments that chose the 15 features, and all of 2025 was scored once on 7 November by the earlier model, so the final test is "untouched by this study, not pristine". The M4 confirmation ran on committees already opened: "a check, not a pristine test". The 7.7-point typical error was estimated on the same 2026 committees, so development coverage is not fully independent. | WL l. 1872-1876; Run 2 README; Run 1 `error_analysis.md` "Limits" |
| | **Inputs at the point of use.** The tool reads text the same way (Word first, PDF fallback under 50 words, the same splitter), centres features within the committee it is given (the tool always sees a whole committee), and ranks from text alone: grades, when supplied, feed only the review flags. A damaged file is handled as in training (graded from the other file). M4 reads the same body text, cut at the same 1,024 tokens, in training and in the tool. | WL l. 1826-1829; `grade.py` `read_paper`; WL "Unreadable papers no longer stop a committee" (l. 2114-2121); DC section 3; Run 2 README "How the tool uses M4" |

**Not shown.**

- **One recorded mismatch between study and tool is still open.** The study's pipeline removes
  emails, ID numbers and header lines before computing features (`pooled_data.py`, the `Redactor`
  call); the grading tool does not (`grade.py` has no redaction step). "How much this shifts the
  features was not measured" (WL l. 2101-2103).
- Countries recur across folds (93 countries appear in both years); country is not held out and its
  effect was not examined (WL l. 1733, l. 1987).
- Duplicate texts were checked by the reviewer (WL l. 2010-2011), but the count is not recorded.
- No 2025 section split was checked by a person, and 2025 needed the wording fallback more often (63
  of 528 against 28 of 703) (WL l. 1979-1981).
- Whether the published 2025 score includes penalties is not confirmed (DC section 6, "Open").
- The final test is now used. Any later change has no untouched test until the next conference.

---

## 6. Measured user outcome

**Claim.** On the nine held-out final-test committee-years, the models order papers better than
length; the encoder is ahead of the ridge but its interval includes zero. Award-related outcomes on
the final test do not separate the model from length.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: a result on selected examples | Per committee-year scores for B0, M1, M3 and M4 on the nine final-test committee-years. | Run 1 `final_test_results.json` key `per_committee_year`; Run 2 `final_test_confirmation.json` key `per_committee_year` |
| 3: task outcome against the baseline on representative held-out cases, with counts and the size of the difference | 271 papers, 9 committee-years, 6 families. B0 0.491 [0.383, 0.582]; M1 0.607 [0.487, 0.704]; M3 0.638 [0.537, 0.727]; M4 0.648 [0.507, 0.760]. M3 − B0 +0.147 [0.086, 0.209]. M4 − M1 +0.041 [-0.012, 0.070], M4 ahead in 5 of 9. | Run 1 `final_test_results.json`; Run 2 `final_test_confirmation.json` |
| | **Derived on 2 December 2026 from the recorded per-committee-year values** (paired family bootstrap, 2,000 resamples, seed 20261126, as the recorded differences; no model run and no test paper read, so this is not a new run of the final test). As printed: final test M1 − B0, all +0.1157 [+0.0206, +0.1987]; 2025 +0.1557 [+0.0365, +0.2352]; 2026 +0.0658 [-0.0660, +0.2089]. Final test M4 − B0, all +0.1566 [+0.0638, +0.2239]; 2025 +0.1795 [+0.0264, +0.2643]; 2026 +0.1279 [+0.0020, +0.2095]. **The 2026-only M1 − B0 interval includes zero.** | verify section 2, rows marked DERIVED (M1 and B0 from `final_test_results.json` `per_committee_year`; M4 from `final_test_confirmation.json` `per_committee_year`, after a check that both list the same nine committee-years) |
| | **Typical miss** (percentile points in the committee): final test 20.1 [17.0, 24.4]; development 20.0 [18.5, 21.4]; a random order misses by about 33. **Likely rank range** on the final test: holds the human place for 85% [78, 89] of papers, covers 60% of the committee. | Run 1 `error_analysis.json` keys `mean_absolute_rank_error`, `rank_range_coverage` |
| | **Awards on the final test:** best paper in M1's top 3: 44% against 44% for length (0.00 [-0.27, 0.38]); top 40% reading list: 7 of 9 committee-years, the same as length. | Run 1 `error_analysis.json` key `awards.final_test`; `awards.md` "Final-test check" |
| 5: whether the outcome meets the acceptance condition; uncertainty where it could change the decision | R1 (development) is met. On the final test, M3 − B0 has an interval above zero, and so do the derived M1 − B0 and M4 − B0 over all nine committee-years. For M4 against M1 the confirmation reads "confirmed, not clearly confirmed". The pilot decision rule (DC section 4: the tool's model minus B0 with an interval entirely above zero at the next conference) has not been applied yet; the final test is already used, so the derived intervals are a check on the records, not that rule's test. | criterion 2 table; verify section 2 |
| | **Variation that could change the decision.** Per committee-year Spearman runs from 0.12 to 0.85 (all 40 committee-years, M1); higher with more spread (rho 0.46 [0.14, 0.67]) and lower with more ties (−0.43 [-0.65, -0.15]). By year on the final test, M4 − M1 is +0.024 [-0.042, 0.077] in 2025 and +0.062 [-0.005, 0.123] in 2026. One seed for M4. | Run 1 `error_analysis.json` key `committee_difficulty`; Run 2 `final_test_confirmation.json` |

**Not shown.**

- **No M4 − B0 interval exists for development.** The encoder's development record (Run 2
  `results.json`) holds no per-committee values, so it cannot be derived (verify section 3, "not
  recomputable"). For the final test, M1 − B0 and M4 − B0 now exist only as derivations from the
  records (above), not as outputs of the original runs.
- By year, the final test has 4 or 5 committee-years per year; the 2026 M1 − B0 interval includes
  zero.
- No outcome in the chairs' terms (readings saved, decisions changed) is measured; that needs the
  pilot (DC section 4, Stage 2).
- The final-test set is small (9 committee-years) and was opened once for M1 and M3 before the M4
  check.

---

## 7. Failure analysis

**Claim.** The main failure is length: long papers are ranked too high and short ones too low, and
padding a paper lifts its rank. Two mitigations were tested on further cases: a padding guard on
held-out families (including a post-hoc stress test) and a fine-tuned encoder. Both reduce the
failure; neither removes it. The records say when a person must read the paper.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: a concrete error | Of the 20 most over-ranked development papers, 15 are in the longest third of their committee and all 20 have a human score in the bottom third. Of the 20 most under-ranked, 16 are in the shortest third and 18 have a human score in the top third. | Run 1 `error_analysis.md` point 1; `error_analysis.json` key `largest_misses_development` |
| 3: an important failure pattern and its consequence, across reviewed cases | **Length** (960 development papers): the longest third over-ranked by 11.1 [8.9, 13.3] percentile points, the shortest third under-ranked by 8.3 [6.2, 10.4]. **Padding** (M1, held-out fits over 1,231 papers): 100 words of filler +25.5 [24.3, 26.7], 300 words +40.7 [39.5, 41.8], about 100 words of keyword stuffing +47.3 [46.7, 47.9], resolutions pasted twice +24.9 [23.5, 26.3], ten fake references +11.5 [10.7, 12.2]; keyword stuffing moves 91% of papers outside the top 3 into it; no manipulation lowered a rank. **Big misses are not where graders disagree** (rho 0.01 [-0.06, 0.08]). **Committee:** 0.12 to 0.85 per committee-year. | Run 1 `error_analysis.md`; DC section 4, Stage 0 (from `padding.json`) |
| 5: a plausible cause or mitigation tested on additional cases | **Padding guard** (cause: the features count words and keywords). Fitted on unmodified papers only, checked on held-out families over 1,231 papers at a 10% budget: flags 98.5% [97.8, 99.1] of 100-word filler, 100% of keyword stuffing, 99.9% of resolutions pasted twice, 98.7% of reworded resolutions, 57.1% [52.6, 61.0] of ten fake references; 9.1% [7.0, 11.6] of unmodified papers. | Run 1 `padding_guard.md`; `padding_guard.json` |
| | **Post-hoc stress test** (cause of the high filler rate: the test filler repeats a sentence). With distinct sentences, filler is flagged on 31.9% [27.4, 36.2] of papers, leaving 19.0 [17.8, 20.2] of its 27.9 percentile points undetected; distinct keyword stuffing is still flagged on all papers. Not pre-registered; nothing changed in response. | Run 1 `padding_guard_posthoc.json`; WL "Padding guard: post-hoc stress test" (l. 2628) |
| | **Encoder M4** (cause: a model that does not read). On development folds: filler lowers a rank (100 words −10.9 [-12.8, -9.1]); keywords in distinct sentences still +35.0 [32.5, 37.5]; resolutions pasted twice +17.1 [15.6, 18.7]; mean over eight manipulations 5.4 [4.2, 6.6] against 31.2 [30.3, 32.1]; longest third over-ranked 6.1 against 11.2 rank points. | Run 2 README "Padding", "Length" |
| | **Remaining failure rate.** Guard: non-repeating filler mostly gets through (68% missed); fake references 43% missed (4.95 [4.50, 5.47] of 11.55 points undetected); 9.1% false flags, about three papers in a 30-paper committee. M4: keywords in fresh sentences still lift a paper about 35 points, and 38% of those papers reach their committee's top three. | Run 1 `padding_guard.md` "What it does not catch", "The cost to chairs"; Run 2 README "Padding" |
| | **When a person must act.** A padding flag means read the paper (the rank is never changed). Papers whose text came from the PDF (10 development papers missed by 35.2 [17.7, 48.4]; too few to judge) and papers of permanent Security Council members (ranked 7.1 [3.2, 10.8] points too low) need a person. Papers that could not be graded are listed and must be read. Committees with many ties or little spread need care. Awards are always the chairs' decision. | Run 1 `error_analysis.md` "When the tool should not be used"; README "When not to use it" |

**Not shown.**

- Whether flagged papers are papers the humans graded lower: no human score was used to evaluate the
  guard (Run 1 `padding_guard.md` "Limits"; DC section 4, "Not done").
- Padding written by someone other than the team, or by a language model, was never tested (Run 2
  README "Risks accepted").
- A full paraphrase of repeated text was not tested (Run 1 `padding_guard.md`).
- The guard was fitted and measured on the ridge's padding, not the encoder's (README "When not to
  use it").
- For M4, only accuracy, padding and length were checked; the subgroup points (PDF text, permanent
  members, ties) were measured on M1 only (README "When not to use it").

---

## 8. Approved constraint

**Claim.** The operating constraint used throughout is the proposal's "under 10 seconds per paper on
a CPU", at the 95th percentile. Both ranking paths meet it on all 819 papers of the 2026 committee
folders, with the slowest paper under 4 seconds. A stress test of the ridge path found where the
limit is crossed: PDF papers of about 100,000 body words (the longest real paper has 949).

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: the approved operating constraint | Under 10 seconds per paper on a CPU, at the 95th percentile (DC section 4, Stage 1 table). | DC section 4, Stage 0 and Stage 1 |
| 3: measured under a realistic condition, with the effect on quality or usability | Through the real grading path, all 819 papers in the 24 committee folders of 2026 (at most 949 body words; 12-thread desktop CPU): **ridge** median 0.15 s, 95th percentile 0.32 s, slowest 3.5 s, peak memory 0.46 GB; **with the padding guard** 0.15, 0.29, 3.3 s; **with the encoder ranking** 0.47, 0.75, 3.93 s, plus 5.9 s to load once and 0.6 s for the hash check, peak memory 1.52 GB. Through the API: 32 papers in 7.7 s and 57 papers in 13.9 s, about 0.24 s per paper with the upload, ranks identical to `grade.assess`. Through the real server on the synthetic sample (another machine): median 0.03 s and at most 0.154 s for a 10-paper committee over 25 requests. | Run 1 `timing.json` key `seconds_per_paper.deployed`, `timing_with_guard.json`; Run 2 `timing_with_encoder.json`; README "The API"; Run 3 `reliability.md` "Observations worth knowing" |
| 5: a difficult condition or operating limit, and where the system remains useful | **Stress test, ridge path, one thing varied at a time** (synthetic papers grown with distinct sentences, the slow case for the padding guard; Apple M4, 10 CPUs). **Word length:** never crossed in the tested range; at 100,000 body words, 4.30 s per paper at the 95th percentile, 40.5 s for the 10-paper committee. **PDF length:** crossed at 100,000 body words (13.04 s at the 95th percentile, 107.05 s committee wait); 3.88 s at 50,000. **Committee size:** never crossed; 400 ordinary Word papers, 0.01 s per paper, 1.8 s for the committee. **One thread** changed little (PDF 50,000 words: 3.817 s against 3.879 s). | Run 3 `stress_timing.md` "Results", "Where the limit is"; `stress_timing.json` |
| | **Where the time goes.** At the largest Word condition the padding guard takes 3.79 of the 4.30 s (it compares every pair of body sentences, so its cost grows with the square of the length); at the largest PDF condition the guard takes 7.85 s and splitting 3.49 s. In the real-paper runs, the slowest papers were slow because of reading their files (up to 3.1 s), not the model (encoder at most 0.98 s). Earlier study (not comparable): an old `.doc` file took 7.3 s through LibreOffice; `.doc` is now refused. | Run 3 `stress_timing.md` "Where the limit is"; Run 2 README "CPU time with M4"; WL "CPU time per paper" (l. 1382-1406) |
| | **Ridge against encoder, the trade-off.** Speed: 0.32 s against 0.75 s at the 95th percentile on real papers, plus 5.9 s to load the encoder once. Memory: 0.46 GB against 1.52 GB. Accuracy: the encoder +0.067 [0.021, 0.109] in development and +0.041 [-0.012, 0.070] on the final-test check. Padding: mean gain over eight manipulations 31.2 against 5.4 percentile points. The encoder cuts 4 of 960 development papers at 1,024 tokens. A machine without the encoder's weights or libraries ranks with the ridge and says so. | Run 1 `timing.json`; Run 2 `timing_with_encoder.json`, README "Answer", "R9, as applied", `results.json` key `token_lengths`; `final_test_confirmation.json` |
| | **Where the tool remains useful, on these records.** Both paths are far inside the limit for papers of real length (at most 949 body words) and committees of real size; the ridge path stays inside it for Word papers up to the 100,000 words tested and committees up to 400 papers, and for PDF papers up to 50,000 words. The API refuses files over 20 MB and requests of more than 400 files, which bounds the largest input it accepts. | Run 3 `stress_timing.md` "What this does not show"; README "The API" |

**Not shown.**

- **Approval of the constraint is not recorded in the repository.** The 10-second limit comes from
  the proposal; the work log asks the team to confirm it was the constraint approved at project
  review (WL l. 2232-2233), and `docs/instructor_review.md` says the approval is not recorded. The
  stress-test record calls it "the approved constraint", but no record of the approval itself exists.
  Only the team can supply it.
- Each timing ran on one machine, once per condition (the real-paper runs on one machine, the stress
  test on another). No slower or busy machine was tested.
- The stress test used synthetic documents: they stand in for real papers for timing only. Its PDFs
  all had a clean text layer; real PDFs from other programs can be slower to read.
- **The encoder was not stress-tested:** its weights and PyTorch were not on the stress-test machine,
  so how its cost grows with paper length or committee size is not measured.
- The Docker images were built (757 MB ridge-only, 2.24 GB with the encoder) but not timed. One
  observation outside a container: the first M4 request on the 10-paper sample took 81 s end to end
  (encoder load included), on a Windows desktop CPU, once; not broken down (4 December 2026).
- The emblem check was not timed in the two-year runs (no reference bank on that machine).

---

## 9. Responsible ML

**Claim.** Six risks were examined with evidence: misuse by padding, fairness, privacy, human
oversight, interpretability and shift across years. Misuse by padding is the most consequential,
because it changes ranks and award reading lists for whoever knows the trick, and it was tested with
measurements, a mitigation on held-out families, a post-hoc stress test and a second model.

| Topic | Evidence | Who could be harmed | Protection that exists | Risk that remains |
| --- | --- | --- | --- | --- |
| **Misuse by padding** | M1: +25.5 (filler), +47.3 (keywords) percentile points; M4: filler lowers the rank, keywords in fresh sentences +35.0 (Run 1 `padding.json` via DC section 4; Run 2 README) | Honest delegates pushed down by padded papers; the conference's fairness | Padding guard flags for review, never changes a rank (Run 1 `padding_guard.md`); M4 as ranking model; use only where delegates do not know what the tool rewards (DC "What is not approved") | Non-repeating filler 68% missed by the guard; fake references 43% missed; M4 open to keywords; attacks only the team's own (Run 1 `padding_guard_posthoc.json`; Run 2 README) |
| **Fairness** | Long papers +11.1, short −8.3 percentile points; permanent Security Council members −7.1 [3.2, 10.8]; PDF-text papers miss by 35.2 on 10 papers (Run 1 `error_analysis.md`) | Delegates who write short strong papers; delegations of permanent members; delegates whose Word file could not be read | "When not to use it": read both papers before comparing long and short; a person checks PDF-text and permanent-member papers (README); pilot subgroup rule (DC section 4) | Second-language writers and school type not examined (`docs/instructor_review.md`, flaw 8); M4 not re-measured on subgroups |
| **Privacy** | Tool and API run locally, delete uploads, log counts only, make no outbound calls (README "The API", "Privacy and limits"); a killed server left one request's uploads on disk, now removed when the service next starts, POSIX only (Run 3 `reliability.md`); earlier research sent paper text to Gemini, Claude and Codex (README "Privacy and limits") | Delegates, whose papers can carry name, ID and country | Data and artifacts git-ignored; only aggregates in the run folders (Run 2 README); the team states papers are anonymised and consent was signed (README "Data provenance and visibility") | The tool itself does not redact text (WL l. 2101-2103); the API has no login; no consent document is in the repository |
| **Human oversight** | No grade shown by default; the guard never changes a rank; papers not graded are listed; every output names the ranking model (WL "Placed grade hidden by default", "Tool switched to the fine-tuned encoder") | Delegates, if a chair trusted the order without reading | Every paper is still read and graded by the chairs; awards stay theirs; award reading list, not a pick (DC "Recommendation") | Flag precision not measured (DC section 3.2); the likely rank range covers 60% of a committee |
| **Interpretability** | Ridge's 15 weights can be read but are not importances (overlapping length features) (WL l. 1574-1590); M4's weights cannot be read (Run 2 README) | Delegates or chairs who ask why a paper ranked where it did | Criterion ranks still come from the ridge; the paper itself is the explanation (README "When not to use it") | The overall rank from M4 has no explanation |
| **Shift across years** | Other-year M1 beats length by +0.134 [0.098, 0.176]; years separable before centring (AUC 0.855), not after (0.338) (Run 1 `development_results.json`, `eda.json`) | Next year's delegates, if the guide or page limit changes | Centring within the committee; whole committees only; freeze and re-check at the next conference (DC section 4) | No untouched test until the next conference; machines without the weights rank with the ridge (README "Privacy and limits") |

**The most consequential risk and how it was checked.** Misuse by padding: measured on all 1,231
papers with held-out fits (`padding.json`), mitigated by a guard evaluated on held-out families
against pre-registered rules (`padding_guard.json`), stress-tested post hoc with non-repeating text
(`padding_guard_posthoc.json`), and re-measured under the encoder (Run 2 `results.json`). The
guard catches repeated text and keyword density; the encoder removes the gain from filler. What
remains: varied filler under the ridge, fake references, and keywords in fresh sentences under the
encoder. That is why the use restriction "not where delegates know what the tool rewards" stays (DC
"Recommendation"; WL l. 3216-3218).

**Not shown.**

- Subgroups beyond permanent members, length and text source (for example second-language writers,
  school type) were not examined.
- No test with padding written by someone outside the team or by a language model.
- No audit of the earlier research's data transfers beyond what README "Privacy and limits" lists.

---

## 10. Working application

**Claim.** The grading tool, its local page and its API run the whole workflow on a committee
folder: read, split, check format, rank, flag. A reviewer can run a fresh task on a synthetic
committee, with a light install, and compare the output with a committed expected result.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: an interface, endpoint or inference component | `grade.py` (report and CSV), `grade_app.py` (local page at `http://127.0.0.1:8767`), `api.py` (`GET /health`, `POST /rank`). | README "Quick start", "The API" |
| 3: the complete workflow on a representative task; how processing, model and evaluation fit | All 819 papers in the 24 committee folders of 2026 went through the real grading path: 819 graded, 6 of them from one file with a flag, 0 not graded. The API ranked two real 2026 committees with ranks identical to `grade.assess`. The parts and their separation (data processing, model logic, evaluation, serving) are in README "How it works". On a synthetic committee, the encoder and `--ridge` both ran, named their model in the first line, gave identical criterion ranks, and their orders agreed at Spearman 0.90. | Run 1 `timing.json` keys `graded_papers`, `graded_from_one_file`, `not_graded`; WL l. 2304-2306; WL l. 3194-3197 |
| 5: the reviewer completes a fresh, representative task and checks the output against an expected result | **The task:** rank the ten papers of `sample/2026/nine-seas-assembly`. **The command:** `python scripts/check_sample.py`, after the light install (`pip install --no-deps -r requirements-api.txt` and `httpx==0.29.0`). It runs the committee through `grade.py` (child process, ridge forced) and through `POST /rank` (FastAPI test client), compares the command-line CSV column by column with `docs/expected/nine-seas-assembly_ridge.csv` and the API answer on the fields it shares with the CSV, prints the tool's ranks beside the baseline's (rank by body word count, B0) and the invented scores' order, and ends with `MATCH` or the list of differences (exit status 1). The ridge is forced and the private inputs are pointed at missing files, so a machine with or without the encoder weights gives the same answer. The expected file was written twice with identical results. **Expected result:** tool ranks 1 to 10 as in the table of `docs/expected/README.md`; B0 swaps the last two papers; eight papers carry a "Possible padding" flag. | `docs/expected/README.md`; `scripts/check_sample.py`; `docs/REPRODUCE.md` part 2 |
| | The README also says what any sample output contains (ten ranked papers, likely rank ranges, "Format points unavailable", no grade, the ranking model in the first line), and `test_sample.py` checks that the API and `grade.py` give the same order. | README "Try it without the private data"; WL "Decision case and synthetic sample" (l. 2390-2405) |

**Not shown.**

- **The sample is invented.** Agreement between the tool, B0 and the invented scores is a property of
  the generator, not evidence about the model (`docs/expected/README.md`). The padding flag fires on
  eight of ten sample papers because the generator reuses template sentences.
- **The default Docker image is ridge-only.** It was built and smoke-tested on 3 December 2026 (757 MB,
  `scripts/docker_smoke.py --build`: MATCH), and `.github/workflows/ci.yml` rebuilds it and runs the
  same check on every push. **The encoder image** (`--build-arg WITH_ENCODER=1`, 2.24 GB, 4 December
  2026) adds PyTorch; CI builds it and checks that, without weights, it ranks exactly like the ridge.
  With the weights mounted it was not run as a container: the same files and package versions in a
  Python 3.12 environment with the weights ranked the sample with M4, every ridge column equal to the
  expected file (README "The API").
- **M4 cannot be run by an outside reviewer:** its weights (568 MB) are not in the repository. The
  expected result is for the ridge.

---

## 11. End-to-end reliability

**Claim.** The workflow was run through the real server and `grade.py` on 44 ordinary, difficult,
refusal and failure cases with the expected behaviour fixed before the run. The first run failed 3
cases; the defects were fixed and the second run passed all 44. Repeated use gave identical answers.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: one successful system run | The 819-paper run on real 2026 papers: 819 graded, 0 not graded. | Run 1 `timing.json` |
| 3: ordinary and difficult inputs; expected and observed behaviour | **Ordinary:** the six synthetic committees through `/rank` and `grade.py --ridge`: 200, 10 ranked, nothing ungraded, every rank equal between API and CLI. **Difficult** (expected, then what the chair sees): a damaged Word file in the committee goes to not graded with a request to resubmit, the other ten keep their ranks; a damaged Word file with a good PDF is graded from the PDF with a review line; a near-empty paper is ranked last with review lines saying its sections are empty; a padded paper (448 filler words) is flagged "Possible padding" and keeps the rank it gained (2 to 1); four or two papers are ranked and the answer says the padding check was skipped; non-ASCII and spaced file names come back unchanged with the same ranks; a PDF with no text layer goes to not graded with "probably a scan without a text layer ... Ask the delegate to resubmit". **Refusals:** one paper 422; `.txt` and `.doc` 415; a file over 20 MB 413; no files 422; the same name twice 400; 401 files 413; a 0-byte file refuses the whole upload with 400 naming the file; a path in a file name is dropped and nothing is written outside the request folder. | Run 3 `reliability.md` "Cases"; `reliability.json` |
| | **Earlier, on real papers.** Seven papers stopped the tool on 26 November; after the fix, a paper with one unreadable file is graded from the other with a "Check by hand" line, and a paper with no readable file is listed after the ranking with the reason. On the real 2026 folders: 819 graded, 6 from one file, 0 not graded. Five tests cover these cases. | WL "Unreadable papers no longer stop a committee" (l. 2108-2150) |
| 5: repeated use and a credible operational failure; recovery, refusal or handoff and its effect on the user | **Repeated use:** the same committee 25 times to one server, one distinct answer; the six committees interleaved over 24 requests, no mismatch; 12 concurrent requests, all 12 identical to the ordinary answers; resident memory grew by 2.7 MB after the first of 61 requests; no upload folder left and no traceback in the log. Earlier reruns of the study's own scripts gave identical outputs (`awards.json`, Run 2 `results.json`, padding-guard files). | Run 3 `reliability.md` cases `repeated-*`; WL l. 2738-2739, l. 3000-3001, l. 2646-2647 |
| | **Operational failures, with recovery and effect on the user:** malformed multipart, a missing boundary, a JSON body and a declared 400 MB upload each get a 400, 422 or 413 (not a 500) and the next request is answered identically; a client that disconnects mid-upload or before the answer leaves no upload folder and other requests are unaffected; no encoder weights: `/health` and `/rank` say "M1 ridge" with the reason, ranks equal the ridge-only ranks; wrong encoder weights: the ridge ranks and the reason is given; a missing or truncated ridge model file: the server does not start and the CLI exits, both with one plain line naming the file and how to restore it (the operator acts, no chair gets a wrong answer); a server killed during a request: the restarted server gives the same answer and the killed request's uploads are removed at the restart (the client resends); a normal stop finishes the request in flight. | Run 3 `reliability.md` cases `failure-*` |
| | **Three defects found and fixed** (the first run, 41 of 44 passed, is kept in `reliability_first_run_before_fixes.json`): a PDF with no text layer was ranked 11th of 11 as a 0-word paper with nothing saying the file had no text, now not graded with a resubmit message; a missing or truncated model file gave a Python traceback, now one plain line; a server killed during a request left that request's uploaded papers on disk after the restart, now removed when the service next starts (POSIX only). Each has a unit test. | Run 3 `reliability.md` "What the check found and what was changed"; `reliability_first_run_before_fixes.json` |
| | **Encoder fallback, in unit tests:** the encoder falls back to the ridge when the weights folder is missing, the hash differs, a library is missing, the tokenizer files changed, or loading or scoring fails, and every output says which model ranked and why (15 tests with a stub scorer). The whole suite: 306 tests pass. | Run 2 README "How the tool uses M4"; WL l. 3199-3204; WL l. 3251 |

**Not shown.**

- Every input was synthetic (the invented sample and documents built from it), on one machine, once.
  It shows how the software behaves, not how well the model ranks real papers.
- **Only the ridge path was exercised.** PyTorch was not installed, so the wrong-weights case stopped
  at "torch, transformers, sentencepiece are not installed" and the hash-mismatch fallback was not
  reached; that fallback is covered only by `tests/test_encoder_rank.py`.
- **There is no duplicate check:** the same paper sent twice under two names gets the same rank
  twice and nothing says so; the chair must notice it.
- **The clean-up of a killed server's uploads is skipped on Windows** (POSIX only).
- The padding guard is not selective on the synthetic sample (8 of 10 flagged unmodified); this says
  nothing about real papers.
- The Docker image is built and smoke-tested in CI on every push (both variants), but its non-root user
  and HEALTHCHECK are not checked by any test (WL l. 2300).
- Two machines can rank the same committee differently (one with the encoder's weights, one without);
  the output says which model ranked, but the effect on a user who compares them is not studied (README
  "Privacy and limits").
- Fixed on 4 December 2026: `name (12).pdf` and `name (12) word.docx` are now one paper (the
  conference's " word" suffix is dropped when pairing; two Word files for one name stop the run),
  checked on a real 2026 committee folder, 48 files to 24 papers (`tests/test_grade.py`).

---

## 12. Recommendation and depth

**Claim.** The recommendation is "approve with changes": a second opinion that orders one committee
for the chairs, never a grade, never an award pick, never where delegates know what it rewards. It
is withdrawn if the frozen model does not beat length at the next conference.

**Who should use it, when, and when to keep the current method.**

- **Who:** the chairs of one AUBMUNC committee, as a second opinion on the order of their own
  committee's papers; the secretariat decides on use (DC "Recommendation", "What is approved").
- **Under which conditions:** a whole committee at once; delegates do not know what the tool rewards;
  every paper is still read and graded; the output says "ranked by M4" when M4 was intended (DC
  section 5); a person checks PDF-text papers and permanent-member papers; papers that could not be
  graded are read anyway (README "When not to use it").
- **Keep the current method:** for every grade, for award winners (the top 40% is a reading list
  only), for exact ranks, across committees, for a single paper, for committees whose format or
  rubric differs from the training data, and with care where many papers share a score (DC
  "What is not approved"; DC section 5).
- **When the recommendation is withdrawn:** if the frozen model, scored once on the next conference,
  does not beat length with an interval entirely above zero, the decision becomes reject (DC
  "Condition that would change the decision"; DC section 4, "Stop rule"). It is also not to be used in
  any year when the shadow-mode rules have not been re-checked with the frozen model (DC section 5).
  Proposed, not yet confirmed by the team: if M4 − M1 is zero or negative there, the tool goes back to
  M1 (DC section 4, freeze table).

**Decision trace A: padding → guard → stress test → encoder; the use restriction stays.**

| Date | Step | Finding | Record |
| --- | --- | --- | --- |
| 3 Nov | Initial finding (earlier model) | 100 words of filler +28, keyword stuffing +47 percentile points; no change lowered a rank | WL "Padding test" (l. 1428-1456) |
| 26 Nov | Same test on the two-year ridge | Still +25.5 and +47.3; training on two years did not fix padding | DC section 4, Stage 0 (`padding.json`); WL l. 2068-2079 |
| 26 Nov | Follow-up test 1: padding guard, rules fixed first | Repeated text and keywords flagged at 98.5% to 100%; fake references 57.1%; 9.1% false flags | Run 1 `padding_guard.md` |
| 26 Nov | Follow-up test 2: post-hoc, non-repeating text | Filler flagged on 31.9%; 19.0 of 27.9 points undetected | Run 1 `padding_guard_posthoc.json` |
| 27-28 Nov | Follow-up test 3: encoder (R9) | Filler now lowers a rank; keywords in fresh sentences +35.0 | Run 2 README "Padding" |
| Effect | Recommendation | The guard is in the tool as a flag that never changes a rank; "not where delegates know what the tool rewards" stays under both models; Stage 2 needs a padding check first | DC "What is not approved", section 4 Stage 2; WL l. 3216-3218 |

**Decision trace B: award top 3 → shortlist analysis with one chair as comparison → award reading list.**

| Date | Step | Finding | Record |
| --- | --- | --- | --- |
| 26 Nov | Initial finding | M1's top 3 held the human best paper in 52% of development committee-years (length 35%) and 44% on the final test (length 44%) | Run 1 `error_analysis.md` "Awards" |
| 26 Nov | Follow-up test, rules R7 and R8 fixed first | One chair's top 3 holds the other chairs' best in 51%; M1's top 40% holds it in 94% [84, 100] (length 74%, one chair 92%); M3 not better (R7) | Run 1 `awards.md` |
| 26 Nov | Change to the tool | The "top 3" framing dropped; the top 40% marked as an award reading list; ranks unchanged | WL "Award reading list in the tool" (l. 2791) |
| 28 Nov | Re-check for M4 | M4's top 40% holds the best paper in 94% [84, 100] of the same committee-years | `models/encoder_m4.json` key `award_reading_list` |
| Effect | Recommendation | Not approved: choosing award winners or treating the top 3 as a pick. Approved: a reading list. The pilot reports the reading list's hit rate as the first untouched check | DC "Recommendation"; DC section 4, Stage 1 table |

**Decision trace C: ridge kept → encoder's one final-test check → switch with a hash-checked fallback.**

| Date | Step | Finding | Record |
| --- | --- | --- | --- |
| 26 Nov | Initial decision | M3 passed R3 (+0.032 [0.007, 0.059]) but the tool kept M1: small, uncertain gain; PyTorch and a 90 MB model | Run 1 README "Deployed model" |
| 27-28 Nov | Follow-up test 1: R9 on development | M4 +0.067 [0.021, 0.109], much harder to pad; passes R9 | Run 2 README "R9, as applied" |
| 28 Nov | Follow-up test 2: one final-test confirmation | +0.041 [-0.012, 0.070]: confirmed, not clearly confirmed | Run 2 `final_test_confirmation.json` |
| 28 Nov | First decision | Keep M1; M4 recorded as the next model to confirm (five reasons) | Run 2 README "Decision" |
| 28 Nov | Reversed the same day | The team asked to use the more accurate model; the tool ranks with M4 when the file with the tested SHA-256 is present, and with M1 otherwise | Run 2 README "Decision reversed"; `encoder_rank.py`; commit `46f07fa` |
| Effect | Recommendation | Verdict unchanged (approve with changes). M4 labelled "better on the evidence so far"; the use restriction stays; the next conference is M4's first untouched test; a rule for keeping M4 is proposed for the freeze | DC "Recommendation"; DC section 4 freeze table |

**Not shown.**

- The rule for keeping M4 at the next conference still needs the team's confirmation (DC section 4).
- The recommendation's benefit in chair-hours cannot be stated: *t*, *N*<sub>3</sub>, *k* and *B* are
  TO MEASURE.

---

## 13. Independent reproduction

**Claim.** Every headline number of the study can be re-derived from the committed per-committee-year
records by one command that runs no model and reads no paper, within tolerances set by the records'
rounding. Rerunning the study itself needs the private papers.

| What the level asks | Evidence | Where it is recorded |
| --- | --- | --- |
| 1: a partial route to check or repeat the result | Synthetic sample: `python scripts/check_sample.py` (expected result in `docs/expected/`). The unit tests run on synthetic data (258 pass in the full environment, WL l. 3251; the light-install subset is listed in `.github/workflows/ci.yml`). | README "Start here"; `docs/REPRODUCE.md` part 2 |
| 3: how to check the result; the comparison linked to inputs, settings, records and contributors | `docs/REPRODUCE.md` part 4 traces each headline number to its record file and key, the command that wrote it, its input and its settings (split seed 20261126, five family folds by ten repeats, penalty grid, bootstrap of 2,000 resamples, M4 seed 20261127). **Model identity:** M1 `models/pooled_surface.json`, SHA-256 `a47cd351...4f53` as stored in Git with LF line endings (DC section 4 freeze table; the earlier quoted `7c626d40...d281` is the same file with CRLF endings); M4 weights SHA-256 `86f61840...9ab6` (`final_test_confirmation.json` key `model_sha256`); `docs/REPRODUCE.md` part 1, item 5 says how verify checks both. **Settings:** M4 settings in Run 2 `results.json` (`settings`), the penalty grid and chosen penalty in `development_results.json` (`alphas`, `chosen_alpha_counts`), sample seed 490. **Contributors:** WL "Who did what" (l. 1998) describes roles; `CONTRIBUTIONS.md` and `docs/REPRODUCE.md` part 3 name the data-collection area, but every owner is still TO FILL. | `docs/REPRODUCE.md` parts 1 (item 5), 3 and 4 |
| 5: a rerun recovers the main comparison within a justified tolerance; the result traces back to its inputs | `python scripts/verify_results.py` recomputes, with `pooled_eval.family_interval` (the function that wrote the records) and the same seed: the development comparison from `development_committee_scores.csv` (every arm and paired difference, overall and by year), the final test from `final_test_results.json` `per_committee_year`, and the encoder's final-test confirmation in full. Result: 74 passed, 0 failed, 6 derived, 1 not recomputable. | verify (final line); `docs/REPRODUCE.md` part 1 |
| | **Earlier internal reruns (not independent):** the error analysis reproduced M1's 0.585 and 0.607 with separate code; `awards.json` was identical on a rerun; Run 2 `results.json` byte-identical on a rerun; the saved JSON ridge gives the same deviations as the scikit-learn pipeline to 5e-15; the reviewer recomputed the length-only score with separate code. | WL l. 2170-2171, l. 2738-2739, l. 3000-3001, l. 2036, l. 2010-2011 |
| | **Tolerances and why:** 0.0001 for means and interval bounds (the records store four decimals; a mean or bootstrap percentile of inputs each off by at most 0.00005 is off by at most 0.00005, plus 0.00005 for rounding the result); 0.00015 for paired differences of two recorded arms; 0.0001 for the encoder's final-test M4 − M1 (its M1 was read from the 4-decimal record); printed precision for numbers quoted in README.md; exact for counts, names and hashes. No Monte Carlo allowance: the records hold the per-committee-year averages over the ten repeats, so the recomputation draws the same resamples. | `docs/REPRODUCE.md` part 1, "Tolerances, each from its cause" |
| | **Full rerun:** the commands are in `docs/REPRODUCE.md` part 3 and the run READMEs; they need the private data under `data/`. `pooled_eval.py final` and `pooled_finetune.py confirm` refuse to run again. | `docs/REPRODUCE.md` part 3 |

**Not shown.**

- **The verification re-derives the comparison from recorded per-committee values; it is not a
  rerun of the models.** No one outside the team has rerun the study, which needs the private papers
  and grades (README "Data provenance and visibility").
- **The encoder's development intervals cannot be recomputed:** `results.json` holds no
  per-committee values; only the consistency of its means is checked (`docs/REPRODUCE.md` part 1, item 3).
- M4 training is not bit-for-bit reproducible on a GPU, so a retrained M4 has a different hash and no
  test behind it (Run 2 README "How to reproduce"). The GPU environment has no requirements file.
- `padding.json` was assembled by a one-off script; no single command rebuilds it (WL l. 2104).
- **Contributors are still to fill in** in `CONTRIBUTIONS.md`; no member is linked to any result.
- The CI workflow reruns the verification, the sample check and the Docker smoke tests on each push
  (green on main, 4 December 2026, commit `c3ac737`); it is the team's own machine, not an outside
  reviewer.
