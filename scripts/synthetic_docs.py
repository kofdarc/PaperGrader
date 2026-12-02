"""Synthetic test documents built from the committed sample/ papers, for scripts/reliability_check.py and
scripts/stress_timing.py. Everything here is invented text; nothing comes from a real paper.

A sample paper (written by scripts/make_sample.py) is one Word file with one run per paragraph: five header
lines, four body paragraphs, then "References:" and the entries. read_paper() reads those parts back,
write_docx() writes a changed copy (same package and formatting, only the paragraph texts replaced), and
write_pdf() renders the same text as a text-layer PDF with PyMuPDF.
"""
import random
import re
import shutil
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "sample"
PARAGRAPH_RE = re.compile(r"<w:p>.*?</w:p>|<w:p/>", re.S)
TEXT_RE = re.compile(r"<w:t[^>]*>(.*?)</w:t>", re.S)
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]+")


def committees():
    """The six sample committee-year folders, sorted."""
    return sorted(p for p in SAMPLE.glob("*/*") if p.is_dir())


def unescape(text):
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'") \
        .replace("&amp;", "&")


def read_paper(path):
    """dict(header, body, references): the paragraph texts of one sample paper, in order."""
    with ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
    texts = [unescape("".join(TEXT_RE.findall(p))) for p in PARAGRAPH_RE.findall(xml)]
    texts = [t for t in texts if t.strip()]
    cut = texts.index("References:") if "References:" in texts else len(texts)
    return dict(header=texts[:5], body=texts[5:cut], references=texts[cut + 1:])


def write_docx(source, target, body=None, header=None, references=None):
    """Copy the sample paper source to target with some paragraph texts replaced (same formatting)."""
    original = read_paper(source)
    with ZipFile(source) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    xml = parts["word/document.xml"].decode("utf-8")
    for key, new in (("header", header), ("body", body), ("references", references)):
        if new is None:
            continue
        old = original[key]
        if len(new) != len(old):
            raise ValueError(f"{key}: give {len(old)} paragraphs, not {len(new)}")
        for before, after in zip(old, new):
            xml = xml.replace(f">{escape(before)}</w:t>", f">{escape(after)}</w:t>", 1)
    parts["word/document.xml"] = xml.encode("utf-8")
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for name, data in parts.items():
            archive.writestr(name, data)
    return Path(target)


def write_pdf(target, paper, width=85, lines_per_page=50):
    """A text-layer PDF of the paper's header, body and references (Times 11 pt, wrapped lines)."""
    lines = list(paper["header"]) + [""]
    for text in paper["body"]:
        lines += textwrap.wrap(text, width) + [""]
    if paper["references"]:
        lines += ["References:"] + [w for entry in paper["references"] for w in textwrap.wrap(entry, width)]
    lines = [line or " " for line in lines]  # PyMuPDF refuses a page whose lines are all empty
    document = pymupdf.open()
    for start in range(0, len(lines), lines_per_page):
        page = document.new_page()
        page.insert_text((72, 80), lines[start:start + lines_per_page], fontname="tiro", fontsize=11, lineheight=1.2)
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    document.save(target)
    return Path(target)


def write_image_only_pdf(target):
    """A one-page PDF with shapes but no text layer, as a scan without OCR would be."""
    document = pymupdf.open()
    page = document.new_page()
    for i in range(12):
        page.draw_rect(pymupdf.Rect(72, 80 + 50 * i, 520, 110 + 50 * i), color=(0, 0, 0), fill=(0.6, 0.6, 0.6))
    document.save(target)
    return Path(target)


def vocabulary():
    """Every distinct word of the sample papers' bodies, sorted (deterministic)."""
    seen = set()
    for folder in committees():
        for path in folder.glob("*.docx"):
            for text in read_paper(path)["body"]:
                seen.update(w.lower() for w in WORD_RE.findall(text))
    return sorted(seen)


def extend_body(body, target_words, seed, vocab):
    """The four body paragraphs grown to about target_words words in total, equally per paragraph, with
    distinct random sentences (12 to 24 words drawn from vocab). Distinct sentences are the slow case for the
    padding guard's pairwise sentence comparison, which skips pairs already found to repeat."""
    rng = random.Random(seed)
    body = list(body)
    total = sum(len(t.split()) for t in body)
    i = 0
    while total < target_words:
        n = rng.randint(12, 24)
        sentence = " ".join(rng.choice(vocab) for _ in range(n))
        body[i % len(body)] += " " + sentence[0].upper() + sentence[1:] + "."
        total += n
        i += 1
    return body


def copy_committee(folder, target):
    """Copy one sample committee folder's Word files into target."""
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    for path in sorted(Path(folder).glob("*.docx")):
        shutil.copy2(path, target / path.name)
    return target
