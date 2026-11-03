# To review: sentence classifier plan

3 November 2026. Six items need your answer (and John's on item 1) before anything is built.
Write your answer under each **Answer** line. The example sentences are invented, so this file
holds no paper text and can stay in git.

The goal: keep the blend's total rho near 0.69 and cut the padding test's gains (21 to 47
percentile points today) to under 5 to 10.

---

## 1. Sentence classes

Each body sentence gets exactly one class. The section it sits in already says national or
international, so the classes do not repeat that.

| Class | Definition | Example |
| --- | --- | --- |
| Stance | States what the country believes, supports, opposes or prioritises on this topic. | "Lebanon supports a ceasefire monitored by the UN." |
| Action taken | Something the country or a body has already done or is doing: a law, programme, ratification, vote, funding. | "In 2019, Lebanon ratified the Paris Agreement." |
| Future proposal | Something the paper wants done from now on, by anyone. | "Lebanon proposes a regional fund for water desalination." |
| Evidence | A specific fact, figure, date or cited finding that is not itself an action. | "Over 1.5 million refugees live in Lebanon (UNHCR, 2024)." |
| Context | Describes the problem or background without a country action, proposal or specific fact. | "Water scarcity threatens stability across the region." |
| Generic | Says nothing specific to the topic or country; could go in any paper. | "The delegation looks forward to fruitful debate." |

**Context is a sixth class I added since my last message.** Without it, background sentences with
no figure get split between Evidence and Generic depending on who labels them. I recommend keeping
it: those sentences are legitimate, so they should count neither as padding nor as substance.

Tie-break when a sentence fits two classes: **Future proposal > Action taken > Evidence > Stance >
Context > Generic.** For example, "In 2019, Lebanon ratified X, cutting emissions by 30%" is Action
taken.

Borderline cases to agree on:

- "Lebanon will continue its national vaccination campaign." Is that an action taken or a future
  proposal? I suggest **Action taken**: continuing is not a new proposal. This matches the v4
  future-only rule.
- "Lebanon urges all member states to respect international law." It is vague. I suggest
  **Generic**: a proposal must say what should be done concretely enough to check whether it
  happened.
- A proposal on another committee's topic: label it **Future proposal**. Relevance is measured
  separately, by similarity to the committee's papers.

**Answer (keep 6 classes / change to …; the tie-break order; the three borderline cases):**

---

## 2. How many sentences, and who labels them

The sample is drawn: 1,107 sentences from 60 section-cleared papers, 2 from every committee plus
12 at random (`scripts/sample_sentences.py`, seed 20261103). They are in
`artifacts/sentence_labels/sentences_marc.xlsx`, about 1.5 to 2 hours at 5 seconds a sentence.
John's workbook, `sentences_john.xlsx`, has 221 of the same sentences: 12 whole papers, one from
each of 12 committees. He labels them without seeing yours, to measure agreement (Cohen's kappa).
A later round of about 300 sentences targets the ones the classifier is least sure about.

Nothing else is hand-checked. The proposal does not require it.

**Answer (OK / change the numbers; is John available?):**

---

## 3. When the classifier is good enough

Tested on labelled sentences from held-out committees:

- Generic versus everything else: precision and recall of at least 0.8. This class is what stops
  padding.
- Future proposal: F1 of at least 0.7.
- If your agreement with John on a class is below kappa 0.6, that class is merged or dropped
  rather than learnt.

**Answer (OK / change):**

---

## 4. Success rule for the new model, fixed before it is run

On the same folds, seed and committees as `artifacts/baselines/minilm`:

- Total within-committee rho is at least **0.67**. The current 0.693 cannot be told apart from
  about ±0.04 with 24 committees, so this checks the model is no worse, not that it is better.
- In `scripts/padding_test.py`, 100 words of filler and 100 words of keyword stuffing each gain
  under **5** percentile points (stretch goal) or under **10** (acceptable). A new variant of
  varied, plausible fake proposals is reported alongside.
- If rho falls below 0.67, the trade-off between rho and padding gain is reported as the result,
  not tuned away.

**Answer (OK / change the thresholds):**

---

## 5. Fixes that need no labels (to test first)

These can run now and show how much resistance comes for free. Each gets its own padding-test and
rho result.

- [ ] Count repeated or near-duplicate sentences once, and add a repetition ratio
- [ ] Cap each length feature at its committee's 90th percentile
- [ ] Let body text running past page 1 lower the rank, not only the format score

**Answer (tick the ones to test):**

---

## 6. Two small confirmations

**a. Label check.** `artifacts/slm_extract/labels_reviewed.csv` has all 20 papers unchanged, and
18 were confirmed about a second apart. If you read them first elsewhere (for example on
`label_sheet.html`), say where, and I will add it to the work log.

**Answer:**

**b. Gemini wording.** Check that these say what you mean:

- the opening note of `README.md` (line 9)
- the "Gemini comparison (outside test, not part of the project)" section of `README.md`
- the sentence about Gemini in `docs/model_alternatives.md` (line 53)
- the "Gemini is not part of the project" entry at the end of `WORK_LOG.md`

**Answer (OK / changes):**

---

## After your answers

1. Run the no-label fixes you ticked and report their rho and padding results.
2. Build the sentence-labelling page, with the classes as agreed.
3. After labelling: train the classifier, add the new features and pooling to the blend, then run
   `baselines.py`, `blend.py` and `padding_test.py` against the rule in item 4.
