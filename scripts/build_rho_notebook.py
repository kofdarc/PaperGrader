"""Build the local rho explorer notebook (no data or outputs embedded).

Run: python scripts/build_rho_notebook.py
Writes notebooks/PaperGrader_rho_explorer.ipynb.
"""
import json
from pathlib import Path
from textwrap import dedent

cells = []


def md(source):
    cells.append(dict(cell_type='markdown', metadata={}, source=dedent(source).strip() + '\n'))


def code(source):
    cells.append(dict(cell_type='code', metadata={}, execution_count=None, outputs=[],
                      source=dedent(source).strip() + '\n'))


md('''
# PaperGrader: rho explorer

Where the model's within-committee Spearman (rho) comes from, by committee, section and grader,
and a playground for trying to raise it.

**Local only.** It reads `data/grades.csv` and files under `artifacts/`, including the dataset. Outputs show anonymous
paper and grader IDs and committee names, so don't publish an executed copy. Paper text is read
only to compute the hand-crafted counts and is never shown.

**Metric.** As in `baselines.py`: committees are held out five at a time, ten repeats (seed
20261026). For each committee, rho is averaged over repeats, then committees are averaged with
equal weight. Model rho is measured against the grader-corrected labels.

**Overfitting warning.** Every experiment here reuses the same 24 committees. Try many variants,
keep the best, and the winning rho will be optimistic. Each experiment therefore reports a paired
committee-bootstrap interval against the deployed model. Treat a gain as real only when the
interval clears zero, and confirm it at the next conference.

Sections:

1. Data by committee
2. Human agreement: the ceiling
3. Model rho by committee and section
4. Rho by grader
5. Where the signal is: feature by target
6. Optimization playground
7. Largest rank disagreements
8. Experiment log
''')

code('''
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

ROOT = Path.cwd() if (Path.cwd() / 'baselines.py').exists() else Path.cwd().parent
sys.path.insert(0, str(ROOT))
import json
from baselines import (TARGETS, balanced_group_folds, bootstrap_interval, center_by_group, choose_alpha,
                       extract_features, fit_ridge, spearman, standardize)

get_ipython().run_line_magic('matplotlib', 'inline')
pd.set_option('display.width', 200, 'display.max_columns', 40, 'display.precision', 3)

SEED, FOLDS, REPEATS = 20261026, 5, 10        # Same as the deployed evaluation.
FAST_REPEATS = 3                              # For sweeps; confirm winners with REPEATS.
ALPHAS = [0.1, 1, 10, 100, 1000, 10000]
BOOT_SEED, BOOTSTRAPS = 20261029, 10000
NAMES = dict(crit1_intro='Introduction', crit2_national='National', crit3_international='International',
             crit4_resolutions='Resolutions', crit5_format='Format', total='Total')
CRITERIA = TARGETS[:5]

# The 683 section-cleared papers of the deployed run, in its order. Features, labels and weights
# are rebuilt from the dataset as baselines.py does, so the baseline reproduces exactly.
eligible = set(pd.read_csv(ROOT / 'artifacts/baselines/minilm/features.csv').paper_id)
with open(ROOT / 'artifacts/dataset/candidates.jsonl', encoding='utf-8') as stream:
    records = [r for r in map(json.loads, stream) if r['paper_id'] in eligible]
papers = pd.DataFrame(dict(paper_id=[r['paper_id'] for r in records], committee=[r['committee'] for r in records]))
features = pd.concat([papers, pd.DataFrame([extract_features(r) for r in records])], axis=1)
FEATURES = [c for c in features.columns if c not in ('paper_id', 'committee')]
grades = pd.read_csv(ROOT / 'data/grades.csv')
grades = grades[grades.paper_id.isin(papers.paper_id) & (grades[CRITERIA].sum(axis=1) > 0)].copy()
offsets = pd.read_csv(ROOT / 'artifacts/prepared/grader_offsets.csv')

committees = papers.committee.to_numpy()
WEIGHTS = np.asarray([float(r.get('weight', 1.0)) for r in records])
Y = center_by_group(np.asarray([[r['targets'][t] for t in TARGETS] for r in records]), committees)  # corrected, centered
del records  # holds paper text; nothing below needs it
display(Markdown(f'**{len(papers)} papers, {papers.committee.nunique()} committees, '
                 f'{len(grades)} grades by {grades.grader_id.nunique()} graders.**'))
''')

code('''
def rho(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 3 or np.std(a[ok]) < 1e-12 or np.std(b[ok]) < 1e-12:
        return np.nan
    return spearman(a[ok], b[ok])


def heatmap(frame, title, diverging=False, fmt='{:.2f}', ax=None, vmax=None):
    """Annotated heatmap; diverging centres the colours on zero."""
    values = frame.to_numpy(float)
    ax = ax or plt.subplots(figsize=(1.1 * frame.shape[1] + 4, 0.32 * frame.shape[0] + 1.5))[1]
    if diverging:
        limit = vmax or np.nanmax(np.abs(values))
        image = ax.imshow(values, cmap='RdBu', vmin=-limit, vmax=limit, aspect='auto')
    else:
        image = ax.imshow(values, cmap='viridis', vmin=0 if vmax is None else None, vmax=vmax, aspect='auto')
    ax.set_xticks(range(frame.shape[1]), frame.columns, rotation=30, ha='right')
    ax.set_yticks(range(frame.shape[0]), [str(i)[:42] for i in frame.index], fontsize=8)
    for (i, j), v in np.ndenumerate(values):
        if np.isfinite(v):
            ax.text(j, i, fmt.format(v), ha='center', va='center', fontsize=7,
                    color='black' if diverging or v > np.nanmean(values) else 'white')
    ax.set_title(title)
    plt.colorbar(image, ax=ax, fraction=0.03)
    return ax


def committee_rho(prediction_runs, target, truth=None):
    """Per-committee rho averaged over repeats; prediction_runs is (repeats, papers).

    truth: another centered label matrix to score against (default: the corrected labels Y)."""
    y = (Y if truth is None else truth)[:, TARGETS.index(target)]
    runs = np.atleast_2d(prediction_runs)
    out = {}
    for committee in sorted(set(committees)):
        mask = committees == committee
        values = [rho(run[mask], y[mask]) for run in runs]
        values = [v for v in values if np.isfinite(v)]
        out[committee] = np.mean(values) if values else np.nan
    return pd.Series(out, name=target)


def cv_predict(columns, target, repeats=REPEATS, alphas=ALPHAS, fixed_alpha=None, matrix=None, train_on=None):
    """Committee-held-out ridge exactly as baselines.py; returns (repeats, papers) predictions.

    columns: feature names from FEATURES (or a matrix passed in directly).
    train_on: another centered label matrix to train on (default: the corrected labels Y)."""
    x = matrix if matrix is not None else features[columns].to_numpy(float)
    x = center_by_group(x, committees)
    t = TARGETS.index(target)
    y = (Y if train_on is None else train_on)[:, t]
    runs = np.zeros((repeats, len(y)))
    for repeat in range(repeats):
        for fold, held in enumerate(balanced_group_folds(list(committees), FOLDS, SEED + repeat)):
            test = np.isin(committees, held)
            train_x, test_x = standardize(x[~test], x[test])
            alpha = fixed_alpha or choose_alpha(train_x, y[~test], WEIGHTS[~test], committees[~test], alphas,
                                                SEED + 1000 * repeat + 10 * fold + t)
            runs[repeat, test] = test_x @ fit_ridge(train_x, y[~test], WEIGHTS[~test], alpha)
    return runs


def paired(candidate, baseline):
    """Mean committee difference with a committee-bootstrap 95% interval and committees ahead."""
    diff = (candidate - baseline).dropna()
    low, high = bootstrap_interval(diff.to_numpy(), BOOT_SEED, BOOTSTRAPS)
    return dict(diff=diff.mean(), low=low, high=high, ahead=f'{(diff > 0).sum()}/{len(diff)}')


EXPERIMENTS = []


def record(name, target, candidate, baseline, note=''):
    """Score an experiment against the baseline and keep it in the log (section 8)."""
    row = dict(experiment=name, target=NAMES[target], rho=candidate.mean(), baseline=baseline.mean(),
               **paired(candidate, baseline), note=note)
    EXPERIMENTS[:] = [r for r in EXPERIMENTS if (r['experiment'], r['target']) != (name, row['target'])]
    EXPERIMENTS.append(row)
    return row
''')

md('''
## 1. Data by committee

Rho can only be as good as the spread it ranks. Committees with few papers, a narrow score
range, or many tied totals give noisy, low rho whatever the model does.
''')

code('''
paper_mean = grades.groupby('paper_id')[TARGETS].mean()
per_paper = paper_mean.join(papers.set_index('paper_id'))
rows = []
for committee, block in grades.groupby('committee'):
    totals = per_paper[per_paper.committee == committee]['total']
    rows.append(dict(committee=committee, papers=block.paper_id.nunique(), graders=block.grader_id.nunique(),
                     grades_per_paper=len(block) / block.paper_id.nunique(),
                     total_mean=totals.mean(), total_sd=totals.std(),
                     tied_share=1 - totals.round(1).nunique() / len(totals),
                     topic=block.topic.iloc[0]))
by_committee = pd.DataFrame(rows).set_index('committee').sort_values('papers', ascending=False)
display(by_committee)
''')

code('''
order = per_paper.groupby('committee')['total'].median().sort_values().index
fig, ax = plt.subplots(figsize=(10, 7))
ax.boxplot([per_paper.loc[per_paper.committee == c, 'total'] for c in order],
           tick_labels=[c[:42] for c in order], orientation='horizontal')
ax.set_xlabel('Mean total per paper (all graders)'); ax.set_title('Total scores by committee')
plt.tight_layout(); plt.show()

spread = per_paper.groupby('committee')[CRITERIA].std() / per_paper.groupby('committee')[CRITERIA].mean()
heatmap(spread.rename(columns=NAMES).loc[order[::-1]], 'Spread of each criterion (SD / mean): low = little to rank')
plt.show()
''')

md('''
## 2. Human agreement: the ceiling

For each grade, compare the grader's score with the mean of the *other* graders on the same paper.
A committee's human rho is how well one grader ranks papers like their colleagues. Model rho near
this level is about as good as a person; far above it suggests the label is noisy rather than the
model being superhuman.
''')

code('''
def leave_one_out(frame=grades):
    """Each grade beside the mean of the other graders on the same paper."""
    sums = frame.groupby('paper_id')[TARGETS].transform('sum')
    counts = frame.groupby('paper_id')[TARGETS[0]].transform('count')
    peers = (sums - frame[TARGETS]).div(counts - 1, axis=0)
    out = frame[['paper_id', 'committee', 'grader_id'] + TARGETS].copy()
    for t in TARGETS:
        out['peer_' + t] = peers[t].where(counts > 1)
    return out

loo = leave_one_out()

def human_rho(frame, target, minimum=5):
    """Per committee: mean over graders of rho(grader, peers) on that grader's papers."""
    per_grader = (frame.dropna(subset=['peer_' + target]).groupby(['committee', 'grader_id'])
                  .apply(lambda g: rho(g[target], g['peer_' + target]) if len(g) >= minimum else np.nan,
                         include_groups=False))
    return per_grader.groupby('committee').mean()

human = pd.DataFrame({t: human_rho(loo, t) for t in TARGETS})
heatmap(human.rename(columns=NAMES), 'Human rho: one grader vs the others, by committee')
plt.show()
display(human.mean().rename(NAMES).to_frame('mean human rho').T)
''')

md('''
## 3. Model rho by committee and section

The deployed model is recomputed here, fold for fold. The check below confirms it matches
`artifacts/baselines/minilm/summary.csv` (total 0.648).
''')

code('''
baseline_runs = {t: cv_predict(FEATURES, t) for t in TARGETS}
baseline = pd.DataFrame({t: committee_rho(baseline_runs[t], t) for t in TARGETS})
saved = pd.read_csv(ROOT / 'artifacts/baselines/minilm/summary.csv').query("model == 'handcrafted'")
check = pd.DataFrame(dict(recomputed=baseline.mean(), saved=saved.set_index('target')['mean_spearman']))
display(check.rename(index=NAMES).T)
assert np.allclose(check.recomputed, check.saved, atol=1e-6), 'Recomputed baseline does not match the saved run'
''')

code('''
fig, axes = plt.subplots(1, 2, figsize=(18, 9))
heatmap(baseline.rename(columns=NAMES), 'Model rho by committee', ax=axes[0])
gap = (baseline - human).rename(columns=NAMES)
heatmap(gap, 'Model minus human (blue = model ahead)', diverging=True, ax=axes[1])
axes[1].set_yticks([])
plt.tight_layout(); plt.show()

summary = pd.DataFrame(dict(model=baseline.mean(), human=human.mean(), worst_committee=baseline.idxmin(),
                            worst=baseline.min(), best=baseline.max())).rename(index=NAMES)
display(summary)
''')

code('''
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
size = papers.committee.value_counts()
for ax, t in zip(axes, ['total', 'crit1_intro']):
    ax.scatter(size.loc[baseline.index], baseline[t])
    for c in baseline.index:
        ax.annotate(c[:18], (size[c], baseline.loc[c, t]), fontsize=6)
    ax.axhline(baseline[t].mean(), ls='--', lw=1)
    ax.set_xlabel('Papers in committee'); ax.set_ylabel('rho'); ax.set_title(f'{NAMES[t]}: rho vs committee size')
plt.tight_layout(); plt.show()
''')

md('''
## 4. Rho by grader

For each grader: how many papers they marked, how spread out their totals are, their severity
offset (positive = generous, from the label correction), their agreement with colleagues, and how
well the model ranks *their* scores. A grader the model disagrees with but colleagues agree with
points at something the model misses. A grader nobody agrees with is noise in the label.

Change `GRADER_TARGET` to look at one section.
''')

code('''
GRADER_TARGET = 'total'
MIN_PAPERS = 5

model_oof = pd.DataFrame({t: baseline_runs[t].mean(axis=0) for t in TARGETS}, index=papers.paper_id)
t = GRADER_TARGET
frame = loo.join(model_oof[[t]].rename(columns={t: 'model'}), on='paper_id')
frame['label'] = frame.paper_id.map(pd.Series(Y[:, TARGETS.index(t)], index=papers.paper_id))
offset_col = t if t in offsets.columns else None
rows = []
for (committee, grader), g in frame.groupby(['committee', 'grader_id']):
    if len(g) < MIN_PAPERS:
        continue
    severity = (offsets.query('committee == @committee and grader_id == @grader')[offset_col].mean()
                if offset_col else np.nan)
    rows.append(dict(committee=committee, grader=grader, papers=len(g), score_sd=g[t].std(),
                     severity=severity, rho_vs_peers=rho(g[t], g['peer_' + t]),
                     model_vs_grader=rho(g['model'], g[t]), model_vs_label=rho(g['model'], g['label'])))
graders = pd.DataFrame(rows)
graders['model_minus_peers'] = graders.model_vs_grader - graders.rho_vs_peers
display(Markdown(f'**{NAMES[t]}: {len(graders)} graders with at least {MIN_PAPERS} papers.** '
                 'Sorted by how much worse the model ranks them than their colleagues do.'))
display(graders.sort_values('model_minus_peers').reset_index(drop=True))
''')

code('''
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
ax = axes[0]
ax.scatter(graders.rho_vs_peers, graders.model_vs_grader, s=graders.papers * 3, alpha=.6)
ax.plot([-.5, 1], [-.5, 1], ls='--', lw=1, color='grey')
for _, r in graders.iterrows():
    ax.annotate(r.grader, (r.rho_vs_peers, r.model_vs_grader), fontsize=6)
ax.set_xlabel('Grader vs colleagues'); ax.set_ylabel('Model vs grader')
ax.set_title(f'{NAMES[t]}: below the line = model ranks this grader worse than colleagues do')
ax = axes[1]
ax.scatter(graders.score_sd, graders.rho_vs_peers, alpha=.6)
ax.set_xlabel(f'SD of the grader\\'s {NAMES[t].lower()} scores'); ax.set_ylabel('Grader vs colleagues')
ax.set_title('Graders who barely spread their scores agree less')
plt.tight_layout(); plt.show()
''')

code('''
# Every section at once: mean over graders of each agreement, per target.
def grader_table(target):
    f = loo.join(model_oof[[target]].rename(columns={target: 'model'}), on='paper_id')
    out = []
    for (c, g_id), g in f.groupby(['committee', 'grader_id']):
        if len(g) >= MIN_PAPERS:
            out.append(dict(peers=rho(g[target], g['peer_' + target]), model=rho(g['model'], g[target])))
    return pd.DataFrame(out).mean()

display(pd.DataFrame({NAMES[t]: grader_table(t) for t in TARGETS}).rename(
    index=dict(peers='grader vs colleagues', model='model vs grader')))
''')

md('''
## 5. Where the signal is: feature by target

Each feature's own within-committee rho with each corrected label, averaged over committees. Strong,
consistent single features are what ridge can use. A section whose row is pale everywhere needs
new features rather than tuning.
''')

code('''
signal = pd.DataFrame({
    NAMES[t]: {f: np.nanmean([rho(features.loc[committees == c, f], Y[committees == c, TARGETS.index(t)])
                              for c in sorted(set(committees))]) for f in FEATURES}
    for t in TARGETS})
heatmap(signal, 'Single-feature rho with each label (mean over committees)', diverging=True)
plt.show()
''')

md('''
## 6. Optimization playground

Every cell scores a variant against the deployed model with the same folds, adds it to the
experiment log, and prints the paired difference. Sweeps use `FAST_REPEATS`; re-run a winner with
`REPEATS` before believing it.

### 6a. Ridge penalty

The deployed model picks the penalty in an inner split. This shows rho at each fixed penalty.
''')

code('''
alpha_curve = pd.DataFrame({NAMES[t]: {a: committee_rho(cv_predict(FEATURES, t, FAST_REPEATS, fixed_alpha=a), t).mean()
                                         for a in ALPHAS} for t in TARGETS})
ax = alpha_curve.plot(logx=True, marker='o', figsize=(8, 4.5))
for t in TARGETS:
    ax.axhline(baseline[t].mean(), lw=.5, ls=':', color='grey')
ax.set_xlabel('Ridge penalty (fixed)'); ax.set_ylabel('mean rho'); ax.set_title('Rho by penalty (dotted = deployed)')
plt.show()
''')

md('''
### 6b. Drop one feature

Positive = rho goes *up* without that feature. Small differences here are noise. Look for
features that hurt across several sections.
''')

code('''
ablation = {}
for t in TARGETS:
    fast_base = committee_rho(cv_predict(FEATURES, t, FAST_REPEATS), t)
    ablation[NAMES[t]] = {f: (committee_rho(cv_predict([x for x in FEATURES if x != f], t, FAST_REPEATS), t)
                              - fast_base).mean() for f in FEATURES}
ablation = pd.DataFrame(ablation)
heatmap(ablation, 'Change in rho when the feature is dropped (red = feature helps)', diverging=True, fmt='{:+.3f}')
plt.show()
''')

md('''
### 6c. Section-specific features

The deployed model gives every section all 15 features. Here each section gets only its own word
count plus the paper-wide features. Edit `SECTION_FEATURES` to try other sets.
''')

code('''
GLOBAL = ['sentence_count', 'mean_word_length', 'lexical_diversity', 'digit_count', 'reference_word_count',
          'reference_url_count', 'reference_entries']
SECTION_FEATURES = {
    'crit1_intro': ['words_introduction'] + GLOBAL,
    'crit2_national': ['words_national', 'treaty_mentions', 'un_body_mentions'] + GLOBAL,
    'crit3_international': ['words_international', 'treaty_mentions', 'un_body_mentions'] + GLOBAL,
    'crit4_resolutions': ['words_resolutions', 'proposal_mentions', 'un_body_mentions'] + GLOBAL,
}
for t, cols in SECTION_FEATURES.items():
    r = record('section-specific features', t, committee_rho(cv_predict(cols, t), t), baseline[t])
    print(f"{NAMES[t]:<14} {r['rho']:.3f} vs {r['baseline']:.3f}  diff {r['diff']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f})")
''')

md('''
### 6d. Log-transformed counts

Counts are skewed: one paper with 900 words can dominate. `log1p` compresses the long tail.
''')

code('''
COUNTS = [f for f in FEATURES if f.startswith(('words_', 'word_count', 'sentence', 'digit', 'treaty', 'un_body',
                                                'proposal', 'reference'))]
logged = features[FEATURES].copy()
logged[COUNTS] = np.log1p(logged[COUNTS])
for t in TARGETS:
    r = record('log1p counts', t, committee_rho(cv_predict(None, t, matrix=logged.to_numpy(float)), t), baseline[t])
    print(f"{NAMES[t]:<14} {r['rho']:.3f}  diff {r['diff']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f})")
''')

md('''
### 6e. Endnote features

The 13 endnote features from `citations.py`, if `artifacts/citations/features.csv` exists.
''')

code('''
path = ROOT / 'artifacts/citations/features.csv'
if path.exists():
    from citations import FEATURES as cite_cols   # the 13 used by baselines.py --citations
    cites = pd.read_csv(path).set_index('paper_id').loc[papers.paper_id]
    combined = np.column_stack([features[FEATURES].to_numpy(float), cites[cite_cols].to_numpy(float)])
    for t in TARGETS:
        r = record('+ endnote features', t, committee_rho(cv_predict(None, t, matrix=combined), t), baseline[t])
        print(f"{NAMES[t]:<14} {r['rho']:.3f}  diff {r['diff']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f})")
else:
    print('No endnote features; run citations.py first.')
''')

md('''
### 6f. Total from the sections

Instead of a separate total model, add up the five section predictions, each weighted by that
section's label spread.
''')

code('''
section_sum = sum(baseline_runs[t] * Y[:, TARGETS.index(t)].std() / baseline_runs[t].std() for t in CRITERIA)
r = record('total = sum of sections', 'total', committee_rho(section_sum, 'total'), baseline['total'])
print(f"Total {r['rho']:.3f} vs {r['baseline']:.3f}  diff {r['diff']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f})")
''')

md('''
### 6g. Blend with the embedding model

`artifacts/baselines/minilm/predictions.csv` holds the out-of-fold predictions of the MiniLM +
hand-crafted model on the same folds. A weighted average of the two rankings is scored at each
weight. Choosing the weight here and scoring it on the same committees is optimistic.
''')

code('''
pred = pd.read_csv(ROOT / 'artifacts/baselines/minilm/predictions.csv',
                   usecols=['repeat', 'model', 'target', 'paper_id', 'predicted_centered'])
pred = pred[pred.model == 'embeddings_handcrafted']
other = {t: pred[pred.target == t].pivot(index='repeat', columns='paper_id', values='predicted_centered')
              [papers.paper_id].to_numpy() for t in TARGETS}

def zscore(runs):
    return (runs - runs.mean(axis=1, keepdims=True)) / runs.std(axis=1, keepdims=True)

blend = pd.DataFrame({NAMES[t]: {w: committee_rho((1 - w) * zscore(baseline_runs[t]) + w * zscore(other[t]), t).mean()
                                   for w in np.linspace(0, 1, 11)} for t in TARGETS})
ax = blend.plot(marker='o', figsize=(8, 4.5))
ax.set_xlabel('Weight on MiniLM + hand-crafted'); ax.set_ylabel('mean rho'); ax.set_title('Blending two models')
plt.show()
# Score the equal-weight blend, which can be fixed in advance, rather than the best weight above,
# which was chosen on these committees.
for t in TARGETS:
    candidate = committee_rho(0.5 * zscore(baseline_runs[t]) + 0.5 * zscore(other[t]), t)
    r = record('equal blend with MiniLM + hand-crafted', t, candidate, baseline[t],
               note=f'best weight here {blend[NAMES[t]].idxmax():.1f}')
    print(f"{NAMES[t]:<14} {r['rho']:.3f}  diff {r['diff']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f})")
''')

md('''
### 6h. Your experiment

Template: build any feature matrix with one row per paper, in `papers` order, and score it.
''')

code('''
# Example: add a squared word count, which lets the model reward length up to a point.
my_matrix = np.column_stack([features[FEATURES].to_numpy(float), features['word_count'] ** 2])
for t in ['total']:
    r = record('+ word_count squared', t, committee_rho(cv_predict(None, t, matrix=my_matrix), t), baseline[t])
    print(f"{NAMES[t]:<14} {r['rho']:.3f}  diff {r['diff']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f})")
''')

md('''
### 6i. Reliability-weighted label

The current label removes each grader's leniency offset, then averages graders **equally**
(shrinking papers with few grades). Here each grader is weighted by how consistent they are: the
inverse of their residual variance after the paper and leniency effects, shrunk toward the
committee average so that a grader with few papers is not trusted blindly.

Two different questions:

* **Fair test:** train on the weighted label, score against the current label. A gain means the
  weighted label is a better thing to learn from.
* **Yardstick change:** score the deployed model against the weighted label. A cleaner label is
  easier to rank, so a gain here is about the label, not the model. Don't compare it with 0.648.
''')

code('''
SHRINK_PAPERS = 5   # a grader's variance counts like this many papers of the committee average

def weighted_labels(shrink=SHRINK_PAPERS, fixed=None):
    """Leniency-corrected grades averaged with inverse residual-variance grader weights; centered.

    fixed: a Series of weights by grader_id to use instead (renormalised over each paper's graders)."""
    g = grades.merge(offsets.drop(columns='component'), on=['committee', 'grader_id'], how='left',
                     suffixes=('', '_offset'))
    corrected = pd.DataFrame({c: g[c] - g[c + '_offset'].fillna(0) for c in CRITERIA})
    corrected['total'] = corrected[CRITERIA].sum(axis=1)
    out, weights_used = {}, {}
    for t in TARGETS:
        frame = g[['paper_id', 'committee', 'grader_id']].assign(score=corrected[t])
        k = frame.groupby('paper_id').score.transform('count')
        resid = frame.score - frame.groupby('paper_id').score.transform('mean')
        # E[resid^2] = sigma^2 (k-1)/k for equal weights; undo that so k=2 and k=3 papers compare.
        frame['sq'] = (resid ** 2 * k / (k - 1)).where(k > 1)
        per = frame.dropna(subset=['sq']).groupby(['committee', 'grader_id']).sq.agg(['sum', 'count'])
        committee_mean = per['sum'].groupby('committee').sum() / per['count'].groupby('committee').sum()
        prior = committee_mean.reindex(per.index.get_level_values('committee')).to_numpy()
        variance = (per['sum'] + shrink * prior) / (per['count'] + shrink)
        if fixed is None:
            frame['w'] = 1 / frame.set_index(['committee', 'grader_id']).index.map(variance).to_numpy(float)
            frame['w'] = frame['w'].fillna(frame['w'].median())
        else:
            frame['w'] = frame.grader_id.map(fixed).astype(float)
        label = (frame.w * frame.score).groupby(frame.paper_id).sum() / frame.w.groupby(frame.paper_id).sum()
        out[t] = label.reindex(papers.paper_id).to_numpy()
        weights_used[t] = frame.groupby(['committee', 'grader_id']).w.first()
    return center_by_group(pd.DataFrame(out)[TARGETS].to_numpy(), committees), pd.DataFrame(weights_used)

W, grader_weights = weighted_labels()
same = pd.Series({NAMES[t]: np.nanmean([rho(Y[committees == c, i], W[committees == c, i])
                                         for c in sorted(set(committees))]) for i, t in enumerate(TARGETS)})
spread = (grader_weights / grader_weights.groupby('committee').transform('mean')).describe().loc[['min', '50%', 'max']]
display(Markdown('**How much the label changes** (within-committee rho between current and weighted label):'))
display(same.to_frame('rho(current, weighted)').T)
display(Markdown('**Grader weights relative to their committee average:**'))
display(spread.rename(columns=NAMES))
''')

code('''
rows = []
for t in TARGETS:
    trained = committee_rho(cv_predict(FEATURES, t, train_on=W), t)          # scored on the current label
    r = record('train on reliability-weighted label', t, trained, baseline[t], note='scored on current label')
    yardstick = committee_rho(baseline_runs[t], t, truth=W)                  # deployed model, new yardstick
    rows.append(dict(target=NAMES[t], deployed=baseline[t].mean(), trained_on_weighted=r['rho'],
                     diff=r['diff'], low=r['low'], high=r['high'], deployed_vs_weighted_label=yardstick.mean()))
display(pd.DataFrame(rows).set_index('target'))
display(Markdown('`trained_on_weighted` is the fair comparison with `deployed`. '
                 '`deployed_vs_weighted_label` uses a different yardstick.'))
''')

md('''
### 6j. Production dais weights

The conference's grading code weights each grader by dais role (for example 25:35:40),
renormalised over the graders of each paper. The coefficients are in `data/grader_weights.csv`, by
grader ID only; `fallback` marks graders given the 25% default. The same two questions as 6i,
plus a check of the premise: do graders with a higher coefficient agree more with their colleagues?
''')

code('''
path = ROOT / 'data/grader_weights.csv'
if path.exists():
    production = pd.read_csv(path).set_index('grader_id')
    P, _ = weighted_labels(fixed=production['weight'])
    same = pd.Series({NAMES[t]: np.nanmean([rho(Y[committees == c, i], P[committees == c, i])
                                             for c in sorted(set(committees))]) for i, t in enumerate(TARGETS)})
    display(Markdown('**How much the label changes** (within-committee rho between current and production-weighted):'))
    display(same.to_frame('rho(current, production)').T)
    rows = []
    for t in TARGETS:
        trained = committee_rho(cv_predict(FEATURES, t, train_on=P), t)
        r = record('train on production dais weights', t, trained, baseline[t], note='scored on current label')
        rows.append(dict(target=NAMES[t], deployed=baseline[t].mean(), trained_on_production=r['rho'],
                         diff=r['diff'], low=r['low'], high=r['high'],
                         deployed_vs_production_label=committee_rho(baseline_runs[t], t, truth=P).mean()))
    display(pd.DataFrame(rows).set_index('target'))

    # Premise check: weight relative to committee colleagues against agreement with colleagues.
    check = graders.merge(production, left_on='grader', right_index=True)
    check['relative_weight'] = check.weight / check.groupby('committee').weight.transform('mean')
    assigned = check[check.fallback == 0]
    display(Markdown(f"**Do higher-weighted graders agree more with colleagues?** ({NAMES[GRADER_TARGET]}) "
                     f"rho(relative weight, agreement) = {rho(assigned.relative_weight, assigned.rho_vs_peers):.2f} "
                     f"over {len(assigned)} graders with an assigned role; "
                     f"fallback graders agree at {check[check.fallback == 1].rho_vs_peers.mean():.2f} on average "
                     f"against {assigned.rho_vs_peers.mean():.2f} for the others."))
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(check.relative_weight, check.rho_vs_peers, c=check.fallback, cmap='coolwarm', alpha=.7)
    ax.set_xlabel('Weight relative to committee average'); ax.set_ylabel('Agreement with colleagues')
    ax.set_title('Dais weight vs agreement (red = 25% fallback)'); plt.show()
else:
    print('No data/grader_weights.csv.')
''')

md('''
## 7. Largest rank disagreements

Within each committee, the papers whose model rank differs most from their label rank. Open them
in the review app (`python review_app.py`) to see what the model misses.
''')

code('''
DISAGREE_TARGET, TOP = 'total', 15
t = DISAGREE_TARGET
frame = papers.assign(label=Y[:, TARGETS.index(t)], model=baseline_runs[t].mean(axis=0))
frame['label_rank'] = frame.groupby('committee').label.rank(pct=True)
frame['model_rank'] = frame.groupby('committee').model.rank(pct=True)
frame['rank_gap'] = frame.model_rank - frame.label_rank
worst = frame.reindex(frame.rank_gap.abs().sort_values(ascending=False).index).head(TOP)
display(worst.merge(features[['paper_id', 'word_count', 'proposal_mentions', 'reference_entries']], on='paper_id')
        .round(2).reset_index(drop=True))
display(Markdown('Positive gap = the model ranks the paper higher than the graders did.'))
''')

md('''
## 8. Experiment log

Everything scored above, best first. `low`/`high` is the 95% committee-bootstrap interval of the
difference from the deployed model. Saved to `artifacts/analytics/rho_experiments.csv`.
''')

code('''
log = pd.DataFrame(EXPERIMENTS).sort_values('diff', ascending=False)
log['clears_zero'] = log.low > 0
display(log.reset_index(drop=True))
out = ROOT / 'artifacts/analytics/rho_experiments.csv'
out.parent.mkdir(parents=True, exist_ok=True)
log.to_csv(out, index=False)
''')

notebook = dict(cells=cells, metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3'),
                                           language_info=dict(name='python')), nbformat=4, nbformat_minor=5)
for index, cell in enumerate(notebook['cells']):
    cell['id'] = f'cell-{index:02d}'
path = Path(__file__).resolve().parent.parent / 'notebooks' / 'PaperGrader_rho_explorer.ipynb'
path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'Wrote {path}')
