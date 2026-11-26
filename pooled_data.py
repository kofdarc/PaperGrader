"""Build one table of graded papers for both conference years and set aside the final test.

Two steps, in this order:

    python pooled_data.py join      # grades + files -> table.csv, exclusions.csv, split.json
    python pooled_data.py extract   # text and sections -> papers.jsonl

`join` reads grades and file names only. It draws the final-test split before any paper is opened.
"""
import argparse
import csv
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

CRITERIA = ["intro", "national", "international", "resolutions", "format"]
RUBRIC_MAX = [15, 20, 20, 40, 5]
RUBRIC_MAX_OVERRIDES = {"International Criminal Court": [15, 25, 35, 20, 5]}
TEST_COMMITTEE = "Fake Committee - Testing"
SPLIT_SEED = 20261126
TEST_SHARE = 0.2
MIN_WORDS = 100
MIN_PAPERS = 5

# 2025 grades use short committee names; the paper folders use the full names.
COMMITTEES_2025 = {
    "HRC 1": "United Nations Human Rights Council I",
    "HRC 2": "United Nations Human Rights Council II",
    "UN Women 1": "United Nations Entity for Gender Equality and the Empowerment of Women I",
    "UN Women 2": "United Nations Entity for Gender Equality and the Empowerment of Women II",
    "UNEP": "United Nations Environment Programme",
    "UNICEF": "United Nations Children's Fund",
    "GA6": "United Nations General Assembly Sixth Committee",
    "ECOSOC": "United Nations Economic & Social Council",
    "IATA": "International Air Transport Association",
    "CCPCJ": "Commission on Crime Prevention and Criminal Justice",
    "UNESCO": "United Nations Educational, Scientific & Cultural Organization",
    "WHO": "World Health Organization",
    "GA4": "United Nations General Assembly Fourth Committee",
    "UNSC": "United Nations Security Council",
    "FJCC": "Futuristic Joint Crisis Committee",
    "HSSC": "Historical Supreme Soviet Council",
}

# Hand-written: spelling mistakes and abbreviations only. A name that could be two different
# delegations (Congo / Democratic Republic of the Congo) is deliberately left unmatched.
ALIASES = {
    "uae": "unitedarabemirates",
    "uk": "unitedkingdom",
    "us": "unitedstatesofamerica",
    "usa": "unitedstatesofamerica",
    "unitedstates": "unitedstatesofamerica",
    "alghanistan": "afghanistan",
    "phillipines": "philippines",
    "airnewzaeland": "airnewzealand",
    "britishairlines": "britishairways",
    "ethiopeanairlines": "ethiopianairlines",
    "turkeyimperialorderoftherumsultanate": "turkey",
}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def name_key(name):
    """Letters only, lower case, accents removed, then the alias table."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    plain = re.sub(r"[^a-z]", "", plain)
    return ALIASES.get(plain, plain)


def family(committee):
    """Same committee in both years, and its I / II sessions, share one family."""
    return re.sub(r"\s+I{1,3}$", "", committee.strip())


def find_files(folder):
    """delegate id -> {'pdf': path, 'word': path}, read from the '(id)' in each file name."""
    files = defaultdict(dict)
    for path in Path(folder).rglob("*"):
        match = re.search(r"\((\d+)\)( word)?\.(pdf|docx)$", path.name)
        if match and path.stat().st_size > 0:
            files[match.group(1)]["word" if match.group(3) == "docx" else "pdf"] = str(path)
    return files


def join_2025(data):
    grades = json.loads((data / "2025-grades" / "grades.json").read_text(encoding="utf-8"))
    manifest = read_csv(data / "2025-r2-papers" / "manifest.csv")
    files = find_files(data / "2025-r2-papers")
    by_committee = defaultdict(lambda: defaultdict(set))
    for row in manifest:
        by_committee[row["committee"]][name_key(row["country"])].add(row["delegate_id"])
    rows, excluded = [], []
    for short, delegations in grades.items():
        committee = COMMITTEES_2025[short]
        papers = by_committee[committee]
        keys = Counter(name_key(country) for country in delegations)
        graded = set()
        for country, entry in delegations.items():
            key = name_key(country)
            graded.add(key)
            ids = papers.get(key, set())
            reason = None
            if keys[key] > 1 or len(ids) > 1:
                reason = "name_matches_more_than_one"
            elif not ids or not files.get(next(iter(ids))):
                reason = "no_matching_paper"
            elif not entry.get("position_paper"):
                reason = "score_is_zero"
            if reason:
                excluded.append(dict(year=2025, committee=committee, key=country, reason=reason))
                continue
            delegate = next(iter(ids))
            rows.append(dict(year=2025, committee=committee, delegate_id=delegate, country=country,
                             label=float(entry["position_paper"]), n_graders="", grader_range="",
                             pdf=files[delegate].get("pdf", ""), word=files[delegate].get("word", "")))
        for key in sorted(set(papers) - graded):
            excluded.append(dict(year=2025, committee=committee, key=key, reason="no_matching_grade"))
    return rows, excluded


def join_2026(data):
    grades = read_csv(data / "2026-db-export" / "grades_raw.csv")
    audit = {row["delegate_id"]: row["audit_status"] for row in read_csv(data / "2026-db-export" / "audit.csv")}
    files = find_files(data / "2026-papers-by-committee")
    per_paper = defaultdict(list)
    for row in grades:
        per_paper[row["delegate_id"]].append(row)
    rows, excluded = [], []
    for delegate, entries in per_paper.items():
        committee, country = entries[0]["committee"], entries[0]["country"]
        if committee == TEST_COMMITTEE:
            excluded.append(dict(year=2026, committee=committee, key=delegate, reason="test_committee"))
            continue
        limits = RUBRIC_MAX_OVERRIDES.get(committee, RUBRIC_MAX)
        totals = []
        for entry in entries:
            marks = [float(entry[name] or 0) for name in CRITERIA]
            if not any(marks):
                continue  # an all-zero row is treated as unfinished grading
            if any(mark < 0 or mark > limit for mark, limit in zip(marks, limits)):
                continue  # outside the rubric range
            totals.append(sum(marks))
        reason = None
        if audit.get(delegate) == "rejected":
            reason = "audit_rejected"
        elif not totals:
            reason = "no_usable_grade_row"
        elif not files.get(delegate):
            reason = "no_paper_file"
        if reason:
            excluded.append(dict(year=2026, committee=committee, key=delegate, reason=reason))
            continue
        rows.append(dict(year=2026, committee=committee, delegate_id=delegate, country=country,
                         label=statistics.mean(totals), n_graders=len(totals),
                         grader_range=max(totals) - min(totals),
                         pdf=files[delegate].get("pdf", ""), word=files[delegate].get("word", "")))
    return rows, excluded


def draw_split(committee_years, seed=SPLIT_SEED, share=TEST_SHARE):
    """Pick whole families for the final test. committee_years: list of (year, committee)."""
    families = sorted({family(committee) for _, committee in committee_years})
    wanted = round(share * len(families))
    while True:
        order = np.random.default_rng(seed).permutation(len(families))
        test = sorted(families[i] for i in order[:wanted])
        per_year = Counter(year for year, committee in committee_years if family(committee) in test)
        if all(per_year[year] >= 2 for year in {year for year, _ in committee_years}):
            return dict(seed=seed, families=len(families), test_families=test,
                        test_committee_years=sorted(f"{y}|{c}" for y, c in committee_years if family(c) in test),
                        development_committee_years=sorted(f"{y}|{c}" for y, c in committee_years
                                                           if family(c) not in test))
        seed += 1


def join(args):
    data, out = Path(args.data), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    rows_2025, excluded_2025 = join_2025(data)
    rows_2026, excluded_2026 = join_2026(data)
    rows = sorted(rows_2025 + rows_2026, key=lambda r: (r["year"], r["committee"], r["delegate_id"]))
    for index, row in enumerate(rows, 1):
        # An anonymous ID: the delegate ID stays only in this ignored table.
        row.update(paper_id=f"Q{index:04d}", committee_year=f"{row['year']}|{row['committee']}",
                   family=family(row["committee"]))
    split = draw_split(sorted({(row["year"], row["committee"]) for row in rows}))
    test = set(split["test_committee_years"])
    for row in rows:
        row["part"] = "final_test" if row["committee_year"] in test else "development"
    fields = ["paper_id", "year", "committee", "committee_year", "family", "part", "delegate_id", "country",
              "label", "n_graders", "grader_range", "pdf", "word"]
    write_csv(out / "table.csv", rows, fields)
    excluded = excluded_2025 + excluded_2026
    write_csv(out / "exclusions.csv", excluded, ["year", "committee", "key", "reason"])
    (out / "split.json").write_text(json.dumps(split, indent=2), encoding="utf-8")
    summary = dict(
        papers={str(year): sum(row["year"] == year for row in rows) for year in (2025, 2026)},
        committee_years=len({row["committee_year"] for row in rows}), families=split["families"],
        excluded={f"{year} {reason}": count for (year, reason), count in
                  sorted(Counter((e["year"], e["reason"]) for e in excluded).items())},
        split_seed=split["seed"], test_families=split["test_families"],
        test_committee_years=split["test_committee_years"],
        test_papers=sum(row["part"] == "final_test" for row in rows))
    (out / "join_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


def extract_one(row):
    """Word text first, PDF text when the Word text is unusable, then the automatic section split."""
    from text_pipeline import Redactor, compare_texts, extract_docx, extract_pdf, quality_flags, words
    from sectioning import split_ordered
    redactor = Redactor([])  # no name list here: removes emails, 8-digit IDs, phones, header lines
    errors, raw_word, raw_pdf = [], "", ""
    for kind, reader in (("word", extract_docx), ("pdf", extract_pdf)):
        if not row[kind]:
            errors.append(f"{kind}_missing")
            continue
        try:
            text = reader(row[kind])[0]
            if kind == "word":
                raw_word = text
            else:
                raw_pdf = text
        except Exception as error:  # a damaged or mislabelled file is a data fact, not a crash
            errors.append(f"{kind}_{type(error).__name__}")
    word_text, pdf_text = redactor.redact(raw_word)[0], redactor.redact(raw_pdf)[0]
    use_word = len(words(word_text)) >= 50 or len(words(pdf_text)) < 50
    text = word_text if use_word else pdf_text
    flags = quality_flags(text) + errors
    overlap, ratio = compare_texts(word_text, pdf_text)
    if overlap is not None and (overlap < .65 or ratio < .60):
        flags.append("word_pdf_mismatch")
    sections, method, diagnostics = split_ordered(text)
    body = diagnostics.get("model_text", "")
    return dict(paper_id=row["paper_id"], year=int(row["year"]), committee=row["committee"],
                committee_year=row["committee_year"], family=row["family"], part=row["part"],
                label=float(row["label"]), n_graders=row["n_graders"], grader_range=row["grader_range"],
                source="word" if use_word else "pdf", text=text, body=body, sections=sections,
                section_method=method, section_flags=diagnostics.get("flags", []),
                quality_flags=sorted(set(flags)), words=len(words(text)), body_words=len(words(body)))


def extract(args):
    out = Path(args.output)
    rows = read_csv(out / "table.csv")
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        records = list(pool.map(extract_one, rows, chunksize=8))
    excluded = read_csv(out / "exclusions.csv")
    excluded = [e for e in excluded if e["reason"] not in ("too_little_text", "committee_too_small")]
    kept = []
    for record in records:
        if record["body_words"] < MIN_WORDS:
            excluded.append(dict(year=record["year"], committee=record["committee"], key=record["paper_id"],
                                 reason="too_little_text"))
        else:
            kept.append(record)
    sizes = Counter(record["committee_year"] for record in kept)
    for record in [r for r in kept if sizes[r["committee_year"]] < MIN_PAPERS]:
        excluded.append(dict(year=record["year"], committee=record["committee"], key=record["paper_id"],
                             reason="committee_too_small"))
    kept = [r for r in kept if sizes[r["committee_year"]] >= MIN_PAPERS]
    with open(out / "papers.jsonl", "w", encoding="utf-8") as handle:
        for record in kept:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    write_csv(out / "exclusions.csv", excluded, ["year", "committee", "key", "reason"])

    def by_year(test):
        return {str(year): sum(test(r) for r in kept if r["year"] == year) for year in (2025, 2026)}
    summary = dict(
        extracted=len(records), kept=len(kept), kept_by_year=by_year(lambda r: True),
        committee_years=len({r["committee_year"] for r in kept}),
        source_pdf=by_year(lambda r: r["source"] == "pdf"),
        sections_unresolved=by_year(lambda r: r["section_method"] == "ordered_unresolved"),
        section_methods={str(year): dict(Counter(r["section_method"] for r in kept if r["year"] == year))
                         for year in (2025, 2026)},
        quality_flags={str(year): dict(Counter(f for r in kept if r["year"] == year for f in r["quality_flags"]))
                       for year in (2025, 2026)},
        excluded={f"{year} {reason}": count for (year, reason), count in
                  sorted(Counter((int(e["year"]), e["reason"]) for e in excluded).items())})
    (out / "extract_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["join", "extract"])
    parser.add_argument("--data", default="data")
    parser.add_argument("--output", default="artifacts/pooled")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    join(args) if args.command == "join" else extract(args)


if __name__ == "__main__":
    main()
