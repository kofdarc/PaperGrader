"""Build a prepared papers.jsonl from the synthetic sample, in the format pooled_eval.py reads.

    python scripts/make_sample.py                                   # sample/ (once)
    python scripts/prepare_sample.py --output artifacts/sample      # -> artifacts/sample/papers.jsonl
    python pooled_eval.py development --input artifacts/sample --embeddings none \
        --output artifacts/sample/run --repeats 2 --folds 3

This is the sample's stand-in for `pooled_data.py join` + `extract`: it reads sample/scores.csv instead
of the private grade exports, then sends every paper through the study's own extraction
(`pooled_data.extract_one`: Word text first, redaction, automatic section split), so each record has
exactly the fields of the real artifacts/pooled/papers.jsonl. Every committee-year is marked
"development": with only three families there is no room for a final test. The data is synthetic and
the numbers it produces say nothing about the real model.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pooled_data import MIN_PAPERS, MIN_WORDS, extract_one, family  # noqa: E402


def prepare(sample, output):
    sample, output = Path(sample), Path(output)
    with open(sample / "scores.csv", encoding="utf-8", newline="") as handle:
        scores = list(csv.DictReader(handle))
    records = []
    for index, row in enumerate(scores, 1):
        committee = row["committee"]
        records.append(extract_one(dict(
            paper_id=f"S{index:04d}", year=row["year"], committee=committee,
            committee_year=f"{row['year']}|{committee}", family=family(committee), part="development",
            label=row["score"], n_graders="", grader_range="",
            word=str(sample / row["folder"] / f"{row['paper']}.docx"), pdf="")))
    kept = [r for r in records if r["body_words"] >= MIN_WORDS]
    sizes = {g: sum(r["committee_year"] == g for r in kept) for g in {r["committee_year"] for r in kept}}
    kept = [r for r in kept if sizes[r["committee_year"]] >= MIN_PAPERS]
    output.mkdir(parents=True, exist_ok=True)
    with open(output / "papers.jsonl", "w", encoding="utf-8") as handle:
        for record in kept:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return records, kept


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sample", default="sample")
    parser.add_argument("--output", default="artifacts/sample")
    args = parser.parse_args()
    records, kept = prepare(args.sample, args.output)
    methods = sorted({r["section_method"] for r in kept})
    print(f"{len(kept)} of {len(records)} synthetic papers kept in {len({r['committee_year'] for r in kept})} "
          f"committee-years; section methods {methods}. Wrote {args.output}/papers.jsonl (synthetic data).")


if __name__ == "__main__":
    main()
