"""Where a paper's endnote and footnote markers sit, mapped to the four body sections.

Text extraction keeps the note text (under References) but drops the reference marks, so the models
never see which sentences are cited. This reads the marks from the Word file: real Word note
references and hand-typed superscript numbers. Each body sentence is assigned to the section whose
extracted text contains it, so the existing section split, redactions and text hashes are unchanged.

The Position Paper Guide asks for an endnote on every national and international action, which the
per-section counts and cited-sentence shares measure. A paper without a Word file gets zeros and
word_file = 0.
"""

import argparse
import csv
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from baselines import SECTION_NAMES, read_jsonl, write_csv

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MARKER = re.compile(r"^\s*(?:[ivxlc]+|\d+)\s*$", re.I)
# A typed superscript number right after a word's period ("billion.2 Next") still ends the sentence,
# but a decimal ("$1.2 million") does not.
SENTENCE_END = re.compile(r"(?:(?<=[.!?])|(?<=[^\W\d_][.!?])(?:\d{1,3}|[ivx]{1,4}))[\"'”’)\]]*\s+")
# A sentence that states something checkable: a number, a year, a percentage or a named instrument.
FACTUAL = re.compile(r"\d|\b(?:Act|Law|Decree|Strategy|Plan|Policy|Code|Convention|Treaty|Agreement|"
                     r"Protocol|Resolution|Programme|Program|Initiative|Ministry|Agency)\b")
TOKEN = re.compile(r"[a-z0-9]+")


def marked_paragraph(node):
    """Paragraph text as extract_docx builds it, plus the character offsets of note markers."""
    parts, markers = [], []

    def length():
        return sum(map(len, parts))

    def visit(element):
        if element.tag in (W + "del", W + "instrText"):
            return
        if element.tag == W + "r":
            props = element.find(W + "rPr")
            align = props.find(W + "vertAlign") if props is not None else None
            superscript = align is not None and align.get(W + "val") == "superscript"
            if element.find(W + "endnoteReference") is not None or element.find(W + "footnoteReference") is not None:
                markers.append(length())
            elif superscript and MARKER.match("".join(t.text or "" for t in element.iter(W + "t"))):
                markers.append(length())
        if element.tag == W + "t":
            parts.append(element.text or "")
        elif element.tag in (W + "tab", W + "br", W + "cr"):
            parts.append(" " if element.tag == W + "tab" else "\n")
        else:
            for child in element:
                visit(child)

    visit(node)
    text = "".join(parts)
    lead = len(text) - len(text.lstrip())
    text = text.strip()
    return text, [min(max(m - lead, 0), len(text)) for m in markers]


def word_sentences(path):
    """Body sentences of a Word file in order, each with its number of note markers."""
    with ZipFile(path) as package:
        body = ET.fromstring(package.read("word/document.xml")).find(W + "body")
    paragraphs = []

    def walk(node):
        if node.tag == W + "del":
            return
        if node.tag == W + "p":
            paragraphs.append(marked_paragraph(node))
        else:
            for child in node:
                walk(child)

    walk(body)
    sentences = []
    for text, markers in paragraphs:
        if not text:
            continue
        spans, start = [], 0
        for match in SENTENCE_END.finditer(text):
            spans.append((start, match.start()))
            start = match.end()
        spans.append((start, len(text)))
        counts = [0] * len(spans)
        for m in markers:
            # A marker after the period, or before the space that ends a sentence, belongs to that sentence.
            index = next((i for i, (_, end) in enumerate(spans) if m <= end), len(spans) - 1)
            counts[index] += 1
        sentences += [(text[s:e], c) for (s, e), c in zip(spans, counts) if text[s:e].strip()]
    return sentences


def tokens(text):
    return TOKEN.findall(text.lower())


def assign(sentence, sections):
    """The section containing the sentence: exact match first, then most-shared words (redactions)."""
    words = tokens(sentence)
    if len(words) < 3:
        return None
    joined = " ".join(words)
    for name, (text, _) in sections.items():
        if joined in text:
            return name
    best, share = None, 0.0
    for name, (_, vocabulary) in sections.items():
        value = sum(w in vocabulary for w in words) / len(words)
        if value > share:
            best, share = name, value
    return best if share >= 0.8 else None


def paper_features(record, word_path):
    result = dict(word_file=0, word_note_markers=0, sentences_matched_share=0.0)
    for name in SECTION_NAMES:
        result[f"notes_{name}"] = 0
        result[f"cited_share_{name}"] = 0.0
    result["factual_cited_share"] = 0.0
    if word_path is None or not word_path.is_file():
        return result
    sections = {}
    for name in SECTION_NAMES:
        words = tokens(record["sections"].get(name, ""))
        sections[name] = (" ".join(words), set(words))
    sentences = word_sentences(word_path)
    totals = {name: [0, 0] for name in SECTION_NAMES}  # sentences, cited sentences
    factual = [0, 0]
    matched = body = 0
    for text, count in sentences:
        name = assign(text, sections)
        if len(tokens(text)) >= 3:
            body += 1
        if name is None:
            continue
        matched += 1
        result[f"notes_{name}"] += count
        totals[name][0] += 1
        totals[name][1] += count > 0
        if name in ("national", "international") and FACTUAL.search(text):
            factual[0] += 1
            factual[1] += count > 0
    for name, (n, cited) in totals.items():
        result[f"cited_share_{name}"] = cited / n if n else 0.0
    result["factual_cited_share"] = factual[1] / factual[0] if factual[0] else 0.0
    result["word_file"] = 1
    result["word_note_markers"] = sum(c for _, c in sentences)
    # Matched among sentences with three or more words; the header and references never match.
    result["sentences_matched_share"] = matched / body if body else 0.0
    return result


FEATURES = ["word_file"] + [f"notes_{n}" for n in SECTION_NAMES] + [f"cited_share_{n}" for n in SECTION_NAMES] \
           + ["factual_cited_share"]


def load_citations(path, records):
    """Citation feature rows in record order; every record must have one."""
    with open(path, encoding="utf-8", newline="") as stream:
        rows = {row["paper_id"]: row for row in csv.DictReader(stream)}
    missing = [r["paper_id"] for r in records if r["paper_id"] not in rows]
    if missing:
        raise ValueError(f"No citation features for {len(missing)} papers, e.g. {missing[0]}; rerun citations.py")
    return [{name: float(rows[r["paper_id"]][name]) for name in FEATURES} for r in records]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--word-dir", default="data/word")
    parser.add_argument("--output", default="artifacts/citations/features.csv")
    args = parser.parse_args()
    rows = []
    for record in read_jsonl(args.input):
        path = Path(args.word_dir) / f"{record['paper_id']}.docx"
        rows.append(dict(paper_id=record["paper_id"], committee=record["committee"],
                         **paper_features(record, path)))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_csv(output, rows, list(rows[0]))
    with_word = [r for r in rows if r["word_file"]]
    marked = [r for r in with_word if r["word_note_markers"]]
    summary = dict(papers=len(rows), word_files=len(with_word), papers_with_markers=len(marked),
                   mean_sentences_matched=sum(r["sentences_matched_share"] for r in with_word) / len(with_word))
    (output.parent / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
