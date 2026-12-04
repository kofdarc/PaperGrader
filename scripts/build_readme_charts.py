"""Draw the README's two-year study charts from the committed records.

    python scripts/build_readme_charts.py

Writes docs/images/two_year_development.png and docs/images/two_year_final_test.png. Reads only
committed records (no private data, no model run):
    docs/runs/2026-11-26-pooled-strategy/development_results.json
    docs/runs/2026-11-26-pooled-strategy/final_test_results.json
    docs/runs/2026-11-27-finetuned-encoder/final_test_confirmation.json
The same charts appear in notebooks/PaperGrader_instructor_colab.ipynb, section 5.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "docs/runs/2026-11-26-pooled-strategy"
ENCODER_RUN = ROOT / "docs/runs/2026-11-27-finetuned-encoder"
IMAGES = ROOT / "docs/images"
COLORS = {"B0": "#9e9e9e", "M1": "#4c72b0", "M2": "#8c8cd9", "M3": "#55a868", "M4": "#dd8452"}
plt.rcParams.update({"figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})


def color_for(arm):
    return next((c for key, c in COLORS.items() if arm.startswith(key)), "#777777")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def development_chart():
    recorded = read(RUN / "development_results.json")["spearman"]
    arms = [a for a in ["B0 length only", "M1 pooled", "M2 pooled", "M3 pooled",
                        "M1 same year only", "M1 other year only", "M1 pooled, centred target"] if a in recorded]
    names = {"B0 length only": "B0\nlength", "M1 pooled": "M1\nridge", "M2 pooled": "M2\nembeddings",
             "M3 pooled": "M3\nridge+emb.", "M1 same year only": "M1\nsame year",
             "M1 other year only": "M1\nother year", "M1 pooled, centred target": "M1\ncentred"}
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    for i, arm in enumerate(arms):
        r = recorded[arm]["all"]
        ax.errorbar(i, r["mean"], yerr=[[r["mean"] - r["low"]], [r["high"] - r["mean"]]], fmt="o", ms=9,
                    color=color_for(arm), capsize=5, lw=2, label="mean, 95% interval" if i == 0 else None)
    ax.set_xticks(range(len(arms)), [names[a] for a in arms], fontsize=8)
    ax.set_ylabel("mean Spearman within committee")
    ax.set_title("Development (960 papers, 31 committee-years): every model beats length (B0)")
    ax.legend(loc="lower right")
    plt.tight_layout()
    fig.savefig(IMAGES / "two_year_development.png")
    plt.close(fig)


def final_test_chart():
    final_record = read(RUN / "final_test_results.json")["per_committee_year"]
    confirmation = read(ENCODER_RUN / "final_test_confirmation.json")["per_committee_year"]
    groups = list(confirmation["M4"])
    series = [("B0 length only", final_record["B0 length only"]), ("M1 ridge", final_record["M1"]),
              ("M4 encoder", confirmation["M4"])]
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    width = 0.26
    for k, (name, values) in enumerate(series):
        mean = sum(values[g] for g in groups) / len(groups)
        ax.bar([i + (k - 1) * width for i in range(len(groups))], [values[g] for g in groups], width,
               label=f"{name} (mean {mean:.2f})", color=color_for(name))
    short = [g.replace("United Nations ", "UN ").replace("General Assembly ", "GA ").replace("|", " ")
             for g in groups]
    ax.set_xticks(range(len(groups)), short, fontsize=7, rotation=30, ha="right")
    ax.set_ylabel("Spearman with the chairs")
    ax.set_ylim(0, 1.08)
    ax.set_title("Final test (271 papers, set aside before any text was read)")
    ax.legend(fontsize=8, ncol=3, loc="upper center", frameon=False)
    plt.tight_layout()
    fig.savefig(IMAGES / "two_year_final_test.png")
    plt.close(fig)


if __name__ == "__main__":
    IMAGES.mkdir(parents=True, exist_ok=True)
    development_chart()
    final_test_chart()
    print("Wrote docs/images/two_year_development.png and docs/images/two_year_final_test.png")
