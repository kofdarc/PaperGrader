"""Score BEYMUN 2025 HRC 1 and HRC 2 with the 2026 models and export the numbers for the Colab study.

HRC 1 and HRC 2 are scored as two separate committees: features are centred and the blend is scaled
within each. The models are refitted on all 683 section-cleared 2026 papers: the deployed hand-crafted
ridge, MiniLM + hand-crafted ridge, and their equal blend (the median nested weight, as in
padding_test.py). The export holds countries, dais grades, counted features and model scores, plus
2026 committee-level reference numbers. No paper text, delegate ID or 2026 paper ID is written.

  python scripts/beymun2025_export.py "<HRC 1 folder>" "<HRC 2 folder>" "<folder with HRC 1.xlsx, HRC 2.xlsx>"
"""
import argparse
import json
import os
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np
import openpyxl
import pandas as pd
from scipy.stats import spearmanr

from baselines import SECTION_NAMES, TARGETS, center_by_group, extract_features
from grade import collect, read_paper
from padding_test import Fitted
from text_pipeline import quality_flags, split_sections, words

ALPHAS = [0.1, 1, 10, 100, 1000, 10000]
MODELS = ["handcrafted", "embeddings_handcrafted", "blend"]


def key(country):
    """Match countries across file names and the sheets, whose accents arrive garbled."""
    text = unicodedata.normalize("NFKD", country).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", text)


def sheet(path):
    rows = list(openpyxl.load_workbook(path, data_only=True).active.iter_rows(values_only=True))
    header = list(rows[0])
    return {key(r[0]): dict(sheet_country=r[0], best_delegate=r[header.index("Best Delegate")],
                            diplomacy=r[header.index("Diplomacy")], dais=r[header.index("Position paper")])
            for r in rows[1:] if r[0]}


def readable(files):
    """Drop a Word or PDF file that cannot be opened, keeping the other one."""
    kept, bad = {}, []
    for kind, path in files.items():
        try:
            read_paper({kind: path})
            kept[kind] = path
        except Exception:
            bad.append(f"unreadable_{kind}")
    return kept, bad


def train(seed):
    from embeddings import load_embeddings
    from review_app import manual_check_reasons
    records = [json.loads(l) for l in open("artifacts/dataset/candidates.jsonl", encoding="utf-8") if l.strip()]
    records = [r for r in records if not manual_check_reasons(r)]
    committees = np.asarray([r["committee"] for r in records])
    hand = np.asarray([list(extract_features(r).values()) for r in records], dtype=float)
    vectors, _ = load_embeddings("artifacts/embeddings/minilm.npz", records)
    labels = center_by_group(np.asarray([[r["targets"][t] for t in TARGETS] for r in records], dtype=float),
                             committees)
    weights = np.asarray([float(r.get("weight", 1.0)) for r in records])
    x_first = center_by_group(hand, committees)
    x_second = center_by_group(np.column_stack([hand, vectors]), committees)
    fitted = {t: (Fitted(x_first, labels[:, i], weights, committees, ALPHAS, seed + i),
                  Fitted(x_second, labels[:, i], weights, committees, ALPHAS, seed + i))
              for i, t in enumerate(TARGETS)}
    return records, committees, hand, labels, fitted


def reference(records, committees, hand, labels):
    """2026 committee-level numbers to compare the two HRC halves with."""
    grades = pd.read_csv("data/grades.csv")
    paper_mean = grades.groupby(["committee", "paper_id"]).total.mean().reset_index()
    spread = paper_mean.groupby("committee").total.agg(papers="count", grade_mean="mean", grade_sd="std")
    metrics = pd.read_csv("artifacts/baselines/blend/committee_metrics.csv").query("target == 'total'")
    rho = metrics.pivot_table(index="committee", columns="model", values="spearman")
    graders = grades.groupby("committee").grader_id.nunique().rename("graders")
    committees_2026 = spread.join(graders).join(rho).reset_index()

    names = list(extract_features(records[0]))
    rows = []
    for j, name in enumerate(names):
        per = [spearmanr(hand[committees == c, j], labels[committees == c, TARGETS.index("total")]).statistic
               for c in sorted(set(committees))]
        rows.append(dict(feature=name, rho_2026=np.nanmean(per)))
    summary = pd.concat([pd.read_csv("artifacts/baselines/blend/summary.csv").assign(source="held-out, vs corrected labels"),
                         pd.read_csv("artifacts/benchmark/blend/summary.csv").assign(source="vs raw peer grades")])
    return committees_2026, pd.DataFrame(rows), summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hrc1")
    parser.add_argument("hrc2")
    parser.add_argument("sheets")
    parser.add_argument("--output", default="artifacts/beymun2025")
    parser.add_argument("--seed", type=int, default=20261029)
    args = parser.parse_args()

    records, committees, hand, labels, fitted = train(args.seed)
    print(f"Trained on {len(records)} papers from {len(set(committees))} committees")

    from sentence_transformers import SentenceTransformer
    from embeddings import MODEL, REVISION, token_chunks
    encoder = SentenceTransformer(MODEL, revision=REVISION, cache_folder="artifacts/models", device="cpu",
                                  local_files_only=True).eval()
    limit = encoder.max_seq_length - encoder.tokenizer.num_special_tokens_to_add() - 8
    width = encoder.get_sentence_embedding_dimension()

    def section_vector(text):
        chunks = list(token_chunks(text, encoder.tokenizer, limit))
        if not chunks:
            return np.zeros(width)
        encoded = encoder.encode([c for c, _ in chunks], batch_size=32, convert_to_numpy=True,
                                 normalize_embeddings=True)
        pooled = sum(v * n for v, (_, n) in zip(encoded, chunks))
        return pooled / max(np.linalg.norm(pooled), 1e-12)

    out = []
    for label, folder, name in [("HRC 1", args.hrc1, "HRC 1.xlsx"), ("HRC 2", args.hrc2, "HRC 2.xlsx")]:
        grades = sheet(Path(args.sheets) / name)
        rows, h, v = [], [], []
        for stem, files in sorted(collect([folder]).items()):
            country = stem.split("_")[1].replace("\ufffd", "\u00f4")
            files, bad = readable(files)
            text, _, flags = read_paper(files) if files else ("", None, [])
            sections, _, diagnostics = split_sections(text)
            flags = bad + flags + quality_flags(text) + diagnostics["flags"]
            features = extract_features(dict(sections=sections))
            h.append(list(features.values()))
            v.append(np.concatenate([section_vector(sections.get(s, "")) for s in SECTION_NAMES]))
            g = grades.get(key(country), {})
            rows.append(dict(committee=label, country=country,
                             files="+".join(sorted(files)), flags=";".join(dict.fromkeys(flags)),
                             dais=g.get("dais"), diplomacy=g.get("diplomacy"), best_delegate=g.get("best_delegate"),
                             in_sheet=bool(g), text_words=len(words(text)), **features))
        h, v = np.asarray(h), np.asarray(v)
        group = [0] * len(h)
        x_first, x_second = center_by_group(h, group), center_by_group(np.column_stack([h, v]), group)
        for target, (first, second) in fitted.items():
            p1, p2 = first(x_first), second(x_second)
            pb = 0.5 * p1 / np.std(p1) + 0.5 * p2 / np.std(p2)
            for row, a, b, c in zip(rows, p1, p2, pb):
                row.update({f"handcrafted_{target}": a, f"embeddings_handcrafted_{target}": b, f"blend_{target}": c})
        scored = {key(r["country"]) for r in rows}
        for k, g in grades.items():
            if k not in scored:
                rows.append(dict(committee=label, country=g["sheet_country"].replace("\ufffd", "\u00f4"), files="",
                                 flags="no_paper_file", dais=g["dais"], diplomacy=g["diplomacy"],
                                 best_delegate=g["best_delegate"], in_sheet=True))
        out += rows

    papers = pd.DataFrame(out)
    papers["status"] = np.select(
        [papers.files.eq(""), ~papers.in_sheet, papers.text_words.fillna(0).eq(0), papers.dais.eq(0)],
        ["no paper file", "not in sheet", "no text extracted", "graded 0"], "scored")
    committees_2026, features_2026, summary = reference(records, committees, hand, labels)

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    tables = dict(hrc_papers=papers, ref2026_committees=committees_2026, ref2026_features=features_2026,
                  ref2026_summary=summary)
    with zipfile.ZipFile(output / "beymun2025_hrc.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
        for name, table in tables.items():
            table.to_csv(output / f"{name}.csv", index=False)
            bundle.write(output / f"{name}.csv", f"{name}.csv")
    print(papers.status.value_counts().to_string())
    print(f"Wrote {output / 'beymun2025_hrc.zip'}")


if __name__ == "__main__":
    main()
