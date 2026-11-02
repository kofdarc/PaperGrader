"""Build the PaperGrader visual workbook for Google Colab.

The notebook runs without the private dataset. Part A charts the aggregate results
recorded in WORK_LOG.md, docs/TECHNICAL.md and docs/decision_case.md. Part B rebuilds
each method live on a simulated cohort (a "digital twin") tuned to the real headline
statistics, so every step can be rerun and changed in Colab.

    python scripts/build_visual_workbook.py
    python scripts/build_visual_workbook.py --execute   # also run it and save outputs
"""
import argparse
import json
from pathlib import Path
from textwrap import dedent

OUT = Path(__file__).resolve().parents[1] / 'notebooks' / 'PaperGrader_Visual_Workbook.ipynb'
cells = []


def md(source):
    cells.append(dict(cell_type='markdown', metadata={}, source=dedent(source).strip() + '\n'))


def code(source, hide=False):
    meta = {'cellView': 'form'} if hide else {}
    cells.append(dict(cell_type='code', metadata=meta, execution_count=None, outputs=[],
                      source=dedent(source).strip() + '\n'))


# ---------------------------------------------------------------------------
md(r'''
# 📄 PaperGrader: a visual workbook

**Machine-assisted ranking and review of Model UN position papers**
EECE 490/690 · Machine Learning · AUBMUNC 2026 cohort

This workbook walks through the whole project in pictures: the data, the labels, the
models, how they were tested, and what the results allow us to claim. Each section names
the course chapter it draws on (C1–C7).

> **▶ To run it:** open in Google Colab and choose **Runtime → Run all**. It needs no
> uploads, no keys and no GPU, and the whole notebook finishes in about two minutes.

### How the workbook is organised

| Part | What it shows | Data |
| --- | --- | --- |
| **A. Results** | The real 2026 results: data funnel, sectioning, label reliability, model comparison, human benchmark, format rules, emblems, error analysis and the deployment decision | Aggregate numbers copied from the project's run reports. No paper text, names or grades. |
| **B. Methods lab** | Every method rebuilt live: grader-offset labels, committee-held-out ridge, leakage, nested tuning, permutation tests, committee bootstrap, PCA and clustering, a neural network, the human benchmark, panel replacement, top-*k* agreement and flag precision | A **simulated twin cohort**: 24 committees, 692 papers and 69 graders, tuned to match the real headline statistics |
| **C. Summary** | Scorecard, course map and limits | — |

The real papers and grades are private and never leave the AUBMUNC machine, so Part B
uses simulated data. The simulated cohort has the same structure as the real one, so each
method runs exactly as it does in the project code (`papergrader.py`, `baselines.py`,
`benchmark.py`, `grade.py`). Its numbers will be close to the real ones, but they are
**not** the real results. Part A holds those.
''')

md('## ⚙️ Setup')
code(r'''
#@title Imports, plotting style and helpers (run me first)
import warnings, math, re, time
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from scipy import stats
from scipy.stats import spearmanr, rankdata, norm
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import GroupKFold, KFold
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from IPython.display import display, Markdown, HTML

try:
    import google.colab  # noqa: F401
    IN_COLAB = True
except ImportError:
    IN_COLAB = False

# One validated palette for the whole notebook. Colour follows the entity, never its rank.
BLUE, ORANGE, AQUA, YELLOW = '#2a78d6', '#eb6834', '#1baf7a', '#eda100'
MAGENTA, GREEN, VIOLET, RED = '#e87ba4', '#008300', '#6250d6', '#e34948'
INK, INK2, MUTED, GRID, SURFACE = '#0b0b0b', '#52514e', '#8a8984', '#e4e3df', '#fcfcfb'
MODEL, HUMAN, ALT = BLUE, ORANGE, AQUA          # fixed roles used in every chart
SEQ = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95', '#0d366b']

mpl.rcParams.update({
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
    'figure.dpi': 110, 'font.size': 10.5, 'axes.titlesize': 12.5, 'axes.titleweight': 'bold',
    'axes.titlelocation': 'left', 'axes.titlepad': 24, 'axes.labelcolor': INK2,
    'axes.edgecolor': GRID, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8, 'axes.axisbelow': True,
    'xtick.color': INK2, 'ytick.color': INK2, 'xtick.major.size': 0, 'ytick.major.size': 0,
    'legend.frameon': False, 'lines.linewidth': 2, 'text.color': INK,
    'axes.prop_cycle': mpl.cycler(color=[BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]),
})

def subtitle(ax, text):
    """Grey one-line explanation under a chart title."""
    ax.text(0, 1.012, text, transform=ax.transAxes, color=INK2, fontsize=9.5, va='bottom')

def forest(ax, labels, est, lo, hi, color=BLUE, zero=0.0, fmt='{:+.3f}'):
    """Point estimate with 95% interval per row, plus a reference line."""
    y = np.arange(len(labels))[::-1]
    ax.axvline(zero, color=MUTED, lw=1, ls='--', zorder=1)
    for yi, e, l, h, c in zip(y, est, lo, hi, np.broadcast_to(np.array(color, dtype=object), len(est))):
        ax.plot([l, h], [yi, yi], color=c, lw=2.2, solid_capstyle='round', zorder=2)
        ax.scatter([e], [yi], s=70, color=c, edgecolor=SURFACE, linewidth=2, zorder=3)
        ax.text(e, yi + 0.14, fmt.format(e), va='bottom', ha='center', fontsize=9, color=INK2)
    ax.set_yticks(y, labels); ax.grid(axis='y', visible=False); ax.set_ylim(-0.6, len(labels) - 0.35)

def stat_tiles(items, title=None):
    """A row of headline numbers rendered as HTML tiles."""
    tiles = ''.join(
        f"<div style='flex:1;min-width:120px;padding:14px 16px;border-radius:10px;"
        f"background:#f3f2ee;border-left:4px solid {c}'>"
        f"<div style='font-size:26px;font-weight:700;color:#0b0b0b'>{v}</div>"
        f"<div style='font-size:12px;color:#52514e'>{k}</div></div>"
        for k, v, c in items)
    head = f"<div style='font-weight:700;margin:4px 0 8px'>{title}</div>" if title else ''
    display(HTML(f"{head}<div style='display:flex;gap:10px;flex-wrap:wrap'>{tiles}</div>"))

def committee_spearman(truth, pred, groups, minimum=3):
    """Mean of per-committee Spearman correlations, and the per-committee values."""
    out = {}
    for g in np.unique(groups):
        m = groups == g
        if m.sum() >= minimum and np.std(truth[m]) > 0 and np.std(pred[m]) > 0:
            out[g] = spearmanr(truth[m], pred[m])[0]
    s = pd.Series(out)
    return s.mean(), s

def center(a, g):
    """Subtract each committee's mean (features or labels)."""
    a = np.asarray(a, float).copy()
    for k in np.unique(g): a[g == k] -= a[g == k].mean(0)
    return a

def committee_bootstrap(values, reps=4000, seed=0):
    """95% interval for the mean of per-committee values, resampling whole committees."""
    v = np.asarray(values, float); rng = np.random.default_rng(seed)
    means = v[rng.integers(0, len(v), (reps, len(v)))].mean(1)
    return np.percentile(means, [2.5, 97.5]), means

print('Ready.', 'Running in Colab' if IN_COLAB else 'Running locally',
      '| numpy', np.__version__, '| pandas', pd.__version__, '| matplotlib', mpl.__version__)
''', hide=True)

# ---------------------------------------------------------------------------
md(r'''
# Part A · Results from the real 2026 cohort

## A1 · The problem, and the question we chose · *C1 Machine Learning in the Real World*

At a Model UN conference, two to four chairs grade every position paper on a five-part
rubric: **introduction (15), national position (20), international action (20), proposed
resolutions (40) and format (5)**. That is a lot of reading, and graders often disagree.
In 2026, one paper in ten had graders **28 or more points apart**.

C1 asks us to frame a learning problem around a real decision rather than a metric. The
decision here is narrow and testable:

> **Can a model replace the *third* human grade on a paper, while sending the papers it is
> unsure about, or that graders disagree on, back to a person?**

The model never assigns an absolute grade, and it never compares papers across committees.
It **ranks papers within one committee** and raises flags for a human to check.
''')

code(r'''
#@title Headline numbers
stat_tiles([('position papers', '692', BLUE), ('human grades', '1,961', ORANGE),
            ('graders', '69', AQUA), ('committees', '24', YELLOW),
            ('automated tests', '107', VIOLET)], 'The 2026 AUBMUNC cohort')
''', hide=True)

code(r'''
#@title The pipeline, end to end
fig, ax = plt.subplots(figsize=(13, 4.6)); ax.set_xlim(0, 13); ax.set_ylim(0, 4.6); ax.axis('off')
def box(x, y, w, h, text, color, sub=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12',
                                fc=color + '22', ec=color, lw=1.6))
    ax.text(x + w/2, y + h/2 + (0.13 if sub else 0), text, ha='center', va='center', fontsize=10, fontweight='bold')
    if sub: ax.text(x + w/2, y + h/2 - 0.2, sub, ha='center', va='center', fontsize=8, color=INK2)
def arrow(x1, y1, x2, y2):
    ax.annotate('', (x2, y2), (x1, y1), arrowprops=dict(arrowstyle='-|>', color=MUTED, lw=1.4))
box(0.1, 3.2, 1.8, 0.9, 'Word + PDF', INK2, '692 papers')
box(2.3, 3.2, 1.8, 0.9, 'Extract text', BLUE, 'OCR fallback')
box(4.5, 3.2, 1.8, 0.9, 'Redact PII', BLUE, 'names · IDs · email')
box(6.7, 3.2, 1.9, 0.9, 'Split sections', BLUE, 'intro→nat→intl→res')
box(9.0, 3.2, 1.9, 0.9, 'Human review', YELLOW, 'local web app')
box(0.1, 1.6, 1.8, 0.9, 'Raw grades', INK2, '1,961 rows')
box(2.3, 1.6, 3.0, 0.9, 'Grader-offset labels', ORANGE, 'quality + grader offset')
box(6.7, 1.6, 1.9, 0.9, 'Features', BLUE, 'text features + MiniLM')
box(9.0, 1.6, 1.9, 0.9, 'Ridge model', BLUE, 'committee-held-out')
box(0.1, 0.1, 3.0, 0.9, 'Format rules + emblem', AQUA, 'Word/PDF rules · CLIP')
box(11.2, 0.85, 1.7, 1.2, 'grade.py', VIOLET, 'ranks · grades\n· flags')
for a in [(1.9, 3.65, 2.3, 3.65), (4.1, 3.65, 4.5, 3.65), (6.3, 3.65, 6.7, 3.65), (8.6, 3.65, 9.0, 3.65),
          (1.9, 2.05, 2.3, 2.05), (9.95, 3.2, 7.65, 2.5), (8.6, 2.05, 9.0, 2.05),
          (10.9, 2.05, 11.2, 1.65), (3.1, 0.55, 11.2, 1.1)]:
    arrow(*a)
ax.annotate('', (9.95, 1.6), (3.8, 1.6), arrowprops=dict(arrowstyle='-|>', color=MUTED, lw=1.4,
            connectionstyle='arc3,rad=0.18'))
ax.text(6.9, 1.12, 'labels = training targets', fontsize=8, color=INK2, ha='center')
ax.set_title('From submitted files to a committee report')
plt.show()
''', hide=True)

md(r'''
## A2 · Building the dataset · *C2 Preparing Data*

C2 stresses that data preparation is most of the work and that every exclusion should be
recorded. Each stage below kept a written reason for every paper it dropped. Text
extraction and "ready for training" were kept apart: a paper only became training-ready
after a person approved its privacy, sections and text against fingerprints of the exact
version they checked.
''')

code(r'''
#@title Data funnel and sectioning quality
funnel = pd.Series({'Submitted papers': 843, 'With a PDF': 819, 'Selected (≥2 usable grades)': 700,
                    'Verified Word + PDF': 692, 'Section-cleared (modelling set)': 683,
                    'Fully human-approved': 28})
fig, axes = plt.subplots(1, 3, figsize=(15, 4.4), gridspec_kw={'width_ratios': [1.35, 1, 1]})
ax = axes[0]
ax.barh(funnel.index[::-1], funnel.values[::-1], color=[YELLOW] + [BLUE]*5, height=0.62)
for i, v in enumerate(funnel.values[::-1]):
    ax.text(v + 10, i, f'{v:,}', va='center', fontsize=9.5, color=INK2)
ax.set_xlim(0, 980); ax.grid(axis='y', visible=False)
ax.set_title('Data funnel'); subtitle(ax, 'Each step records why papers left')

ax = axes[1]
methods = pd.Series({'Four paragraphs': 630, 'Wording + order cues': 61, 'Saved manual split': 1})
sources = pd.Series({'Heading found': 633, 'Citation pattern': 44, 'Manual': 1, 'Unresolved': 14})
ax.barh(methods.index[::-1], methods.values[::-1], color=BLUE, height=0.55)
for i, v in enumerate(methods.values[::-1]): ax.text(v + 8, i, str(v), va='center', fontsize=9.5, color=INK2)
ax.set_xlim(0, 760); ax.grid(axis='y', visible=False)
ax.set_title('How sections were split'); subtitle(ax, '692 papers, snapshot of 24 Oct')

ax = axes[2]
steps = ['First splitter', 'Learned from\n16 corrections', 'Swap-rule fix']
human = [1/16, 12/16, 14/16]; gem = [49/73, 65/73, 98/107]
x = np.arange(3)
ax.plot(x, np.array(human)*100, marker='o', ms=8, color=HUMAN, label='matches human corrections')
ax.plot(x, np.array(gem)*100, marker='o', ms=8, color=MODEL, label='matches independent Gemini split')
for xi, h, g in zip(x, human, gem):
    ax.text(xi + 0.08, h*100 - 2, f'{h:.0%}', ha='left', va='top', fontsize=9, color=HUMAN)
    ax.text(xi, g*100 + 4, f'{g:.0%}', ha='center', fontsize=9, color=MODEL)
ax.set_xticks(x, steps); ax.set_ylim(0, 110); ax.set_ylabel('% of checked papers'); ax.set_xlim(-0.3, 2.4)
ax.legend(loc='lower right', fontsize=8.5); ax.set_title('The splitter learned from reviews')
subtitle(ax, 'Random samples later matched Gemini on 77 of 80')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
**What this shows.** The rule-based splitter started poorly on the hard cases (1 of 16
human corrections). It got much better once it learned the patterns in those corrections:
sources without headings, header lines leaking into the body, and swapped national and
international paragraphs. Papers with unclear boundaries fell from 29 to 7. Only the
small "Needs manual check" queue (9 papers) was left out of the modelling set.

### Privacy by design
Names, eight-digit IDs, emails and phone numbers were redacted **locally**, files were
renamed to pseudonyms (`P0123`), and nothing was uploaded. The optional Gemini review saw
only numbered, redacted paragraphs, and the section text was always cut locally so the
LLM could never rewrite an author's words.
''')

# ---------------------------------------------------------------------------
md(r'''
## A3 · What is the label? Separating paper quality from grader leniency · *C2, C3*

Every grade is modelled as **paper quality + a constant grader offset**, fitted by least
squares within each committee:

$$ y_{pg} = \theta_p + \beta_g + \varepsilon_{pg}, \qquad \sum_{g \in \text{component}} \beta_g = 0 $$

The constraint makes the system identifiable inside each connected grading component.
The corrected quality is shrunk toward the component mean by $n/(n+1)$. Part B rebuilds
this on simulated grades.

Two checks matter. First, **are the labels stable?** Ranks under every alternative label
(no shrinkage, other priors, keeping all-zero rows, raw means) agree with the chosen labels
at Spearman **> 0.999**. Second, **how much do humans agree?** Each grader's ranking was
compared with the mean of at least two *other* graders of the same papers.
''')

code(r'''
#@title How much do human graders agree? (real, 1,668 assessments, 19 committees)
crit = ['Total', 'Resolutions', 'National', 'International', 'Introduction', 'Format']
human_rho = np.array([0.607, 0.570, 0.490, 0.464, 0.351, 0.300])
fig, axes = plt.subplots(1, 2, figsize=(14, 4.2), gridspec_kw={'width_ratios': [1.5, 1]})
ax = axes[0]
bars = ax.barh(crit[::-1], human_rho[::-1], color=HUMAN, height=0.58)
ax.errorbar([0.607], [5], xerr=[[0.607-0.563], [0.654-0.607]], fmt='none', ecolor=INK, capsize=4, lw=1.4)
for i, v in enumerate(human_rho[::-1]): ax.text((0.654 if i == 5 else v) + 0.012, i, f'{v:.3f}', va='center', fontsize=9.5, color=INK2)
ax.set_xlim(0, 0.8); ax.set_xlabel('Mean within-committee Spearman: one grader vs the others')
ax.grid(axis='y', visible=False); ax.set_title('Humans agree least on introduction and format')
subtitle(ax, 'Black bar: 95% committee-bootstrap interval for the total (0.563 to 0.654)')

ax = axes[1]
ax.bar(['Each grader\nseparately', 'All graders\npooled'], [0.607, 0.367], color=[HUMAN, MUTED], width=0.55)
for i, v in enumerate([0.607, 0.367]): ax.text(i, v + 0.015, f'{v:.3f}', ha='center', color=INK2)
ax.set_ylim(0, 0.75); ax.set_ylabel('Spearman, total score'); ax.grid(axis='x', visible=False)
ax.set_title('Why per-grader correlation matters'); subtitle(ax, 'Pooling mixes harsh and lenient graders')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
**Reading the chart.** One human's ranking of the total agrees with their colleagues at
about **0.61**. That is the bar the model has to clear. On introduction (0.35) and format
(0.30), humans barely agree with each other, so no model can be judged precisely there.
Pooling all graders together drops agreement to 0.37 because strictness differences look
like disagreement. That is why every correlation in this project is computed **within**
a grader or a committee.
''')

# ---------------------------------------------------------------------------
md(r'''
## A4 · Which model? A fair comparison · *C4 Supervised Learning, C6 Tuning and Testing*

All numbers are **committee-held-out**. Whole committees are held out, the ridge penalty
is chosen by inner validation on the training committees only, and the split is repeated
10 times over 5 folds. Agreement is the mean within-committee Spearman between predictions
and grader-corrected labels.

### The 15 text features

Counts and ratios measured on the four body sections (introduction, national,
international, resolutions). The names are the exact names in `baselines.py`.

| # | Feature | What it measures |
| ---: | --- | --- |
| 1 | `words_introduction` | Words in the introduction |
| 2 | `words_national` | Words in the national-position section |
| 3 | `words_international` | Words in the international-action section |
| 4 | `words_resolutions` | Words in the proposed-resolutions section |
| 5 | `word_count` | Total words across the four body sections |
| 6 | `sentence_count` | Sentences in the body (runs of `.` `!` `?`) |
| 7 | `mean_word_length` | Average letters per word |
| 8 | `lexical_diversity` | Different words (ignoring capitals) ÷ √(total words): varied vocabulary, less tied to length |
| 9 | `digit_count` | Digit characters in the body: dates, statistics, resolution numbers |
| 10 | `treaty_mentions` | *treaty, convention, protocol, agreement*, or *resolution* + a number |
| 11 | `un_body_mentions` | *United Nations, UN*, UNSC, UNGA, UNHRC, UNODC, UNICEF, UNESCO, WHO, ILO, IMF, *World Bank* |
| 12 | `proposal_mentions` | Proposal wording in the resolutions only: *propose, recommend, urge, call upon, establish, create, implement* |
| 13 | `reference_word_count` | Words in the reference list |
| 14 | `reference_url_count` | Web addresses in the reference list |
| 15 | `reference_entries` | Non-empty lines in the reference list, a rough count of sources |

Features 1–9 describe length and style, 10–12 count signs of specific, well-sourced
content, and 13–15 describe the bibliography. One quirk: feature 11 also counts the
ordinary word *who*, because WHO is in the pattern and capitals are ignored.

### The other two inputs

| Input | What it contains |
| --- | --- |
| **Sentence embeddings** (tested, not deployed) | `all-MiniLM-L6-v2` applied to each of the four sections: 4 × 384 = 1,536 numbers. Chunked under 256 tokens, token-weighted mean pooling, scaled to length 1 |
| **Format checks** (a separate rule-based score) | 15 pass/fail checks on the Word and PDF files, listed in section A6 |

The full reference is `docs/FEATURES.md` in the repository.
''')

code(r'''
#@title Total-score model comparison (real)
models = pd.DataFrame({
    'model': ['Paper length', 'MiniLM embeddings', 'Boosted trees\n(text features)', 'Ridge, text features\n(deployed)', 'Embeddings +\ntext features'],
    'rho':   [0.523, 0.623, 0.639, 0.648, 0.664]})
colors = [MUTED, ALT, ALT, MODEL, ALT]
fig, axes = plt.subplots(1, 2, figsize=(14, 4.4), gridspec_kw={'width_ratios': [1.25, 1]})
ax = axes[0]
ax.barh(models.model, models.rho, color=colors, height=0.6)
ax.errorbar([0.648], [3], xerr=[[0.648-0.602], [0.692-0.648]], fmt='none', ecolor=INK, capsize=4, lw=1.4)
for i, v in enumerate(models.rho): ax.text(0.405, i, f'{v:.3f}', va='center', fontsize=9.5, color=SURFACE, fontweight='bold')
ax.axvline(0.607, color=HUMAN, ls='--', lw=1.5); ax.text(0.609, -0.55, 'one human grader 0.607', color=HUMAN, fontsize=9)
ax.set_xlim(0.4, 0.75); ax.grid(axis='y', visible=False)
ax.set_xlabel('Mean within-committee Spearman (total)')
ax.set_title('Simple features already carry the signal')
subtitle(ax, 'Permutation test: beyond all 1,000 within-committee shuffles (p = 0.001)')

ax = axes[1]
labels = ['Embeddings + text features\nvs ridge', 'Boosted trees\nvs ridge']
forest(ax, labels, [0.0165, -0.009], [-0.0272, -0.027], [0.0595, 0.010], color=[ALT, ALT])
ax.set_xlabel('Paired difference in Spearman (95% committee bootstrap)')
ax.set_title('Neither alternative is reliably better'); subtitle(ax, 'Both intervals include zero, so the simpler ridge stays')
plt.tight_layout(); plt.show()
''', hide=True)

code(r'''
#@title By criterion: ridge, boosted trees, reused total and own-section embeddings (real)
crit5 = ['Introduction', 'National', 'International', 'Resolutions', 'Format', 'Total']
tab = pd.DataFrame({'Ridge': [0.409, 0.516, 0.506, 0.681, 0.384, 0.648],
                    'Boosted trees': [0.427, 0.495, 0.499, 0.672, 0.363, 0.639],
                    'Reused total': [0.349, 0.479, 0.469, 0.652, 0.390, 0.648],
                    'One human': [0.351, 0.490, 0.464, 0.570, 0.300, 0.607]}, index=crit5)
fig, ax = plt.subplots(figsize=(14, 4.4))
w = 0.2; x = np.arange(len(crit5))
for i, (col, c) in enumerate(zip(tab.columns, [MODEL, ALT, YELLOW, HUMAN])):
    ax.bar(x + (i - 1.5) * w, tab[col], width=w - 0.02, color=c, label=col)
ax.set_xticks(x, crit5); ax.set_ylim(0, 0.8); ax.grid(axis='x', visible=False)
ax.set_ylabel('Mean within-committee Spearman'); ax.legend(ncol=4, loc='upper left')
ax.set_title('Resolutions are easiest to rank; introduction and format are hardest')
subtitle(ax, 'The reused total comes close everywhere: graders\' criterion marks mostly follow their overall view')
plt.tight_layout(); plt.show()
display(tab.style.format('{:.3f}').background_gradient(cmap='Blues', axis=None))
''', hide=True)

md(r'''
**What we learned.**
- Boosted trees never beat ridge. With only 683 labelled papers, the extra flexibility of
  trees buys variance, not accuracy (the bias–variance trade-off from C4).
- The **reused total** (predicting every criterion from the total) is almost as good.
  Separate criterion models add only 0.03 to 0.06, and that gain is reliable only for
  resolutions. The criterion labels are noisy, as C4.1 warns.
- Restricting each criterion to **its own section's embedding** did not help (for example
  introduction 0.409 → 0.375, resolutions 0.681 → 0.686, all intervals include zero).
- The final model trained on all papers scores 0.667 on its own training data against
  0.648 held out, so it barely overfits. **0.648 is the number to quote.**
''')

# ---------------------------------------------------------------------------
md(r'''
## A5 · Would you trust this model? Model vs a human grader · *C4.1*

C4.1 asks three questions: does it beat a baseline, which errors matter, and is there
evidence on new data? The fairest baseline here is **the human it would replace**. For every
held-out grade with at least two other graders, the held-out human and the model are scored
against the same reference: the mean of those other graders.
''')

code(r'''
#@title Model vs one human, judged by the same peer graders (real, 19 committees)
bench = pd.DataFrame({
    'criterion': ['Introduction', 'National', 'International', 'Resolutions', 'Format', 'Total'],
    'human': [0.351, 0.490, 0.464, 0.570, 0.300, 0.607],
    'hand': [0.395, 0.484, 0.466, 0.654, 0.349, 0.626],
    'hand_lo': [-0.026, -0.061, -0.081, 0.033, -0.055, -0.025], 'hand_hi': [0.110, 0.045, 0.081, 0.133, 0.141, 0.066],
    'comb': [0.376, 0.474, 0.480, 0.696, 0.273, 0.665],
    'comb_lo': [-0.074, -0.091, -0.034, 0.070, -0.131, 0.006], 'comb_hi': [0.129, 0.050, 0.068, 0.185, 0.078, 0.111]})
fig, axes = plt.subplots(1, 2, figsize=(15, 4.8))
ax = axes[0]; x = np.arange(6); w = 0.27
ax.bar(x - w, bench.human, w - 0.02, color=HUMAN, label='One human')
ax.bar(x, bench.hand, w - 0.02, color=MODEL, label='Text-feature model (deployed)')
ax.bar(x + w, bench.comb, w - 0.02, color=ALT, label='Embeddings + text features')
ax.set_xticks(x, bench.criterion, rotation=0); ax.set_ylim(0, 0.85); ax.legend(loc='upper left', fontsize=9)
ax.grid(axis='x', visible=False); ax.set_ylabel('Spearman vs mean of other graders')
ax.set_title('The model ranks about as consistently as one grader')

ax = axes[1]
lab = [f'{c}' for c in bench.criterion]
yy = np.arange(6)[::-1]
ax.axvline(0, color=MUTED, ls='--', lw=1)
for off, col, lo, hi, c, name in [(0.16, 'hand', 'hand_lo', 'hand_hi', MODEL, 'Text features'),
                                   (-0.16, 'comb', 'comb_lo', 'comb_hi', ALT, 'Emb. + text features')]:
    d = bench[col] - bench.human
    ax.hlines(yy + off, bench[lo], bench[hi], color=c, lw=2.2)
    ax.scatter(d, yy + off, color=c, s=55, edgecolor=SURFACE, lw=1.5, zorder=3, label=name)
ax.set_yticks(yy, lab); ax.grid(axis='y', visible=False); ax.legend(loc='lower right', fontsize=9)
ax.set_xlabel('Model minus human (95% committee-bootstrap interval)')
ax.set_title('Only resolutions is clearly better than a human')
plt.tight_layout(); plt.show()
''', hide=True)

code(r'''
#@title Panel replacement: swap one of the panel's graders for the model (real, 3,420 comparisons)
fig, axes = plt.subplots(1, 2, figsize=(15, 3.9), gridspec_kw={'width_ratios': [1.2, 1]})
ax = axes[0]
forest(ax, ['Total · text features', 'Total · emb. + text features',
            'Resolutions · text features', 'Resolutions · emb. + text features'],
       [-0.005, 0.011, 0.022, 0.037], [-0.026, -0.011, 0.001, 0.018], [0.017, 0.033, 0.045, 0.057],
       color=[MODEL, ALT, MODEL, ALT])
ax.axvspan(-0.05, -0.03, color=RED, alpha=0.07); ax.text(-0.04, -0.5, 'losses\nruled out', fontsize=8.5, color=RED, ha='center')
ax.set_xlim(-0.055, 0.075)
ax.set_xlabel('Panel with model minus all-human panel (Spearman vs held-out grader)')
ax.set_title('Replacing a grader costs at most ≈0.03 in agreement')
ax = axes[1]
vals = [0.079, 0.074, 0.090]; names = ['Add a 2nd human', 'Add the text-feature\nmodel', 'Add emb. +\ntext features']
ax.bar(names, vals, color=[HUMAN, MODEL, ALT], width=0.55)
for i, v in enumerate(vals): ax.text(i, v + 0.003, f'+{v:.3f}', ha='center', color=INK2)
ax.set_ylim(0, 0.11); ax.grid(axis='x', visible=False); ax.set_ylabel('Gain in total-score agreement')
ax.set_title('Adding the model to one grader helps like a 2nd human')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
**The claim this supports, kept within the evidence:** inside a committee, the model can
stand in for one grader of a three-grader panel with little measurable loss. It is **not**
shown to grade better than people. Its targets are consensus labels averaged over several
graders, it is compared with one noisy grade, and it was chosen after exploratory runs on
the same committees. An untouched next-cohort test is planned (section A8).
''')

# ---------------------------------------------------------------------------
md(r'''
## A6 · Format rules and coat-of-arms matching · *C4, C5, C7*

Format is scored with **fixed rules** read from the Word and PDF files, not learned from
text. Each failed rule costs a penalty, fitted by non-negative least squares to how
graders actually marked format within committees.

The emblem check uses **CLIP ViT-B/32** (C7). Each paper's top-right emblem is embedded,
and its nearest neighbour among other papers' emblems and 198 Wikidata reference arms
(C5, similarity search) is checked against the country in the header.

**The 15 format checks** (from the AUBMUNC 2026 guide): `body_on_first_page` (four sections
end on page 1), `references_after_body` (references start on a later page),
`times_new_roman`, `size_12`, `single_spacing`, `blank_line_between_paragraphs`,
`one_inch_margins`, `justified` (the font, size and justified checks need at least 90% of
the body text to comply), `header_fields` (country or role, committee, topic and delegate ID labels),
`image_top_right` (an emblem in the top-right corner), `untitled_sections` (no "Introduction"
style titles), `endnotes` (at least four markers), `references_label`, `min_sources` (at
least eight entries) and `third_person` (no *we / our / my / me / us*).
''')

code(r'''
#@title Format penalties and emblem matching (real)
fig, axes = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw={'width_ratios': [1.25, 1, 1]})
ax = axes[0]
pen = pd.Series({'Section titles used': 0.61, 'Not Times New Roman': 0.46, 'No emblem': 0.37, 'Not size 12': 0.31,
                 'Each of: not justified, body past p.1,\nno endnotes, header, < 8 sources': 0.17})
yy = np.arange(len(pen))[::-1]
ax.barh(yy, pen.values, color=[MODEL]*4 + [MODEL + '88'], height=0.55)
for yi, (k, v) in zip(yy, pen.items()):
    ax.text(v + 0.01, yi, '−0.15 to −0.19' if k.startswith('Each') else f'−{v:.2f}', va='center', color=INK2, fontsize=9.5)
ax.set_yticks(yy, pen.index); ax.set_xlim(0, 0.75); ax.grid(axis='y', visible=False); ax.set_xlabel('Points deducted (of 5)')
ax.set_title('What graders actually penalised'); subtitle(ax, 'Margins, blank lines, third person: no detectable deduction')

ax = axes[1]
meth = pd.Series({'Name prompt\n(top-1)': 57, 'Name prompt\n(top-5)': 80, 'Image nearest\nneighbour': 96})
ax.bar(meth.index, meth.values, color=[MUTED, MUTED, MODEL], width=0.55)
for i, v in enumerate(meth.values): ax.text(i, v + 1.5, f'{v}%', ha='center', color=INK2)
ax.set_ylim(0, 110); ax.grid(axis='x', visible=False); ax.set_ylabel('% emblems matched to own country')
ax.set_title('Compare images, not names'); subtitle(ax, 'CLIP zero-shot by name is too unreliable to score')

ax = axes[2]
parts = pd.Series({'Matched its country': 601, 'Flagged for review': 22, 'No reference image': 27, 'No country label': 15})
yy = np.arange(len(parts))[::-1]
ax.barh(yy, parts.values, color=[MODEL, ORANGE, MUTED, MUTED], height=0.55)
for yi, v in zip(yy, parts.values): ax.text(v + 8, yi, str(v), va='center', color=INK2, fontsize=9.5)
ax.set_yticks(yy, parts.index); ax.set_xlim(0, 720); ax.grid(axis='y', visible=False); ax.set_xlabel('Papers')
ax.set_title('Emblem check, 665 papers'); subtitle(ax, 'Of 22 flags: 4 clearly wrong · 3 historical · 1 bad crop · 14 valid variants')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
The four clear errors include **Spain's arms on a Portugal paper** and **South Sudan's
emblem on a Sudan paper**. Wrong emblems are rare, so the check is a review flag rather
than an automatic deduction. Held out by committee, the fitted format rules reach
Spearman 0.347 with human format marks, about the same as paper length alone (0.347).
Graders' format marks partly reflect how complete a paper looks, not only the guide's
rules.
''')

# ---------------------------------------------------------------------------
md(r'''
## A7 · Where does the model go wrong? · *C4.1, C6*

A paper's residual is its corrected label minus the model's held-out prediction, both
centred within committee. Positive means the model **under-rates** the paper. Intervals
resample whole committees.
''')

code(r'''
#@title Subgroup residuals and committee spread (real)
fig, axes = plt.subplots(1, 2, figsize=(15, 4.2), gridspec_kw={'width_ratios': [1, 1.15]})
ax = axes[0]
forest(ax, ['P5 delegations (71 papers)'], [1.6], [0.4], [2.8], color=[RED], fmt='{:+.1f} pts')
ax.scatter([3.0, 3.0], [-1, -2], color=MUTED, s=60, zorder=3)
ax.text(3.0, -0.85, '  split by cues (17): ≈ +3, interval includes 0', fontsize=8.5, color=INK2)
ax.text(3.0, -1.85, '  split after review (18): ≈ +3, interval includes 0', fontsize=8.5, color=INK2)
ax.set_yticks([0, -1, -2], ['P5 delegations', 'Cue-split papers', 'Reviewed splits'])
ax.set_ylim(-2.6, 0.7); ax.set_xlim(-1, 7); ax.set_xlabel('Mean residual (points, + = model under-rates)')
ax.set_title('Only one subgroup gap excludes zero')
subtitle(ax, 'No detectable bias by length, number of grades or grader disagreement')

ax = axes[1]
lo, hi = 0.46, 0.84
ax.hlines(0, lo, hi, color=MODEL, lw=6, alpha=0.25)
for v, lab, c in [(0.46, 'Sixth Committee,\nECOSOC 0.46', INK2), (0.84, 'IMO, First\nCommittee 0.84', INK2),
                  (0.63, 'special committees\nmean 0.63', ALT), (0.66, 'standard committees\nmean 0.66', MODEL)]:
    ax.scatter([v], [0], s=110, color=c if c != INK2 else MODEL, edgecolor=SURFACE, lw=2, zorder=3)
    ax.text(v, 0.12 if lab.startswith(('Sixth', 'IMO', 'stand')) else -0.2, lab, ha='center', fontsize=8.5, color=INK2)
ax.set_ylim(-0.45, 0.45); ax.set_xlim(0.38, 0.92); ax.set_yticks([])
ax.set_xlabel('Within-committee Spearman (24 committees)')
ax.set_title('Agreement varies a lot between committees')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
- **P5 papers** are under-rated by about 1.6 points. This could be quality the features miss
  (P5 seats often go to experienced delegates) or grader favour toward major powers. With
  about thirteen subgroups tested, one interval missing zero could be chance, so it has to
  be rechecked on the next cohort.
- **The largest errors** are papers graders marked 20 to 33 points below their committee
  that the model rated about average. In four of the five largest, a grader gave 0 for a
  whole criterion: a content problem that length and citation counts cannot see.
- **Committee leniency cannot be learned from text.** Committee-average labels vary with
  an SD of 8.1 points, but text-predicted averages vary by 1.8 and are unrelated (Spearman
  0.02, permutation p = 0.92). That is why the model only ranks within a committee.
''')

# ---------------------------------------------------------------------------
md(r'''
## A8 · The decision: what is it worth, and how to test it · *C1, C4.1, C6*

Replacing the third grader on the 549 papers that have three or more grades saves
$549\,(1-f)$ grades, where $f$ is the share sent back to a human by the flags. In
chair-hours that is

$$ \text{hours saved} = \frac{549\,(1-f)\,t}{60} $$

where $t$ is the minutes a chair spends on one paper. **$t$ has not been measured yet**, so
the chart below explores it rather than claiming a number. In Colab the sliders are live.
''')

code(r'''
#@title Chair-hours saved (interactive in Colab)
def hours_plot(t=20, f=0.2):
    T = np.linspace(5, 40, 141); Fv = np.linspace(0, 0.6, 121)
    H = 549 * (1 - Fv[:, None]) * T[None, :] / 60
    fig, ax = plt.subplots(figsize=(8.5, 4.3))
    im = ax.contourf(T, Fv, H, levels=14, cmap=mpl.colors.LinearSegmentedColormap.from_list('b', SEQ))
    cs = ax.contour(T, Fv, H, levels=[50, 100, 150, 200, 250, 300], colors=SURFACE, linewidths=0.8)
    ax.clabel(cs, fmt='%d h', fontsize=8)
    ax.scatter([t], [f], s=120, color=ORANGE, edgecolor=SURFACE, lw=2, zorder=3)
    h = 549 * (1 - f) * t / 60
    ax.annotate(f'{h:.0f} chair-hours', (t, f), (8, 10), textcoords='offset points', fontweight='bold')
    ax.set_xlabel('t: minutes per paper per grader (TO MEASURE)'); ax.set_ylabel('f: share flagged back to a human')
    ax.set_title('Hours saved per conference'); ax.grid(False)
    plt.colorbar(im, ax=ax, label='chair-hours'); plt.show()
if IN_COLAB:
    from ipywidgets import interact, FloatSlider
    interact(hours_plot, t=FloatSlider(value=20, min=5, max=40, step=1, description='t (min)'),
             f=FloatSlider(value=0.2, min=0, max=0.6, step=0.02, description='f (flagged)'))
else:
    hours_plot()
''', hide=True)

code(r'''
#@title The pilot plan: success rules fixed before the next conference
plan = pd.DataFrame([
    ['Model vs held-out human, minus human vs human (total)', 'lower 95% bound > −0.05', 'non-inferiority'],
    ['Panel with model replacing one grader, minus all-human', 'lower 95% bound > −0.05', 'non-inferiority'],
    ['Top-k agreement, model vs single human', 'lower bound of difference > −0.10', 'awards matter most'],
    ['Flag precision', 'above base rate, interval excludes 0', 'flags must find real problems'],
    ['CPU inference time', '< 10 s per paper (95th percentile)', 'runs on a chair\'s laptop'],
    ['Subgroup gap (e.g. school type)', 'no group beyond ±0.5 SD of residuals', 'fairness'],
], columns=['Measure', 'Success if', 'Why'])
display(plan.style.hide(axis='index').set_properties(**{'text-align': 'left'}))
display(Markdown('**Stop rule:** if any rule fails, the model does not replace graders, and the failure is the reported result. '
                 'Stage 1 is *shadow mode*: chairs grade as usual, the frozen model scores in the background, and a few '
                 '**anchor papers** graded by every dais finally make cross-committee leniency measurable.'))
''', hide=True)

# ===========================================================================
md(r'''
# Part B · Methods lab: every step rebuilt live

Part B regenerates the project's methods on a **simulated twin cohort**. Change the seed
or any parameter and rerun to see how the conclusions hold up.

## B0 · The simulated cohort

Each simulated paper has a hidden quality $q \sim N(0,1)$. Its five criterion scores load
on $q$ plus criterion-specific variation, and its measurable text features (section lengths,
lexical diversity, treaty mentions…) are noisy functions of those scores. The simulation
uses 13 of the 15 real text features; it leaves out `reference_word_count` and
`reference_url_count`, the two reference-list size counts. Committees
differ in **topic**, which shifts some features, and in **leniency** (SD 8.1 points). Each
grader has a personal **offset** plus per-grade noise. The settings were tuned so that one
human agrees with peers at about 0.6 and length alone ranks at about 0.5, as in the real
data.
''')

code(r'''
#@title Simulator (edit SEED or the parameters and rerun)
CRITERIA = ['introduction', 'national', 'international', 'resolutions', 'format']
MAXIMA = np.array([15, 20, 20, 40, 5.])
FEATURES = ['words_introduction', 'words_national', 'words_international', 'words_resolutions',
            'word_count', 'sentence_count', 'mean_word_length', 'lexical_diversity', 'digit_count',
            'treaty_mentions', 'un_body_mentions', 'proposal_mentions', 'reference_entries']
SEED = 490

def simulate(seed=SEED, n_committees=24, n_papers=692, n_graders=69, grader_sd=4.0,
             noise_sd=9.0, impression_sd=7.0, leniency_sd=8.1):
    rng = np.random.default_rng(seed)
    w = rng.uniform(0.6, 1.6, n_committees)
    sizes = np.maximum(12, np.round(w / w.sum() * n_papers)).astype(int); sizes[-1] += n_papers - sizes.sum()
    panel = np.full(n_committees, 3); extra = n_graders - panel.sum()
    for i in rng.permutation(n_committees)[:abs(extra)]: panel[i] += np.sign(extra)
    comms = [f'C{i+1:02d}' for i in range(n_committees)]
    leniency = rng.normal(0, leniency_sd, n_committees); topic = rng.normal(0, 1, (n_committees, 3))
    papers, grades, gid, pid = [], [], 0, 0
    rho = np.array([.55, .7, .7, .85, .5]); spread = np.array([1.6, 2.2, 2.2, 4.8, 0.6])
    for c in range(n_committees):
        gs = [f'G{gid+k+1:02d}' for k in range(panel[c])]; offs = rng.normal(0, grader_sd, panel[c]); gid += panel[c]
        for _ in range(sizes[c]):
            pid += 1; p = f'P{pid:04d}'
            q = rng.normal(); z = rho * q + np.sqrt(1 - rho**2) * rng.normal(size=5)
            true = MAXIMA * 0.70 + z * spread
            sec = np.array([105, 120, 130, 165]) * np.exp(np.array([.12, .16, .16, .30]) * z[:4] + rng.normal(0, .42, 4))
            wc = sec.sum()
            row = dict(paper_id=p, committee=comms[c], quality=q,
                       words_introduction=sec[0], words_national=sec[1], words_international=sec[2], words_resolutions=sec[3],
                       word_count=wc, sentence_count=wc / rng.normal(23, 3),
                       mean_word_length=5.0 + .07*q + rng.normal(0, .18),
                       lexical_diversity=9.5 + .40*q + .4*topic[c, 0] + rng.normal(0, .7),
                       digit_count=rng.poisson(np.exp(2.6 + .2*q + .6*topic[c, 1])),
                       treaty_mentions=rng.poisson(np.exp(1.0 + .2*q + .5*topic[c, 2])),
                       un_body_mentions=rng.poisson(np.exp(1.3 + .25*q)),
                       proposal_mentions=rng.poisson(np.exp(1.4 + .3*z[3])),
                       reference_entries=rng.poisson(np.clip(8.5 + 1.5*q + rng.normal(0, 1.5), 1, None)))
            row.update({'true_' + k: v for k, v in zip(CRITERIA, true)}); row['true_total'] = true.sum()
            papers.append(row)
            n_g = panel[c] if (rng.random() > .12 or panel[c] == 2) else panel[c] - 1
            for k in sorted(rng.choice(panel[c], n_g, replace=False)):
                raw = true + MAXIMA/100 * (leniency[c] + offs[k] + rng.normal(0, impression_sd)) \
                      + rng.normal(0, 1, 5) * MAXIMA/100 * noise_sd * np.array([1.4, 1.1, 1.1, .8, 1.6])
                raw = np.clip(np.round(raw * [1, 1, 1, 1, 2]) / [1, 1, 1, 1, 2], 0, MAXIMA)
                g = dict(paper_id=p, committee=comms[c], grader_id=gs[k], true_offset=offs[k])
                g.update(dict(zip(CRITERIA, raw))); g['total'] = raw.sum(); grades.append(g)
    return pd.DataFrame(papers), pd.DataFrame(grades), pd.Series(leniency, index=comms)

papers, grades, leniency = simulate()
groups = papers.committee.values
stat_tiles([('papers', f'{len(papers)}', BLUE), ('grades', f'{len(grades):,}', ORANGE),
            ('graders', f'{grades.grader_id.nunique()}', AQUA), ('committees', f'{papers.committee.nunique()}', YELLOW),
            ('papers with 3+ grades', f'{(grades.groupby("paper_id").size() >= 3).sum()}', VIOLET)],
           'Simulated twin cohort (not real data)')
display(grades.head(6).style.format(precision=1).hide(axis='index'))
''', hide=True)

md(r'''
## B1 · Exploratory data analysis · *C3*

C3's first rule: look before you model. Three plots answer three questions. Do committees
grade on different levels? Do the criteria move together? How often do graders disagree?
''')

code(r'''
#@title Committee levels, criterion correlations and grader disagreement
fig = plt.figure(figsize=(16, 4.6)); gsp = fig.add_gridspec(1, 3, width_ratios=[1.6, 1, 1])
ax = fig.add_subplot(gsp[0])
order = grades.groupby('committee').total.median().sort_values().index
data = [grades.loc[grades.committee == c, 'total'] for c in order]
bp = ax.boxplot(data, patch_artist=True, widths=0.6, showfliers=False,
                medianprops=dict(color=INK, lw=1.5), whiskerprops=dict(color=MUTED), capprops=dict(color=MUTED))
for b in bp['boxes']: b.set(facecolor=BLUE + '33', edgecolor=BLUE)
ax.set_xticks(range(1, len(order) + 1), order, rotation=90, fontsize=8)
ax.set_ylabel('Raw total grade'); ax.set_title('Committees grade on different levels')
subtitle(ax, 'Leniency or stronger papers? Text alone cannot tell them apart')

ax = fig.add_subplot(gsp[1])
corr = grades[CRITERIA].corr()
im = ax.imshow(corr, cmap=mpl.colors.LinearSegmentedColormap.from_list('b', SEQ), vmin=0, vmax=1)
ax.set_xticks(range(5), [c[:5] for c in CRITERIA], rotation=45); ax.set_yticks(range(5), [c[:5] for c in CRITERIA])
for i in range(5):
    for j in range(5):
        ax.text(j, i, f'{corr.iloc[i, j]:.2f}', ha='center', va='center', fontsize=8.5,
                color=SURFACE if corr.iloc[i, j] > 0.6 else INK)
ax.grid(False); ax.set_title('Criteria move together'); subtitle(ax, 'One overall impression drives all five')

ax = fig.add_subplot(gsp[2])
gap = grades.groupby('paper_id').total.agg(lambda s: s.max() - s.min())
thr = gap.quantile(0.9)
ax.hist(gap, bins=30, color=ORANGE, edgecolor=SURFACE)
ax.axvline(thr, color=INK, ls='--', lw=1.4); ax.text(thr, ax.get_ylim()[1]*0.9, f'  top tenth ≥ {thr:.0f} pts', fontsize=9)
ax.set_xlabel('Max − min total across a paper\'s graders'); ax.set_title('Graders often disagree')
subtitle(ax, 'Real cohort: top tenth ≥ 28 points')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
## B2 · Grader-offset labels · *C2 Preparing Data*

This is `papergrader.fit_offsets`, rebuilt. For each committee we solve the least-squares
problem $y_{pg} = \theta_p + \beta_g$ with $\sum_g \beta_g = 0$, using the KKT system

$$ \begin{bmatrix} X^\top X & C^\top \\ C & 0 \end{bmatrix} \begin{bmatrix} \hat{w} \\ \lambda \end{bmatrix} = \begin{bmatrix} X^\top y \\ 0 \end{bmatrix} $$

where $X$ has one indicator column per paper and per grader and $C$ sums the grader
columns. Because we simulated the data, we can check the estimated offsets against the
true ones.
''')

code(r'''
#@title Fit paper quality + grader offsets in every committee
def fit_offsets(frame, value='total', prior=1.0):
    pids = sorted(frame.paper_id.unique()); gids = sorted(frame.grader_id.unique())
    pi = {p: i for i, p in enumerate(pids)}; gi = {g: len(pids) + i for i, g in enumerate(gids)}
    X = np.zeros((len(frame), len(pids) + len(gids)))
    X[np.arange(len(frame)), frame.paper_id.map(pi)] = 1
    X[np.arange(len(frame)), frame.grader_id.map(gi)] = 1
    C = np.zeros((1, X.shape[1])); C[0, len(pids):] = 1          # offsets sum to zero
    kkt = np.block([[X.T @ X, C.T], [C, np.zeros((1, 1))]])
    rhs = np.r_[X.T @ frame[value].values, 0.0]
    w = np.linalg.lstsq(kkt, rhs, rcond=None)[0][:X.shape[1]]
    theta = pd.Series(w[:len(pids)], index=pids); beta = pd.Series(w[len(pids):], index=gids)
    n = frame.groupby('paper_id').size().reindex(pids)
    shrunk = theta.mean() + n / (n + prior) * (theta - theta.mean())   # pseudo-count shrinkage
    return shrunk, beta

labels, offsets = {}, {}
for c, frame in grades.groupby('committee'):
    for col in CRITERIA + ['total']:
        th, be = fit_offsets(frame, col)
        labels.setdefault(col, []).append(th)
        if col == 'total': offsets.update(be.to_dict())
labels = pd.DataFrame({k: pd.concat(v) for k, v in labels.items()}).reindex(papers.paper_id)
for col in CRITERIA + ['total']: papers['label_' + col] = labels[col].values
off = grades.drop_duplicates('grader_id').set_index('grader_id')[['committee', 'true_offset']]
off['estimated'] = pd.Series(offsets)
off['true_centred'] = off.true_offset - off.groupby('committee').true_offset.transform('mean')

raw_mean = grades.groupby('paper_id').total.mean().reindex(papers.paper_id).values
fig, axes = plt.subplots(1, 2, figsize=(14, 4.6))
ax = axes[0]
ax.scatter(off.true_centred, off.estimated, s=45, color=BLUE, edgecolor=SURFACE, lw=1)
lim = np.abs(off[['true_centred', 'estimated']]).values.max() * 1.1
ax.plot([-lim, lim], [-lim, lim], color=MUTED, ls='--', lw=1)
r = np.corrcoef(off.true_centred, off.estimated)[0, 1]
ax.set_xlabel('True grader offset (centred within committee)'); ax.set_ylabel('Estimated offset')
ax.set_title(f'Offsets recovered (r = {r:.2f})'); subtitle(ax, '69 graders; noise limits precision with ~30 papers each')
ax = axes[1]
n_by_paper = grades.groupby('paper_id').size().reindex(papers.paper_id).values
panel_size = grades.groupby('committee').grader_id.nunique().reindex(papers.committee).values
missing = n_by_paper < panel_size
truth_c = center(papers.true_total.values, groups)
err = {name: np.abs(center(v, groups) - truth_c) for name, v in [('Raw mean', raw_mean), ('Offset-corrected', papers.label_total.values)]}
x = np.arange(2); w = 0.36
for i, (name, c) in enumerate([('Raw mean', MUTED), ('Offset-corrected', MODEL)]):
    v = [err[name][~missing].mean(), err[name][missing].mean()]
    ax.bar(x + (i - 0.5) * w, v, w - 0.03, color=c, label=name)
    for xi, vv in zip(x, v): ax.text(xi + (i - 0.5) * w, vv + 0.08, f'{vv:.2f}', ha='center', color=INK2)
ax.set_xticks(x, [f'Full panel ({(~missing).sum()} papers)', f'Missing a grader ({missing.sum()} papers)'])
ax.set_ylabel('Mean |label − true quality| (centred, points)'); ax.legend(loc='upper center', ncol=2)
ax.grid(axis='x', visible=False); ax.set_ylim(0, max(err['Raw mean'].mean() * 1.35, 1))
ax.set_title('Corrected labels sit closer to true quality')
subtitle(ax, 'Offset removal + shrinkage. Real data: ranks agree > 0.999 either way, so the gain is in level, not order')
plt.tight_layout(); plt.show()
''', hide=True)

code(r'''
#@title Why per-grader correlations: pooling hides agreement (the 0.607 vs 0.367 effect)
rows = []
for c, gc in grades.groupby('committee'):
    tot = gc.pivot(index='paper_id', columns='grader_id', values='total')
    for g in tot.columns:
        peers = tot.drop(columns=g)
        ok = tot[g].notna() & (peers.notna().sum(1) >= 2)
        for p in tot.index[ok]:
            rows.append((c, g, p, tot.at[p, g], peers.loc[p].mean()))
peer = pd.DataFrame(rows, columns=['committee', 'grader', 'paper', 'own', 'peer_mean'])
per_grader = peer.groupby(['committee', 'grader']).apply(lambda d: spearmanr(d.own, d.peer_mean)[0])
within = per_grader.groupby('committee').mean()
pooled = peer.assign(own_c=peer.own - peer.groupby('committee').own.transform('mean'),
                     peer_c=peer.peer_mean - peer.groupby('committee').peer_mean.transform('mean'))
fig, axes = plt.subplots(1, 2, figsize=(14, 4.4))
ax = axes[0]
c0 = within.index[0]; d0 = peer[peer.committee == c0]
for (g, d), col in zip(d0.groupby('grader'), [BLUE, ORANGE, AQUA, YELLOW]):
    ax.scatter(d.peer_mean, d.own, s=22, color=col, label=f'{g}: ρ = {spearmanr(d.own, d.peer_mean)[0]:.2f}')
ax.set_xlabel('Mean of the other graders'); ax.set_ylabel('This grader'); ax.legend(fontsize=9)
ax.set_title(f'Committee {c0}: each grader on their own level'); subtitle(ax, 'Strictness shifts a whole cloud up or down')
ax = axes[1]
pooled_r = spearmanr(pooled.own_c, pooled.peer_c)[0]
ax.bar(['Per grader,\nthen averaged', 'All grades\npooled'], [within.mean(), pooled_r], color=[HUMAN, MUTED], width=0.5)
for i, v in enumerate([within.mean(), pooled_r]): ax.text(i, v + 0.01, f'{v:.3f}', ha='center', color=INK2)
ax.set_ylim(0, 1); ax.grid(axis='x', visible=False); ax.set_title('Pooling graders lowers agreement')
subtitle(ax, 'Pooled after removing committee means; strictness gaps now count as disagreement')
plt.tight_layout(); plt.show()
human_peer = within.mean()
print(f'Simulated one-human agreement with peers: {human_peer:.3f}   (real cohort: 0.607)')
''', hide=True)

md(r'''
## B3 · Feature engineering, demonstrated on text · *C2*

These are the exact regular expressions from `baselines.py`, run on two short invented
paragraphs. The real features are computed per rubric section of each paper.
''')

code(r'''
#@title The text-feature extractor (verbatim regexes from baselines.py)
WORD_RE = re.compile(r"\b[^\W_]+(?:['’-][^\W_]+)*\b", re.UNICODE)
SENTENCE_RE = re.compile(r"[.!?]+(?:\s|$)")
TREATY_RE = re.compile(r"\b(?:treaty|treaties|convention|protocol|agreement|resolution\s+\d+)\b", re.I)
UN_RE = re.compile(r"\b(?:united nations|u\.?n\.?|unsc|unga|unhrc|unodc|unicef|unesco|who|ilo|imf|world bank)\b", re.I)
PROPOSAL_RE = re.compile(r"\b(?:propos(?:e|es|ed|al)|recommend(?:s|ed|ation)?|urge(?:s|d)?|call(?:s|ed)? upon|"
                         r"establish(?:es|ed|ing|ment)?|creat(?:e|es|ed|ing|ion)|implement(?:s|ed|ing|ation)?)\b", re.I)
def features(text):
    w = WORD_RE.findall(text)
    return {'words': len(w), 'sentences': len(SENTENCE_RE.findall(text)),
            'mean word length': round(sum(map(len, w)) / len(w), 2),
            'lexical diversity (root TTR)': round(len({t.casefold() for t in w}) / math.sqrt(len(w)), 2),
            'digits': sum(ch.isdigit() for ch in text), 'treaty mentions': len(TREATY_RE.findall(text)),
            'UN body mentions': len(UN_RE.findall(text)), 'proposal wording': len(PROPOSAL_RE.findall(text))}
weak = "We think water is important. Water is very important for people. We want more water for people."
strong = ("Building on the 1997 UN Watercourses Convention and UNGA resolution 64/292, the delegation proposes a "
          "regional monitoring body under UNESCO. It recommends that member states implement shared basin agreements "
          "and urges the World Bank to establish a financing window for 15 transboundary projects by 2030.")
display(pd.DataFrame({'Invented weak paragraph': features(weak), 'Invented strong paragraph': features(strong)}).T)
''', hide=True)

md(r'''
## B4 · The leakage trap: why whole committees are held out · *C6*

A random K-fold split puts papers from the **same committee** in both train and test. A
flexible model can then recognise a committee from its topic (text embeddings encode topic,
and each committee has one) and memorise its leniency. The score looks great and means
nothing for a new committee. Below, the same random forest is scored under both splits.
''')

code(r'''
#@title Random K-fold vs committee-held-out vs within-committee ranking
X = papers[FEATURES].values.astype(float)
# Text embeddings encode a paper's topic, and every committee has one topic. Mimic that with 8 noisy topic dims.
topic_vec = np.random.default_rng(21).normal(size=(papers.committee.nunique(), 8))
code_of = {c: i for i, c in enumerate(sorted(papers.committee.unique()))}
X_topic = np.c_[X, topic_vec[papers.committee.map(code_of)] + np.random.default_rng(22).normal(0, 0.5, (len(X), 8))]
y_raw = raw_mean  # uncorrected mean grade: contains committee leniency
def oof(model_fn, X, y, splitter, groups=None):
    pred = np.zeros(len(y))
    for tr, te in splitter.split(X, y, groups):
        pred[te] = model_fn().fit(X[tr], y[tr]).predict(X[te])
    return pred
rf = lambda: RandomForestRegressor(n_estimators=200, min_samples_leaf=3, n_jobs=-1, random_state=0)
p_random = oof(rf, X_topic, y_raw, KFold(5, shuffle=True, random_state=0))
p_group = oof(rf, X_topic, y_raw, GroupKFold(5), groups)
res = pd.DataFrame({
    'Random K-fold (leaky)': [spearmanr(p_random, y_raw)[0], committee_spearman(y_raw, p_random, groups)[0]],
    'Committee-held-out': [spearmanr(p_group, y_raw)[0], committee_spearman(y_raw, p_group, groups)[0]]},
    index=['Pooled Spearman (all papers)', 'Mean within-committee Spearman'])
fig, ax = plt.subplots(figsize=(10, 4))
x = np.arange(2); w = 0.36
for i, (col, c) in enumerate(zip(res.columns, [RED, BLUE])):
    ax.bar(x + (i - 0.5) * w, res[col], w - 0.03, color=c, label=col)
    for xi, v in zip(x, res[col]): ax.text(xi + (i - 0.5) * w, v + 0.01, f'{v:.2f}', ha='center', color=INK2)
ax.set_xticks(x, res.index); ax.set_ylim(0, 1); ax.legend(); ax.grid(axis='x', visible=False)
ax.set_title('Leaky splits flatter the model'); subtitle(ax, 'Only the right-hand pair estimates performance on a new committee')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
So the project (1) holds out whole committees, (2) **centres features and labels within
committee**, so leniency and topic cannot leak, and (3) reports **mean within-committee
Spearman**, the quantity a chair cares about.

## B5 · Model comparison with nested tuning · *C4, C6, C7*

Same protocol as `baselines.py`: 5 outer committee folds, repeated; the ridge penalty
$\alpha$ is chosen by **inner** committee-held-out validation on training committees
only; features are standardised on training data. We compare the committee-mean baseline,
length only, ridge, boosted trees and a small **neural network** (an MLP, C7).
''')

code(r'''
#@title Committee-held-out comparison (takes ~30-60 s)
Xc, yc = center(X, groups), center(papers.label_total.values, groups)
ALPHAS = [0.1, 1, 10, 100, 1000, 10000]

def choose_alpha(Xtr, ytr, gtr):
    scores = []
    for a in ALPHAS:
        pred = np.zeros(len(ytr))
        for itr, ite in GroupKFold(4).split(Xtr, ytr, gtr):
            m, s = Xtr[itr].mean(0), Xtr[itr].std(0) + 1e-12
            pred[ite] = Ridge(alpha=a).fit((Xtr[itr] - m) / s, ytr[itr]).predict((Xtr[ite] - m) / s)
        scores.append(committee_spearman(ytr, pred, gtr)[0])
    return ALPHAS[int(np.argmax(scores))], scores

def run_models(repeats=3, seed=0):
    preds = {k: np.zeros((repeats, len(yc))) for k in ['Committee mean', 'Length only', 'Ridge', 'Boosted trees', 'Neural net (MLP)']}
    chosen, inner_curves = [], []
    rng = np.random.default_rng(seed); uniq = np.unique(groups)
    for r in range(repeats):
        perm = dict(zip(uniq, rng.permutation(len(uniq)) % 5))
        fold = np.array([perm[g] for g in groups])
        for k in range(5):
            tr, te = fold != k, fold == k
            m, s = Xc[tr].mean(0), Xc[tr].std(0) + 1e-12
            Xtr, Xte = (Xc[tr] - m) / s, (Xc[te] - m) / s
            a, curve = choose_alpha(Xtr, yc[tr], groups[tr]); chosen.append(a); inner_curves.append(curve)
            preds['Committee mean'][r, te] = 0.0
            preds['Length only'][r, te] = Xc[te, FEATURES.index('word_count')]
            preds['Ridge'][r, te] = Ridge(alpha=a).fit(Xtr, yc[tr]).predict(Xte)
            preds['Boosted trees'][r, te] = GradientBoostingRegressor(n_estimators=150, max_depth=2, learning_rate=0.05,
                                                  subsample=0.8, random_state=r).fit(Xtr, yc[tr]).predict(Xte)
            preds['Neural net (MLP)'][r, te] = MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1.0, max_iter=3000, early_stopping=True,
                                                  random_state=r).fit(Xtr, yc[tr]).predict(Xte)
    return {k: v.mean(0) for k, v in preds.items()}, chosen, np.array(inner_curves)

t0 = time.time()
oof_preds, chosen_alphas, inner_curves = run_models()
truth = papers.label_total.values
per_comm = pd.DataFrame({k: committee_spearman(truth, v, groups)[1] for k, v in oof_preds.items() if k != 'Committee mean'})
summary = pd.DataFrame({'mean ρ': per_comm.mean(),
                        'low': [committee_bootstrap(per_comm[k])[0][0] for k in per_comm],
                        'high': [committee_bootstrap(per_comm[k])[0][1] for k in per_comm]})
summary.loc['Committee mean', ['mean ρ', 'low', 'high']] = np.nan
summary['RMSE'] = [np.sqrt(np.mean((center(oof_preds[k], groups) - yc) ** 2)) for k in summary.index]
summary.loc['Length only', 'RMSE'] = np.nan   # raw word counts are not on the grade scale
print(f'done in {time.time() - t0:.0f} s; chosen ridge penalties: {pd.Series(chosen_alphas).value_counts().to_dict()}')

fig, axes = plt.subplots(1, 2, figsize=(15, 4.6), gridspec_kw={'width_ratios': [1.2, 1]})
ax = axes[0]
order = ['Length only', 'Neural net (MLP)', 'Boosted trees', 'Ridge']
cols = {'Length only': MUTED, 'Neural net (MLP)': VIOLET, 'Boosted trees': ALT, 'Ridge': MODEL}
forest(ax, order, summary.loc[order, 'mean ρ'], summary.loc[order, 'low'], summary.loc[order, 'high'],
       color=[cols[k] for k in order], fmt='{:.3f}')
ax.axvline(human_peer, color=HUMAN, ls=':', lw=1.5); ax.text(human_peer, -0.5, ' one human', color=HUMAN, fontsize=9)
ax.set_xlabel('Mean within-committee Spearman, 95% committee bootstrap')
ax.set_title('Simulated: ridge is as good as anything more complex')
ax = axes[1]
for i, curve in enumerate(inner_curves):
    ax.plot(ALPHAS, curve, color=BLUE, alpha=0.18, lw=1)
ax.plot(ALPHAS, inner_curves.mean(0), color=BLUE, lw=2.5, marker='o')
ax.set_xscale('log'); ax.set_xlabel('Ridge penalty α'); ax.set_ylabel('Inner-validation Spearman')
ax.set_title('Nested tuning: α chosen on training committees only'); subtitle(ax, 'Each faint line is one outer fold')
plt.tight_layout(); plt.show()
display(summary.style.format('{:.3f}', na_rep='—'))
display(Markdown('The committee-mean baseline predicts the same value for every paper in a committee, so it cannot rank '
                 '(ρ undefined). Its RMSE is the spread any useful model must beat.'))
''', hide=True)

code(r'''
#@title Is a difference real? Paired committee bootstrap + within-committee permutation test
pairs = [('Boosted trees', 'Ridge'), ('Neural net (MLP)', 'Ridge'), ('Length only', 'Ridge')]
fig, axes = plt.subplots(1, 2, figsize=(15, 4.3))
ax = axes[0]
est, lo, hi = [], [], []
for a, b in pairs:
    d = per_comm[a] - per_comm[b]; ci, _ = committee_bootstrap(d, seed=2)
    est.append(d.mean()); lo.append(ci[0]); hi.append(ci[1])
forest(ax, [f'{a} − Ridge' for a, _ in pairs], est, lo, hi, color=[ALT, VIOLET, MUTED])
ax.set_xlabel('Paired difference in committee Spearman'); ax.set_title('Pair by committee before comparing')
subtitle(ax, 'Better only if the interval excludes zero')

ax = axes[1]
ridge_pred = oof_preds['Ridge']; observed = committee_spearman(truth, ridge_pred, groups)[0]
rng = np.random.default_rng(3); null = []
idx_by = [np.where(groups == g)[0] for g in np.unique(groups)]
for _ in range(500):
    shuffled = truth.copy()
    for ix in idx_by: shuffled[ix] = truth[rng.permutation(ix)]
    null.append(committee_spearman(shuffled, ridge_pred, groups)[0])
null = np.array(null); p = (1 + (null >= observed).sum()) / (1 + len(null))
ax.hist(null, bins=30, color=MUTED, edgecolor=SURFACE)
ax.axvline(observed, color=MODEL, lw=2.5); ax.text(observed, ax.get_ylim()[1] * 0.85, f'  observed {observed:.3f}\n  p = {p:.3f}', color=MODEL)
ax.set_xlabel('Mean committee Spearman with labels shuffled within committees')
ax.set_title('Permutation test: the signal is not chance'); subtitle(ax, 'Shuffling inside committees keeps their structure intact')
plt.tight_layout(); plt.show()
''', hide=True)

code(r'''
#@title Learning curve: does more data help? (how many committees does the model need?)
sizes_c = [4, 7, 10, 14, 19]; rng = np.random.default_rng(5); uniq = np.unique(groups); curve = []
for n_tr in sizes_c:
    for rep in range(12):
        perm = rng.permutation(uniq); test_c, train_c = perm[:5], perm[5:5 + n_tr]
        tr, te = np.isin(groups, train_c), np.isin(groups, test_c)
        m, s = Xc[tr].mean(0), Xc[tr].std(0) + 1e-12
        pr = Ridge(alpha=100).fit((Xc[tr] - m) / s, yc[tr]).predict((Xc[te] - m) / s)
        pm = MLPRegressor(hidden_layer_sizes=(32, 16), alpha=1.0, max_iter=3000, early_stopping=True, random_state=rep).fit((Xc[tr] - m) / s, yc[tr]).predict((Xc[te] - m) / s)
        curve.append((n_tr, tr.sum(), committee_spearman(truth[te], pr, groups[te])[0], committee_spearman(truth[te], pm, groups[te])[0]))
lc = pd.DataFrame(curve, columns=['committees', 'papers', 'Ridge', 'Neural net (MLP)']).groupby('committees').agg(['mean', 'std'])
fig, ax = plt.subplots(figsize=(10, 4.2))
for name, c in [('Ridge', MODEL), ('Neural net (MLP)', VIOLET)]:
    mu, sd = lc[(name, 'mean')], lc[(name, 'std')]
    ax.plot(sizes_c, mu, marker='o', color=c, label=name); ax.fill_between(sizes_c, mu - sd, mu + sd, color=c, alpha=0.12)
ax.set_xlabel('Training committees (≈29 papers each)'); ax.set_ylabel('Held-out committee Spearman')
ax.legend(); ax.set_title('Ridge saturates early; the network needs more data than we have')
subtitle(ax, 'With ~700 papers, fine-tuning a 22M-parameter transformer was never justified')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
## B6 · Unsupervised view: structure in the features · *C5, C5.1*

C5.1's guidance on choosing a method: PCA to see how many directions carry variance,
k-means with a silhouette check to see whether "paper styles" form real clusters.
''')

code(r'''
#@title PCA and k-means on committee-centred, standardised features
Z = (Xc - Xc.mean(0)) / (Xc.std(0) + 1e-12)
pca = PCA().fit(Z); P2 = pca.transform(Z)[:, :2]
fig, axes = plt.subplots(1, 3, figsize=(16, 4.4), gridspec_kw={'width_ratios': [0.9, 1.2, 0.9]})
ax = axes[0]
ev = pca.explained_variance_ratio_
ax.bar(range(1, len(ev) + 1), ev, color=BLUE, width=0.7); ax.plot(range(1, len(ev) + 1), np.cumsum(ev), color=ORANGE, marker='o', ms=4, label='cumulative')
ax.set_xlabel('Principal component'); ax.set_ylabel('Share of variance'); ax.legend(); ax.grid(axis='x', visible=False)
ax.set_title('Scree plot'); subtitle(ax, 'One strong direction, then a flat tail')
ax = axes[1]
sc = ax.scatter(P2[:, 0], P2[:, 1], c=papers.true_total, s=14, cmap=mpl.colors.LinearSegmentedColormap.from_list('b', SEQ))
plt.colorbar(sc, ax=ax, label='hidden true quality')
top = pd.Series(pca.components_[0], index=FEATURES).abs().sort_values(ascending=False).index[:3]
ax.set_xlabel('PC1'); ax.set_ylabel('PC2'); ax.set_title('Quality rises along PC1')
subtitle(ax, 'PC1 loads most on ' + ', '.join(t.replace('_', ' ') for t in top))
ax = axes[2]
ks = range(2, 8); sil = [silhouette_score(Z, KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(Z)) for k in ks]
ax.plot(list(ks), sil, marker='o', color=BLUE); ax.set_xlabel('k (clusters)'); ax.set_ylabel('Silhouette')
ax.set_ylim(0, 0.5); ax.set_title('No natural clusters'); subtitle(ax, 'Silhouette < 0.25: quality is a continuum, so rank it')
plt.tight_layout(); plt.show()
''', hide=True)

code(r'''
#@title Emblem matching as nearest-neighbour search (a toy version of the CLIP check)
rng = np.random.default_rng(11); n_country, dim = 30, 64
proto = rng.normal(size=(n_country, dim)); proto /= np.linalg.norm(proto, axis=1, keepdims=True)
country = np.repeat(np.arange(n_country), 4)
emb = proto[country] + rng.normal(0, 0.09, (len(country), dim))
wrong = rng.choice(len(country), 4, replace=False)          # plant 4 papers using another country's emblem
used = country.copy(); used[wrong] = (country[wrong] + 7) % n_country
emb[wrong] = proto[used[wrong]] + rng.normal(0, 0.09, (4, dim))
emb /= np.linalg.norm(emb, axis=1, keepdims=True)
S = emb @ emb.T; np.fill_diagonal(S, -1)
nn = S.argmax(1); flagged = np.where(country[nn] != country)[0]
fig, axes = plt.subplots(1, 2, figsize=(14, 4.6), gridspec_kw={'width_ratios': [1, 1.1]})
ax = axes[0]
im = ax.imshow(S[:40, :40], cmap=mpl.colors.LinearSegmentedColormap.from_list('b', SEQ), vmin=-0.2, vmax=1)
ax.grid(False); ax.set_title('Cosine similarity, first 40 emblems'); subtitle(ax, 'Blocks = same country; the header says which block a paper should join')
ax.set_xticks([]); ax.set_yticks([])
ax = axes[1]
best_same = np.array([S[i, country == country[i]].max() for i in range(len(country))])
best_other = np.array([S[i, country != country[i]].max() for i in range(len(country))])
ok = np.setdiff1d(np.arange(len(country)), flagged)
ax.scatter(best_other[ok], best_same[ok], s=30, color=BLUE, label='matches its country')
ax.scatter(best_other[flagged], best_same[flagged], s=80, color=RED, edgecolor=SURFACE, lw=1.5, label='flagged for review')
ax.plot([-0.3, 1], [-0.3, 1], color=MUTED, ls='--', lw=1)
ax.set_xlabel('Best similarity to ANOTHER country'); ax.set_ylabel('Best similarity to OWN country'); ax.legend(fontsize=9)
ax.set_title(f'{len(set(flagged) & set(wrong))} of 4 planted errors caught')
subtitle(ax, 'Each wrong paper flags itself plus the peers it resembles: review, don\'t deduct')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
## B7 · Inside the MiniLM features · *C7 Deep Learning*

`embeddings.py` never fine-tunes the transformer. It uses `all-MiniLM-L6-v2` (6 layers,
384-dimensional output) as a frozen encoder:

1. Each rubric section is tokenised and cut into non-overlapping chunks under the
   encoder's limit.
2. Each chunk is encoded and mean-pooled over tokens into a 384-d vector.
3. The chunk vectors are averaged, **weighted by token count**, then L2-normalised.
4. The four section vectors are concatenated into 1,536 dims, with zeros for an empty
   section.

The toy below shows why token weighting matters: a short trailing chunk should not count
as much as a full one.
''')

code(r'''
#@title Token-weighted pooling, in 10 lines
rng = np.random.default_rng(4)
chunks = [rng.normal(0.4, 1, 384), rng.normal(0.4, 1, 384), rng.normal(-1.5, 1, 384)]   # last chunk: a 12-token fragment
tokens = np.array([256, 256, 12])
unweighted = np.mean(chunks, 0); weighted = (tokens[:, None] * np.array(chunks)).sum(0) / tokens.sum()
unit = lambda v: v / np.linalg.norm(v)
full = unit(np.mean(chunks[:2], 0))
fig, axes = plt.subplots(1, 2, figsize=(14, 3.6), gridspec_kw={'width_ratios': [1.4, 1]})
ax = axes[0]
for i, (n, c) in enumerate(zip(tokens, [BLUE, BLUE, ORANGE])):
    ax.barh(i, n, color=c, height=0.55); ax.text(n + 4, i, f'chunk {i+1}: {n} tokens', va='center', fontsize=9)
ax.set_yticks([]); ax.set_xlim(0, 380); ax.grid(axis='y', visible=False); ax.set_title('One section, three chunks')
ax = axes[1]
vals = [unit(unweighted) @ full, unit(weighted) @ full]
ax.bar(['Plain mean', 'Token-weighted mean'], vals, color=[MUTED, MODEL], width=0.5)
for i, v in enumerate(vals): ax.text(i, v + 0.02, f'{v:.3f}', ha='center', color=INK2)
ax.set_ylim(0, 1.1); ax.set_ylabel('Cosine to the section\'s main content'); ax.grid(axis='x', visible=False)
ax.set_title('Weighting keeps fragments from dominating')
plt.tight_layout(); plt.show()
print('Section vector: 384 dims × 4 sections = 1,536 features → ridge regression (dual solve when features > papers)')
''', hide=True)

# ---------------------------------------------------------------------------
md(r'''
## B8 · Would you trust it? The human benchmark and panel replacement · *C4.1*

This is `benchmark.py`, rebuilt. For every grade with at least two peers, the held-out
human and the model's out-of-fold prediction are compared with the **same** reference:
the mean of the other graders. Spearman is computed per grader on their own papers, then
averaged within committee and across committees.
''')

code(r'''
#@title Model vs one human, judged by the same peers
pred_s = pd.Series(oof_preds['Ridge'], index=papers.paper_id)
peer['model'] = peer.paper.map(pred_s)
def per_grader(col):
    s = peer.groupby(['committee', 'grader']).apply(lambda d: spearmanr(d[col], d.peer_mean)[0])
    return s.groupby('committee').mean()
h, m = per_grader('own'), per_grader('model')
diff_ci, diff_boot = committee_bootstrap(m - h, seed=7)
fig, axes = plt.subplots(1, 2, figsize=(14, 4.6))
ax = axes[0]
ax.scatter(h, m, s=60, color=BLUE, edgecolor=SURFACE, lw=1.5)
lim = [min(h.min(), m.min()) - 0.05, max(h.max(), m.max()) + 0.05]
ax.plot(lim, lim, color=MUTED, ls='--'); ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel('One human vs peers (per committee)'); ax.set_ylabel('Model vs the same peers')
ax.set_title('Each dot is a committee'); subtitle(ax, 'Above the line: model agrees with the panel more than the human it replaces')
ax = axes[1]
ax.hist(diff_boot, bins=40, color=BLUE + '88', edgecolor=SURFACE)
for v in diff_ci: ax.axvline(v, color=INK, ls='--', lw=1)
ax.axvline(0, color=RED, lw=1.5); ax.axvline(-0.05, color=RED, lw=1, ls=':'); ax.text(-0.05, ax.get_ylim()[1]*0.9, 'non-inferiority\nmargin −0.05 ', ha='right', fontsize=8.5, color=RED)
ax.set_xlabel('Bootstrap distribution of mean(model − human)')
ax.set_title(f'Difference {(m - h).mean():+.3f}, 95% CI {diff_ci[0]:+.3f} to {diff_ci[1]:+.3f}')
plt.tight_layout(); plt.show()
print(f'human {h.mean():.3f} | model {m.mean():.3f}   (real cohort: human 0.607, text-feature model 0.626)')
''', hide=True)

code(r'''
#@title Panel replacement: two humans vs one human + the model, scored against a held-out third
three = grades.groupby('paper_id').filter(lambda d: len(d) == 3)
rows = []
for c, gc in three.groupby('committee'):
    tot = gc.pivot(index='paper_id', columns='grader_id', values='total').dropna()
    if len(tot) < 5 or tot.shape[1] != 3: continue
    mod = pred_s.reindex(tot.index).values
    for ref in tot.columns:
        panel_g = [g for g in tot.columns if g != ref]
        human_panel = tot[panel_g].mean(1)
        r_h = spearmanr(human_panel, tot[ref])[0]
        for out in panel_g:
            keep = [g for g in panel_g if g != out][0]
            scaled = (mod - mod.mean()) / mod.std() * tot[out].std() + tot[out].mean()   # model on the replaced grader's scale
            r_m = spearmanr((tot[keep] + scaled) / 2, tot[ref])[0]
            r_1 = spearmanr(tot[keep], tot[ref])[0]
            rows.append((c, r_h, r_m, r_1))
pan = pd.DataFrame(rows, columns=['committee', 'two_humans', 'human_plus_model', 'one_human']).groupby('committee').mean()
d_ci, _ = committee_bootstrap(pan.human_plus_model - pan.two_humans, seed=8)
fig, axes = plt.subplots(1, 2, figsize=(14, 4.2))
ax = axes[0]
vals = pan.mean()[['one_human', 'two_humans', 'human_plus_model']]
ax.bar(['One human', 'Two humans', 'One human\n+ model'], vals, color=[MUTED, HUMAN, MODEL], width=0.55)
for i, v in enumerate(vals): ax.text(i, v + 0.01, f'{v:.3f}', ha='center', color=INK2)
ax.set_ylim(0, 0.9); ax.grid(axis='x', visible=False); ax.set_ylabel('Spearman vs held-out grader')
ax.set_title('The model is a good second grader')
ax = axes[1]
forest(ax, ['Human + model\nminus two humans'], [(pan.human_plus_model - pan.two_humans).mean()], [d_ci[0]], [d_ci[1]])
ax.axvspan(-0.1, -0.05, color=RED, alpha=0.08); ax.set_xlim(-0.1, 0.1); ax.set_ylim(-0.8, 0.8)
ax.set_xlabel('Difference (95% committee bootstrap)'); ax.set_title('Simulated panel replacement')
subtitle(ax, 'Real cohort: −0.005 (−0.026 to +0.017)')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
## B9 · The next steps, computed: top-*k* agreement and flag precision · *C4.1, C6*

The decision case lists two analyses marked **TO COMPUTE** that need no new data. Here
they run on the simulated cohort, so the code is ready for the real out-of-fold
predictions.

**Top-*k* agreement.** Mean Spearman treats every rank equally, but awards depend on the
top. For each committee: of the reference top *k* papers, how many does the model also
place in its top *k*? The human it would replace gets the same test.
''')

code(r'''
#@title Top-k agreement: model vs a single human, same reference
rows = []
for c, gc in three.groupby('committee'):
    tot = gc.pivot(index='paper_id', columns='grader_id', values='total').dropna()
    if len(tot) < 10: continue
    mod = pred_s.reindex(tot.index)
    for held in tot.columns:
        ref = tot.drop(columns=held).mean(1)
        for k in [3, 5]:
            top_ref = set(ref.nlargest(k).index)
            rows.append((c, k, len(top_ref & set(tot[held].nlargest(k).index)) / k,
                         len(top_ref & set(mod.nlargest(k).index)) / k, k / len(tot)))
tk = pd.DataFrame(rows, columns=['committee', 'k', 'human', 'model', 'chance']).groupby(['k', 'committee']).mean()
fig, ax = plt.subplots(figsize=(11, 4.2)); x = np.arange(2); w = 0.25
for i, (col, c, name) in enumerate([('chance', GRID, 'Random ranking'), ('human', HUMAN, 'One human'), ('model', MODEL, 'Model')]):
    v = [tk.loc[k][col].mean() for k in [3, 5]]
    ci = [committee_bootstrap(tk.loc[k][col], seed=9)[0] for k in [3, 5]]
    ax.bar(x + (i - 1) * w, v, w - 0.03, color=c, label=name,
           yerr=[[vv - cc[0] for vv, cc in zip(v, ci)], [cc[1] - vv for vv, cc in zip(v, ci)]], ecolor=INK, capsize=3)
ax.set_xticks(x, ['Top 3', 'Top 5']); ax.set_ylim(0, 1); ax.set_ylabel('Share of reference top-k recovered')
ax.legend(); ax.grid(axis='x', visible=False); ax.set_title('Who finds the award candidates?')
subtitle(ax, 'Simulated. In the real pilot this must be non-inferior to a human before awards are touched')
plt.tight_layout(); plt.show()
''', hide=True)

md(r'''
**Flag precision.** A flag is only useful if flagged papers really have unreliable grades.
We hide one grader of each three-grader paper and compute the flags from the other two.
A flagged paper counts as a **real problem** when adding the hidden grade moves its
consensus by at least *d* points. The hidden grader plays the extra review the flag would
trigger. A flag is worth its review cost only if its precision beats the base rate.
''')

code(r'''
#@title Flag precision vs review capacity (hide-one-grader test)
rows = []
for c, gc in three.groupby('committee'):
    tot = gc.pivot(index='paper_id', columns='grader_id', values='total').dropna()
    if len(tot) < 5: continue
    mod = pred_s.reindex(tot.index)
    for held in tot.columns:
        seen = tot.drop(columns=held)
        cons2, cons3 = seen.mean(1), tot.mean(1)
        model_on_scale = (mod - mod.mean()) / mod.std() * cons2.std() + cons2.mean()
        for p in tot.index:
            rows.append((c, p, held, abs(seen.loc[p].iloc[0] - seen.loc[p].iloc[1]),
                         abs(model_on_scale[p] - cons2[p]), abs(cons3[p] - cons2[p])))
fl = pd.DataFrame(rows, columns=['committee', 'paper', 'held', 'grader_gap', 'model_gap', 'shift'])
fig, axes = plt.subplots(1, 2, figsize=(15, 4.5))
for ax, d in zip(axes, [3, 5]):
    fl['real'] = fl['shift'] >= d; base = fl.real.mean()
    for col, c, name in [('grader_gap', ORANGE, 'Grader vs grader gap'), ('model_gap', BLUE, 'Model vs consensus gap')]:
        cap = np.linspace(0.05, 0.5, 19); prec = []
        for f in cap:
            thr = fl.groupby('committee')[col].transform(lambda s: s.quantile(1 - f))  # top-f per committee
            prec.append(fl.loc[fl[col] >= thr, 'real'].mean())
        ax.plot(cap * 100, prec, color=c, marker='o', ms=4, label=name)
    ax.axhline(base, color=MUTED, ls='--'); ax.text(5, base - 0.05, f'base rate {base:.2f}', color=INK2, fontsize=9)
    ax.set_xlabel('Review capacity B: % of committee papers sent to a 3rd human'); ax.set_ylabel('Precision')
    ax.set_ylim(0, 1); ax.legend(fontsize=9); ax.set_title(f'Real problem = consensus moves ≥ {d} points')
plt.tight_layout(); plt.show()
display(Markdown('**Reading it.** In this simulation every paper has the same grading noise, so a big gap between the two '
                 'visible graders says almost nothing about the hidden third grade: the grader-gap flag sits on the base rate. '
                 'The model gap does better, because the model estimates quality independently of both graders. '
                 'This is exactly why the decision case insists on testing each flag before using it: on real data, '
                 '"hard" papers that split graders may exist, and only this test can show it. '
                 'Thresholds then follow review capacity *B*, not a percentile.'))
''', hide=True)

code(r'''
#@title Is "strict grader" a stable trait? Split-half offset reliability
rng = np.random.default_rng(12); a_all, b_all = [], []
for c, gc in grades.groupby('committee'):
    pids = gc.paper_id.unique(); rng.shuffle(pids); half = set(pids[:len(pids)//2])
    _, b1 = fit_offsets(gc[gc.paper_id.isin(half)]); _, b2 = fit_offsets(gc[~gc.paper_id.isin(half)])
    common = b1.index.intersection(b2.index); a_all += list(b1[common]); b_all += list(b2[common])
a_all, b_all = np.array(a_all), np.array(b_all); r = np.corrcoef(a_all, b_all)[0, 1]
fig, ax = plt.subplots(figsize=(7.5, 4.6))
ax.scatter(a_all, b_all, s=50, color=BLUE, edgecolor=SURFACE, lw=1.5)
ax.axvspan(9, max(12, a_all.max() + 1), color=ORANGE, alpha=0.08); ax.axvspan(min(-12, a_all.min() - 1), -9, color=ORANGE, alpha=0.08)
ax.text(9.2, b_all.min(), 'flag zone\n|offset| ≥ 9', color=ORANGE, fontsize=8.5)
lim = np.abs(np.r_[a_all, b_all]).max() + 1; ax.plot([-lim, lim], [-lim, lim], color=MUTED, ls='--', lw=1)
ax.set_xlabel('Offset from half A of the papers'); ax.set_ylabel('Offset from half B')
ax.set_title(f'Split-half reliability r = {r:.2f}'); subtitle(ax, 'If offsets do not recur, the strictness flag is noise: shrink or drop it')
plt.tight_layout(); plt.show()
''', hide=True)

# ---------------------------------------------------------------------------
md(r'''
## B10 · Deployment: from ranks to a committee report · *C1*

`grade.py` never predicts an absolute grade. It places each paper's **within-committee
rank** on one conference-wide distribution, using the normal quantile at its mid-rank:

$$ \text{grade}_i = \mu + \sigma\,\Phi^{-1}\!\left(\frac{r_i - 0.5}{n}\right) $$

The likely **rank range** is the ranks a paper could hold if its predicted total moved by
one typical held-out error (5.4 points in 2026). The chair sets $\mu$ and $\sigma$; the
defaults are the 2026 corrected values, 70.0 and 11.1.
''')

code(r'''
#@title A simulated committee report (interactive in Colab)
comm = papers.groupby('committee').size().idxmax()
sub = papers[papers.committee == comm].copy()
scale = papers.label_total.std() / np.std(oof_preds['Ridge'])
sub['pred'] = pred_s.reindex(sub.paper_id).values * scale
def report(mu=70.0, sd=11.1, err=5.4):
    s = sub.sort_values('pred', ascending=False).reset_index(drop=True); n = len(s)
    s['rank'] = np.arange(1, n + 1)
    s['grade'] = mu + sd * norm.ppf((n - s['rank'] + 0.5) / n)
    p = s.pred.values
    s['best'] = [1 + (p > v + err).sum() for v in p]; s['worst'] = [n - (p < v - err).sum() for v in p]
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.2), gridspec_kw={'width_ratios': [1.3, 1]})
    ax = axes[0]
    ax.hlines(s['rank'], s.best, s.worst, color=BLUE + '66', lw=4)
    ax.scatter(s['rank'], s['rank'], color=BLUE, s=28, zorder=3)
    true_rank = rankdata(-s.true_total.values)
    ax.scatter(true_rank, s['rank'], color=ORANGE, s=22, marker='x', zorder=4, label='true rank (hidden)')
    ax.invert_yaxis(); ax.set_xlabel('Likely rank range (± one typical error)'); ax.set_ylabel('Model rank')
    ax.legend(loc='upper right'); ax.set_title(f'Committee {comm}: {n} papers, ranked with uncertainty')
    subtitle(ax, f'Spearman with hidden truth: {spearmanr(s.pred, s.true_total)[0]:.2f}')
    ax = axes[1]
    ax.scatter(s['rank'], s.grade, color=VIOLET, s=30)
    ax.axhline(mu, color=MUTED, ls='--', lw=1)
    ax.set_xlabel('Rank in committee'); ax.set_ylabel('Reported grade'); ax.set_title('Rank → grade on the conference curve')
    subtitle(ax, f'μ = {mu:.1f}, σ = {sd:.1f}: only the order comes from the model')
    plt.tight_layout(); plt.show()
    display(s[['paper_id', 'rank', 'best', 'worst', 'grade']].head(8).round(1).style.hide(axis='index'))
if IN_COLAB:
    from ipywidgets import interact, FloatSlider
    interact(report, mu=FloatSlider(value=70, min=50, max=90, step=0.5), sd=FloatSlider(value=11.1, min=4, max=20, step=0.1),
             err=FloatSlider(value=5.4, min=0, max=12, step=0.2, description='typical err'))
else:
    report()
''', hide=True)

# ===========================================================================
md(r'''
# Part C · Summary

## C1 · Scorecard
''')

code(r'''
#@title What we can and cannot claim
card = pd.DataFrame([
    ['Ranks papers within a committee', '0.648 held-out Spearman (0.602–0.692)', '✅ shown'],
    ['As consistent as one human grader', '0.626 vs 0.607, difference −0.025 to +0.066', '✅ not worse; not shown better'],
    ['Can replace one of three graders', 'panel change −0.026 to +0.017', '✅ losses > 0.03 unlikely'],
    ['Better than a human on resolutions', '+0.083 (+0.033 to +0.133)', '✅ shown'],
    ['Simple beats complex here', 'boosted trees −0.009, embeddings +0.017 (both CIs span 0)', '✅ ridge kept'],
    ['Labels robust to modelling choices', 'rank agreement > 0.999 across alternatives', '✅ shown'],
    ['Detects wrong emblems', '601 matched, 4 clear errors found', '✅ review aid'],
    ['Free of subgroup bias', 'P5 under-rated by 1.6 pts (0.4–2.8)', '⚠️ recheck next cohort'],
    ['Safe for awards', 'top-k agreement not yet measured on real data', '❌ not yet'],
    ['Compares across committees', 'text does not explain committee means (ρ = 0.02)', '❌ by design'],
    ['Works on a new cohort', 'shadow-mode pilot with pre-registered rules', '⏳ planned'],
], columns=['Claim', 'Evidence (real 2026 cohort)', 'Status'])
display(card.style.hide(axis='index').set_properties(**{'text-align': 'left'}))
''', hide=True)

md(r'''
## C2 · Course map: where each chapter shows up

| Chapter | Idea from the course | Where it lives in PaperGrader |
| --- | --- | --- |
| **C1** ML in the real world | Frame the decision, not the metric; costs of errors | Replace the *third* grade only; hours-saved formula; awards stay human (A1, A8, B10) |
| **C2** Preparing data | Cleaning, exclusions, leakage-safe scaling, feature engineering | Redaction, sectioning, offset-corrected labels, within-committee centring, 15 text features (A2, A3, B2, B3) |
| **C3** EDA | Look first; distributions, correlations, Simpson-type traps | Committee levels, criterion correlation, disagreement, pooled vs per-grader agreement (B1, B2) |
| **C4** Supervised learning | Ridge, trees, bias–variance, metrics | Ridge vs boosted trees vs reused total; RMSE and Spearman (A4, B5) |
| **C4.1** Would you trust it? | Baselines, errors that matter, new-distribution evidence | Human benchmark, panel replacement, top-*k*, subgroup residuals, shadow pilot (A5, A7, B8, B9) |
| **C5 / C5.1** Unsupervised | PCA, clustering, choosing the method, similarity search | Scree and loadings, silhouette, CLIP nearest-neighbour emblem matching (A6, B6) |
| **C6** Tuning and testing | Grouped CV, nested tuning, bootstrap, permutation tests, untouched test | Committee-held-out folds, inner α selection, paired committee bootstrap, within-committee permutation, pre-registered pilot (A4, B4, B5) |
| **C7** Deep learning | Pretrained encoders, embeddings, MLPs, when not to fine-tune | Frozen MiniLM with token-weighted pooling, CLIP ViT-B/32, MLP vs ridge learning curve (A4, A6, B5, B7) |

## C3 · Limits, stated plainly
- All results come from **one conference (2026)**, and the model was chosen after
  exploratory runs on the same committees. The next cohort is the untouched test.
- Automatic redaction is **not a guarantee of anonymity**; most papers have not had a
  full human privacy review.
- Criterion-level ranks for introduction and format are **review aids**, not scores,
  because humans barely agree there.
- Length-based features can be **gamed** if delegates learn what the model rewards. A
  padding test is part of Stage 0.
- The model ranks within a committee. **It is a review aid for chairs, not a replacement
  for them.**

---
<sub>PaperGrader · EECE 490/690 · Part B uses simulated data; every number in Part A comes
from the project's committee-held-out run reports.</sub>
''')

# ---------------------------------------------------------------------------
notebook = dict(nbformat=4, nbformat_minor=5, cells=cells, metadata={
    'colab': {'provenance': [], 'toc_visible': True, 'name': 'PaperGrader_Visual_Workbook.ipynb'},
    'kernelspec': {'name': 'python3', 'display_name': 'Python 3'},
    'language_info': {'name': 'python'}})
for i, cell in enumerate(notebook['cells']):
    cell['id'] = f'cell-{i:03d}'


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--execute', action='store_true', help='run the notebook and save its outputs')
    args = parser.parse_args()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    if args.execute:
        import nbformat
        from nbclient import NotebookClient
        nb = nbformat.read(OUT, as_version=4)
        NotebookClient(nb, timeout=900, kernel_name='python3', resources={'metadata': {'path': str(OUT.parent)}}).execute()
        nbformat.write(nb, OUT)
    print(f'Wrote {OUT} ({len(cells)} cells)')


if __name__ == '__main__':
    main()
