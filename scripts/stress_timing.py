"""Operating limit of the ridge grading path on this machine: seconds per paper and peak memory as one thing
varies at a time (paper length as Word or PDF, committee size, one CPU thread against the default).

The papers are synthetic: committed sample/ papers whose four body paragraphs are grown with distinct random
sentences drawn from the sample's own vocabulary (scripts/synthetic_docs.py). Timing depends on the size and
type of the file, not on the quality of the writing, so they stand in for real papers for timing only.

The stages and their bookkeeping follow scripts/time_grading.py --committees (the deployed path as grade.py
runs it): per paper, reading (Word first, PDF fallback), section split and quality flags, and the format
checks; per committee, the ridge score and the padding guard, each shared equally over the committee's
papers. The very first paper is timed twice and its first pass dropped (warm-up). Each condition also runs
grade.assess once on the whole committee, end to end, for the chair's total wait. Every condition runs in
its own process, so its peak resident memory (getrusage) is its own; the documents are built beforehand by
the parent process and their building is not timed.

  python scripts/stress_timing.py [--output docs/runs/2026-12-02-reliability] [--quick]

Writes stress_timing.json and stress_timing.md.
"""
import argparse
import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synthetic_docs as docs  # noqa: E402

ROOT = docs.ROOT
LIMIT = 10.0
LENGTHS = [500, 1_000, 2_000, 5_000, 10_000, 20_000, 50_000, 100_000]
SIZES = [10, 50, 100, 200, 400]
THREAD_VARIABLES = ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                    "NUMEXPR_NUM_THREADS"]
SECTION_KEYS = ("introduction", "national", "international", "resolutions")


# ---------- building the committees (parent process, not timed) ----------

def build(folder, kind, papers, words, seed=490):
    """A committee of synthetic papers in folder. words: a body length for every paper, or None for ordinary
    lengths (each sample paper grown to a random length between 300 and 950 words, the real papers' range
    reaching 949 words in docs/runs/2026-11-26-pooled-strategy/timing.json)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    sources = sorted(p for c in docs.committees() for p in c.glob("*.docx"))
    vocab = docs.vocabulary()
    rng = np.random.default_rng(seed)
    for i in range(papers):
        source = sources[i % len(sources)]
        paper = docs.read_paper(source)
        target = words if words else int(rng.integers(300, 951))
        body = docs.extend_body(paper["body"], target, seed * 1000 + i, vocab)
        if kind == "docx":
            docs.write_docx(source, folder / f"paper-{i:03d}.docx", body=body)
        else:
            docs.write_pdf(folder / f"paper-{i:03d}.pdf", dict(paper, body=body))
    return folder


# ---------- timing one condition (its own process) ----------

def time_condition(folder, threads):
    """Per-paper stage times as scripts/time_grading.py --committees, plus one end-to-end grade.assess."""
    from threadpoolctl import threadpool_limits
    if threads:
        threadpool_limits(limits=threads)
    import padding_guard
    from final_model import score
    from format_rules import paper_checks
    from grade import DEFAULT_MODEL, assess, collect, load_inputs, read_paper, read_texts
    from text_pipeline import quality_flags, split_sections, words

    model, format_run, error = load_inputs(DEFAULT_MODEL, "no-such-file.json", "no-such-file.csv")
    guard = padding_guard.load_guard(padding_guard.DEFAULT_GUARD)
    papers = collect([folder])
    names = sorted(papers)
    rows, records, failures = [], [], []
    for index, name in enumerate([names[0]] + names):
        files = papers[name]
        row, clock = {}, time.perf_counter()
        try:
            texts, problems = read_texts(files)
            text, word, _ = read_paper(files, texts, problems)
            row["read"], clock = time.perf_counter() - clock, time.perf_counter()
            sections, method, diagnostics = split_sections(text)
            quality_flags(text)
            row["split"], clock = time.perf_counter() - clock, time.perf_counter()
            paper_checks(word, files.get("pdf") if "pdf" in texts else None, sections)
            row["format"] = time.perf_counter() - clock
        except Exception as exc:  # recorded, never hidden
            failures.append(f"{name}: {type(exc).__name__}")
            continue
        if index == 0:  # warm-up pass dropped
            continue
        row["words"] = len(words(" ".join(sections.get(s, "") for s in SECTION_KEYS)))
        rows.append(row)
        records.append(dict(paper_id=name, committee="batch", sections=sections, section_method=method,
                            body=diagnostics.get("model_text", "")))
    clock = time.perf_counter()
    score(model, records)
    score_share = (time.perf_counter() - clock) / len(records)
    clock = time.perf_counter()
    padding_guard.check(records, guard)
    guard_share = (time.perf_counter() - clock) / len(records)
    for row in rows:
        row["score"], row["guard"] = score_share, guard_share
        row["deployed"] = row["read"] + row["split"] + row["format"] + score_share + guard_share
    clock = time.perf_counter()
    ranked, _ = assess(papers, model, format_run, model["label_mean"]["total"], model["label_sd"]["total"], error,
                       guard=guard)
    assess_seconds = time.perf_counter() - clock
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_bytes = peak if sys.platform == "darwin" else peak * 1024  # bytes on macOS, kilobytes on Linux

    def summary(values):
        values = np.asarray(values, dtype=float)
        return dict(median=round(float(np.median(values)), 4), p95=round(float(np.percentile(values, 95)), 4),
                    max=round(float(values.max()), 4))
    stages = ["read", "split", "format", "score", "guard", "deployed"]
    return dict(papers=len(names), timed_papers=len(rows), failures=failures,
                not_graded_by_assess=sum(bool(r.get("not_graded")) for r in ranked),
                body_words=dict(median=float(np.median([r["words"] for r in rows])), max=int(max(r["words"] for r in rows))),
                seconds_per_paper={s: summary([r[s] for r in rows]) for s in stages},
                assess_total_seconds=round(assess_seconds, 3),
                assess_seconds_per_paper=round(assess_seconds / len(names), 4),
                peak_memory_mb=round(peak_bytes / 2 ** 20, 1))


def run_condition(spec, work):
    """Build the committee, then time it in a fresh process with the thread settings of the spec."""
    folder = Path(work) / spec["name"]
    start = time.perf_counter()
    build(folder, spec["kind"], spec["papers"], spec["words"])
    built = time.perf_counter() - start
    env = dict(os.environ)
    if spec["threads"] == 1:
        env.update({k: "1" for k in THREAD_VARIABLES})
    else:
        for k in THREAD_VARIABLES:
            env.pop(k, None)
    result = subprocess.run([sys.executable, __file__, "--time-folder", str(folder), "--threads",
                             str(spec["threads"] or 0)], cwd=ROOT, env=env, capture_output=True, text=True, timeout=3600)
    if result.returncode != 0:
        return dict(spec, error=result.stderr.strip().splitlines()[-3:])
    out = json.loads(result.stdout.strip().splitlines()[-1])
    size = sum(p.stat().st_size for p in folder.iterdir())
    return dict(spec, **out, committee_megabytes=round(size / 2 ** 20, 2), build_seconds=round(built, 1))


def machine():
    def run(args):
        try:
            return subprocess.run(args, capture_output=True, text=True, timeout=10).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return None
    darwin = sys.platform == "darwin"
    memory = run(["sysctl", "-n", "hw.memsize"]) if darwin else None
    return dict(cpu=run(["sysctl", "-n", "machdep.cpu.brand_string"]) if darwin else platform.processor(),
                cpu_count=os.cpu_count(), memory_gb=round(int(memory) / 2 ** 30, 1) if memory else None,
                platform=platform.platform(), python=platform.python_version(),
                numpy=np.__version__, git_head=run(["git", "-C", str(ROOT), "rev-parse", "HEAD"]),
                working_tree_had_uncommitted_changes=bool(run(["git", "-C", str(ROOT), "status", "--porcelain"])))


def conditions(quick=False):
    lengths = LENGTHS[:3] if quick else LENGTHS
    sizes = SIZES[:2] if quick else SIZES
    specs = []
    for kind in ("docx", "pdf"):
        for words in lengths:
            specs.append(dict(name=f"length-{kind}-{words}", vary="length", kind=kind, words=words, papers=10, threads=None))
    for n in sizes:
        specs.append(dict(name=f"committee-docx-{n}", vary="committee size", kind="docx", words=None, papers=n,
                          threads=None))
    for base in ([specs[0]] if quick else [s for s in specs if s["name"] in (
            "committee-docx-10", "committee-docx-400", "length-docx-50000", "length-pdf-50000")]):
        specs.append(dict(base, name=base["name"] + "-1-thread", vary="threads", threads=1))
    return specs


def crossing(results, vary, kind=None):
    """The first condition along one axis whose 95th percentile per paper is over the limit, else None."""
    rows = [r for r in results if r["vary"] == vary and (kind is None or r["kind"] == kind) and "error" not in r]
    return next((r for r in rows if r["seconds_per_paper"]["deployed"]["p95"] > LIMIT), None), rows


def write_markdown(path, result):
    rows = result["conditions"]
    lines = [
        "# Stress test of the 10-second limit (2 December 2026)",
        "",
        f"Written by `scripts/stress_timing.py` on {result['date']}. The constraint stated in the project "
        f"proposal is under {LIMIT:.0f} seconds per paper on a CPU at the 95th percentile; its approval at project "
        "review is not recorded in the repository. The ordinary condition is already on record: "
        "on real papers (another machine, `docs/runs/2026-11-26-pooled-strategy/timing.json`), a median of 0.15 s, "
        "0.32 s at the 95th percentile and 3.5 s at most over 819 papers of at most 949 body words. This run looks "
        "for the operating limit of the ridge path by varying one thing at a time.",
        "",
        "**Synthetic documents.** The papers are committed sample papers whose body is grown with distinct random "
        "sentences from the sample's vocabulary. Timing depends on a document's size and file type, not on the "
        "quality of its writing, so these documents stand in for real papers for timing only; they say nothing about "
        "ranking quality. Distinct sentences are the slow case for the padding guard's pairwise sentence comparison.",
        "",
        f"**Machine.** {result['machine']['cpu']}, {result['machine']['cpu_count']} CPUs, "
        f"{result['machine']['memory_gb']} GB, {result['machine']['platform']}, Python {result['machine']['python']}, "
        f"numpy {result['machine']['numpy']}; ridge-only environment (no PyTorch). Commit "
        f"`{(result['machine']['git_head'] or '')[:12]}`, with uncommitted changes in the working tree. "
        f"Total run time {result['seconds']:.0f} s.",
        "",
        "## Results",
        "",
        "Seconds per paper are the deployed path (read + split + format checks + shared ridge score + shared "
        "padding guard). \"Committee wait\" is one end-to-end `grade.assess` call on the whole committee.",
        "",
        "| Condition | Varied | File | Papers | Body words (median / max) | Median s/paper | p95 s/paper | Max s/paper | "
        "Committee wait (s) | Peak memory (MB) | Under 10 s at p95 |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        if "error" in r:
            lines.append(f"| `{r['name']}` | {r['vary']} | {r['kind']} | {r['papers']} | failed: {r['error']} | | | | | | |")
            continue
        s = r["seconds_per_paper"]["deployed"]
        lines.append(f"| `{r['name']}` | {r['vary']} | {r['kind']} | {r['papers']} | "
                     f"{r['body_words']['median']:.0f} / {r['body_words']['max']} | {s['median']:.3f} | {s['p95']:.3f} | "
                     f"{s['max']:.3f} | {r['assess_total_seconds']:.2f} | {r['peak_memory_mb']:.0f} | "
                     f"{'yes' if s['p95'] < LIMIT else '**no**'} |")
    lines += ["", "## Where the limit is", ""] + [f"- {line}" for line in result["findings"]] + [""]
    lines += [
        "## The encoder (cited, not measured here)",
        "",
        "The fine-tuned encoder (M4) could not be stress-tested on this machine: its weights and PyTorch are not "
        "here. Its recorded cost on real papers (`docs/runs/2026-11-27-finetuned-encoder/timing_with_encoder.json`, "
        f"another machine, {result['encoder_record']['cpu']}) is {result['encoder_record']['encoder_median']} s median, "
        f"{result['encoder_record']['encoder_p95']} s at the 95th percentile and {result['encoder_record']['encoder_max']} s "
        f"at most per paper for the encoder stage alone, and {result['encoder_record']['deployed_p95']} s at the 95th "
        f"percentile ({result['encoder_record']['deployed_max']} s at most) for the whole path with the encoder, over "
        f"{result['encoder_record']['papers']} papers of at most {result['encoder_record']['max_words']} body words, "
        f"plus {result['encoder_record']['load_seconds']} s to load the model once per run or server. How its cost "
        "grows with paper length or committee size was not measured.",
        "",
        "## What this does not show",
        "",
        "Synthetic documents on one machine, measured once per condition; another machine, or a busy one, will be "
        "slower or faster. Only the ridge path was timed. The HTTP layer is not included (the reliability check in "
        "this folder records request latencies through the real server). Word and PDF files were timed separately, "
        "not as pairs, and every PDF here has a clean text layer from PyMuPDF; real PDFs from other programs can be "
        "slower to read. The API refuses files over 20 MB and requests of more than 400 files, which bounds the "
        "largest input it will accept.",
        "",
    ]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def findings(results):
    lines = []
    for vary, kind, label in (("length", "docx", "Paper length, Word"), ("length", "pdf", "Paper length, PDF"),
                              ("committee size", None, "Committee size (ordinary Word papers)")):
        crossed, rows = crossing(results, vary, kind)
        if not rows:
            continue
        if crossed:
            before = [r for r in rows if rows.index(r) < rows.index(crossed)]
            last_ok = before[-1] if before else None
            lines.append(f"{label}: the limit is crossed at `{crossed['name']}` (p95 "
                         f"{crossed['seconds_per_paper']['deployed']['p95']:.2f} s per paper)"
                         + (f"; the largest condition under it is `{last_ok['name']}` (p95 "
                            f"{last_ok['seconds_per_paper']['deployed']['p95']:.2f} s)." if last_ok else "."))
        else:
            top = rows[-1]
            p95 = top["seconds_per_paper"]["deployed"]["p95"]
            worst = max(rows, key=lambda r: r["seconds_per_paper"]["deployed"]["p95"])
            lines.append(f"{label}: never crossed in the tested range. Largest condition `{top['name']}` "
                         f"({top['body_words']['max']} body words at most, {top['papers']} papers): p95 {p95:.2f} s per "
                         f"paper, {LIMIT / p95 if p95 else float('inf'):.1f} times under the limit ({LIMIT - p95:.2f} s "
                         f"margin). Slowest p95 on this axis: `{worst['name']}`, "
                         f"{worst['seconds_per_paper']['deployed']['p95']:.2f} s. Committee wait for `{top['name']}`: "
                         f"{top['assess_total_seconds']:.1f} s.")
    for kind in ("docx", "pdf"):
        rows = [r for r in results if r["vary"] == "length" and r["kind"] == kind and "error" not in r]
        if rows:
            top = rows[-1]
            stages = {k: v["p95"] for k, v in top["seconds_per_paper"].items() if k != "deployed"}
            slowest = max(stages, key=stages.get)
            lines.append(f"Where the time goes at `{top['name']}` (p95 per paper): " + ", ".join(
                f"{k} {v:.2f} s" for k, v in stages.items()) + f". The largest stage is {slowest}"
                + (" (the padding guard compares every pair of body sentences, so its cost grows with the square of "
                   "the paper's length)." if slowest == "guard" else "."))
    for r in [r for r in results if r["vary"] == "threads" and "error" not in r]:
        base = next((b for b in results if b["name"] == r["name"].replace("-1-thread", "") and "error" not in b), None)
        if base:
            lines.append(f"One thread, `{r['name']}`: p95 {r['seconds_per_paper']['deployed']['p95']:.3f} s per paper "
                         f"against {base['seconds_per_paper']['deployed']['p95']:.3f} s with the default threads; "
                         f"committee wait {r['assess_total_seconds']:.2f} s against {base['assess_total_seconds']:.2f} s.")
    return lines


def encoder_record():
    path = ROOT / "docs" / "runs" / "2026-11-27-finetuned-encoder" / "timing_with_encoder.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    seconds = data["seconds_per_paper"]
    return dict(source=str(path.relative_to(ROOT)), cpu=data["cpu"], papers=data["papers"],
                max_words=data["body_words"]["max"], load_seconds=data["encoder"]["load_seconds"],
                encoder_median=seconds["encoder"]["median"], encoder_p95=seconds["encoder"]["p95"],
                encoder_max=seconds["encoder"]["max"], deployed_p95=seconds["deployed"]["p95"],
                deployed_max=seconds["deployed"]["max"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "docs" / "runs" / "2026-12-02-reliability"))
    parser.add_argument("--quick", action="store_true", help="A few small conditions only (a smoke test)")
    parser.add_argument("--markdown-only", action="store_true",
                        help="Rewrite stress_timing.md from the saved stress_timing.json without timing anything")
    parser.add_argument("--time-folder", help=argparse.SUPPRESS)  # internal: time one built committee
    parser.add_argument("--threads", type=int, default=0, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.markdown_only:  # rewrite the findings and stress_timing.md from the saved stress_timing.json
        path = Path(args.output) / "stress_timing.json"
        result = json.loads(path.read_text(encoding="utf-8"))
        result["findings"] = findings(result["conditions"])
        path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        write_markdown(Path(args.output) / "stress_timing.md", result)
        return 0
    if args.time_folder:
        os.chdir(ROOT)
        sys.path.insert(0, str(ROOT))
        print(json.dumps(time_condition(Path(args.time_folder), args.threads or None)))
        return 0
    start = time.perf_counter()
    results = []
    with tempfile.TemporaryDirectory(prefix="papergrader-stress-") as work:
        for spec in conditions(args.quick):
            result = run_condition(spec, work)
            results.append(result)
            if "error" in result:
                print(f"{spec['name']}: FAILED {result['error']}", flush=True)
            else:
                s = result["seconds_per_paper"]["deployed"]
                print(f"{spec['name']}: median {s['median']:.3f} s, p95 {s['p95']:.3f} s, max {s['max']:.3f} s per "
                      f"paper; committee {result['assess_total_seconds']:.2f} s; peak {result['peak_memory_mb']:.0f} MB",
                      flush=True)
            shutil.rmtree(Path(work) / spec["name"], ignore_errors=True)
    result = dict(date=time.strftime("%Y-%m-%d"), command="python scripts/stress_timing.py" + (" --quick" if args.quick else ""),
                  synthetic_documents=True, limit_seconds_p95=LIMIT, machine=machine(),
                  thread_variables_for_one_thread=THREAD_VARIABLES, seconds=round(time.perf_counter() - start, 1),
                  conditions=results, findings=findings(results), encoder_record=encoder_record())
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "stress_timing.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    write_markdown(output / "stress_timing.md", result)
    for line in result["findings"]:
        print(line)
    return 1 if any("error" in r for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
