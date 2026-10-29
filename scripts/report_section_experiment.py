"""Run with python -m scripts.report_section_experiment after section evaluation."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from baselines import TARGETS, bootstrap_interval, write_csv


def report(directory):
    directory = Path(directory)
    run = json.loads((directory / "run.json").read_text(encoding="utf-8"))
    with (directory / "summary.csv").open(encoding="utf-8", newline="") as stream:
        summary = {(r["model"], r["target"]): r for r in csv.DictReader(stream)}
    with (directory / "committee_metrics.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    grouped = defaultdict(dict)
    for r in rows:
        grouped[(r["model"], r["target"], r["committee"])][int(r["repeat"])] = float(r["spearman"])
    comparisons = [
        ("own_section_embeddings", "embeddings"),
        ("own_section_embeddings_handcrafted", "embeddings_handcrafted"),
        ("own_section_embeddings_handcrafted", "handcrafted"),
    ]
    paired = []
    for target in TARGETS[:4]:
        for model, reference in comparisons:
            committees = sorted({c for m, t, c in grouped if m in [model, reference] and t == target})
            differences = []
            for committee in committees:
                a = grouped.get((model, target, committee), {})
                b = grouped.get((reference, target, committee), {})
                if set(a) != set(range(run["repeats"])) or set(a) != set(b):
                    raise ValueError("Paired comparison has mismatched committee/repeat coverage")
                delta = np.asarray([a[i] - b[i] for i in sorted(a)])
                if np.isfinite(delta).all():
                    differences.append(float(delta.mean()))
            low, high = bootstrap_interval(differences, 20261029, 10000)
            paired.append(dict(target=target, model=model, reference=reference,
                               committees=len(differences), mean_delta=float(np.mean(differences)),
                               low=float(low), high=float(high), seed=20261029, resamples=10000))
    write_csv(directory / "paired_comparisons.csv", paired, list(paired[0]))
    models = ["handcrafted", "embeddings", "own_section_embeddings",
              "embeddings_handcrafted", "own_section_embeddings_handcrafted"]
    lines = ["# Own-section embedding comparison", "",
             f"{run['papers']} papers, {run['committees']} committees, {run['folds']} outer folds, "
             f"{run['repeats']} repeats; same eligible papers and folds for every variant.", "",
             "Mean within-committee Spearman correlation:", "",
             "| Criterion | Hand-crafted | All sections | Own section | All + features | Own + features |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for target in TARGETS[:4]:
        values = [float(summary[(m, target)]["mean_spearman"]) for m in models]
        lines.append("| " + target + " | " + " | ".join(f"{v:.3f}" for v in values) + " |")
    lines += ["", "Paired differences (first model minus reference), bootstrapping committees "
              "after averaging repeats; 10,000 resamples, seed 20261029:", "",
              "| Criterion | Comparison | Difference | 95% interval |",
              "| --- | --- | ---: | --- |"]
    for r in paired:
        lines.append(f"| {r['target']} | {r['model']} vs {r['reference']} | "
                     f"{r['mean_delta']:+.3f} | {r['low']:+.3f} to {r['high']:+.3f} |")
    gains = [r for r in paired if r["reference"] == "handcrafted" and r["low"] > 0]
    if not gains:
        lines += ["", "None of the own-section-plus-features comparisons against hand-crafted "
                  "features has a paired interval wholly above zero. Keep hand-crafted features "
                  "as the reference; this experiment does not establish a better representation."]
    lines += ["", "The own-section variants use only the corresponding section's embedding block. "
              "The combined variant retains all original hand-crafted features, isolating the "
              "effect of restricting embeddings. Format and total are excluded from these two variants.", "",
              "These are exploratory, unadjusted intervals across multiple comparisons. They do not "
              "constitute a final independent model evaluation. Automatic privacy checks and corrected "
              "targets remain provisional. Encoder weights and cached embeddings are unchanged."]
    (directory / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", default="artifacts/baselines/minilm_sections")
    report(parser.parse_args().directory)
