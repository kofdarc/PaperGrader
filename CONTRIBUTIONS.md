# Contributions

The course asks for a clear record of each team member's contribution, and each member must be
able to explain and defend the submitted work. This file is the record. Every blank marked
**TO FILL** is for the team to complete; nothing here was filled in on anyone's behalf.

## Team members

One row per member. "Commits" can be counted with `git shortlog -sn --all` once the work is
committed. Commits made by AI agents under a member's direction are recorded under that member's
Git name, so the count shows who committed, not who wrote the code.

| Member | Areas of work | Commits | What they can explain and defend |
| --- | --- | --- | --- |
| TO FILL | TO FILL | TO FILL | TO FILL |
| TO FILL | TO FILL | TO FILL | TO FILL |
| TO FILL | TO FILL | TO FILL | TO FILL |

## Areas of work that need an owner

Each area should have at least one member who can explain it without notes. Taken from the
repository map in the README.

| Area | Files | Owner |
| --- | --- | --- |
| Problem framing and stakeholder (chairs, secretariat), the 10-second constraint | `docs/decision_case.md`, `WORK_LOG.md` | TO FILL |
| Data collection, joining grades to files, exclusions, permission from the conference | `pooled_data.py`, `download_papers.py` | TO FILL |
| Text extraction and section splitting | `text_pipeline.py`, `sectioning.py`, `review_app.py` | TO FILL |
| Exploratory data analysis | `pooled_eda.py` | TO FILL |
| Features, models and the family-held-out evaluation (the split, the folds, the intervals) | `pooled_eval.py`, `baselines.py`, `embeddings.py` | TO FILL |
| Final test and decision rules R1 to R4 | `pooled_eval.py`, `WORK_LOG.md` (26 November 2026) | TO FILL |
| Deployed model and what its rank ranges mean | `pooled_model.py`, `final_model.py`, `models/` | TO FILL |
| Error analysis, padding test, fairness checks, "when not to use it" | `pooled_errors.py`, `scripts/padding_test.py` | TO FILL |
| Fine-tuned encoder experiment (M4, M5, rule R9, the one final-test confirmation) | `pooled_finetune.py`, `docs/runs/2026-11-27-finetuned-encoder/` | TO FILL |
| Format rules and the emblem check | `format_rules.py`, `coat_of_arms.py` | TO FILL |
| Grading tool and local page | `grade.py`, `grade_app.py`, `grade_ui/` | TO FILL |
| API and Docker image | `api.py`, `Dockerfile`, `requirements-api.txt` | TO FILL |
| Tests | `test_*.py` | TO FILL |
| Earlier 2026-only study (labels, reliability, benchmark) | `papergrader.py`, `reliability.py`, `benchmark.py`, `awards.py`, `blend.py` | TO FILL |
| README, technical guide, run records | `README.md`, `docs/` | TO FILL |
| Final presentation | (not in the repository) | TO FILL |

## Use of AI assistants

Large parts of the code, the analysis and the work log in this repository were written by AI
coding agents (Claude Code, and at times Codex) working under the team's direction and review.
The team set the goals, made the decisions recorded in `WORK_LOG.md` (for example which model the
tool keeps and when the final test was opened), and checked the agents' work between steps.

- `WORK_LOG.md` records, entry by entry, what was asked, what the agents did, what was checked and
  what was decided. The 26 November 2026 entry has a "Who did what" section for the two-year study.
- Some research checks also used AI services on paper text (Gemini, Claude, Codex). They are listed
  in the README under "Privacy and limits" and are not part of the tool.
- Because so much was written by agents, each member should be ready to explain the parts they own
  in their own words: at least the final-test split, the family-held-out folds, what the likely rank
  range means, and why the tool keeps M1. Also: what fine-tuning a pretrained encoder means, why its
  loss compares pairs of papers within one committee, and why the tool still uses the simpler model
  even though the fine-tuned encoder scored higher.

Which member directed and reviewed which agent work: **TO FILL**.
