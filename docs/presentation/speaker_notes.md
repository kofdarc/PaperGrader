# PaperRanker final presentation: speaker notes

> **Earlier deck, replaced by the team on 4 December 2026.** Kept for the record. Where it says the Docker
> image has not been built: it was built and smoke-tested on 3 December 2026 (see README, "The API").

The deck is `PaperRanker_final_presentation.pdf`, built from `deck.json` with the slide builder kept in
`builder/` (rebuild commands in `BUILD.md`). `PaperRanker_final_presentation.pptx` is an
editable PowerPoint copy of the same 25 slides, generated from the same `deck.json`; if the two ever differ, the
PDF and `deck.json` are the reference. A PDF has no notes pane, so present from this file.

Slides 1 to 12 are the talk for a **ten-minute slot**, live demo included. Slide 13 opens the backup part, and
slides 14 to 24 are shown only when a question needs them. Slide 25 repeats the ask so the screen ends on it
after questions.

The course order (C1 to C7) is not written on the slides, because the house rules allow nothing above a title.
Say it as you go: the column "Course stage" below is the cue.

Who presents which slide is for the team to decide; no member's name or personal share of the work is written
here, because none is recorded in the project's files.

## Time budget for the ten-minute slot

The spoken text of slides 1 to 12 is about 840 words: 5:35 at 150 words a minute. The budget below gives each
slide time at about 125 words a minute, to point at charts and pause. The "Spoken" column is the talking time
per slide; "Budget" adds the demo run on slide 11.

| Slide | Course stage | Title (short) | Spoken | Budget |
| --- | --- | --- | --- | --- |
| 1 | Title | Ranks a committee's papers better than length | 0:15 | 0:15 |
| 2 | C1, the problem | A second opinion on what to read first | 0:40 | 0:40 |
| 3 | C2, data and split | 271 of 1,231 papers locked away first | 0:35 | 0:35 |
| 4 | C3, EDA | Committee medians run from 53 to 87 | 0:25 | 0:25 |
| 5 | C4, baseline against model | Fifteen features beat length by 0.145 | 0:40 | 0:40 |
| 6 | C6, failure analysis | Filler lifts a paper 25.5 points | 0:30 | 0:30 |
| 7 | C6, when not to use it | Top 3 fails, top 40% held the best paper 94% | 0:35 | 0:35 |
| 8 | C6, against the chairs | One chair plus the encoder agrees like two chairs | 0:55 | 0:55 |
| 9 | C5, unsupervised | Padding flag misses 68% of non-repeating filler | 0:30 | 0:30 |
| 10 | C7, beyond traditional ML | Fine-tuned encoder ranks better than the ridge | 0:40 | 0:40 |
| 11 | Deployment | Live demo on a synthetic committee | 0:30 + run | 1:30 |
| 12 | Recommendation | Approve as a second opinion | 0:30 | 0:30 |
| | | Slide changes and pauses (11 changes, about 5 s each) | | 0:55 |
| | | Reserve for a slow demo, a stumble or the room | | 1:00 |
| | | **Total** | | **9:40** |

If the run is short on time, cut in this order: the "If asked" lines are never part of the talk; then shorten
slide 4 to one sentence; then switch the demo to the ridge (below).

## Demo plan (slide 11)

- **Before the session**, on the presenting laptop: open a terminal in the repository with the environment active,
  and run `python grade.py sample/2026/nine-seas-assembly` once to warm the disk cache. Leave the terminal open.
- **Measured on the team laptop on 1 December 2026, one run each** (rehearse on the machine you will present
  from; these are not guarantees): with the encoder weights present, 40 s for the first run and 12 s for a second
  run, most of it loading PyTorch and the encoder; with `--ridge`, 2.5 s. A later trial the same day (warm disk
  cache): 9.9 s and 10.1 s with the encoder, 1.8 s with `--ridge`. Wall-clock for the whole command, not a
  benchmark.
- **What to show:** the first line names the ranking model (M4 when its tested weights are present, otherwise
  M1 and why); the second line marks 4 of 10 papers as the award reading list and says it is a reading list, not
  a choice of winner; then one entry with its rank, likely rank range and criterion ranks.
- **Say while it runs (about 30 s):** "These ten papers and their scores are invented, so this shows that the
  tool works, not how well it ranks. It reads one committee's files, ranks them inside the committee, and writes
  no grade. It runs on this laptop and sends nothing out."
- **If it is slow past 45 s or fails:** stop it, and run `python grade.py sample/2026/nine-seas-assembly --ridge`
  (the ridge fallback, 2.5 s here), saying that this is the fallback model the tool uses when the encoder weights
  are missing. If the terminal itself fails, show the expected first lines in the README, section "For
  reviewers", and move on. Do not spend more than 1:30 on the demo.

## Trial walk-through (1 December 2026)

What was run, on the team laptop, to check the plan above; what a machine cannot check is said too.

| Step | Command or action | Result |
| --- | --- | --- |
| Deck matches its source | `build_deck.py deck.json` (see `BUILD.md`), compare text with the PDF | 25 slides, identical text on every page |
| Editable copy matches | `python scripts/build_presentation_pptx.py`, compare slide text with the PDF | same 25 titles and numbers (font substituted) |
| Demo, encoder | `python grade.py sample/2026/nine-seas-assembly` | ranked 10 papers with M4, marked 4 for the reading list; 9.9 s and 10.1 s (40 s on the day's first run) |
| Demo, fallback | same with `--ridge` | ranked with M1 and said why; 1.8 s |
| Numbers a viewer can check | `python scripts/check_public_comparison.py` | 118 checks, 0 failed; 0.2 s |
| Spoken timing | word count of slides 1 to 12 | about 850 words, 5:40 at 150 words a minute |
| Spoken timing aloud | a full rehearsal with a stopwatch | **not done by a machine: rehearse once aloud and note each slide's time against the budget** |

## Main talk

### Slide 1. PaperRanker ranks a committee's papers better than length alone

*About 0:15.*

Hello, we are the PaperRanker team. PaperRanker ranks Model UN position papers inside one committee.
Our question for the next ten minutes: is the extra complexity of machine learning justified here?

**If asked which conference:** AUBMUNC, its graded position papers of 2025 and 2026.

### Slide 2. Chairs need a second opinion on what to read first, not a machine grade out of 100

*C1, the problem. About 0:40.*

Our users are the committee chairs and the secretariat. Two to four chairs grade every paper by hand on a
five-part rubric. In 2026, 68 chairs entered 1,980 grades on 703 papers, and on a typical paper the highest and
lowest grades are 13 points apart. We support one
decision: which papers to read first, and which to read again. Our poster promised a language model grading out
of 100. We moved to ranking within a committee, because committees grade on different scales, so a score out of
100 does not travel between committees.

**If asked "Why not keep a score out of 100?":** committee medians run from 53 to 87, and a committee's leniency
cannot be separated from its topic. A rank inside one committee does not depend on that scale. A small language
model we tried as a grader also ranked poorly (0.225 on one committee, earlier study).

**If asked "How long does grading take now?":** the grade log shows grades entered by the same chair a median of
5.15 minutes apart (1,798 gaps, 10th to 90th percentile 1.23 to 33.17 minutes). That is the spacing of logged
entries, which can be typed in a batch or include breaks, so it is not reading time and we claim no hours.

### Slide 3. We locked away 271 of 1,231 papers as the final test before reading any text

*C2, data and split. About 0:35.*

We have 1,231 graded papers from two conferences. Before reading any text, we locked away a final test with a
fixed seed: six committee families, 271 papers. A family is one committee in both years plus its sessions, and it
never straddles a split, so the model is always scored on committees it has never seen. Every exclusion, such as
the 49 disqualified zero scores of 2025, is logged.

**If asked "Why not a random split of papers?":** papers in one committee share a topic and a grading style.
Splitting a committee between training and test would leak that and overstate how well the model does on a new
committee.

### Slide 4. Committee medians run from 53 to 87 out of 100, so we only compare papers inside one committee

*C3, what the data showed. About 0:25.*

The data showed that committees grade on very different scales. In both years the most lenient committee's median
is over 30 points above the strictest one's. So every feature and every score is centred within its committee,
and the model only compares papers from the same room.

**If asked "What is centring?":** subtracting the committee's average from each paper's value, so a paper is
described relative to its own committee. Raw features even reveal the year (AUC 0.86); centred ones do not (0.34).

### Slide 5. Fifteen surface features beat paper length by 0.145 in development, and the final test agrees

*C4, baseline against model. About 0:40.*

Length tracks the score, so our non-ML baseline ranks papers by length. Our model is a ridge regression on fifteen
surface features, such as section lengths and lexical diversity. We measure the Spearman correlation with the
chairs' order inside each committee. The ridge beats length by 0.145 in development, with an interval from 0.106
to 0.192, and on the final test, opened once, it scores 0.607 against 0.491. A MiniLM blend added only 0.03, so
the blend was not adopted.

**If asked "Why ridge regression?":** fifteen correlated counts and about a thousand papers: a penalised linear
model is stable, fast, and its weights can be read. The penalty was chosen inside the training families and was
100 in all 50 fits.

### Slide 6. The ridge rewards length, so 100 words of filler lift a paper 25.5 percentile points

*C6, failure analysis. About 0:30.*

Where does it fail? Its big misses follow length: the longest third of a committee is ranked about 11 points too
high. That makes it easy to game. A hundred words of filler lift a paper 25.5 percentile points, and no change we
tried ever lowered a rank.

**If asked "Are these attacks realistic?":** they are the team's own synthetic attacks, applied to all 1,231
papers. Real padding may look different, which is one more reason the tool must stay unknown to delegates.

### Slide 7. A top 3 cannot name the winner, but the ridge's top 40% held the best paper 94% of the time

*C6, when not to use it. About 0:35.*

For awards, the ridge's top three holds the chairs' best paper only 52% of the time, but one chair alone manages
51%. Nobody can name a winner from a top three, because the best paper usually wins by a small margin. A longer
list works: the top 40% held the best paper in 94% of development committee-years. The tool marks it as an award
reading list.

**If asked "Was the 94% confirmed on the final test?":** no. There the list held the best paper in 7 of 9
committee-years, the same as length; nine committees can neither confirm nor contradict it.

### Slide 8. On the same 2026 papers, one chair plus the encoder agrees with a third chair as well as two chairs do

*C6, testing against the people it serves. About 0:55.*

Beating length is not enough; the real comparison is the chairs. In 2026, 473 development papers were graded by
exactly three chairs, and every case is judged by the chairs of its own committee. On the left, one chair's own
order against the encoder, both judged by the other two chairs: 0.607 against 0.663. Both top-40% lists held the
other chairs' best paper in 44 of 48 cases, but not the same 44: each caught three the other missed. On the right, we held one chair back as the judge, and compared the other two chairs
with one chair plus the encoder: 0.607 against 0.613, a gap of plus 0.006 with an interval from minus 0.017 to
0.031, inside the margin we fixed in advance. This is a retrospective proxy: no chair read in the model's order,
and nobody's time was measured.

**If asked "Does the ridge do as well?":** a little worse. One chair plus the ridge against two chairs is -0.014
[-0.047, 0.019], which only just clears the margin, and its reading list loses 0.062 [-0.125, 0.000].

**If asked "What about the final test?":** only two test committee-years have three chairs per paper. There the
same contrast is +0.033 [0.028, 0.038], but two families are too few for that interval to mean much.

**If asked "So can the encoder replace a chair?":** not on this evidence. It is retrospective, one chair as the
judge is a noisy label, and our Stage 1 rule needs the frozen model on an untouched conference. The tool still
replaces no grade.

**If asked "How much time does it save?":** we cannot say. We can count readings: 946 chair readings of these 473
papers under two chairs, 473 under one chair plus the model. Minutes per reading were never measured, so there
are no hours (backup slide 18).

### Slide 9. Our unsupervised padding flag catches repeated text but only 32% of filler that never repeats

*C5, the unsupervised part. About 0:30.*

Because padding works, we built an unsupervised padding flag. It learns only from unmodified papers, using signals
like repeated sentences and keyword density. On held-out committees it catches nearly all repeated filler and
keyword stuffing. The honest miss: filler whose sentences all differ is caught only 32% of the time. A flag means
read this paper; it never changes a rank.

**If asked "Why rules and not a clustering detector?":** we compared a DBSCAN-style density detector with plain
rules under a rule written beforehand. The detector was ahead by 0.4 points with an interval touching zero, so
the simpler rules stayed.

### Slide 10. A fine-tuned text encoder ranks better than the ridge, and filler now costs a paper places

*C7, beyond traditional ML. About 0:40.*

Is traditional machine learning enough for text? A small language model grader failed, and frozen embeddings did
not beat the ridge. Fine-tuning did: we trained a small pretrained encoder to put the better of two papers from
one committee first. In development it scored 0.648 against 0.582, and filler now costs a paper places. On the
final test the interval of its gain includes zero. It now ranks in the tool, with the ridge as fallback.

**If asked "Why switch when the interval includes zero?":** it has a higher mean on both splits and is ahead in five of nine final committee-years, and much
harder to pad, so we call it better on the evidence so far, not proven. The tool uses only the exact file we
tested, checked by its SHA-256 hash, and falls back to the ridge otherwise.

### Slide 11. Now a live run on a synthetic committee of ten invented papers

*Deployment. About 1:30 in all; see "Demo plan (slide 11)" in speaker_notes.md.*

Let us show it. [Switch to the terminal and run `python grade.py sample/2026/nine-seas-assembly`.] These ten papers
and scores are invented, so this shows that the tool works, not how well it ranks. The first line says which model
ranked; the second marks the top four of ten as the award reading list, a list to read first, not a winner. Each
paper gets a rank, a likely rank range and criterion ranks. Everything runs on this laptop and sends nothing out.

### Slide 12. Approve PaperRanker as a second opinion that never sets a grade

*Recommendation. About 0:30.*

We recommend approval with changes: a second opinion that orders a committee, marks an award reading list and
flags papers to reread. Never let it set a grade or pick winners, and keep it unknown to delegates. Once loaded,
it ranks a paper in 0.75 seconds at the 95th percentile on a CPU, against our 10-second limit; loading the encoder
takes 6 to 10 seconds, once per run. The next conference is the
untouched test, and it is where chair time must be measured. Thank you.

**If asked "Does it meet 10 seconds for a 1,500-word paper?":** once the model is loaded, yes: 1.12 s median and
1.31 s worst on 12 synthetic 1,500-word texts. Loading the encoder took 9.69 s, so a cold start is about 11 s, over
the target; the tool loads it once per run. The encoder reads only its first 1,024 tokens, about 60% of such a paper.

**If asked "What if the next conference fails?":** if the tool's model does not beat length with an interval
above zero, the decision becomes reject. If the encoder does not beat the ridge, the tool goes back to the ridge.

## Backup (only when asked)

### Slide 13. Backup for questions

Section break. Jump to the slide that answers the question.

### Slide 14. The talk follows the course from problem framing to deep learning

Show this if the instructor asks how the project follows the course. It maps each lecture, C1 to C7, to the slide
where that stage is presented. Say: "We followed the course order. Framing first, then the data and the split,
then exploring the data, then the baseline and the supervised model, then how we tested it, where it fails and how
it compares with the chairs, then the unsupervised padding flag, and last the fine-tuned text encoder."

### Slide 15. Whole committee families are held out, so every score comes from committees the model never saw

A family is one committee in both years plus its I and II sessions. The 23 development families were split into
five folds of whole families, repeated ten times. Each bracket is a 95% interval from a bootstrap over families:
resample them 2,000 times, recompute the mean, keep the middle 95%. We claim a difference only when its whole
interval is above zero.

**If asked "Why resample families and not papers?":** papers in one family share a topic and graders, so they
are not independent. Resampling papers would make the intervals look narrower than they are.

### Slide 16. Every decision rule was written before its results, and each final-test check ran once

R1: the ridge must beat length; it did. R2: pool both years unless that harms; no harm. R3: more complexity must
beat the ridge; the MiniLM ridge failed, the blend passed. R4: the label scale made no difference. R9, written
before the encoder existed: more accurate and not easier to pad; it passed. B1, written on 1 December before the
chair comparison ran: is one chair plus the encoder worse than two chairs by more than 0.05? No, plus 0.006. The
final test was opened once, with the blend, and the script refuses a second run; the encoder was scored on it once,
as a check.

**If asked "Isn't scoring the encoder on an opened test cheating?":** that is why we call it a check, not a
pristine test. The next conference is the untouched test.

### Slide 17. A ridge trained only on the other year still beats length by 0.134

Trained on one year and scored on the other year's held-out committees, the ridge reaches 0.574, against 0.580 for
a same-year model and 0.585 for both years pooled; length alone is 0.440. Pooling did no harm and gave no clear
gain.

**If asked "So why pool?":** the rule put the burden on showing harm, because the model is meant for a future year
and the second year is our only evidence about that.

### Slide 18. The matched check counts 473 fewer chair readings, but gives no hours, because no reading was timed

Same 473 papers and 48 cases as slide 8, with a third chair held back as the judge. Two chairs take 946 readings;
one chair plus the encoder, 473. Agreement 0.607 against 0.613; the best paper on the top-40% list in 0.927 of
cases for both; a reader following the order meets the best paper after about 5.7 papers against 5.2. Minutes per
reading were never measured, so we give no hours.

**If asked "Did any chair use it?":** no. No chair read in the model's order, no chair or secretariat member was
asked for this check, and nothing was approved. It is a retrospective proxy built from the grades they already gave.

**If asked "Doesn't the grade log tell you the time?":** it gives workload, not time: 1,980 grade events on 703
papers by 68 chairs, with logged entries a median of 5.15 minutes apart. Entries can be typed in a batch after
reading, or include breaks, so that spacing is not minutes per reading.

**If asked "Does adding the encoder to two chairs help?":** agreement with the third chair rises by 0.041 [0.022,
0.062], but the reading list does not improve (-0.031 [-0.104, 0.021]).

### Slide 19. Each Responsible ML risk is tied to a number we measured on our own papers

Misuse: keywords in fresh sentences still lift a paper 35 points under the encoder. Distribution shift: raw
features reveal the year, centred ones do not. Fairness: papers of the five permanent Security Council members
are ranked about 7 points too low on average, so a person checks them. Interpretability: the ridge can be read,
the encoder cannot. Human oversight: the dais grades every paper. Privacy: the tool runs locally.

**If asked "Why are permanent members ranked low?":** we did not find the cause. It is an average over 103 papers
with an interval of 3.2 to 10.8 points, so the tool's limits tell chairs to check those papers.

### Slide 20. The API answers in about 0.24 s per paper, but the Docker image has not been built yet

GET health says which model ranks and why; POST rank takes one committee's files and returns ranks, rank ranges,
flags and the award reading list. The Dockerfile is written, but Docker was not available on the machine, so the
image has not been built; the same files ran outside Docker in a fresh environment. A synthetic sample of 60
invented papers lets anyone run the code without the private data.

**If asked "Does Docker use the encoder?":** no. The image is slim and ridge-only, without PyTorch or the 568 MB
weights, and its health endpoint says so.

### Slide 21. The papers stay private, and the team states they are anonymised and used with consent

The 2026 data are every grader's criterion marks and the files; 2025 has one published score per delegation, and
zero means disqualified. The papers live in folders git ignores. The team states the papers are anonymised and the
delegates signed consent. Earlier research checks did send paper text to outside AI services.

**If asked "Can someone reproduce your numbers?":** not the numbers, which need the private papers. They can run
the code, the tests and the study's mechanics on the synthetic sample, and `python
scripts/check_public_comparison.py` recomputes the headline means, counts and the chair comparison's counts from
the committed aggregate records.

### Slide 22. Every more complex option we dropped failed to earn its extra cost

In an earlier study on a different, 2026-only dataset, a three-billion-parameter language model graded one
committee at 0.225 against 0.547 for the ridge, at about 24 seconds per paper, and bge-m3 embeddings did not help.
In the two-year study, MiniLM failed rule R3 and the blend's gain was too small for PyTorch. For the padding flag,
a density detector and a meaning-based repetition signal did not beat plain rules.

**If asked "Why compare numbers from two studies?":** we don't. The earlier-study rows are marked as a different
dataset and are not comparable.

### Slide 23. Six limits stay open until the next conference scores the frozen models

One training run for the encoder; nine final-test committee-years, so its gain has an interval that includes zero;
test committees already opened for the ridge; padding attacks written by us; the 94% award figure is development
only; and the chair comparison is retrospective, with no chair time measured.

**If asked "What would remove these limits?":** the next conference, scored once with the frozen models and with
a timed sample of chair readings, plus repeated seeds and attacks written by someone outside the team.

### Slide 24. The team directed the work and its recorded decisions, and AI coding agents wrote much of the code

Every decision is dated in `WORK_LOG.md` with the evidence it rested on. On 28 November the team decided that
the tool ranks with the encoder only when its tested weights are present, falls back to the ridge otherwise, and
leaves every grade to the chairs. Claude Code, and at times Codex, wrote large parts of the code, the analysis and
the work log; the team set the goals and checked the agents' work between steps. Directing a decision is not the
same as writing its code, and we say which is which (see "A defence any member can give" in `qa_prep.md`).

**If asked "How do we know you understand the code?":** each member should explain, in their own words, the
final-test split, the held-out families, the intervals, what fine-tuning is and how the chair comparison was
matched (see `qa_prep.md`).

### Slide 25. Approve PaperRanker as a second opinion for the chairs, with the dais as the final grader

Leave this on screen at the end of questions. If needed: we ask to run it in shadow mode at the next conference,
where it is scored once against length and a sample of chair readings is timed.
