"""Draw the hand-labelling sample for the sentence classifier and write it as Excel workbooks.

Two papers from every committee plus twelve more at random, all section-cleared, are split into
sentences. Marc's workbook has every sentence; John's has the papers marked for double labelling,
one from each of twelve committees, without Marc's labels. Each row has a dropdown for the class.
Workbooks hold paper text, so they are written under the git-ignored artifacts/ folder.

  python -m scripts.sample_sentences
"""
import argparse
import csv
import hashlib
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from baselines import SECTION_NAMES, read_jsonl

VERSION = "sentences-v1"
CLASSES = [
    ("S", "Stance", "States what the country believes, supports, opposes or prioritises on this topic."),
    ("A", "Action taken", "Something the country or a body has already done or is doing: a law, programme, "
                          "ratification, vote, funding. Continuing an existing measure counts here."),
    ("P", "Future proposal", "Something the paper wants done from now on, by anyone, concrete enough to check "
                             "whether it happened. Label off-topic proposals P too."),
    ("E", "Evidence", "A specific fact, figure, date or cited finding that is not itself an action."),
    ("C", "Context", "Describes the problem or background without a country action, proposal or specific fact."),
    ("G", "Generic", "Says nothing specific to the topic or country; could go in any paper. Vague calls "
                     "such as 'urges all states to respect international law' count here."),
    ("?", "Unsure", "Use sparingly and say why in the note."),
    ("X", "Not a sentence", "Splitting error: a fragment, heading, or two sentences joined. Say which in the note."),
]
TIE_BREAK = "P > A > E > S > C > G"
SECTION_CODES = dict(introduction="INTRO", national="NAT", international="INTL", resolutions="RES")

# A period after one of these, or after a single letter, does not end a sentence.
ABBREVIATIONS = {
    "mr", "mrs", "ms", "dr", "prof", "st", "no", "nos", "art", "arts", "res", "vol", "para", "sec", "fig",
    "e.g", "i.e", "etc", "vs", "approx", "inc", "ltd", "co", "corp", "jan", "feb", "mar", "apr", "jun",
    "jul", "aug", "sep", "sept", "oct", "nov", "dec", "u.s", "u.k", "u.n", "e.u", "u.s.a", "h.e", "gov",
    "dept", "est", "cf", "al", "op", "rev", "ch",
}
# Typed endnote marks often sit straight after the stop: "strengthening.ii In", "health.[3] The".
BOUNDARY = re.compile(r"[.!?]+[\"'”’)\]]*(?P<mark>[ivx]{1,5}|\[\d{1,3}\]|\d{1,2})?\s+(?=[\"'“‘(\[]?[A-Z0-9])")
MISSING_SPACE = re.compile(r"(?<=[a-z0-9]{2}[.!?])(?=[A-Z][a-z])")
NO_LETTERS = re.compile(r"[^A-Za-z]*|\[?[ivx\d]{1,5}\]?\.?")


def split_sentences(text):
    """Split a section into sentences, keeping abbreviations, initials and decimals intact.

    Pieces with no words, such as a stray "[2]", are joined to the sentence before them.
    """
    pieces = []
    for paragraph in re.split(r"\n\s*\n|\n", text or ""):
        paragraph = MISSING_SPACE.sub(" ", " ".join(paragraph.split()))
        start = 0
        for match in BOUNDARY.finditer(paragraph):
            stop = match.start()
            before = paragraph[start:stop + 1].rstrip(".!?\"'”’)]")
            last = before.split()[-1].casefold() if before.split() else ""
            last = last.lstrip("(\"'“‘[")
            if paragraph[stop] == "." and (last in ABBREVIATIONS or re.fullmatch(r"[a-z]", last)):
                continue
            # "67.1 TWh" is a decimal, not a stop followed by endnote 1.
            if (match.group("mark") or "").isdigit() and stop and paragraph[stop - 1].isdigit():
                continue
            pieces.append(paragraph[start:match.end()].strip())
            start = match.end()
        pieces.append(paragraph[start:].strip())
    sentences = []
    for piece in filter(None, pieces):
        if sentences and NO_LETTERS.fullmatch(piece):
            sentences[-1] += " " + piece
        else:
            sentences.append(piece)
    return sentences


def choose_papers(records, per_committee, extra, double, seed):
    rng = random.Random(seed)
    by_committee = defaultdict(list)
    for record in records:
        by_committee[record["committee"]].append(record["paper_id"])
    chosen, first = [], []
    for committee in sorted(by_committee):
        picked = rng.sample(sorted(by_committee[committee]), min(per_committee, len(by_committee[committee])))
        chosen += picked
        first.append(picked[0])
    rest = sorted(set(r["paper_id"] for r in records) - set(chosen))
    chosen += rng.sample(rest, extra)
    doubled = set(rng.sample(first, double))
    return chosen, doubled


def write_workbook(path, rows, title):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    book = Workbook()
    sheet = book.active
    sheet.title = "Sentences"
    headers = ["row_id", "paper", "committee", "topic", "country", "section", "n", "sentence", "label", "note"]
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    shade = PatternFill("solid", fgColor="EEF2F7")
    last_paper, shaded = None, False
    for row in rows:
        sheet.append([row[h] for h in headers])
        if row["paper"] != last_paper:
            last_paper, shaded = row["paper"], not shaded
        for cell in sheet[sheet.max_row]:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if shaded:
                cell.fill = shade
    for column, width in zip("ABCDEFGHIJ", [12, 8, 22, 26, 14, 13, 4, 90, 7, 30]):
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "H2"
    sheet.auto_filter.ref = f"A1:J{sheet.max_row}"
    choices = DataValidation(type="list", formula1='"' + ",".join(code for code, _, _ in CLASSES) + '"',
                             allow_blank=True, showErrorMessage=True,
                             errorTitle="Unknown class", error="Use one of the codes on the Classes sheet.")
    sheet.add_data_validation(choices)
    choices.add(f"I2:I{sheet.max_row}")

    legend = book.create_sheet("Classes")
    legend.append([title])
    legend.append([])
    legend.append(["Code", "Class", "Definition"])
    for line in CLASSES:
        legend.append(list(line))
    legend.append([])
    legend.append(["Tie-break", TIE_BREAK, "When a sentence fits two classes, take the first in this order."])
    legend.append(["Section", "", "The section already says national or international; the class does not repeat it."])
    legend.append(["Order", "", "Rows run paper by paper in reading order; shading changes with each paper."])
    for column, width in zip("ABC", [10, 18, 100]):
        legend.column_dimensions[column].width = width
    for cell in legend[3]:
        cell.font = Font(bold=True)
    legend["A1"].font = Font(bold=True, size=13)
    book.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--grades", default="data/grades.csv")
    parser.add_argument("--countries", default="artifacts/format/coat_of_arms.csv")
    parser.add_argument("--output", default="artifacts/sentence_labels")
    parser.add_argument("--per-committee", type=int, default=2)
    parser.add_argument("--extra", type=int, default=12)
    parser.add_argument("--double", type=int, default=12, help="Papers in John's workbook")
    parser.add_argument("--seed", type=int, default=20261103)
    args = parser.parse_args()

    from review_app import manual_check_reasons
    records = [r for r in read_jsonl(args.input) if not manual_check_reasons(r)]
    by_id = {r["paper_id"]: r for r in records}
    with open(args.grades, encoding="utf-8", newline="") as stream:
        topics = {r["paper_id"]: r["topic"] for r in csv.DictReader(stream)}
    with open(args.countries, encoding="utf-8", newline="") as stream:
        countries = {r["paper_id"]: r.get("country", "") for r in csv.DictReader(stream)}

    chosen, doubled = choose_papers(records, args.per_committee, args.extra, args.double, args.seed)
    rows = []
    for pid in sorted(chosen, key=lambda p: (by_id[p]["committee"], p)):
        record = by_id[pid]
        for section in SECTION_NAMES:
            for n, sentence in enumerate(split_sentences(record["sections"].get(section, "")), 1):
                rows.append(dict(row_id=f"{pid}-{SECTION_CODES[section]}{n:02d}", paper=pid,
                                 committee=record["committee"], topic=topics.get(pid, ""),
                                 country=countries.get(pid, ""), section=section, n=n, sentence=sentence,
                                 label="", note=""))

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    write_workbook(output / "sentences_marc.xlsx", rows, "Sentence labels: Marc")
    john = [row for row in rows if row["paper"] in doubled]
    write_workbook(output / "sentences_john.xlsx", john, "Sentence labels: John (label without seeing Marc's)")
    manifest = dict(
        version=VERSION, seed=args.seed, papers=len(chosen), sentences=len(rows), john_papers=sorted(doubled),
        john_sentences=len(john), tie_break=TIE_BREAK, classes=[code for code, _, _ in CLASSES],
        sections_sha256={pid: by_id[pid]["sections_sha256"] for pid in sorted(chosen)},
        sentences_sha256=hashlib.sha256("\n".join(r["row_id"] + "\t" + r["sentence"] for r in rows)
                                        .encode("utf-8")).hexdigest(),
    )
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{len(chosen)} papers, {len(rows)} sentences; John: {len(doubled)} papers, {len(john)} sentences")
    print(f"Written to {output}")


if __name__ == "__main__":
    main()
