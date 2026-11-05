"""Build the Colab notebook that studies the BEYMUN 2025 HRC test (no data or outputs embedded).

Run: python scripts/build_beymun2025_notebook.py
Writes notebooks/PaperGrader_beymun2025_hrc.ipynb. Its input is artifacts/beymun2025/beymun2025_hrc.zip,
made by scripts/beymun2025_export.py.
"""
import json
from pathlib import Path
from textwrap import dedent

cells = []


def md(source):
    cells.append(dict(cell_type='markdown', id=f'cell{len(cells):02d}', metadata={}, source=dedent(source).strip() + '\n'))


def code(source):
    cells.append(dict(cell_type='code', id=f'cell{len(cells):02d}', metadata={}, execution_count=None, outputs=[],
                      source=dedent(source).strip() + '\n'))


md('''
# PaperGrader on BEYMUN 2025: HRC 1 and HRC 2

The 2026-trained models ranked the position papers of the 2025 Human Rights Council, which they never
saw. HRC 1 and HRC 2 are studied **separately**: each is ranked as its own committee and compared with
its own dais's position-paper grades.

**Models** (fitted on the 683 section-cleared AUBMUNC 2026 papers):

- **Hand-crafted**: the deployed ridge on counted features (length, sentences, citations, ...).
- **MiniLM + hand-crafted**: the same features plus frozen MiniLM section embeddings.
- **Blend**: the equal-weight average of the two, each scaled within the committee.
- **Word count**: a baseline that ranks by body length alone.

**Colab:** open this notebook at [Google Colab](https://colab.research.google.com/), choose
Runtime > Run all, and upload `beymun2025_hrc.zip` when prompted. The zip holds country names, the
dais's grades, counted features and model scores. It has no paper text, delegate names or delegate IDs.

**Reading the numbers.** Each committee has about 38 graded papers, so a single Spearman rho has a
95% interval about ±0.3 wide. The dais grade is one number per paper, so grader leniency cannot be
removed as it was in 2026. Treat differences between models within one committee as noise unless
the paired interval clears zero.

Sections:

1. Load and coverage
2. Grade distributions
3. Headline agreement
4. Model vs dais, paper by paper
5. Why the two committees differ
6. Length
7. Feature by feature
8. Comparing the models
9. Criterion predictions
10. Top papers
11. Position paper vs diplomacy
12. Robustness
13. Summary
''')

code('''
from pathlib import Path
import io
import zipfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.stats import spearmanr, kendalltau, pearsonr, rankdata
from IPython.display import display, Markdown
get_ipython().run_line_magic('matplotlib', 'inline')

SEED, BOOTSTRAPS = 20261104, 5000
COMMITTEES = ['HRC 1', 'HRC 2']
# Committee identity: categorical slots 1-2. Models: slots 3, 4, 7 plus gray for the length baseline.
CC = {'HRC 1': '#2a78d6', 'HRC 2': '#eb6834'}
GRAY, INK, MUTED = '#8a8984', '#0b0b0b', '#52514e'
MODELS = {'blend': ('Blend', '#6250d6'), 'handcrafted': ('Hand-crafted', '#1baf7a'),
          'embeddings_handcrafted': ('MiniLM + hand-crafted', '#eda100'), 'word_count': ('Word count', GRAY)}
CRIT = {'crit1_intro': 'Introduction', 'crit2_national': 'National', 'crit3_international': 'International',
        'crit4_resolutions': 'Resolutions', 'crit5_format': 'Format', 'total': 'Total'}
plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titlesize': 12, 'axes.labelsize': 10, 'font.size': 10,
                     'axes.edgecolor': '#b5b4ae', 'axes.labelcolor': MUTED, 'xtick.color': MUTED,
                     'ytick.color': MUTED, 'axes.grid': True, 'grid.color': '#e6e5e0', 'grid.linewidth': .6,
                     'axes.axisbelow': True, 'legend.frameon': False})
pd.set_option('display.width', 200, 'display.max_columns', 30, 'display.max_rows', 120, 'display.precision', 3)
''')

md('''
## 1. Load and coverage

The cell looks for the zip locally (`artifacts/beymun2025/`) or in Colab's `/content`, and asks for an
upload only if it finds none.
''')
code('''
candidates = [Path('artifacts/beymun2025/beymun2025_hrc.zip'), Path('../artifacts/beymun2025/beymun2025_hrc.zip'),
              Path('beymun2025_hrc.zip'), Path('/content/beymun2025_hrc.zip')]
source = next((p for p in candidates if p.is_file()), None)
if source is None:
    from google.colab import files
    uploaded = files.upload()
    if 'beymun2025_hrc.zip' not in uploaded:
        raise ValueError('Upload beymun2025_hrc.zip, then rerun this cell.')
    data = uploaded['beymun2025_hrc.zip']
else:
    data = source.read_bytes()
with zipfile.ZipFile(io.BytesIO(data)) as bundle:
    tables = {Path(n).stem: pd.read_csv(bundle.open(n)) for n in bundle.namelist()}
papers = tables['hrc_papers']
ref_committees, ref_features, ref_summary = (tables['ref2026_committees'], tables['ref2026_features'],
                                             tables['ref2026_summary'])
papers['flags'] = papers['flags'].fillna('')
for m in ['handcrafted', 'embeddings_handcrafted', 'blend']:
    papers[m] = papers[f'{m}_total']
scored = papers[papers.status == 'scored'].copy()
for c in COMMITTEES:
    mask = scored.committee == c
    scored.loc[mask, 'dais_rank'] = rankdata(-scored.loc[mask, 'dais'], method='average')
    scored.loc[mask, 'model_rank'] = rankdata(-scored.loc[mask, 'blend'], method='average')
    scored.loc[mask, 'n'] = mask.sum()
scored['rank_gap'] = scored.model_rank - scored.dais_rank   # positive: the model ranks it lower

coverage = papers.pivot_table(index='status', columns='committee', values='country', aggfunc='count', fill_value=0)
display(coverage)
for status in ['graded 0', 'no paper file', 'not in sheet', 'no text extracted']:
    rows = papers[papers.status == status]
    if len(rows):
        print(f'{status}: ' + ', '.join(f'{r.committee} {r.country}' + (f' ({r.text_words:.0f} words)'
              if r.text_words == r.text_words and status == 'graded 0' else '') for r in rows.itertuples()))
''')

md('''
Only papers with status **scored** enter the agreement numbers: they have a file with text and a
nonzero dais grade. A grade of 0 for a submitted paper is most likely a penalty (late, or not in
the required form), not a judgment of quality; section 12 shows the effect of counting the zeros.
''')
code('''
fig, ax = plt.subplots(figsize=(7.5, 2.6))
order = ['scored', 'graded 0', 'no text extracted', 'not in sheet', 'no paper file']
shades = ['#2a78d6', '#e34948', '#eda100', '#8a8984', '#c9c8c2']
for y, c in enumerate(COMMITTEES):
    left = 0
    for status, shade in zip(order, shades):
        n = coverage.get(c, pd.Series()).get(status, 0)
        if n:
            ax.barh(y, n, left=left, color=shade, edgecolor='white', linewidth=2, height=.6)
            ax.text(left + n / 2, y, str(n), ha='center', va='center', color='white' if status == 'scored' else INK,
                    fontsize=9)
            left += n
ax.set_yticks([0, 1], COMMITTEES); ax.invert_yaxis(); ax.grid(False)
ax.set_xlabel('papers or sheet rows')
ax.legend([plt.Rectangle((0, 0), 1, 1, color=s) for s in shades], order, ncol=5, loc='upper center',
          bbox_to_anchor=(.5, -.35), fontsize=8)
ax.set_title('What could be compared in each committee', loc='left')
plt.show()
''')

md('''
## 2. Grade distributions

How each dais used the scale. A narrow spread, or many papers sharing the same grade, leaves little
ordering for any ranker to recover.
''')
code('''
def describe(x):
    x = np.asarray(x, dtype=float)
    q1, q3 = np.percentile(x, [25, 75])
    values, counts = np.unique(x, return_counts=True)
    return dict(papers=len(x), mean=x.mean(), sd=x.std(ddof=1), min=x.min(), q1=q1, median=np.median(x), q3=q3,
                max=x.max(), iqr=q3 - q1, distinct_grades=len(values),
                papers_in_ties=int(counts[counts > 1].sum()))

display(pd.DataFrame({c: describe(scored.loc[scored.committee == c, 'dais']) for c in COMMITTEES}).T)

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw=dict(width_ratios=[1.4, 1]))
ax = axes[0]
bins = np.arange(0, 90, 5)
for i, c in enumerate(COMMITTEES):
    x = papers.loc[(papers.committee == c) & papers.dais.notna() & (papers.files.fillna('') != ''), 'dais']
    ax.hist(x, bins=bins, color=CC[c], alpha=.55, edgecolor='white', linewidth=1.5, label=c)
ax.set_xlabel('dais position-paper grade (all papers with a file, zeros included)'); ax.set_ylabel('papers')
ax.legend(); ax.set_title('Grade histogram', loc='left')
ax = axes[1]
rng = np.random.default_rng(SEED)
for i, c in enumerate(COMMITTEES):
    x = scored.loc[scored.committee == c, 'dais']
    ax.scatter(i + rng.uniform(-.18, .18, len(x)), x, s=26, color=CC[c], edgecolor='white', linewidth=.8, zorder=3)
    ax.boxplot(x, positions=[i], widths=.5, showfliers=False, medianprops=dict(color=INK),
               boxprops=dict(color=MUTED), whiskerprops=dict(color=MUTED), capprops=dict(color=MUTED))
ax.set_xticks([0, 1], COMMITTEES); ax.set_ylabel('dais grade (scored papers)')
ax.set_title('Spread of the scored papers', loc='left')
plt.tight_layout(); plt.show()
''')

md('''
### Compared with the 2026 committees

Each gray dot is a 2026 committee: the spread of its papers' mean grades. HRC 1 and HRC 2 are placed
on the same axis. The 2026 spread is of each paper's mean over 2 to 4 graders. If a 2025 grade is one
grader's mark, its spread would be wider than a mean's for the same agreement, so the two are only
roughly comparable.
''')
code('''
fig, ax = plt.subplots(figsize=(9, 2.4))
ax.scatter(ref_committees.grade_sd, np.zeros(len(ref_committees)) + rng.uniform(-.15, .15, len(ref_committees)),
           s=30, color=GRAY, alpha=.7, label='2026 committees')
for c in COMMITTEES:
    sd = scored.loc[scored.committee == c, 'dais'].std(ddof=1)
    ax.scatter([sd], [0], s=140, color=CC[c], edgecolor='white', linewidth=2, zorder=3)
    ax.annotate(f'{c}\\nsd {sd:.1f}', (sd, 0), xytext=(0, 14), textcoords='offset points', ha='center',
                fontsize=9, color=INK)
ax.set_yticks([]); ax.set_ylim(-.5, .8); ax.set_xlabel('SD of paper grades within the committee')
ax.set_title('How widely each committee spread its grades', loc='left'); ax.legend(loc='lower right')
plt.show()
''')

md('''
## 3. Headline agreement

Spearman rho between each model's ranking and the dais grade, with a 95% bootstrap interval over
papers, plus Kendall tau and Pearson r for reference. The dashed lines show the 2026 held-out results:
the mean committee rho of a single human grader against their peers, of the deployed model, and of
the blend.
''')
code('''
def boot(x, y, stat=lambda a, b: spearmanr(a, b).statistic, n=BOOTSTRAPS, seed=SEED):
    x, y = np.asarray(x), np.asarray(y)
    r = np.random.default_rng(seed)
    values = []
    for _ in range(n):
        i = r.integers(0, len(x), len(x))
        values.append(stat(x[i], y[i]))
    return np.nanpercentile(values, [2.5, 97.5])

rows = []
for c in COMMITTEES:
    d = scored[scored.committee == c]
    for m, (name, _) in MODELS.items():
        rho = spearmanr(d[m], d.dais).statistic
        low, high = boot(d[m], d.dais)
        rows.append(dict(committee=c, model=name, key=m, papers=len(d), spearman=rho, low=low, high=high,
                         kendall=kendalltau(d[m], d.dais).statistic, pearson=pearsonr(d[m], d.dais).statistic))
agreement = pd.DataFrame(rows)
display(agreement.drop(columns='key').set_index(['committee', 'model']))

def ref_value(source, model):
    s = ref_summary[(ref_summary.target == 'total') & (ref_summary.source == source)]
    column = 'model' if source.startswith('held') else 'scorer'
    s = s[s[column] == model]
    if source.startswith('vs raw'):
        s = s[s.reference == 'raw_peer']
    return float(s.iloc[0]['mean_spearman'])

REF = {'Single human grader (2026)': ref_value('vs raw peer grades', 'human'),
       'Hand-crafted, held out (2026)': ref_value('held-out, vs corrected labels', 'handcrafted'),
       'Blend, held out (2026)': ref_value('held-out, vs corrected labels', 'blend_nested')}

fig, ax = plt.subplots(figsize=(10, 4.2))
width = .2
for j, (m, (name, color)) in enumerate(MODELS.items()):
    d = agreement[agreement.key == m]
    x = np.arange(len(COMMITTEES)) + (j - 1.5) * width
    ax.bar(x, d.spearman, width * .9, color=color, label=name, edgecolor='white', linewidth=1.5)
    ax.errorbar(x, d.spearman, yerr=[d.spearman - d.low, d.high - d.spearman], fmt='none', ecolor=INK,
                elinewidth=1, capsize=3)
    for xi, v in zip(x, d.spearman):
        ax.text(xi, v / 2 if v > .12 else v + .02, f'{v:.2f}', ha='center', fontsize=8,
                color='white' if v > .12 else INK)
for (label, value), style in zip(REF.items(), [':', '--', '-.']):
    ax.axhline(value, color=MUTED, linestyle=style, linewidth=1, label=f'{label}: {value:.2f}')
ax.set_xticks(range(len(COMMITTEES)), COMMITTEES); ax.set_xlim(-.5, 1.5); ax.set_ylim(-.15, 1)
ax.axhline(0, color=MUTED, linewidth=.8)
ax.set_ylabel('Spearman rho with the dais grade')
ax.legend(ncol=1, loc='center left', bbox_to_anchor=(1.01, .5), fontsize=8)
ax.set_title('Agreement with the dais, by committee (95% bootstrap intervals)', loc='left')
plt.show()
''')

md('''
### Is the blend better than the deployed model here?

Paired bootstrap of blend rho minus hand-crafted rho: the same resampled papers are used for both, so
the interval reflects only the difference between the models.
''')
code('''
def paired(d, a, b, n=BOOTSTRAPS):
    r = np.random.default_rng(SEED)
    diff = []
    for _ in range(n):
        i = r.integers(0, len(d), len(d))
        s = d.iloc[i]
        diff.append(spearmanr(s[a], s.dais).statistic - spearmanr(s[b], s.dais).statistic)
    return np.mean(diff), *np.nanpercentile(diff, [2.5, 97.5])

rows = []
for c in COMMITTEES:
    d = scored[scored.committee == c]
    for a, b in [('blend', 'handcrafted'), ('blend', 'word_count'), ('handcrafted', 'word_count')]:
        mean, low, high = paired(d, a, b)
        rows.append(dict(committee=c, comparison=f'{MODELS[a][0]} minus {MODELS[b][0]}', difference=mean,
                         low=low, high=high, clears_zero=low > 0 or high < 0))
display(pd.DataFrame(rows).set_index(['committee', 'comparison']))
''')

md('''
## 4. Model vs dais, paper by paper

Left: the blend's score against the dais grade. Right: rank against rank (1 = best). Points on the
diagonal are papers the model places where the dais did; the band marks ±25% of the committee.
''')
code('''
for c in COMMITTEES:
    d = scored[scored.committee == c]
    n = len(d)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
    ax = axes[0]
    ax.scatter(d.blend, d.dais, s=34, color=CC[c], edgecolor='white', linewidth=.8, zorder=3)
    slope, intercept = np.polyfit(d.blend, d.dais, 1)
    xs = np.linspace(d.blend.min(), d.blend.max(), 10)
    ax.plot(xs, intercept + slope * xs, color=MUTED, linewidth=1, linestyle='--')
    extremes = (d.dais.rank() <= 3) | (d.dais.rank(ascending=False) <= 3) | (d.blend.rank() <= 3)         | (d.blend.rank(ascending=False) <= 3) | (np.abs(d.rank_gap) >= n / 4)
    for r in d[extremes].itertuples():
        ax.annotate(r.country[:14], (r.blend, r.dais), xytext=(3, 2), textcoords='offset points', fontsize=7,
                    color=MUTED)
    ax.set_xlabel('blend score (higher = model ranks it better)'); ax.set_ylabel('dais grade')
    ax.set_title(f'{c}: blend vs dais (rho {spearmanr(d.blend, d.dais).statistic:.2f})', loc='left')
    ax = axes[1]
    xs = np.array([0, n + 1])
    ax.fill_between(xs, xs - n / 4, xs + n / 4, color=CC[c], alpha=.08, linewidth=0)
    ax.plot(xs, xs, color=MUTED, linewidth=1)
    ax.scatter(d.dais_rank, d.model_rank, s=34, color=CC[c], edgecolor='white', linewidth=.8, zorder=3)
    for r in d[np.abs(d.rank_gap) >= n / 4].itertuples():
        ax.annotate(r.country[:14], (r.dais_rank, r.model_rank), xytext=(3, 2), textcoords='offset points',
                    fontsize=7, color=INK)
    ax.set_xlim(0, n + 1); ax.set_ylim(n + 1, 0)
    ax.set_xlabel('dais rank'); ax.set_ylabel('blend rank')
    ax.set_title(f'{c}: rank vs rank (labelled: off by a quarter or more)', loc='left')
    plt.tight_layout(); plt.show()
''')

md('''
### Largest disagreements

Positive gap: the model ranks the paper lower than the dais did. The flags come from the text
pipeline; a paper whose sections could not be found is often misjudged for that reason.
''')
code('''
cols = ['country', 'dais', 'dais_rank', 'model_rank', 'rank_gap', 'text_words', 'reference_entries', 'files', 'flags']
for c in COMMITTEES:
    d = scored[scored.committee == c].copy()
    d['abs_gap'] = d.rank_gap.abs()
    display(Markdown(f'**{c}**: ten largest gaps out of {len(d)}'))
    display(d.sort_values('abs_gap', ascending=False)[cols].head(10).set_index('country'))
''')

md('''
## 5. Why the two committees differ

Three checks. (a) Do 2026 committees with narrower grade spreads also get lower rho? (b) How much does
HRC 2's rho rest on its few very low grades: what is it when only papers inside HRC 1's grade range
are kept? (c) Which single papers move each committee's rho most when left out?
''')
code('''
fig, ax = plt.subplots(figsize=(8.5, 4.6))
ax.scatter(ref_committees.grade_sd, ref_committees.blend_nested, s=34, color=GRAY, alpha=.8, label='2026 committees (held out)')
b1 = np.polyfit(ref_committees.grade_sd, ref_committees.blend_nested, 1)
xs = np.linspace(3, 17, 10); ax.plot(xs, np.polyval(b1, xs), color=GRAY, linestyle='--', linewidth=1)
for c in COMMITTEES:
    d = scored[scored.committee == c]
    sd, rho = d.dais.std(ddof=1), spearmanr(d.blend, d.dais).statistic
    ax.scatter([sd], [rho], s=150, color=CC[c], edgecolor='white', linewidth=2, zorder=3)
    ax.annotate(c, (sd, rho), xytext=(8, -3), textcoords='offset points', fontsize=10, color=INK)
r_sd = spearmanr(ref_committees.grade_sd, ref_committees.blend_nested).statistic
ax.set_xlabel('SD of paper grades in the committee'); ax.set_ylabel('blend Spearman rho')
ax.set_title(f'(a) Grade spread vs rho; across 2026 committees rho = {r_sd:.2f}', loc='left'); ax.legend(loc='lower right')
plt.show()
''')
code('''
low1, high1 = scored.loc[scored.committee == 'HRC 1', 'dais'].agg(['min', 'max'])
rows = []
for c in COMMITTEES:
    d = scored[scored.committee == c]
    for label, keep in [('all scored papers', d.dais.notna()),
                        (f'dais within HRC 1 range ({low1:g}-{high1:g})', d.dais.between(low1, high1)),
                        ('dais 45 and above', d.dais >= 45),
                        ('middle 80% of dais grades', d.dais.between(*np.percentile(d.dais, [10, 90])))]:
        s = d[keep]
        rows.append(dict(committee=c, papers_kept=label, n=len(s), sd=s.dais.std(ddof=1),
                         blend=spearmanr(s.blend, s.dais).statistic,
                         handcrafted=spearmanr(s.handcrafted, s.dais).statistic,
                         word_count=spearmanr(s.word_count, s.dais).statistic))
display(Markdown('**(b) Restricting the range of grades**'))
display(pd.DataFrame(rows).set_index(['committee', 'papers_kept']))
''')
code('''
fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharey=False)
for ax, c in zip(axes, COMMITTEES):
    d = scored[scored.committee == c].reset_index(drop=True)
    full = spearmanr(d.blend, d.dais).statistic
    loo = np.array([spearmanr(d.blend.drop(i), d.dais.drop(i)).statistic for i in range(len(d))]) - full
    order = np.argsort(loo)
    top = np.r_[order[:6], order[-6:]]
    ax.barh(range(len(top)), loo[top], color=[CC[c] if v > 0 else GRAY for v in loo[top]], height=.7)
    ax.set_yticks(range(len(top)), [f'{d.country[i][:18]} ({d.dais[i]:g})' for i in top], fontsize=8)
    ax.axvline(0, color=MUTED, linewidth=.8)
    ax.set_xlabel('change in rho if this paper is left out')
    ax.set_title(f'(c) {c}: most influential papers (rho {full:.2f})', loc='left')
plt.tight_layout(); plt.show()
display(Markdown('A bar to the right means leaving the paper out raises rho: the model disagrees with the dais '
                 'on it. A bar to the left means the paper supports agreement.'))
''')

md('''
## 6. Length

In 2026 body length alone reached a rho of about 0.5 with the grade, and the padding test showed the
models reward length regardless of content. Here: how length relates to each dais's grade, and whether
the blend adds anything beyond length (partial Spearman, holding word count fixed).
''')
code('''
def partial_spearman(x, y, z):
    rx, ry, rz = (rankdata(v) for v in (x, y, z))
    res = lambda a, b: a - np.polyval(np.polyfit(b, a, 1), b)
    return pearsonr(res(rx, rz), res(ry, rz)).statistic

fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
rows = []
for ax, c in zip(axes, COMMITTEES):
    d = scored[scored.committee == c]
    ax.scatter(d.word_count, d.dais, s=34, color=CC[c], edgecolor='white', linewidth=.8, zorder=3)
    for r in d[(d.word_count > d.word_count.quantile(.9)) | (d.word_count < d.word_count.quantile(.1))].itertuples():
        ax.annotate(r.country[:14], (r.word_count, r.dais), xytext=(3, 2), textcoords='offset points',
                    fontsize=7, color=MUTED)
    ax.set_xlabel('body words (four rubric sections)'); ax.set_ylabel('dais grade')
    ax.set_title(f'{c}: length vs grade (rho {spearmanr(d.word_count, d.dais).statistic:.2f})', loc='left')
    rows.append(dict(committee=c, length_rho=spearmanr(d.word_count, d.dais).statistic,
                     blend_rho=spearmanr(d.blend, d.dais).statistic,
                     blend_given_length=partial_spearman(d.blend, d.dais, d.word_count),
                     handcrafted_given_length=partial_spearman(d.handcrafted, d.dais, d.word_count),
                     embeddings_given_length=partial_spearman(d.embeddings_handcrafted, d.dais, d.word_count),
                     blend_vs_length=spearmanr(d.blend, d.word_count).statistic))
plt.tight_layout(); plt.show()
display(pd.DataFrame(rows).set_index('committee'))
display(Markdown('`*_given_length` is the rank agreement left after removing what word count explains from both '
                 'the model score and the grade. `blend_vs_length` shows how much the blend itself tracks length.'))
''')

md('''
## 7. Feature by feature

Spearman of each counted feature with the dais grade in each committee, beside its mean
within-committee rho with the corrected total in 2026. A feature that predicted in 2026 but not in a
2025 committee is one the model leans on that this dais did not reward.
''')
code('''
features = ref_features.feature.tolist()
rows = []
for f in features:
    row = dict(feature=f, **{'2026 mean': float(ref_features.set_index('feature').loc[f, 'rho_2026'])})
    for c in COMMITTEES:
        d = scored[scored.committee == c]
        row[c] = spearmanr(d[f], d.dais).statistic if d[f].nunique() > 1 else np.nan
    rows.append(row)
feat = pd.DataFrame(rows).set_index('feature').sort_values('2026 mean')
fig, ax = plt.subplots(figsize=(9, 7))
y = np.arange(len(feat))
ax.barh(y - .27, feat['2026 mean'], .26, color=GRAY, label='2026 mean')
for k, c in enumerate(COMMITTEES):
    ax.barh(y + (k * .27), feat[c], .26, color=CC[c], label=c)
ax.set_yticks(y, feat.index, fontsize=8); ax.axvline(0, color=MUTED, linewidth=.8)
ax.set_xlabel('Spearman with the grade'); ax.legend(loc='lower right')
ax.set_title('Which counted features track the grade', loc='left')
plt.tight_layout(); plt.show()
display(feat)
''')

md('''
## 8. Comparing the models

How much the three models agree with each other in each committee, and where the blend's ranking moved
papers relative to the deployed model.
''')
code('''
names = ['handcrafted', 'embeddings_handcrafted', 'blend', 'word_count', 'dais']
fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
for ax, c in zip(axes, COMMITTEES):
    d = scored[scored.committee == c][names]
    m = d.corr(method='spearman').to_numpy()
    im = ax.imshow(m, cmap='Blues', vmin=0, vmax=1)
    labels = [MODELS.get(n, ('Dais',))[0] for n in names]
    ax.set_xticks(range(len(names)), labels, rotation=35, ha='right', fontsize=8)
    ax.set_yticks(range(len(names)), labels, fontsize=8); ax.grid(False)
    for i in range(len(names)):
        for j in range(len(names)):
            ax.text(j, i, f'{m[i, j]:.2f}', ha='center', va='center', fontsize=8,
                    color='white' if m[i, j] > .6 else INK)
    ax.set_title(f'{c}: Spearman between rankings', loc='left')
plt.tight_layout(); plt.show()
''')
code('''
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, c in zip(axes, COMMITTEES):
    d = scored[scored.committee == c].copy()
    d['hand_rank'] = rankdata(-d.handcrafted)
    d['emb_rank'] = rankdata(-d.embeddings_handcrafted)
    ax.scatter(d.hand_rank, d.emb_rank, s=20 + 2 * (d.dais - d.dais.min()), color=CC[c], alpha=.75,
               edgecolor='white', linewidth=.8, zorder=3)
    n = len(d); ax.plot([0, n + 1], [0, n + 1], color=MUTED, linewidth=1)
    for r in d[np.abs(d.hand_rank - d.emb_rank) >= n / 4].itertuples():
        ax.annotate(f'{r.country[:12]} ({r.dais:g})', (r.hand_rank, r.emb_rank), xytext=(3, 2),
                    textcoords='offset points', fontsize=7, color=INK)
    ax.set_xlim(n + 1, 0); ax.set_ylim(n + 1, 0)
    ax.set_xlabel('hand-crafted rank'); ax.set_ylabel('MiniLM + hand-crafted rank')
    ax.set_title(f'{c}: where the two blended models disagree (dot size = dais grade)', loc='left', fontsize=10)
plt.tight_layout(); plt.show()
''')

md('''
## 9. Criterion predictions

The dais gave one grade per paper, not criterion marks, so each predicted criterion is compared with
that one grade. In 2026, graders' criterion marks mostly followed their overall view, so the predicted
total is expected to do best.
''')
code('''
targets = list(CRIT)
fig, ax = plt.subplots(figsize=(10, 3.4))
m = np.array([[spearmanr(scored.loc[scored.committee == c, f'{model}_{t}'], scored.loc[scored.committee == c, 'dais']).statistic
               for t in targets] for c in COMMITTEES for model in ['handcrafted', 'blend']])
rows = [f'{c}: {MODELS[model][0]}' for c in COMMITTEES for model in ['handcrafted', 'blend']]
im = ax.imshow(m, cmap='Blues', vmin=0, vmax=1, aspect='auto')
ax.set_xticks(range(len(targets)), [CRIT[t] for t in targets]); ax.set_yticks(range(len(rows)), rows); ax.grid(False)
for i in range(m.shape[0]):
    for j in range(m.shape[1]):
        ax.text(j, i, f'{m[i, j]:.2f}', ha='center', va='center', fontsize=9, color='white' if m[i, j] > .6 else INK)
ax.set_title('Spearman of each predicted criterion with the dais grade', loc='left')
plt.colorbar(im, ax=ax, fraction=.02); plt.tight_layout(); plt.show()
''')

md('''
## 10. Top papers

Awards go to the top of a committee. For each k: how many of the dais's top k the model also put in
its top k, against what random ordering would give (k squared over n).
''')
code('''
rows = []
for c in COMMITTEES:
    d = scored[scored.committee == c]
    n = len(d)
    dais_order = d.sort_values('dais', ascending=False).country.tolist()
    for m in ['blend', 'handcrafted', 'word_count']:
        model_order = d.sort_values(m, ascending=False).country.tolist()
        for k in [1, 3, 5, 10]:
            rows.append(dict(committee=c, model=MODELS[m][0], k=k, overlap=len(set(dais_order[:k]) & set(model_order[:k])),
                             random=k * k / n))
top = pd.DataFrame(rows)
fig, axes = plt.subplots(1, 2, figsize=(12, 3.8), sharey=True)
for ax, c in zip(axes, COMMITTEES):
    t = top[top.committee == c]
    for j, m in enumerate(['blend', 'handcrafted', 'word_count']):
        s = t[t.model == MODELS[m][0]]
        ax.bar(np.arange(4) + (j - 1) * .25, s.overlap / s.k, .23, color=MODELS[m][1], label=MODELS[m][0],
               edgecolor='white', linewidth=1.5)
    s = t[t.model == 'Blend']
    ax.scatter(np.arange(4), s.random / s.k, marker='_', s=400, color=INK, label='random', zorder=3)
    ax.set_xticks(range(4), [f'top {k}' for k in [1, 3, 5, 10]]); ax.set_ylim(0, 1)
    ax.set_ylabel('share of the dais top k found'); ax.set_title(c, loc='left')
axes[0].legend(fontsize=8)
plt.tight_layout(); plt.show()
for c in COMMITTEES:
    d = scored[scored.committee == c]
    side = pd.DataFrame({'dais top 10': d.sort_values('dais', ascending=False).apply(lambda r: f'{r.country} ({r.dais:g})', axis=1).values[:10],
                         'blend top 10': d.sort_values('blend', ascending=False).apply(lambda r: f'{r.country} ({r.dais:g})', axis=1).values[:10]},
                        index=range(1, 11))
    display(Markdown(f'**{c}**')); display(side)
''')

md('''
## 11. Position paper vs diplomacy

The sheets also hold each delegate's diplomacy score and best-delegate total. Does the position-paper
grade relate to how the delegate performed in committee, and does the model's score?
''')
code('''
rows = []
fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), sharey=True)
for ax, c in zip(axes, COMMITTEES):
    d = scored[(scored.committee == c) & (scored.diplomacy > 0)]
    ax.scatter(d.diplomacy, d.dais, s=34, color=CC[c], edgecolor='white', linewidth=.8, zorder=3)
    ax.set_xlabel('diplomacy score'); ax.set_ylabel('position-paper grade')
    ax.set_title(f'{c} (rho {spearmanr(d.diplomacy, d.dais).statistic:.2f}, n {len(d)})', loc='left')
    rows.append(dict(committee=c, papers=len(d), paper_vs_diplomacy=spearmanr(d.diplomacy, d.dais).statistic,
                     blend_vs_diplomacy=spearmanr(d.blend, d.diplomacy).statistic,
                     paper_vs_best_delegate=spearmanr(d.best_delegate, d.dais).statistic))
plt.tight_layout(); plt.show()
display(pd.DataFrame(rows).set_index('committee'))
display(Markdown('Delegates with a diplomacy score of 0 are left out. The best-delegate total includes the '
                 'position-paper grade, so its correlation with it is inflated by construction.'))
''')

md('''
## 12. Robustness

The headline rho under other inclusion rules: counting zero grades as the lowest papers, dropping papers
the text pipeline flagged, and dropping papers with only one file.
''')
code('''
def flagged(f):
    serious = ('ambiguous_section_boundaries', 'sources_unavailable', 'word_pdf_mismatch', 'missing_rubric_sections',
               'unreadable', 'empty_text', 'short_text')
    return any(s in f for s in serious)

rows = []
with_zeros = papers[papers.status.isin(['scored', 'graded 0'])]
for c in COMMITTEES:
    variants = {'scored (headline)': scored[scored.committee == c],
                'zeros counted as last': with_zeros[with_zeros.committee == c],
                'no serious extraction flag': scored[(scored.committee == c) & ~scored['flags'].map(flagged)],
                'both Word and PDF present': scored[(scored.committee == c) & (scored.files == 'pdf+word')]}
    for label, d in variants.items():
        rows.append(dict(committee=c, papers=label, n=len(d),
                         **{MODELS[m][0]: spearmanr(d[m], d.dais).statistic for m in MODELS}))
robust = pd.DataFrame(rows).set_index(['committee', 'papers'])
display(robust)
''')

md('''
## 13. Summary

Computed from the cells above, so it stays correct if the data change.
''')
code('''
lines = []
for c in COMMITTEES:
    a = agreement[agreement.committee == c].set_index('key')
    d = scored[scored.committee == c]
    lines.append(f'- **{c}** ({len(d)} papers, grade SD {d.dais.std(ddof=1):.1f}): blend rho '
                 f'{a.loc["blend", "spearman"]:.2f} ({a.loc["blend", "low"]:.2f} to {a.loc["blend", "high"]:.2f}), '
                 f'hand-crafted {a.loc["handcrafted", "spearman"]:.2f}, word count {a.loc["word_count", "spearman"]:.2f}.')
lines.append(f'- 2026 references: single human grader {REF["Single human grader (2026)"]:.2f}, '
             f'hand-crafted {REF["Hand-crafted, held out (2026)"]:.2f}, blend {REF["Blend, held out (2026)"]:.2f}.')
display(Markdown('\\n'.join(lines)))
''')

notebook = dict(cells=cells, metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3'),
                                           language_info=dict(name='python'), colab=dict(provenance=[])),
                nbformat=4, nbformat_minor=5)
path = Path(__file__).resolve().parents[1] / 'notebooks' / 'PaperGrader_beymun2025_hrc.ipynb'
path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'Wrote {path}')
