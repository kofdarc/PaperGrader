# PaperRanker final presentation: question preparation

For every team member before the presentation. Each answer is short enough to say in about 20 seconds.
The file after each answer is where the number lives, so it can be shown on screen if the instructor asks.
Run folders: `docs/runs/2026-11-26-pooled-strategy/` (two-year study, ridge) is written **26-nov** below, and
`docs/runs/2026-11-27-finetuned-encoder/` (fine-tuned encoder) is written **27-nov**, and
`docs/runs/2026-12-01-chair-comparison/` (matched comparison with the chairs) is written **1-dec**.

## Five things every member must be able to explain

### 1. Why the test committees were set aside first

If we had looked at the test committees while choosing features, models or rules, every choice would be
slightly tuned to them, and the test score would flatter the model. So the final test (six committee families,
271 papers, nine committee-years) was drawn with a fixed seed (20261126) **before any paper text was extracted**,
and the decision rules were written down before any model was fitted. It was opened once, on 26 November, and
the script refuses a second run. The encoder was scored on it once more, on 28 November, and we call that a
*check*, not a pristine test, because those committees had already been opened. The next conference is the
untouched test.
Sources: `WORK_LOG.md`, 26 November 2026, "Rules fixed before any modelling" and "Data after the rules";
26-nov `final_test_results.json`.

### 2. What "held-out committee families" means

A committee family is one committee in both conference years plus its I and II sessions (for example the
General Assembly Sixth Committee of 2025 and of 2026 are one family). Papers in one family share a topic and a
grading style. If some of a family's papers were in training and others in testing, the model would be tested
on a committee it already knows, which is not how it is used: the tool always meets a new committee. So every
split keeps whole families on one side: five folds of whole families, repeated ten times, on the 23
development families. The model is always scored on committees it has never seen.
Sources: `WORK_LOG.md`, 26 November 2026, "Splits"; 26-nov `development_results.json` (`folds`, `repeats`,
`families`).

### 3. What the intervals are

Every number in brackets, for example 0.585 [0.530, 0.637], is a 95% interval from a bootstrap over committee
families: draw the families with replacement 2,000 times, recompute the average Spearman each time, and keep
the middle 95% of those averages. It shows how much the result could move with a different set of committees.
Families, not papers, are resampled because papers in one committee are not independent. A difference (for
example ridge minus length, +0.145 [0.106, 0.192]) counts as real only when its whole interval is above zero;
that is how rules R1 to R4 and R9 were written. The encoder's final-test gain over the ridge, +0.041 [-0.012,
0.070], includes zero, so the final test alone does not show the gain is real.
Sources: 26-nov `development_results.json`; 27-nov `final_test_confirmation.json` (`intervals`, `differences`).

### 4. What fine-tuning is, and why the tool uses the encoder with a fallback

A pretrained text encoder (`microsoft/deberta-v3-small`) has already learned general English from a large
corpus. Fine-tuning continues its training on our papers: for two papers from the same committee-year, the
loss pushes the better-graded paper to get the higher score (a pairwise loss), so committee leniency can never
leak in. It is not a frozen embedding (MiniLM was frozen, and it did not beat the ridge); its weights change.
The tool uses it because it has a higher mean on both splits (development and final test) and is ahead in five of nine final committee-years (development +0.067 [0.021, 0.109]; final test
+0.041 [-0.012, 0.070]) and filler now lowers a paper's rank instead of raising it. "Better on the evidence so
far", not proven: one training run, and the final-test interval includes zero. The fallback: the tool uses the
encoder only if the exact weight file scored on the final test is present (checked by SHA-256) and PyTorch,
transformers and sentencepiece are installed; otherwise it ranks with the ridge, exactly as before, and every
output says which model ranked and why. The ridge also still gives the criterion ranks.
Sources: 27-nov `README.md` ("Decision reversed"), `results.json`, `final_test_confirmation.json`;
`encoder_rank.py`; `CONTRIBUTIONS.md`.

### 5. How the chair comparison was matched, and why it is only a proxy

2025 has no per-grader marks, so only 2026 can be used. We took the 2026 development papers graded by exactly
three chairs (473 papers, 16 committee-years, one panel of three chairs each). Each chair in turn gives one case,
48 in all. **Part A:** one chair's own order against the encoder's, both judged by the mean of the other two
chairs. **Part B:** one chair is held back as the judge, a label no arm uses, and the other two chairs' mean is
compared with one chair plus the encoder (their within-panel ranks averaged with equal weight, no tuning). The
model scores are held out: the papers of a case were never in the training of the model that scored them. The
rules, including the primary contrast and its -0.05 margin, were written before the script existed. It is a
proxy: no chair read in the model's order or saw a model score, nobody's time was measured, and nobody was asked.
Sources: `WORK_LOG.md`, 1 December 2026; 1-dec `README.md`, "How it was matched"; `pooled_chair_comparison.py`.

## The twelve most likely questions

**1. Why is machine learning justified here, and not just counting words?**
Length alone reaches 0.440 Spearman inside a committee; the ridge on 15 surface features reaches 0.585
[0.530, 0.637], a gain of +0.145 [0.106, 0.192] in development, and the final test agrees (0.607 against
0.491). That gain passed rule R1, written before any model was fitted.
Source: 26-nov `development_results.json` (`spearman` > `B0 length only`, `M1 pooled`; `differences` >
`R1 M1 pooled - B0`), `final_test_results.json` (`spearman` > `B0 length only`, `M1`).

**2. Why did you pivot from the poster's grading out of 100?**
Committees grade on different scales: committee medians run from 53 to 87 out of 100, and leniency cannot be
separated from topic, so an absolute score does not mean the same thing in two committees. A small language
model used as a grader also ranked poorly (0.225 on one committee, earlier study). A rank inside one committee
avoids the scale problem and is what the chairs need to decide where to look.
Sources: 26-nov `eda.json` (`label` > committee medians); `docs/decision_case.md` section 1;
`docs/model_alternatives.md`; `docs/instructor_review.md` ("Poster versus delivered system").

**3. Why ridge regression, and why keep it over the MiniLM blend?**
Fifteen correlated count features and about a thousand papers: a penalised linear model is stable, fast and
its weights can be read. The penalty was chosen inside the training families and was 100 in all 50 fits. The
blend (M3) added only +0.032 [0.007, 0.059] in development and needed PyTorch and a 90 MB model; on the final
test its gain came entirely from the 2026 committees.
Sources: 26-nov `development_results.json` (`chosen_alpha_counts`; `differences` > `R3 M3 pooled - M1 pooled`);
`final_test_results.json` (`differences` > `M3 - M1`); 26-nov `README.md`.

**4. You kept the ridge over a +0.03 blend, then switched to the encoder at +0.04 on the test. Isn't that
inconsistent?**
The two gains are different in kind. The blend's gain was small, uncertain, came from one year on the final
test, and did nothing for padding. The encoder's development gain is about twice as large, +0.067 [0.021,
0.109], it passed a rule (R9) that also required it not to be easier to pad, and it turns filler from a gain
into a loss (mean padding gain 5.4 against 31.2 percentile points). Its final-test interval includes zero, so
we say "better on the evidence so far", and the ridge stays as the fallback.
Sources: 26-nov `development_results.json`; 27-nov `results.json` (`differences` > `M4 - M1`; `r9`;
`padding` > `mean_over_manipulations`), `final_test_confirmation.json`.

**5. Can students game it?**
Yes, less with the encoder but still. Under the ridge, 100 words of filler lift a paper by 25.5 [24.3, 26.7]
percentile points and keyword stuffing by 47.3 [46.7, 47.9]. Under the encoder, filler costs a paper places
(-10.9 [-12.8, -9.1]) but keywords written as fresh sentences still lift it 35.0 [32.5, 37.5]. The padding flag
catches repeated text and stuffed keywords but only 31.9% of filler whose sentences all differ. So the tool
must not be used where delegates know what it rewards. All attacks were written by the team.
Sources: 26-nov `padding.json` (`results`, model `M1 deployed`), `padding_guard_posthoc.json`; 27-nov
`results.json` (`padding` > `by_manipulation`).

**6. Can it pick award winners?**
No, and neither can one chair alone: the ridge's top 3 held the chairs' best paper in 52% of development
committee-years, one chair's top 3 in 51%. Its top 40% held the best paper in 94% [84, 100] (length 74%), so
the tool marks that top 40% as an award reading list. On the final test the list held it in 7 of 9
committee-years, the same as length, which neither confirms nor contradicts the 94%.
On the matched 2026 panels, the encoder's top 40% and one chair's own top 40% each held the other chairs'
best paper in 44 of 48 cases.
Sources: 26-nov `awards.json` (`development` > `hit_rate`; `human_ceiling`; `final_test` > `hit_rate`),
`awards.md`; 1-dec `chair_comparison.json` (`development` > `part_a` > `arms` > `hit_top_40`).

**7. Does it work on a new conference year?**
A ridge trained only on the other year still beats length by +0.134 [0.098, 0.176] and scores 0.574 against
0.580 for a same-year model. Raw features reveal the year (AUC 0.86) but not after centring within the
committee (0.34), which is why the tool always ranks a whole committee.
Sources: 26-nov `development_results.json` (`differences` > `M1 other year only - B0`; `spearman` > `M1 other
year only`, `M1 same year only`), `eda.json` (`can_a_classifier_tell_the_year`).

**8. Is it fair to every delegate?**
Not fully. Papers of the five permanent Security Council members are ranked 7.1 points too low on average
[3.2, 10.8] (103 papers, aggregate only), and the longest third of a committee is over-ranked by 11.1 points
[8.9, 13.3] under the ridge (6.1 under the encoder). The tool's limits tell chairs to check these papers;
a school-type subgroup check is planned for the next conference.
Sources: 26-nov `error_analysis.json` (`subgroups_development` > `Security Council permanent five (aggregate
only)`), `error_analysis.md`; 27-nov `README.md` ("Length"); `docs/decision_case.md` section 4.

**9. Does it meet your real-world constraint?**
The constraint is under 10 seconds per paper on a CPU. Over 819 papers of 2026, the whole grading path with
the encoder takes a median of 0.47 s and 0.75 s at the 95th percentile (3.9 s at most), plus 5.9 s to load the
model once; with the ridge, 0.15 s median and 0.32 s at the 95th percentile. Through the API it is about
0.24 s per paper with the ridge. At the proposal's 1,500-word limit (12 synthetic texts, encoder): 1.12 s median
and 1.31 s worst per paper once loaded, but loading took 9.69 s, so a cold start is about 11 s, over the 10 s
target; and the encoder reads only its first 1,024 tokens, about 60% of a 1,500-word paper. Loading happens once
per run or server.
Sources: 1-dec `boundary-result.json`, 1-dec `README.md` ("Speed and coverage"); 27-nov `timing_with_encoder.json` (`seconds_per_paper` > `deployed`; `encoder` > `load_seconds`);
26-nov `timing.json` (`seconds_per_paper` > `deployed`); `README.md` ("Speed through the API").

**10. Is the Docker API running, and can we reproduce your results?**
The API runs locally (FastAPI: `GET /health`, `POST /rank`). The Docker image was **built and smoke-tested on
3 December 2026** (757 MB, ridge only: `scripts/docker_smoke.py --build` ranked the synthetic committee
through the container and matched the expected file), and CI repeats that on every push. The study's numbers need the private
papers, but the code, the tests, the grading tool, the API and the study's evaluation mechanics run on the
synthetic sample of 60 invented papers.
Sources: `README.md` ("The API", "Try it without the private data", "Data provenance and visibility").

**11. Can the encoder replace one of the chairs?**
Not on this evidence, and the tool replaces no grade. In the matched check, one chair plus the encoder agreed with
a third, held-back chair as well as two chairs did: +0.006 [-0.017, 0.031], inside the -0.05 margin fixed in
advance, and both put that chair's best paper on the top-40% list in 0.927 of cases. But it is retrospective (no
chair read in the model's order), the judge is one chair, a noisy label, and our Stage 1 rule needs the frozen
model on an untouched conference. With the ridge instead of the encoder the lower bound (-0.047) only just clears
the margin.
Sources: 1-dec `chair_comparison.json` (`development` > `contrasts` > `B1`); `docs/decision_case.md`, sections 2.4
and 4.

**12. How much chair time does it save?**
We do not know, and we do not guess. We can count readings: on those 473 papers, 946 chair readings under two
chairs and 473 under one chair plus the model, with a 196-paper award reading list. Turning readings into hours
needs the minutes per reading, which nobody has measured. The 2026 grade log does record workload: 1,980 grade
events on 703 papers by 68 chairs, spaced a median of 5.15 minutes apart within a chair's committee-day, but that is
the spacing of logged entries, not reading time (batch entry, breaks); the decision case keeps it as TO MEASURE and the pilot
plan times a sample of readings at the next conference. This check asked no chair or secretariat member how they
would use a model order.
Sources: 1-dec `chair_comparison.json` (`development` > `workload`), `workload_cadence.json`;
`docs/decision_case.md`, sections 2.1 and 6.

## A defence any member can give

Use only what the work log records; say "the team", not a personal claim, unless you did it yourself.

- **The decision.** `WORK_LOG.md`, 28 November 2026, "Tool switched to the fine-tuned encoder, with the ridge as
  fallback": after reading the evidence, the team decided that the tool ranks with the encoder (M4) only when the
  exact tested weight file is present (checked by SHA-256), falls back to the ridge (M1) otherwise, and leaves
  every grade to the chairs.
- **A line you can say:** "We directed that decision: we read the comparison, M4 0.648 against M1 0.607 on the
  final test with a paired gain of +0.041 [-0.012, 0.070], and chose to use the better model only with a tested
  file and a fallback, because the interval includes zero. The code that loads and checks the file was written
  by an AI coding agent under our direction, and we checked its output: every report names the model that ranked."
- **Keep apart:** directing and checking a decision (recorded) from writing the model code (largely done by AI
  agents). Do not claim hours, roles or authorship the files do not record.

## The challenge that would reverse the recommendation

"If the frozen model, scored once on the next conference, does not beat paper length with an interval entirely
above zero, the recommendation becomes reject" (`docs/decision_case.md`, Recommendation and section 4). Two
smaller reversals are also fixed in advance: if M4 does not beat M1 with a paired interval above zero, the tool
goes back to the ridge; and replacing a chair stays off the table unless the Stage 1 rule (model replacing one
grader, lower bound above -0.05) passes on that untouched conference. The retrospective +0.006 [-0.017, 0.031]
does not meet that rule. Answer a challenge with this rule, not with a defence of today's numbers.

## Also worth having ready

- **Who did what, and the AI agents:** see `CONTRIBUTIONS.md`. Large parts of the code, analysis and work log
  were written by AI coding agents (Claude Code, at times Codex) under the team's direction and review; the team
  set the goals, made the decisions in `WORK_LOG.md` and checked the work between steps. No member's name or
  personal share is recorded in the project's files, so none is claimed here.
- **Consent and anonymisation:** the team states the papers are anonymised and the delegates signed consent
  to the use of their data (`README.md`, "Data provenance and visibility"). Earlier research checks did send
  paper text to outside AI services (`README.md`, "Privacy and limits").
- **The 2025 label:** a zero means disqualified (confirmed by the team, `WORK_LOG.md`, 26 November 2026);
  whether the published 2025 score includes penalties is still not confirmed with the secretariat.
