"""Grade one committee's position papers from their Word and/or PDF files, as set out in the proposal.

The model ranks the papers within the committee; committee leniency and topic cannot be separated in
the training data, so it predicts no absolute grade. Ranks are placed on one conference grade
distribution that the user sets. Format is scored by the fixed rules. With the dais's grades, the
report also flags model-vs-consensus and grader-vs-grader disagreements and strict or lenient graders.
An emblem that looks like another country's is flagged for review.
Everything runs locally and no paper text is written.
"""

import argparse
import csv
import functools
import json
import shutil
import tempfile
from pathlib import Path

import numpy as np
from scipy.stats import norm, rankdata

from baselines import TARGETS
from final_model import score
from format_rules import CHECKS, check_matrix, deducted_points, paper_checks
from papergrader import CRITERIA, fit_offsets
from review_app import MANUAL_CHECKS
from text_pipeline import SECTIONS, compare_texts, convert_legacy, extract_docx, extract_pdf, quality_flags, \
    split_sections, words

CONTENT = ["crit1_intro", "crit2_national", "crit3_international", "crit4_resolutions"]
LABELS = dict(crit1_intro="Introduction", crit2_national="National actions",
              crit3_international="International actions", crit4_resolutions="Resolutions", total="Total")
CHECK_TEXT = {
    "body_on_first_page": "the four sections fit on page 1",
    "references_after_body": "references start after the body page",
    "times_new_roman": "Times New Roman",
    "size_12": "font size 12",
    "single_spacing": "single line spacing",
    "blank_line_between_paragraphs": "a blank line between paragraphs",
    "one_inch_margins": "1-inch margins",
    "justified": "justified text",
    "header_fields": "header with country, committee, topic and delegate ID",
    "image_top_right": "emblem in the top-right corner",
    "untitled_sections": "no section titles",
    "endnotes": "endnote citations in the text",
    "third_person": "written in the third person",
    "references_label": "a References label",
    "min_sources": "at least 8 sources",
}
# Flag thresholds are the top tenth of AUBMUNC 2026: grader offsets on the total (|offset| >= 9.1) and
# the spread between a paper's graders (>= 27.5 points). Model-vs-consensus uses twice the model's
# held-out within-committee error on the total.
STRICT_OFFSET = 9.0
GRADER_SPREAD = 28.0


def collect(paths):
    """Pair files by name: paper.docx and paper.pdf are one paper. A folder contributes its paper files."""
    papers = {}
    expanded = []
    for path in map(Path, paths):
        expanded += sorted(p for p in path.iterdir() if p.suffix.lower() in (".docx", ".doc", ".pdf"))             if path.is_dir() else [path]
    for path in expanded:
        kind = {".docx": "word", ".doc": "word", ".pdf": "pdf"}.get(path.suffix.lower())
        if kind is None or not path.is_file():
            raise SystemExit(f"Not a .docx, .doc or .pdf file: {path}")
        papers.setdefault(path.stem, {})[kind] = path
    return papers


def read_paper(files, workdir):
    """Text for the content model, with the same Word-first rule as the training pipeline."""
    word, pdf, flags = files.get("word"), files.get("pdf"), []
    if word is not None and word.suffix.lower() == ".doc":
        soffice = shutil.which("soffice") or next(
            (p for p in ["C:/Program Files/LibreOffice/program/soffice.exe"] if Path(p).is_file()), None)
        word = convert_legacy(word, Path(workdir), soffice)
    word_text = extract_docx(word)[0] if word is not None else ""
    pdf_text = extract_pdf(pdf)[0] if pdf is not None else ""
    use_word = len(words(word_text)) >= 50 or len(words(pdf_text)) < 50
    if word_text and pdf_text:
        overlap, ratio = compare_texts(word_text, pdf_text)
        if overlap is not None and (overlap < .65 or ratio < .60):
            flags.append("word_pdf_mismatch")
    return (word_text if use_word else pdf_text), word, flags


def place(deviations, mean, sd):
    """Put each paper's position on the conference distribution: its mid-rank quantile of N(mean, sd)."""
    ranks = rankdata(np.asarray(deviations), method="average")
    return mean + sd * norm.ppf((ranks - .5) / len(ranks))


def likely_ranks(deviations, error):
    """Ranks the paper could hold if its true standing were one typical error better or worse."""
    deviations = np.asarray(deviations)
    best = [1 + int(np.sum(np.delete(deviations, i) > d + error)) for i, d in enumerate(deviations)]
    worst = [1 + int(np.sum(np.delete(deviations, i) > d - error)) for i, d in enumerate(deviations)]
    return best, worst


def human_flags(grades, deviations, error):
    """Review flags from the dais's grades: (row, criterion values) pairs for papers in this batch."""
    pids, gids, fitted, components, count = fit_offsets(grades)
    flags = {pid: [] for pid in pids}
    graders = []
    for j, gid in enumerate(gids):
        offset = float(fitted[len(pids) + j].sum())
        graders.append(dict(grader=gid, offset=offset))
        if abs(offset) >= STRICT_OFFSET and count == 1:
            for row, _ in grades:
                if row["grader_id"] == gid:
                    flags[row["paper_id"]].append(f"graded by {gid}, who is "
                                                  f"{'lenient' if offset > 0 else 'strict'} by {abs(offset):.1f} points")
    totals = {}
    for row, values in grades:
        totals.setdefault(row["paper_id"], []).append(sum(values))
    for pid, values in totals.items():
        if len(values) > 1 and max(values) - min(values) >= GRADER_SPREAD:
            flags[pid].append(f"graders disagree by {max(values) - min(values):.0f} points")
    consensus = fitted[:len(pids)].sum(axis=1)
    if count == 1 and len(pids) > 1:
        model = np.asarray([deviations[pid] for pid in pids])
        # Compare positions on the papers the dais graded, both centred on those papers.
        gap = (model - model.mean()) - (consensus - consensus.mean())
        for pid, value in zip(pids, gap):
            if abs(value) >= 2 * error:
                flags[pid].append(f"model places it {abs(value):.0f} points {'above' if value > 0 else 'below'} "
                                  "the dais consensus")
    return flags, graders, dict(zip(pids, consensus)), count


def read_grades(path, names):
    rows = []
    with open(path, encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["paper"] not in names:
                raise SystemExit(f"Grades name a paper that was not supplied: {row['paper']}")
            rows.append((dict(paper_id=row["paper"], grader_id=row["grader_id"]),
                         [float(row[c]) for c in CRITERIA]))
    return rows


@functools.lru_cache(maxsize=None)
def clip_model(cache_dir):
    """Load CLIP once per process, so a running app does not reload it for every batch."""
    from coat_of_arms import load_clip
    return load_clip(cache_dir)


def emblem_reviews(papers, checks, bank_path, cache_dir):
    """Match each top-right emblem to the header's country with the saved bank (coat_of_arms.py)."""
    from coat_of_arms import load_bank, review_new
    bank, results = load_bank(bank_path), []
    for (name, files), check in zip(sorted(papers.items()), checks):
        if not files.get("pdf") or not check.get("top_right_image_box"):
            results.append(None)
            continue
        results.append(review_new(files["pdf"], check["top_right_image_box"], bank, clip_model(cache_dir)))
    return results


def load_inputs(model_path, format_run_path, evaluation_path):
    """The saved model, the format penalties and the model's held-out typical error on the total."""
    model = json.loads(Path(model_path).read_text(encoding="utf-8"))
    if "label_mean" not in model:
        raise SystemExit("The saved model has no conference distribution; rerun: python final_model.py train")
    format_run = json.loads(Path(format_run_path).read_text(encoding="utf-8"))
    error = None
    if Path(evaluation_path).is_file():
        with open(evaluation_path, encoding="utf-8", newline="") as stream:
            error = next((float(r["mean_rmse"]) for r in csv.DictReader(stream)
                          if r["model"] == "handcrafted" and r["target"] == "total"), None)
    return model, format_run, error


def assess(papers, model, format_run, mean, sd, error=None, grades=None, emblem_bank=None,
           cache_dir="artifacts/models"):
    if len(papers) < 2:
        raise SystemExit("Supply a whole committee: the model ranks papers within their committee.")
    records, checks, rows = [], [], []
    with tempfile.TemporaryDirectory() as workdir:
        for name, files in sorted(papers.items()):
            text, word, flags = read_paper(files, workdir)
            sections, _, diagnostics = split_sections(text)
            flags += quality_flags(text) + diagnostics["flags"]
            if any(not sections[s].strip() for s in SECTIONS[:4]):
                flags.append("missing_rubric_sections")
            records.append(dict(paper_id=name, committee="batch", sections=sections))
            checks.append(paper_checks(word, files.get("pdf"), sections))
            rows.append(dict(paper=name, files="+".join(sorted(files)), words=len(words(text)),
                             review=list(dict.fromkeys(MANUAL_CHECKS[f] for f in flags if f in MANUAL_CHECKS))))
    scored = score(model, records)
    deviations = {t: [s[f"{t}_deviation"] for s in scored] for t in TARGETS}
    grade = place(deviations["total"], mean, sd)
    penalties = np.asarray([format_run["penalties"][c] for c in CHECKS])
    points = deducted_points(check_matrix(checks), penalties)
    if error:
        best, worst = likely_ranks(deviations["total"], error)
    for i, row in enumerate(rows):
        row.update(rank=scored[i]["total_rank"], grade=float(grade[i]), format_points=float(points[i]),
                   total_deviation=deviations["total"][i])
        if error:
            row.update(likely_best=best[i], likely_worst=worst[i])
        for target in CONTENT:
            row[f"{target}_rank"] = int(rankdata(-np.asarray(deviations[target]), method="min")[i])
        row["failed_checks"] = [c for c in CHECKS if checks[i].get(c) is False]
        row["unknown_checks"] = [c for c in CHECKS if not isinstance(checks[i].get(c), bool)]
        row["flags"] = []
    if emblem_bank and Path(emblem_bank).is_file():
        for row, result in zip(rows, emblem_reviews(papers, checks, emblem_bank, cache_dir)):
            row["emblem"] = result["emblem_status"] if result else "no emblem or PDF"
            if result and result["emblem_flag"]:
                row["flags"].append(result["emblem_flag"])
    graders = []
    if grades:
        flags, graders, consensus, components = human_flags(
            grades, {r["paper"]: r["total_deviation"] for r in rows}, error or float("inf"))
        for row in rows:
            row["flags"] += flags.get(row["paper"], [])
        if components > 1:
            graders.append(dict(note="The graders form separate groups, so offsets and consensus are not "
                                     "comparable across the whole committee."))
    return sorted(rows, key=lambda r: (r["rank"], r["paper"])), graders


def report(rows, graders, mean, sd, penalties):
    n = len(rows)
    lines = [f"{n} papers ranked within the committee; grades place each rank on a distribution with "
             f"mean {mean:.1f} and spread {sd:.1f}."]
    for row in rows:
        likely = (f", likely {row['likely_best']}-{row['likely_worst']}" if "likely_best" in row else "")
        lines.append(f"\n{row['rank']:>3} of {n}  {row['paper']}  grade {row['grade']:.1f}{likely}"
                     f"  ({row['files']}, {row['words']} words)")
        lines.append("      Criterion ranks: " + ", ".join(f"{LABELS[t]} {row[f'{t}_rank']}" for t in CONTENT))
        lines.append(f"      Format {row['format_points']:.1f} / 5" + (", fails: " + "; ".join(
            f"{CHECK_TEXT[c]} (-{penalties[c]:.2f})" for c in row["failed_checks"]) if row["failed_checks"] else ""))
        if row["unknown_checks"]:
            lines.append("      Not checked: " + "; ".join(CHECK_TEXT[c] for c in row["unknown_checks"]))
        if row.get("emblem") and row["emblem"] != "review":
            lines.append(f"      Emblem: {row['emblem']}")
        for text in row["review"]:
            lines.append(f"      Check by hand: {text}")
        for text in row["flags"]:
            lines.append(f"      Flag: {text}")
    if graders:
        lines.append("\nGrader offsets on the total (positive is lenient):")
        for grader in graders:
            lines.append(f"  {grader['note']}" if "note" in grader else f"  {grader['grader']}: {grader['offset']:+.1f}")
    lines.append("\nThe likely range is the model's typical within-committee error on the total. Format starts at 5 "
                 "and loses the grader-fitted penalty for each failed rule. The dais remains the final grader.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="One committee's Word and/or PDF files, or a folder of them; same name = same paper")
    parser.add_argument("--mean", type=float, help="Conference grade mean (default: the 2026 corrected mean)")
    parser.add_argument("--sd", type=float, help="Conference grade spread (default: the 2026 corrected spread)")
    parser.add_argument("--grades", help="Optional dais grades: paper (file name without extension), grader_id, "
                                         + ", ".join(CRITERIA))
    parser.add_argument("--model", default="artifacts/model/handcrafted.json")
    parser.add_argument("--format-run", default="artifacts/format/run.json")
    parser.add_argument("--evaluation", default="artifacts/baselines/minilm/summary.csv",
                        help="Held-out results giving the model's typical error")
    parser.add_argument("--emblem-bank", default="artifacts/format/emblem_bank.npz",
                        help="Reference emblems from coat_of_arms.py; the emblem check is skipped when missing")
    parser.add_argument("--cache-dir", default="artifacts/models")
    parser.add_argument("--output", help="Optional CSV of ranks, grades, checks and flags (no paper text)")
    args = parser.parse_args()
    model, format_run, error = load_inputs(args.model, args.format_run, args.evaluation)
    mean = model["label_mean"]["total"] if args.mean is None else args.mean
    sd = model["label_sd"]["total"] if args.sd is None else args.sd
    papers = collect(args.files)
    grades = read_grades(args.grades, papers) if args.grades else None
    rows, graders = assess(papers, model, format_run, mean, sd, error, grades, args.emblem_bank, args.cache_dir)
    print(report(rows, graders, mean, sd, format_run["penalties"]))
    if args.output:
        fields = ["rank", "paper", "grade", "likely_best", "likely_worst", *[f"{t}_rank" for t in CONTENT],
                  "format_points", "failed_checks", "unknown_checks", "emblem", "review", "flags", "files", "words"]
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: ";".join(v) if isinstance(v, list) else v for k, v in row.items()})


if __name__ == "__main__":
    main()
