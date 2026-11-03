"""Time each grade.py stage per paper on this CPU, plus MiniLM section embeddings for the blend.

Stage 0 of docs/decision_case.md requires under 10 seconds per paper of up to 1,500 words at the
95th percentile. Papers are read from data/word and data/pdfs. A second check repeats each paper's
sections to about 1,500 body words and times the stages that depend on text length. Model loading
is reported separately, because grade.py and grade_app.py load once per run, not once per paper.

  python scripts/time_grading.py [--threads 1] [--sample 100]
"""
import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", type=int, default=os.cpu_count())
    parser.add_argument("--sample", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261103)
    parser.add_argument("--output", help="Optional CSV of per-paper stage times (paper IDs and word counts only)")
    args = parser.parse_args()

    import psutil
    import torch
    from threadpoolctl import threadpool_limits
    torch.set_num_threads(args.threads)
    threadpool_limits(limits=args.threads)
    from sentence_transformers import SentenceTransformer

    from baselines import SECTION_NAMES
    from coat_of_arms import load_bank, review_new
    from embeddings import MODEL, REVISION, token_chunks
    from final_model import score
    from format_rules import paper_checks
    from grade import clip_model, load_inputs, read_paper
    from text_pipeline import quality_flags, split_sections, words

    records = [json.loads(line) for line in open("artifacts/dataset/candidates.jsonl", encoding="utf-8")]
    by_id = {r["paper_id"]: r for r in records}
    body_words = {pid: len(words(" ".join(r["sections"].get(s, "") for s in SECTION_NAMES))) for pid, r in by_id.items()}
    ids = sorted(body_words)
    longest = sorted(ids, key=body_words.get)[-10:]
    papers = list(dict.fromkeys(list(np.random.default_rng(args.seed).choice(ids, args.sample, replace=False)) + longest))

    loads = {}
    start = time.perf_counter()
    model, _, _ = load_inputs("artifacts/model/handcrafted.json", "artifacts/format/run.json",
                              "artifacts/baselines/minilm/summary.csv")
    loads["ridge model"] = time.perf_counter() - start
    start = time.perf_counter()
    clip, bank = clip_model("artifacts/models"), load_bank("artifacts/format/emblem_bank.npz")
    loads["CLIP and emblem bank"] = time.perf_counter() - start
    start = time.perf_counter()
    encoder = SentenceTransformer(MODEL, revision=REVISION, cache_folder="artifacts/models", device="cpu",
                                  local_files_only=True).eval()
    loads["MiniLM"] = time.perf_counter() - start
    limit = encoder.max_seq_length - encoder.tokenizer.num_special_tokens_to_add() - 8

    def embed(sections):
        texts = [chunk for s in SECTION_NAMES for chunk, _ in token_chunks(sections.get(s, ""), encoder.tokenizer, limit)]
        return encoder.encode(texts, batch_size=32, convert_to_numpy=True, normalize_embeddings=True)

    process, peak, rows = psutil.Process(), 0, []
    with tempfile.TemporaryDirectory() as workdir:
        # The first paper is timed twice and its first pass dropped, so one-off warm-up is not counted.
        for index, pid in enumerate([papers[0]] + papers):
            word = Path(f"data/word/{pid}.docx")
            files = {"word": word if word.exists() else word.with_suffix(".doc"), "pdf": Path(f"data/pdfs/{pid}.pdf")}
            row, clock = dict(paper=pid, words=body_words[pid]), time.perf_counter()
            text, word, _ = read_paper(files, workdir)
            row["read"], clock = time.perf_counter() - clock, time.perf_counter()
            sections = split_sections(text)[0]
            quality_flags(text)
            row["split"], clock = time.perf_counter() - clock, time.perf_counter()
            check = paper_checks(word, files["pdf"], sections)
            row["format"], clock = time.perf_counter() - clock, time.perf_counter()
            if check.get("top_right_image_box"):
                review_new(files["pdf"], check["top_right_image_box"], bank, clip)
            row["emblem"], clock = time.perf_counter() - clock, time.perf_counter()
            embed(sections)
            row["minilm"] = time.perf_counter() - clock
            peak = max(peak, process.memory_info().rss)
            if index:
                rows.append(row)
    frame = pd.DataFrame(rows)
    clock = time.perf_counter()
    score(model, [dict(paper_id=p, committee="batch", sections=by_id[p]["sections"]) for p in papers])
    frame["score"] = (time.perf_counter() - clock) / len(papers)
    frame["deployed"] = frame[["read", "split", "format", "emblem", "score"]].sum(axis=1)
    frame["blend"] = frame["deployed"] + frame["minilm"]

    long_times = []
    for pid in ids[:40:2]:
        sections = by_id[pid]["sections"]
        repeat = max(1, round(1500 / max(body_words[pid], 1)))
        padded = {s: " ".join([sections.get(s, "")] * repeat) for s in SECTION_NAMES}
        clock = time.perf_counter()
        split_sections("\n\n".join(padded[s] for s in SECTION_NAMES))
        embed(padded)
        long_times.append((sum(len(words(v)) for v in padded.values()), time.perf_counter() - clock))

    print(f"{args.threads} threads; peak memory {peak / 2 ** 30:.2f} GB; loading once per run: "
          + ", ".join(f"{k} {v:.1f} s" for k, v in loads.items()))
    stages = ["read", "split", "format", "emblem", "minilm", "deployed", "blend"]
    print(frame[stages].describe(percentiles=[.5, .95]).loc[["mean", "50%", "95%", "max"]].round(2).to_string())
    print(f"{len(frame)} papers, body words median {frame.words.median():.0f}, max {frame.words.max()}")
    sizes, seconds = zip(*long_times)
    print(f"Sections repeated to {min(sizes)}-{max(sizes)} words: split + MiniLM 95th percentile "
          f"{np.percentile(seconds, 95):.2f} s, max {max(seconds):.2f} s")
    if args.output:
        frame.to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
