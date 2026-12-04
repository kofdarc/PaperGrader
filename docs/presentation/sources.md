# PaperRanker final presentation: where every number comes from

> **Earlier deck, replaced by the team on 4 December 2026.** Kept for the record. Where it says the Docker
> image has not been built: it was built and smoke-tested on 3 December 2026 (see README, "The API").

One section per slide of `PaperRanker_final_presentation.pdf` (built from `deck.json`). Paths are relative to the
repository root. **26-nov** = `docs/runs/2026-11-26-pooled-strategy/`, **27-nov** =
`docs/runs/2026-11-27-finetuned-encoder/`, **1-dec** = `docs/runs/2026-12-01-chair-comparison/`. Keys use `>` for nesting in a JSON file. Rounding: values are shown
to the precision of the source's own write-up (three decimals for Spearman, one for percentile points and
percentages unless the write-up rounds further).

## Slide 1. PaperRanker ranks a committee's papers better than length alone

No number. "Better than length" rests on slide 5.

## Slide 2. Chairs need a second opinion on what to read first, not a machine grade out of 100

| Number on slide | Source |
| --- | --- |
| 68 chairs, 1,980 grades, 703 papers (2026) | 1-dec `workload_cadence.json` > `distinct_chairs` = 68, `entries` = 1980, `papers` = 703 |
| Two to four chairs, five-part rubric | `README.md`, "The problem" |
| 13 points apart on a typical 2026 paper | 26-nov `eda.json` > `graders_2026` > `median_gap_between_graders` = 13.0 (development 2026 papers) |
| Poster: grading by a large language model, score out of 100 | `docs/instructor_review.md`, "Poster versus delivered system" |
| 100 (score out of 100) | same |

## Slide 3. We locked away 271 of 1,231 papers as the final test before reading any text

| Number on slide | Source |
| --- | --- |
| 1,231 papers kept, from 2025 and 2026 | `WORK_LOG.md`, 26 Nov 2026, "Data after the rules"; 26-nov `padding.json` > `papers` = 1231 |
| 271 papers, 9 committee-years, 6 families (final test) | 26-nov `final_test_results.json` > `test_papers` = 271; `spearman` > `M1` > `all` > `committee_years` = 9, `families` = 6 |
| six committee families, fixed seed | `WORK_LOG.md`, 26 Nov 2026, "Data after the rules" (seed 20261126, first try) |
| 960 papers, 31 committee-years, 23 families (development) | 26-nov `development_results.json` > `papers`, `committee_years`, `families` |
| 49 disqualified zero scores (2025) | `WORK_LOG.md`, 26 Nov 2026, "Data after the rules" and "2025 zeros" |
| 32 unmatched records (2025) | same entry: 16 grades with no paper + 16 papers with no grade |
| 36 papers excluded (2026) | same entry: 25 test-committee + 7 audit rejections + 2 no usable grade row + 1 no file + 1 too little text |

The per-paper exclusion log (`artifacts/pooled/exclusions.csv`) is private and git-ignored; the counts are from the work log.

## Slide 4. Committee medians run from 53 to 87 out of 100, so we only compare papers inside one committee

| Number on slide | Source |
| --- | --- |
| 53.0 (lowest 2025 committee median) | 26-nov `eda.json` > `label` > `2025` > `committee_median_min` |
| 84.5 (highest 2025) | `eda.json` > `label` > `2025` > `committee_median_max` |
| 55.8 (lowest 2026) | `eda.json` > `label` > `2026` > `committee_median_min` |
| 87.4 (highest 2026) | `eda.json` > `label` > `2026` > `committee_median_max` |
| "53 to 87" in the title | the extremes above, rounded |
| "over 30 points" | 84.5 − 53.0 = 31.5; 87.4 − 55.8 = 31.6 |

Development committees only (the EDA did not read the final test).

## Slide 5. Fifteen surface features beat paper length by 0.145 in development, and the final test agrees

| Number on slide | Source |
| --- | --- |
| 0.440 (length, development) | 26-nov `development_results.json` > `spearman` > `B0 length only` > `all` > `mean` = 0.4404 |
| 0.585 (ridge, development) | same > `M1 pooled` > `all` > `mean` = 0.5853 |
| 0.617 (blend, development) | same > `M3 pooled` > `all` > `mean` = 0.6171 |
| 0.491 / 0.607 / 0.638 (final test) | 26-nov `final_test_results.json` > `spearman` > `B0 length only` / `M1` / `M3` > `all` > `mean` |
| +0.145 [0.106, 0.192] | `development_results.json` > `differences` > `R1 M1 pooled - B0` > `all` |
| +0.032 (blend over ridge) | `development_results.json` > `differences` > `R3 M3 pooled - M1 pooled` > `all` > `mean` = 0.0318 |
| needed PyTorch | 26-nov `README.md`, "Deployed model" |

Note: the run README and the work log give the ridge's development interval as [0.530, 0.637]; the project README
prints [0.530, 0.636]. The JSON value is `high` = 0.6365. The slide does not show this interval.

## Slide 6. The ridge rewards length, so 100 words of filler lift a paper 25.5 percentile points

| Number on slide | Source (26-nov `padding.json` > `results`, entries with `model` = `M1 deployed`, key `mean_percentile_gained`) |
| --- | --- |
| 47.3 keyword stuffing | `manipulation` = `keywords_100` (47.3161) |
| 40.7 300 words of filler | `filler_300` (40.7275) |
| 25.5 100 words of filler | `filler_100` (25.5045); interval [24.3, 26.7] from `percentile_low`, `percentile_high` |
| 24.9 resolutions pasted twice | `resolutions_twice` (24.8739) |
| 11.5 ten fake references | `fake_references_10` (11.4724) |
| No manipulation lowered any rank | same entries, `share_falling` = 0.0 |
| 11 points too high (longest third), 8 too low (shortest third) | 26-nov `error_analysis.md`, "What matters" point 1 (11.1 [8.9, 13.3] and 8.3 [6.2, 10.4]) from `error_analysis.json` |
| 1,231 papers (source line) | `padding.json` > `papers` |

## Slide 7. A top 3 cannot name the winner, but the ridge's top 40% held the best paper 94% of the time

| Number on slide | Source (26-nov `awards.json`) |
| --- | --- |
| 35% / 74% length, top 3 / top 40% | `development` > `hit_rate` > `B0 length only` > `top 3` (0.3548) / `top 40%` (0.7419) |
| 52% / 94% ridge | `development` > `hit_rate` > `M1` > `top 3` (0.5161) / `top 40%` (0.9355) |
| [84, 100] | `development` > `hit_rate` > `M1` > `top 40%` > `low` 0.8387, `high` 1.0 |
| 51% / 92% one chair alone | `development` > `human_ceiling` > `hit_rate` > `one human` > `top 3` (0.5104) / `top 40%` (0.9167) |
| 31 committee-years | `development` > `committee_years` |
| 16 committee-years of 2026 (one chair) | `awards.md`, "How it was measured"; `human_ceiling` entries have `committee_years` = 16 |

## Slide 8. On the same 2026 papers, one chair plus the encoder agrees with a third chair as well as two chairs do

| Number on slide | Source (1-dec = `docs/runs/2026-12-01-chair-comparison/chair_comparison.json` > `development`) |
| --- | --- |
| 44 of 48, each catches 3 the other misses | `part_a` > `arms` > `one chair` / `M4` > `hit_top_40` > `mean` = 0.9167 x 48 = 44; `part_a` > `reading_list_discordant_cases` > `M4 - one chair` = 3.0 and 3.0 |
| judged by its own committee's chairs | `design` > `part_a`, `part_b`: every target comes from the same panel's chairs |
| 473 papers | `eligibility` > `eligible_papers` = 473 (of `papers_in_2026_committee_years` = 602) |
| 48 matched cases, 16 committee-years | `eligibility` > `cases` > `part_a` / `part_b` = 48; `committee_years` = 16 |
| 0.607 one chair, 0.663 encoder (left, judged by the other two chairs) | `part_a` > `arms` > `one chair` / `M4` > `spearman` > `mean` (0.6072, 0.6626) |
| 0.607 two chairs, 0.613 one chair + encoder (right, judged by a reserved chair) | `part_b` > `arms` > `two chairs` / `one chair + M4` > `spearman` > `mean` (0.6072, 0.6133) |
| +0.006 [-0.017, 0.031] | `contrasts` > `B1` > `interval` (0.0061, -0.0166, 0.0311); reading `non-inferior in this retrospective proxy` |
| -0.05 margin | `contrasts` > `B1` > `margin`; `docs/decision_case.md`, section 4, Stage 1 table |
| 2026 in the title | `design` > `panel`; 2025 has no per-grader marks |

The two left-hand and right-hand "0.607" values are the same number by construction: a chair's agreement with the
mean of the other two is computed on the same pairs either way. Rules: `WORK_LOG.md`, 1 December 2026. The values
are from the re-run after the coordinator's tie fix in `assisted` (same entry).

## Slide 9. Our unsupervised padding flag catches repeated text but only 32% of filler that never repeats

| Number on slide | Source (rules, 10% budget) |
| --- | --- |
| 100.0% keyword stuffing | 26-nov `padding_guard.json` > `results` > `lexical 10%` > `rules` > `detection` > `keywords_100` = 1.0 |
| 99.9% resolutions pasted twice | same > `resolutions_twice` = 0.9994 |
| 98.5% repeating filler (100 words) | same > `filler_100` = 0.9845 |
| 57.1% ten fake references | same > `fake_references_10` = 0.5715 (written 57.1% in `padding_guard.md`) |
| 31.9% non-repeating filler (title: 32%) | 26-nov `padding_guard_posthoc.json` > `results` > `lexical 10%` > `rules` > `detection` > `filler_100_distinct` = 0.3189 |
| 9.1% unmodified papers | `padding_guard.json` > `results` > `lexical 10%` > `rules` > `false_flag_rate` > `mean` = 0.0909 |
| about one honest paper in eleven | `padding_guard.md`, "The cost to chairs" |

The non-repeating filler row is a post-hoc test, not pre-registered (`padding_guard.md`).

## Slide 10. A fine-tuned text encoder ranks better than the ridge, and filler now costs a paper places

| Number on slide | Source |
| --- | --- |
| 0.582 ridge, 0.648 encoder (development, same folds) | 27-nov `results.json` > `spearman` > `M1` > `all` > `mean` = 0.5815; `M4` > `all` > `mean` = 0.6481 |
| 0.607 ridge, 0.648 encoder (final test) | 27-nov `final_test_confirmation.json` > `spearman` > `M1` > `all` > `mean` = 0.6071; `M4` > `all` > `mean` = 0.6479 |
| +25.7 under the ridge (100 words of filler) | 27-nov `results.json` > `padding` > `by_manipulation` > `M1` > `filler_100` > `mean_percentile_gained` = 25.73 |
| −10.9 under the encoder | 27-nov `README.md`, "Padding" table (-10.9 [-12.8, -9.1]); `results.json` > `padding` > `by_manipulation` > `M4` > `filler_100` |
| +0.041 [−0.012, 0.070] | `final_test_confirmation.json` > `differences` > `M4 - M1` > `all` (0.0408, -0.0123, 0.0703) |
| ridge as automatic fallback | 27-nov `README.md`, "Decision reversed"; `encoder_rank.py` |

The ridge's 0.582 here differs from 0.585 on slide 5 because this run used one repeat of the folds, the 26 November study ten (27-nov `README.md`, "Answer").

## Slide 11. Now a live run on a synthetic committee of ten invented papers

| Number on slide | Source |
| --- | --- |
| ten invented papers; `sample/2026/nine-seas-assembly` | `README.md`, "For reviewers" (10 papers ranked); `scripts/make_sample.py` (invented templates) |

## Slide 12. Approve PaperRanker as a second opinion that never sets a grade

| Number on slide | Source |
| --- | --- |
| 0.75 s once loaded; loading the encoder 6 to 10 s once | 27-nov `timing_with_encoder.json` (p95 0.7531; load 5.9 s over 819 real papers); 1-dec `boundary-result.json` > `model_load_seconds` = 9.69 (12 synthetic 1,500-word texts, warm median 1.12 s, worst 1.31 s) |
| 0.75 s per paper, 95th percentile, with the encoder | 27-nov `timing_with_encoder.json` > `seconds_per_paper` > `deployed` > `p95` = 0.7531 (819 papers) |
| 10 s limit | same > `limit_seconds` |
| "approve with changes", second opinion, never sets a grade | `docs/decision_case.md`, "Recommendation" |
| "time the chairs" at the next conference | `docs/decision_case.md`, section 2.1 (*t*: "time a sample of papers during the next one") |

## Slide 13. Backup for questions

No number.

## Slide 14. The talk follows the course from problem framing to deep learning

No numbers. Course stages C1 to C7 are the course's lectures C1 to C7 (the lecture files are not in the repository). The slide numbers in the last column follow this deck's order (slides 2 to 10).

## Slide 15. Whole committee families are held out, so every score comes from committees the model never saw

| Number on slide | Source |
| --- | --- |
| 23 development families | 26-nov `development_results.json` > `families` |
| five folds, ten repeats | same > `folds` = 5, `repeats` = 10 |
| 2,000 resamples, 95% | `WORK_LOG.md`, 26 Nov 2026, "Three evaluations on the development part"; 27-nov `final_test_confirmation.json` > `intervals` |

## Slide 16. Every decision rule was written before its results, and each final-test check ran once

| Number on slide | Source |
| --- | --- |
| R1 +0.145 [0.106, 0.192] | 26-nov `development_results.json` > `differences` > `R1 M1 pooled - B0` > `all` |
| R2 +0.005 [−0.012, 0.018] | same > `R2 M1 pooled - M1 same year only` > `all` |
| R3 −0.020 (MiniLM ridge), +0.032 (blend) | same > `R3 M2 pooled - M1 pooled` / `R3 M3 pooled - M1 pooled` > `all` > `mean` |
| R4 −0.001 | same > `R4 M1 centred target - M1 z target` > `all` > `mean` |
| R9 +0.067; padding 5.4 vs 31.2 | 27-nov `results.json` > `r9` > `M4` > `spearman_gain` > `mean` (0.0666), `mean_padding_gain` (5.4), `m1_mean_padding_gain` (31.22) |
| B1 +0.006 [-0.017, 0.031] | 1-dec `chair_comparison.json` > `development` > `contrasts` > `B1` > `interval` |
| 26 Nov, 28 Nov, 1 Dec | `WORK_LOG.md`, entries of 26 and 28 November and 1 December 2026 |

## Slide 17. A ridge trained only on the other year still beats length by 0.134

| Number on slide | Source (26-nov `development_results.json`) |
| --- | --- |
| 0.440 length only | `spearman` > `B0 length only` > `all` > `mean` |
| 0.574 other year only | `spearman` > `M1 other year only` > `all` > `mean` = 0.5744 |
| 0.580 same year only | `spearman` > `M1 same year only` > `all` > `mean` = 0.58 |
| 0.585 both years | `spearman` > `M1 pooled` > `all` > `mean` |
| +0.134 [0.098, 0.176] | `differences` > `M1 other year only - B0` > `all` |

## Slide 18. The matched check counts 473 fewer chair readings, but gives no hours, because no reading was timed

| Number on slide | Source (1-dec `chair_comparison.json` > `development`) |
| --- | --- |
| 473 papers, 48 cases | `eligibility` > `eligible_papers`, `cases` |
| 946 / 473 chair readings | `workload` > `chair_readings_two_chairs` / `chair_readings_one_chair_plus_model` |
| 0.607 / 0.613 Spearman with the reserved chair | `part_b` > `arms` > `two chairs` / `one chair + M4` > `spearman` > `mean` |
| 0.927 / 0.927 best paper on the top-40% list | `part_b` > `arms` > same > `hit_top_40` > `mean` (0.9271 each) |
| 5.7 / 5.2 papers read to reach the best paper | `part_b` > `arms` > same > `reading_position` > `mean` (5.698, 5.172) |
| Minutes per reading not measured | `workload` > `hours`; `docs/decision_case.md`, section 6 (*t* TO MEASURE) |
| 16 committee-years | `eligibility` > `committee_years` |

## Slide 19. Each Responsible ML risk is tied to a number we measured on our own papers

| Number on slide | Source |
| --- | --- |
| 35.0 points (keywords in fresh sentences, encoder) | 27-nov `results.json` > `padding` > `by_manipulation` > `M4` > `keywords_100_distinct`; 27-nov `README.md` "Padding" table 35.0 [32.5, 37.5] |
| AUC 0.86 raw, 0.34 centred | 26-nov `eda.json` > `can_a_classifier_tell_the_year` > `raw_features` = 0.855, `features_centred_within_committee` = 0.338 |
| 7.1 points too low [3.2, 10.8] | 26-nov `error_analysis.json` > `subgroups_development` > `Security Council permanent five (aggregate only)` > `permanent five` > `mean_signed_rank_error` (-7.1299, -10.7586, -3.2206); 103 papers |
| 15 weights | `README.md`, "When not to use it" |
| runs locally; earlier checks sent text to AI services | `README.md`, "Privacy and limits" |

## Slide 20. The API answers in about 0.24 s per paper, but the Docker image has not been built yet

| Number on slide | Source |
| --- | --- |
| about 0.24 s per paper (through the API, ridge, upload included) | `README.md`, "The API" > "Speed through the API" (32 papers in 7.7 s, 57 in 13.9 s) |
| 60 invented papers | `README.md`, "Data provenance and visibility" ("Its 60 papers and scores were generated...") |
| Docker image not built | `README.md`, "The API" (note under "With Docker") |

## Slide 21. The papers stay private, and the team states they are anonymised and used with consent

No number besides the years. Every statement is from `README.md`, "Data provenance and visibility" and "Privacy
and limits"; the zero rule from `WORK_LOG.md`, 26 Nov 2026, "2025 zeros".

## Slide 22. Every more complex option we dropped failed to earn its extra cost

| Number on slide | Source |
| --- | --- |
| 0.225 vs 0.547; 24 s per paper (earlier study) | `docs/model_alternatives.md`, "Zero-shot small language model" (IMF, against corrected labels) |
| −0.009 bge-m3 (earlier study) | `docs/model_alternatives.md`, "Summary, total score" |
| −0.020 [−0.061, 0.025] | 26-nov `development_results.json` > `differences` > `R3 M2 pooled - M1 pooled` > `all` |
| +0.032 [0.007, 0.059] | same > `R3 M3 pooled - M1 pooled` > `all` |
| +0.004 [−0.0005, 0.009] | 26-nov `README.md`, "Padding guard" (R5); `padding_guard.md`, "The two decisions" |
| −0.014 [−0.021, −0.008] | 26-nov `README.md`, "Padding guard" (R6); `padding_guard.md` |

## Slide 23. Six limits stay open until the next conference scores the frozen models

| Number on slide | Source |
| --- | --- |
| one training run, one seed | 27-nov `README.md`, "Limits" and "Limits of this check" |
| +0.041 [−0.012, 0.070], nine committee-years | 27-nov `final_test_confirmation.json` > `differences` > `M4 - M1` > `all` |
| 94% development; 7 of 9 on the final test, same as length | 26-nov `awards.md`, "Final-test check" (0.78 = 7 of 9; `awards.json` > `final_test` > `hit_rate` > `M1` / `B0 length only` > `top 40%` = 0.7778) |
| Chair comparison retrospective, no chair time measured | 1-dec `chair_comparison.json` > `design` > `part_b`, `missing_evidence`, `workload` > `hours` |

## Slide 24. The team directed the work and its recorded decisions, and AI coding agents wrote much of the code

No number besides the date. The 28 November decision (encoder only with its tested weights, ridge fallback,
grades left to the chairs): `WORK_LOG.md`, 28 Nov 2026, "Tool switched to the fine-tuned encoder, with the ridge
as fallback". AI-agent statements: `CONTRIBUTIONS.md`, "Use of AI assistants". No member names or personal
shares are recorded, so none are shown.

## Slide 25. Approve PaperRanker as a second opinion for the chairs, with the dais as the final grader

No number. Shadow mode at the next conference: `docs/decision_case.md`, section 4, "Stage 1".

## Numbers in the speaker notes that are not on a slide

| Number | Source |
| --- | --- |
| 40 committee-years | 26-nov `padding.json` > `committee_years` |
| 0.607 vs 0.491 (final test, notes of slide 5) | slide 5 sources |
| penalty 100 in all 50 fits | 26-nov `development_results.json` > `chosen_alpha_counts` |
| keyword stuffing 47 (notes of slide 6) | slide 6 sources |
| DBSCAN detector ahead by 0.4 points | `padding_guard.md`, "The two decisions" |
| 0.75 s, 10 s | slide 12 sources |
| 103 papers, interval 3.2 to 10.8 | slide 19 sources |
| 568 MB weights | `README.md`, "Fine-tuned text encoder" |
| 44 of 48 cases (both top-40% lists, notes of slide 8) | 1-dec `chair_comparison.json` > `development` > `part_a` > `arms` > `one chair` / `M4` > `hit_top_40` > `mean` = 0.9167 x 48 |
| +0.041 [0.022, 0.062] and -0.031 [-0.104, 0.021] (notes of slide 18) | 1-dec `chair_comparison.json` > `development` > `part_b` > `differences` > `two chairs + M4 - two chairs` > `spearman` / `hit_top_40` |
| Demo: 40 s first run, 12 s second run, 2.5 s with `--ridge` | One run each of `grade.py sample/2026/nine-seas-assembly` on the team laptop, 1 December 2026 (wall-clock, not a benchmark; not stored in a file) |
| 840 spoken words, 9:40 budget | counted from `speaker_notes.md` |
| 1,980 grade events, 703 papers, 68 chairs, median 5.15 minutes apart (notes of slide 18) | 1-dec `workload_cadence.json` > `entries`, `papers`, `distinct_chairs`, `minutes_between_logged_grade_events` > `median` |
| 1.12 s median, 1.31 s worst, 9.69 s load, 1,024 tokens (notes of slide 12) | 1-dec `boundary-result.json` > `median_seconds`, `max_seconds`, `model_load_seconds`, `model_token_limit`; ~60% read = 1,024 / 1,675 to 1,716 `full_tokens` |
