"""Rank one synthetic committee through the command line and through the API, and compare both with the
committed expected result.

    python scripts/check_sample.py            # prints the table and MATCH, or the differences (exit 1)
    python scripts/check_sample.py --write    # rewrites docs/expected/ (only after a deliberate change)

The committee is sample/2026/nine-seas-assembly (ten invented Word papers, scripts/make_sample.py). The
ridge (M1) is forced, and the optional private inputs are pointed at files that do not exist, so the answer
is the same on a machine with or without the encoder weights, format penalties or emblem bank:

    python grade.py sample/2026/nine-seas-assembly --ridge --format-run none --emblem-bank none \
        --output <file>.csv

The API path posts the same ten files to /rank of api.create_app(force_ridge=True) through
fastapi.testclient.TestClient (no server, no network).

Beside the tool's ranks, the table shows the study's baseline B0 (rank by body word count, the feature
pooled_eval.length_baseline reads, computed with the study's own extraction) and the order of the invented
scores in sample/scores.csv. The scores are made up by the generator: agreement between any column and the
invented scores is a property of the generator, not evidence about the model.
"""
import argparse
import csv
import io
import logging
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

COMMITTEE = "sample/2026/nine-seas-assembly"
EXPECTED = ROOT / "docs" / "expected"
EXPECTED_CSV = EXPECTED / "nine-seas-assembly_ridge.csv"
EXPECTED_TABLE = EXPECTED / "nine-seas-assembly_tool_baseline_reference.csv"
MISSING = "no-such-file"  # --format-run and --emblem-bank: keep a machine's private inputs out of the answer
PADDING = "Possible padding"


def run_cli(output):
    """grade.py as a user runs it, in a child process from the repository root."""
    command = [sys.executable, "grade.py", COMMITTEE, "--ridge", "--format-run", MISSING, "--emblem-bank", MISSING,
               "--output", str(output)]
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if done.returncode != 0:
        raise SystemExit(f"grade.py failed ({done.returncode}):\n{done.stderr}")
    return read_csv_text(Path(output).read_text(encoding="utf-8"))


def run_api():
    """The same files through POST /rank, the ridge forced. Returns the response's ranked papers."""
    import os
    from fastapi.testclient import TestClient
    os.chdir(ROOT)  # api.py reads models/ relative to the working directory
    import api
    api.log.setLevel(logging.WARNING)
    client = TestClient(api.create_app(format_run_path=MISSING, force_ridge=True))
    files = [("files", (p.name, p.read_bytes(), "application/octet-stream"))
             for p in sorted((ROOT / COMMITTEE).glob("*.docx"))]
    response = client.post("/rank", files=files)
    if response.status_code != 200:
        raise SystemExit(f"/rank answered {response.status_code}: {response.text}")
    return response.json()


def read_csv_text(text):
    return list(csv.DictReader(io.StringIO(text.replace("\r\n", "\n"))))


def api_as_rows(answer):
    """The API's answer in the CSV's columns, for the fields both carry."""
    from grade import CONTENT, LABELS
    rows = []
    for paper in answer["ranked"]:
        rows.append({
            "rank": str(paper["rank"]), "paper": paper["paper"], "award_reading_list": str(paper["award_reading_list"]),
            "likely_best": str(paper["likely_rank_range"][0]), "likely_worst": str(paper["likely_rank_range"][1]),
            **{f"{t}_rank": str(paper["criterion_ranks"][LABELS[t]]) for t in CONTENT},
            "failed_checks": ";".join(c["id"] for c in paper["failed_checks"]),
            "unknown_checks": ";".join(c["id"] for c in paper["unchecked"]),
            "review": ";".join(paper["review"]), "flags": ";".join(paper["flags"]), "files": paper["files"],
            "words": str(paper["words"]), "ranked_by": answer["ranked_by"]})
    return rows


def differences(expected, actual, label, columns=None):
    """Lines describing every cell that differs; empty when they match."""
    out = []
    if [r["paper"] for r in expected] != [r["paper"] for r in actual]:
        out.append(f"{label}: order differs: expected {[r['paper'] for r in expected]}, got "
                   f"{[r['paper'] for r in actual]}")
    for want, got in zip(expected, actual):
        for column in columns or want:
            if want.get(column) != got.get(column):
                out.append(f"{label}: {want['paper']} {column}: expected {want.get(column)!r}, got {got.get(column)!r}")
    if len(expected) != len(actual):
        out.append(f"{label}: {len(expected)} papers expected, {len(actual)} received")
    return out


def baseline_and_reference(tool_rows):
    """One row per paper: the tool's rank, B0's rank (body words, descending) and the invented scores' rank."""
    from pooled_data import extract_one, family
    from pooled_eval import surface_features
    from scipy.stats import rankdata
    year, folder = COMMITTEE.split("/")[1:]
    with open(ROOT / "sample" / "scores.csv", encoding="utf-8", newline="") as handle:
        scores = {r["paper"]: r for r in csv.DictReader(handle) if r["folder"] == f"{year}/{folder}"}
    papers = [r["paper"] for r in tool_rows]
    words = {}
    for name in papers:
        committee = scores[name]["committee"]
        record = extract_one(dict(paper_id=name, year=year, committee=committee, committee_year=f"{year}|{committee}",
                                  family=family(committee), part="development", label=scores[name]["score"],
                                  n_graders="", grader_range="", word=str(ROOT / COMMITTEE / f"{name}.docx"), pdf=""))
        words[name] = int(surface_features(record)["word_count"])
    b0 = dict(zip(papers, rankdata([-words[p] for p in papers], method="min").astype(int)))
    reference = dict(zip(papers, rankdata([-float(scores[p]["score"]) for p in papers], method="min").astype(int)))
    return [dict(paper=r["paper"], tool_rank=r["rank"], baseline_b0_rank=str(b0[r["paper"]]),
                 body_words=str(words[r["paper"]]), invented_score_rank=str(reference[r["paper"]]),
                 invented_score=scores[r["paper"]]["score"],
                 padding_flag="yes" if PADDING in r["flags"] else "no") for r in tool_rows]


def write_table(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def print_table(rows):
    print(f"{'paper':30} {'tool':>4} {'B0':>4} {'invented':>8}  body words  padding flag")
    for r in rows:
        print(f"{r['paper']:30} {r['tool_rank']:>4} {r['baseline_b0_rank']:>4} {r['invented_score_rank']:>8}  "
              f"{r['body_words']:>10}  {r['padding_flag']}")
    print("tool = grade.py with the ridge (M1); B0 = rank by body word count (the study's baseline); invented = "
          "rank of the made-up score in sample/scores.csv. Synthetic data: agreement here is a property of the "
          "generator, not evidence about the model.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true", help="Rewrite docs/expected/ from this run")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        cli_csv = Path(temp) / "cli.csv"
        cli_rows = run_cli(cli_csv)
        cli_text = cli_csv.read_text(encoding="utf-8")
    api_rows = api_as_rows(run_api())
    table = baseline_and_reference(cli_rows)
    print(f"Committee {COMMITTEE} (synthetic), ridge forced.\n")
    print_table(table)
    if args.write:
        EXPECTED.mkdir(parents=True, exist_ok=True)
        EXPECTED_CSV.write_text(cli_text.replace("\r\n", "\n"), encoding="utf-8")
        write_table(EXPECTED_TABLE, table)
        print(f"\nWrote {EXPECTED_CSV.relative_to(ROOT)} and {EXPECTED_TABLE.relative_to(ROOT)}.")
        return 0
    expected = read_csv_text(EXPECTED_CSV.read_text(encoding="utf-8"))
    expected_table = read_csv_text(EXPECTED_TABLE.read_text(encoding="utf-8"))
    found = differences(expected, cli_rows, "command line")
    found += differences(expected, api_rows, "API", columns=list(api_rows[0]))
    found += differences(expected_table, table, "baseline and reference table")
    print()
    print(f"Command line: {len(cli_rows)} papers compared with {EXPECTED_CSV.relative_to(ROOT).as_posix()}, "
          f"every column.")
    print(f"API: {len(api_rows)} papers compared on {len(api_rows[0])} columns (rank, likely range, criterion "
          "ranks, award reading list, checks, review, flags, files, words, ranked_by).")
    if found:
        print("DIFFERENCES:")
        print("\n".join(f"  {line}" for line in found))
        return 1
    print("MATCH")
    return 0


if __name__ == "__main__":
    sys.exit(main())
