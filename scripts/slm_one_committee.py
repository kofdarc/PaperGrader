"""One-committee comparison: SLM vs hand-crafted ridge vs a held-out human. Paper-bootstrap intervals."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
COMMITTEE = sys.argv[1] if len(sys.argv) > 1 else "International Monetary Fund"
CONTENT = ["crit1_intro", "crit2_national", "crit3_international", "crit4_resolutions"]
TARGETS = CONTENT + ["content"]
rng = np.random.default_rng(20261030)

slm = {}
for f in (ROOT / "artifacts/slm/papers").glob("*.json"):
    d = json.loads(f.read_text(encoding="utf-8"))
    if d["committee"] == COMMITTEE:
        slm[d["paper_id"]] = d["scores"]
hc, label = defaultdict(list), {}
for r in csv.DictReader(open(ROOT / "artifacts/baselines/minilm/predictions.csv", encoding="utf-8")):
    if r["model"] == "handcrafted" and r["committee"] == COMMITTEE and r["target"] in CONTENT:
        hc[(r["target"], r["paper_id"])].append(float(r["predicted_centered"]))
        label[(r["target"], r["paper_id"])] = float(r["actual_centered"])
grades = defaultdict(dict)
for r in csv.DictReader(open(ROOT / "data/grades.csv", encoding="utf-8")):
    if r["committee"] == COMMITTEE and r["paper_id"] in slm:
        grades[r["grader_id"]][r["paper_id"]] = [float(r[t]) for t in CONTENT]
pids = sorted(slm)
graders = sorted(g for g in grades if len(grades[g]) >= 10)


def value(source, target, pid):
    if source == "slm":
        return sum(slm[pid].values()) if target == "content" else slm[pid][target]
    ts = CONTENT if target == "content" else [target]
    if source == "hc":
        return sum(np.mean(hc[(t, pid)]) for t in ts)
    if source == "label":
        return sum(label[(t, pid)] for t in ts)


def rho(a, b):
    return spearmanr(a, b).statistic


def boot(fn, n):
    """Mean and 95% interval of fn(index array) over paper resamples."""
    stats = [fn(rng.integers(0, n, n)) for _ in range(2000)]
    return fn(np.arange(n)), *np.nanpercentile(stats, [2.5, 97.5])


print(f"{COMMITTEE}: {len(pids)} papers, graders {graders}\n")
print("1) Against the chairs' corrected labels")
for t in TARGETS:
    y = np.array([value("label", t, p) for p in pids])
    s = np.array([value("slm", t, p) for p in pids])
    h = np.array([value("hc", t, p) for p in pids])
    m_s = boot(lambda i: rho(y[i], s[i]), len(pids))
    m_h = boot(lambda i: rho(y[i], h[i]), len(pids))
    d = boot(lambda i: rho(y[i], s[i]) - rho(y[i], h[i]), len(pids))
    print(f"  {t:20s} SLM {m_s[0]:.3f}  model {m_h[0]:.3f}  SLM-model {d[0]:+.3f} ({d[1]:+.3f} to {d[2]:+.3f})")

print("\n2) Held-out human vs the other graders' mean (each grader in turn, averaged)")
for k, t in enumerate(TARGETS):
    rows = []  # (grader, pid, human, peer_mean)
    for g in graders:
        for p in pids:
            peers = [grades[o][p] for o in graders if o != g and p in grades[o]]
            if p in grades[g] and peers:
                h = grades[g][p]
                h = sum(h) if t == "content" else h[k]
                pm = [sum(x) if t == "content" else x[k] for x in peers]
                rows.append((g, p, h, np.mean(pm)))
    by_g = defaultdict(list)
    for i, r in enumerate(rows):
        by_g[r[0]].append(i)

    def scores(idx_by_g):
        out = {"human": [], "slm": [], "model": []}
        for g, idx in idx_by_g.items():
            ref = np.array([rows[i][3] for i in idx])
            out["human"].append(rho(ref, [rows[i][2] for i in idx]))
            out["slm"].append(rho(ref, [value("slm", t, rows[i][1]) for i in idx]))
            out["model"].append(rho(ref, [value("hc", t, rows[i][1]) for i in idx]))
        return {k: np.nanmean(v) for k, v in out.items()}

    base = scores(by_g)
    # Resample papers, keep every grader.
    samples = []
    for _ in range(1000):
        draw = rng.choice(pids, len(pids))
        idx = {g: [i for p in draw for i in v if rows[i][1] == p] for g, v in by_g.items()}
        samples.append(scores(idx))
    def ci(f):
        return np.nanpercentile([f(s) for s in samples], [2.5, 97.5])
    lo_s, hi_s = ci(lambda s: s["slm"] - s["human"])
    lo_m, hi_m = ci(lambda s: s["model"] - s["human"])
    print(f"  {t:20s} human {base['human']:.3f}  SLM {base['slm']:.3f} ({base['slm']-base['human']:+.3f}, "
          f"{lo_s:+.3f} to {hi_s:+.3f})  model {base['model']:.3f} ({base['model']-base['human']:+.3f}, "
          f"{lo_m:+.3f} to {hi_m:+.3f})")

raw = np.array([sum(slm[p].values()) for p in pids])
print(f"\nSLM content score spread: min {raw.min():.1f}, median {np.median(raw):.1f}, max {raw.max():.1f} / 95")
