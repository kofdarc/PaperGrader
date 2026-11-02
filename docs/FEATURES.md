# What the model looks at: every feature

PaperGrader uses three groups of inputs. This page defines each one in plain words. The
names in the first column are the exact names in the code (`baselines.py`,
`embeddings.py`, `format_rules.py`), so they can be searched for.

| Group | Count | Used for | Where it is computed |
| --- | ---: | --- | --- |
| [Text features](#1-text-features-15) | 15 | The deployed model: ranks papers on content | `baselines.py`, `extract_features` |
| [Sentence embeddings](#2-sentence-embeddings-1536) | 1,536 | Tested, not deployed | `embeddings.py` |
| [Format checks](#3-format-checks-15) | 15 | The format score (rules, not learned from text) | `format_rules.py` |

The text features are simple counts and ratios measured on the paper's text. "Text
features" is the name used everywhere in this project (earlier drafts called them
"hand-crafted"). They are measured on the **four body sections**: introduction,
national, international and resolutions. The header and the reference list are left out
of the body, apart from the three reference features at the end of the table.

## 1. Text features (15)

| # | Feature | What it measures |
| ---: | --- | --- |
| 1 | `words_introduction` | Number of words in the introduction section |
| 2 | `words_national` | Number of words in the national-position section |
| 3 | `words_international` | Number of words in the international-action section |
| 4 | `words_resolutions` | Number of words in the proposed-resolutions section |
| 5 | `word_count` | Total words across the four body sections |
| 6 | `sentence_count` | Number of sentences in the body, counted as runs of `.` `!` `?` followed by a space or the end |
| 7 | `mean_word_length` | Average number of letters per word in the body |
| 8 | `lexical_diversity` | Number of different words (ignoring capitals) divided by the square root of the total words. It rewards varied vocabulary and is less tied to length than the plain ratio |
| 9 | `digit_count` | Number of digit characters in the body (dates, statistics, resolution numbers) |
| 10 | `treaty_mentions` | Mentions of *treaty / treaties*, *convention*, *protocol*, *agreement*, or *resolution* followed by a number |
| 11 | `un_body_mentions` | Mentions of United Nations bodies: *United Nations*, *UN*, UNSC, UNGA, UNHRC, UNODC, UNICEF, UNESCO, WHO, ILO, IMF, *World Bank* |
| 12 | `proposal_mentions` | Proposal wording in the **resolutions section only**: *propose / proposal*, *recommend*, *urge*, *call upon*, *establish*, *create*, *implement* and their forms |
| 13 | `reference_word_count` | Number of words in the reference list |
| 14 | `reference_url_count` | Number of web addresses (`http://`, `https://`, `www.`) in the reference list |
| 15 | `reference_entries` | Number of non-empty lines in the reference list, a rough count of sources |

Features 1 to 9 describe length and style. Features 10 to 12 count signs of specific,
well-sourced content. Features 13 to 15 describe the bibliography.

**Largest weights.** In the final model, the largest weights on the total score are
resolutions length (`words_resolutions`), `lexical_diversity`, `word_count`,
`mean_word_length`, `proposal_mentions` and the reference list size. Length-like features
can be gamed if delegates learn what is rewarded; the decision case includes a padding
test for this.

**Known quirk.** Feature 11 matches the English word *who*, because WHO (the World Health
Organization) is in the pattern and matching ignores capitals. It therefore counts some
ordinary uses of the pronoun. This has not been changed, because changing it would alter
every reported result.

## 2. Sentence embeddings (1,536)

Each of the four body sections is turned into a 384-number vector by the frozen
`all-MiniLM-L6-v2` model, which no paper or grade ever trains.

- Long sections are cut into chunks under the encoder's limit. Chunk vectors are
  averaged, weighted by token count, then scaled to length 1.
- The four section vectors are joined: 4 sections × 384 numbers = **1,536 features**. An
  empty section contributes zeros.
- The header and the reference list are not encoded.

Tested alone, and together with the 15 text features. Neither clearly beat the 15 text
features alone, so the deployed model uses only the text features.

## 3. Format checks (15)

These are pass/fail rules from the AUBMUNC 2026 position paper guide, read from the
original Word and PDF files. They produce the format score; they are not learned from
text. Each failed check deducts a penalty (fitted to how graders marked format) from 5.

| Check | Passes when | Read from |
| --- | --- | --- |
| `body_on_first_page` | The four sections end on page 1 | PDF |
| `references_after_body` | References start on a later page than the body | PDF |
| `times_new_roman` | At least 90% of body text is Times New Roman | PDF fonts (Word if unnamed) |
| `size_12` | At least 90% of body text is 12 pt | Word |
| `single_spacing` | Single line spacing | Word |
| `blank_line_between_paragraphs` | An empty paragraph, or at least 10 pt of space, between paragraphs | Word |
| `one_inch_margins` | All four margins are 1 inch (2.5 to 2.6 cm) | Word |
| `justified` | At least 90% of body text is justified | Word |
| `header_fields` | Country or role, committee, topic and delegate ID labels are present | Word or top of PDF |
| `image_top_right` | An emblem sits in the top-right of page 1 | PDF |
| `untitled_sections` | No section titles such as "Introduction" in the body | Word |
| `endnotes` | At least four endnote markers in the body | Word |
| `references_label` | A references label or endnote list exists | Word |
| `min_sources` | At least eight reference entries | Word |
| `third_person` | No first-person pronouns (*we, our, my, me, us*) in the body | Word |

MLA citation style is not checked.

**Emblem matching** (`coat_of_arms.py`) is a separate review flag, not a format feature or
a score. A local CLIP image model compares each paper's emblem with other papers' emblems
and with official reference arms, and flags one that seems to belong to a different
country than the header names.
