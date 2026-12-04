"""Build the standalone Colab grades-analysis notebook (no input data embedded)."""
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
# PaperRanker: grade analytics

Analyze `grades.csv`, one row per paper/grader assessment, for the final **692-paper cohort**
with both a verified PDF and a verified Word file. The cohort was filtered locally before
this notebook. This notebook needs only `grades.csv`; paper text, names, the identity key,
and storage credentials are not needed.

**Colab:** open this `.ipynb` at [Google Colab](https://colab.research.google.com/),
choose Runtime > Run all, and upload the final `grades.csv` when prompted.
Uploading grades sends them to your Google runtime. Do not upload `papers.csv` or the identity key.
For local use, install `requirements-analysis.txt` in the project venv and open the notebook in Jupyter.

The analysis covers coverage, data quality, score distributions, rubric usage, committee
variation, within-paper disagreement, and each grader's agreement with their peers.
It is exploratory: committee/topic effects and grading-panel differences are confounded.
No trained model, causal bias estimate, or calibrated confidence score is produced.
`total` is the sum of the five rubric scores before coordinator penalties.
''')

code('''
from pathlib import Path
import hashlib
import json
import platform
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, pearsonr
from IPython.display import display, Markdown
get_ipython().run_line_magic('matplotlib', 'inline')

SEED = 20261021
EXPECTED_PAPERS = 692  # Change only when intentionally analyzing a different cohort.
EXCLUDE_ALL_ZERO = True  # Provisional unfinished grades; sensitivity is shown below.
DISAGREEMENT_THRESHOLD = 20  # Total-score range in points; a review flag, not an exclusion.
BOOTSTRAPS = 2000
CRITERIA = ['crit1_intro', 'crit2_national', 'crit3_international',
            'crit4_resolutions', 'crit5_format']
LABELS = ['Introduction', 'National', 'International', 'Resolutions', 'Format']
DEFAULT_MAX = np.array([15, 20, 20, 40, 5], dtype=float)
ICC_MAX = np.array([15, 25, 35, 20, 5], dtype=float)
ICC = 'International Criminal Court'
plt.rcParams.update({'figure.dpi': 115, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.titlesize': 12,
                     'axes.labelsize': 10, 'font.size': 10})
pd.set_option('display.max_rows', 80)
pd.set_option('display.max_columns', 15)
pd.set_option('display.float_format', lambda value: f'{value:.2f}')
print('Python:', platform.python_version(), 'pandas:', pd.__version__,
      'NumPy:', np.__version__, 'matplotlib:', matplotlib.__version__)
''')

md('''
## 1. Load the final grades table

The cell looks for the project CSV locally or in Colab's `/content` directory.
It prompts for an upload only if no file is found. A SHA-256 digest records exactly
which input was analyzed. Original rows are preserved in `raw`.
''')
code('''
candidates = [Path('data/grades.csv'), Path('../data/grades.csv'),
              Path('grades.csv'), Path('/content/grades.csv')]
source = next((path for path in candidates if path.is_file()), None)
if source is None:
    try:
        from google.colab import files
    except ImportError:
        raise FileNotFoundError('Place grades.csv in data/ or next to this notebook.') from None
    uploaded = files.upload()
    if 'grades.csv' not in uploaded:
        raise ValueError('Upload the final file named grades.csv, then rerun this cell.')
    source = Path('grades.csv')
input_sha256 = hashlib.sha256(source.read_bytes()).hexdigest()
raw = pd.read_csv(source, dtype={'paper_id': str, 'grader_id': str})
required = ['paper_id', 'committee', 'topic', 'grader_id'] + CRITERIA + ['total']
assert set(required) <= set(raw.columns), 'Missing required columns'
assert not raw[['paper_id', 'committee', 'grader_id']].isna().any().any(), 'Missing identifiers'
assert not raw.duplicated(['paper_id', 'grader_id']).any(), 'Resolve duplicate paper/grader rows'
assert raw.groupby('paper_id')['committee'].nunique().eq(1).all(), 'Paper has multiple committees'
assert raw.paper_id.nunique() == EXPECTED_PAPERS, 'Unexpected paper cohort; check input file'
for column in CRITERIA + ['total']:
    raw[column] = pd.to_numeric(raw[column], errors='coerce')
overview = pd.Series({'Papers': raw.paper_id.nunique(), 'Grade rows': len(raw),
                     'Committees': raw.committee.nunique(), 'Graders': raw.grader_id.nunique()},
                    name='Raw cohort')
display(overview.to_frame())
print('Input SHA-256:', input_sha256)
''')

md('''
## 2. Audit scores before analysis

Rubric maxima are 15 / 20 / 20 / 40 / 5. ICC uses 15 / 25 / 35 / 20 / 5.
These values come from the export audit and should be checked against authoritative
rubric metadata before final research conclusions. Both rubrics total 100 points.

Rows with missing/nonfinite values, scores outside the rubric, or totals inconsistent
with the criterion sum are excluded from the analytical view, never silently clipped.
All-zero rows remain visible in the audit and can be included using the setting above.
Identifier variants are flagged for review, not automatically merged.
''')
code('''
maxima = pd.DataFrame(np.tile(DEFAULT_MAX, (len(raw), 1)), index=raw.index, columns=CRITERIA)
maxima.loc[raw.committee.eq(ICC), CRITERIA] = ICC_MAX
scores = raw[CRITERIA]
finite = pd.Series(np.isfinite(raw[CRITERIA + ['total']].to_numpy()).all(axis=1), index=raw.index)
outside = scores.lt(0) | scores.gt(maxima)
total_mismatch = ~np.isclose(scores.sum(axis=1, min_count=5), raw.total, equal_nan=False)
all_zero = scores.eq(0).all(axis=1)
bad = ~finite | outside.any(axis=1) | total_mismatch
audit = raw[['paper_id', 'committee', 'grader_id']].copy()
audit['nonfinite'] = ~finite
audit['out_of_range'] = outside.any(axis=1)
audit['total_mismatch'] = total_mismatch
audit['all_zero'] = all_zero
flagged = audit.loc[bad | all_zero]
display(flagged)
print('Out-of-range criterion values:', int(outside.to_numpy().sum()))
aliases = (raw.assign(canonical=raw.grader_id.str.strip().str.casefold())
           .groupby('canonical').grader_id.agg(lambda s: sorted(set(s))))
display(aliases.loc[aliases.map(len).gt(1)].rename('Possible ID variants').to_frame())
valid = raw.loc[~bad].copy()
clean = raw.loc[~bad & (~all_zero if EXCLUDE_ALL_ZERO else True)].copy()
assert not clean.empty
clean_max = maxima.loc[clean.index]
fraction = clean[CRITERIA].div(clean_max)
fraction.columns = LABELS
print(f'Analysis: {len(clean):,} rows, {clean.paper_id.nunique():,} papers; '
      f'{len(raw) - len(clean)} raw rows excluded.')
print('Papers lost after row exclusions:', raw.paper_id.nunique() - clean.paper_id.nunique())
''')

md('''
## 3. Coverage and grader workload

Raw counts describe the collected dataset; analytic counts reflect row exclusions.
A paper can have fewer valid grades than its original `n_grades`. Graders can serve
more than one committee, so unique grader counts should not be added across committees.
''')
code('''
coverage = pd.concat([raw.groupby('paper_id').size().rename('Raw grades per paper'),
                      clean.groupby('paper_id').size().rename('Analytic grades per paper')], axis=1).fillna(0)
distribution = pd.concat([coverage[c].value_counts().sort_index().rename(c)
                          for c in coverage.columns], axis=1).fillna(0).astype(int)
display(distribution.rename_axis('Grade count'))
committees = sorted(raw.committee.unique())
committee_codes = {name: f'C{i+1:02d}' for i, name in enumerate(committees)}
committee_key = pd.DataFrame({'code': list(committee_codes.values()), 'committee': committees})
display(committee_key)
committee_summary = raw.groupby('committee').agg(
    papers=('paper_id', 'nunique'), raw_grades=('paper_id', 'size'), graders=('grader_id', 'nunique'))
committee_summary['analytic_grades'] = clean.groupby('committee').size()
committee_summary['code'] = committee_summary.index.map(committee_codes)
display(committee_summary)
workload = raw.groupby('grader_id').agg(grades=('paper_id', 'size'),
                                      papers=('paper_id', 'nunique'), committees=('committee', 'nunique'))
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
committee_summary.set_index('code').papers.plot.bar(ax=axes[0], color='#31688e')
axes[0].set(title='Papers per committee', xlabel='Committee code', ylabel='Papers')
axes[1].hist(workload.grades, bins=15, color='#35a27b', edgecolor='white')
axes[1].set(title='Raw grading workload', xlabel='Grade rows per grader', ylabel='Graders')
plt.tight_layout(); plt.show()
display(workload.sort_values('grades', ascending=False).head(15))
''')

md('''
## 4. Total-score distributions and sensitivity

Grade-weighted summaries give papers with more grades more influence. Paper-weighted
summaries first average each paper's scores, so every paper contributes once.
Differences between committees are descriptive: their topics and grading panels differ.
''')
code('''
def sample_summary(frame):
    paper_means = frame.groupby('paper_id').total.mean()
    return pd.Series({'grade_rows': len(frame), 'papers': frame.paper_id.nunique(),
                      'grade_weighted_mean': frame.total.mean(),
                      'paper_weighted_mean': paper_means.mean(),
                      'median_grade': frame.total.median(), 'grade_sd': frame.total.std()})
sensitivity = pd.DataFrame({'Raw rows': sample_summary(raw),
                            'Valid, including all-zero': sample_summary(valid),
                            'Valid, excluding all-zero': sample_summary(valid.loc[~all_zero.loc[valid.index]])}).T
display(sensitivity)
paper_stats = clean.groupby(['paper_id', 'committee']).total.agg(
    n_grades='size', mean='mean', median='median', sd='std', minimum='min', maximum='max').reset_index()
paper_stats['range'] = paper_stats.maximum - paper_stats.minimum
paper_stats['committee_code'] = paper_stats.committee.map(committee_codes)
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].hist(clean.total, bins=np.arange(0, 105, 5), color='#31688e', edgecolor='white')
axes[0].set(title='Individual grades (analytic rows)', xlabel='Total / 100', ylabel='Grade rows', xlim=(0, 100))
axes[1].hist(paper_stats['mean'], bins=np.arange(0, 105, 5), color='#35a27b', edgecolor='white')
axes[1].set(title='Paper mean grades (one vote per paper)', xlabel='Mean total / 100', ylabel='Papers', xlim=(0, 100))
plt.tight_layout(); plt.show()
display(clean[CRITERIA + ['total']].describe().T)
''')

md('''
## 5. Rubric usage and criterion relationships

Criterion scores are divided by their committee-specific maxima to make scale usage
comparable. These fractions do not establish equivalent difficulty across committees.
Ceiling/floor rates count exact maximum/zero scores. Correlations below use
committee-centered fractions, reducing between-committee level effects. Correlation
still does not measure inter-grader agreement or prove that criteria are redundant.
''')
code('''
criterion_summary = pd.DataFrame({'mean_fraction': fraction.mean(), 'sd_fraction': fraction.std(),
                                  'zero_rate': fraction.eq(0).mean(), 'ceiling_rate': fraction.eq(1).mean()})
display(criterion_summary)
centered = fraction - fraction.groupby(clean.committee).transform('mean')
correlation = centered.corr(method='spearman')
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].boxplot([fraction[c].to_numpy() for c in LABELS], tick_labels=LABELS, showfliers=False)
axes[0].set(title='Criterion fractions of available points', ylabel='Score / maximum', ylim=(-.03, 1.03))
axes[0].tick_params(axis='x', rotation=25)
im = axes[1].imshow(correlation, vmin=-1, vmax=1, cmap='RdBu_r')
axes[1].set_xticks(range(5), LABELS, rotation=35, ha='right')
axes[1].set_yticks(range(5), LABELS)
axes[1].set_title('Within-committee Spearman correlations')
for i in range(5):
    for j in range(5):
        value = correlation.iloc[i, j]
        axes[1].text(j, i, f'{value:.2f}', ha='center', va='center',
                     color='white' if abs(value) > .65 else 'black')
fig.colorbar(im, ax=axes[1], shrink=.8)
plt.tight_layout(); plt.show()
''')

md('''
## 6. Committee variation and within-paper disagreement

Means and spreads use analytic rows. A large paper range is a review signal, not
proof of a bad grader or a bad paper. Papers with more graders have more opportunities
for a large range; interpret ranges alongside grade counts. Sample SD needs two grades.
''')
code('''
by_committee = paper_stats.groupby('committee').agg(
    papers=('paper_id', 'size'), mean_paper_total=('mean', 'mean'),
    median_paper_range=('range', 'median'), mean_within_paper_sd=('sd', 'mean'))
display(by_committee)
fig, axes = plt.subplots(2, 1, figsize=(12, 8))
groups = [clean.loc[clean.committee.eq(c), 'total'].to_numpy() for c in committees]
axes[0].boxplot(groups, tick_labels=list(committee_codes.values()), showfliers=False)
axes[0].set(title='Grade distributions by committee', ylabel='Total / 100', ylim=(0, 102))
multi = paper_stats.loc[paper_stats.n_grades.ge(2)]
axes[1].hist(multi['range'], bins=np.arange(0, 105, 5), color='#c77936', edgecolor='white')
axes[1].axvline(DISAGREEMENT_THRESHOLD, color='#a41e34', linestyle='--', label='Review threshold')
axes[1].set(title='Within-paper total-score ranges', xlabel='Highest minus lowest grade (points)', ylabel='Papers')
axes[1].legend()
plt.tight_layout(); plt.show()
review = multi.loc[multi['range'].ge(DISAGREEMENT_THRESHOLD)].sort_values('range', ascending=False)
print(f'{len(review)} of {len(multi)} multi-graded papers have a range >= {DISAGREEMENT_THRESHOLD} points.')
display(review[['paper_id', 'committee_code', 'n_grades', 'mean', 'sd', 'minimum', 'maximum', 'range']].head(20))
''')

md('''
## 7. Grader agreement with the other graders

For each paper, compare a grader's score with the mean of **all other graders of that
same paper**. The grader's own score is excluded from the reference. Positive residuals
mean higher scores than peers; negative residuals mean lower scores. This is an
agreement diagnostic, not an identified or causal estimate of grader strictness.
Different grader panels and assigned papers can still affect the results.

Paper-level bootstrap intervals resample papers within each grader/committee group.
Groups with fewer than five papers have no interval. These exploratory 95% intervals
are not adjusted for comparing many graders.
''')
code('''
peer = clean.copy()
count = peer.groupby('paper_id').total.transform('size')
peer = peer.loc[count.ge(2)].copy()
for column in CRITERIA + ['total']:
    grouped = peer.groupby('paper_id')[column]
    peer[column + '_peer_mean'] = (grouped.transform('sum') - peer[column]) / (grouped.transform('size') - 1)
    peer[column + '_residual'] = peer[column] - peer[column + '_peer_mean']
peer['absolute_total_residual'] = peer.total_residual.abs()

def bootstrap_mean(values, seed):
    values = np.asarray(values, dtype=float)
    if len(values) < 5:
        return np.nan, np.nan
    rng = np.random.default_rng(seed)
    means = values[rng.integers(0, len(values), size=(BOOTSTRAPS, len(values)))].mean(axis=1)
    return tuple(np.quantile(means, [.025, .975]))

grader_rows = []
for i, ((committee, grader), group) in enumerate(peer.groupby(['committee', 'grader_id'])):
    low, high = bootstrap_mean(group.total_residual, SEED + i)
    grader_rows.append({'committee': committee, 'code': committee_codes[committee], 'grader_id': grader,
                        'papers': group.paper_id.nunique(), 'mean_residual': group.total_residual.mean(),
                        'mean_absolute_residual': group.absolute_total_residual.mean(),
                        'ci_low': low, 'ci_high': high})
grader_agreement = pd.DataFrame(grader_rows)
display(grader_agreement.sort_values('mean_absolute_residual', ascending=False).head(20))
plot = grader_agreement.loc[grader_agreement.papers.ge(5)].copy()
plot = plot.loc[plot.mean_residual.abs().sort_values(ascending=False).head(20).index].sort_values('mean_residual')
fig, ax = plt.subplots(figsize=(10, 7))
ys = np.arange(len(plot))
ax.hlines(ys, plot.ci_low, plot.ci_high, color='#31688e', linewidth=2)
ax.scatter(plot.mean_residual, ys, color='#31688e', zorder=3)
ax.axvline(0, color='gray', linestyle='--')
ax.set_yticks(ys, plot.code + ' / ' + plot.grader_id)
ax.set(title='Largest absolute mean peer differences (up to 20 groups)',
       xlabel='Grade minus other-graders mean (points); 95% paper-bootstrap interval')
plt.tight_layout(); plt.show()
''')

md('''
## 8. Agreement by criterion and committee

Absolute residuals are reported in native rubric points and as fractions of available
points. Committee correlations pair each human grade with its other-grader mean.
Repeated observations share papers, so ordinary independent-row p-values would be
misleading and are not reported. Correlation measures ranking/association, not absolute
agreement; read it alongside mean absolute error.

The macro mean gives each eligible committee equal weight. Its bootstrap interval
resamples committees, describing variation across this observed conference's committees.
It does not establish generalization to a future year or model performance.
''')
code('''
criterion_agreement = []
for column, label in zip(CRITERIA, LABELS):
    residual = peer[column + '_residual'].abs()
    scale = maxima.loc[peer.index, column]
    criterion_agreement.append({'criterion': label, 'mean_absolute_error_points': residual.mean(),
                                'mean_absolute_error_fraction': (residual / scale).mean()})
display(pd.DataFrame(criterion_agreement).set_index('criterion'))

agreement_rows = []
for committee, group in peer.groupby('committee'):
    x, y = group.total, group.total_peer_mean
    enough = group.paper_id.nunique() >= 5 and x.nunique() > 1 and y.nunique() > 1
    agreement_rows.append({'committee': committee, 'code': committee_codes[committee],
                            'papers': group.paper_id.nunique(), 'grade_pairs': len(group),
                            'mae_points': group.absolute_total_residual.mean(),
                            'spearman': float(spearmanr(x, y).statistic) if enough else np.nan,
                            'pearson': float(pearsonr(x, y).statistic) if enough else np.nan})
committee_agreement = pd.DataFrame(agreement_rows)
display(committee_agreement)
macro = []
for i, metric in enumerate(['mae_points', 'spearman', 'pearson']):
    values = committee_agreement[metric].dropna()
    low, high = bootstrap_mean(values, SEED + 1000 + i)
    macro.append({'metric': metric, 'committees': len(values), 'macro_mean': values.mean(),
                  'committee_bootstrap_low': low, 'committee_bootstrap_high': high})
display(pd.DataFrame(macro).set_index('metric'))
''')

md('''
## 9. Export analysis tables

Exports stay in this runtime. They include pseudonymous IDs but no document paths,
names, credentials, or paper text. These are descriptive analytics, not training targets.
Files are written under the project's ignored `artifacts/analytics/` locally or
`/content/paperranker_analytics/` in Colab. Download or copy them to Drive yourself
if you want to retain them after the Colab runtime expires.
''')
code('''
if source.parent.name == 'data':
    output = source.parent.parent / 'artifacts' / 'analytics'
else:
    output = Path('/content/paperranker_analytics') if Path('/content').exists() else Path('analytics_output')
output.mkdir(parents=True, exist_ok=True)
tables = {'data_quality': flagged, 'committee_key': committee_key, 'coverage_per_paper': coverage,
          'grade_count_distribution': distribution, 'committee_summary': committee_summary,
          'criterion_summary': criterion_summary, 'criterion_correlations': correlation,
          'paper_summary': paper_stats, 'disagreement_review': review,
          'grader_workload': workload, 'grader_agreement': grader_agreement,
          'committee_agreement': committee_agreement,
          'criterion_agreement': pd.DataFrame(criterion_agreement), 'sensitivity': sensitivity,
          'macro_agreement': pd.DataFrame(macro)}
for name, table in tables.items():
    table.to_csv(output / f'{name}.csv', index=True)
summary = {'papers': int(raw.paper_id.nunique()), 'raw_grade_rows': len(raw),
           'analytic_grade_rows': len(clean), 'analytic_papers': int(clean.paper_id.nunique()),
           'committees': int(raw.committee.nunique()), 'graders': int(raw.grader_id.nunique()),
           'invalid_rows': int(bad.sum()), 'all_zero_rows': int(all_zero.sum()),
           'exclude_all_zero': EXCLUDE_ALL_ZERO, 'input_sha256': input_sha256,
           'seed': SEED, 'bootstrap_replicates': BOOTSTRAPS,
           'review_range_threshold': DISAGREEMENT_THRESHOLD,
           'review_papers': len(review), 'outputs': sorted(tables)}
(output / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
display(Markdown(f'**{summary["papers"]} papers**, **{summary["raw_grade_rows"]:,} raw grades**, '
                 f'**{summary["analytic_grade_rows"]:,} analytic grades**. '
                 f'Exported {len(tables)} tables.'))
print('Output folder:', output)
''')

md('''
## Interpretation and next steps

- Check rubric exceptions and flagged rows before making final label decisions.
- Treat all-zero exclusion as a sensitivity choice rather than a confirmed correction.
- Keep committee-level results separate from claims about paper quality or grader bias.
- Inspect high-disagreement papers using their local anonymized Word/PDF files.
- For model evaluation, construct grader-corrected labels separately, refit human-reference
  labels without the held-out human, and hold out whole committees. The descriptive
  peer agreement above is not a leakage-free model benchmark.
- This cohort requires both file formats and at least two usable grades. It can differ
  systematically from excluded submissions. Results describe the retained cohort.
''')

notebook = dict(cells=cells, metadata={
    'colab': {'name': 'PaperRanker_grade_analytics.ipynb', 'provenance': []},
    'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
    'language_info': {'name': 'python', 'version': '3.12'}}, nbformat=4, nbformat_minor=5)
for i, cell in enumerate(cells):
    cell['id'] = f'paperranker-{i:02d}'
destination = Path('notebooks/PaperRanker_grade_analytics.ipynb')
destination.parent.mkdir(parents=True, exist_ok=True)
destination.write_text(json.dumps(notebook, indent=2), encoding='utf-8')
print(destination)
