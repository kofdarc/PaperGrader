"""Write a small synthetic sample of position papers, so the system can be run without the private data.

    python scripts/make_sample.py              # writes sample/ (seed 490)
    python scripts/make_sample.py --output some/folder --seed 7

Everything here is invented: the countries, committees, topics, organisations, treaties, sources and
scores. The text comes from templates and word lists in this file only; no real paper was read to
write them. Scores are made from the generated features plus noise, so a model has something to
fit, but results on this sample say nothing about how the real model performs.

Layout: three made-up committees, each meeting in two invented conference years (2025 and 2026), with
ten papers per committee-year. Two years are needed because the study code compares pooled,
same-year and cross-year training. The same seed always gives byte-identical files.
"""
import argparse
import csv
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SEED = 490
YEARS = (2025, 2026)
PAPERS_PER_COMMITTEE_YEAR = 10
NOTICE = "Synthetic sample: invented text, not a real paper."

# Each committee: folder name, full name, and an invented topic per year with its vocabulary.
COMMITTEES = [
    dict(folder="nine-seas-assembly", name="Assembly of the Nine Seas", topics={
        2025: dict(title="Fog-harvesting rights along shared coasts", issue="competing claims to coastal fog",
                   resource="harvested fog water", unit="litre", activity="fog netting"),
        2026: dict(title="Salt-marsh beacons and night shipping", issue="unlit salt-marsh channels",
                   resource="beacon coverage", unit="beacon", activity="channel lighting")}),
    dict(folder="sky-lantern-council", name="Council on Sky Lantern Safety", topics={
        2025: dict(title="Licensing night-sky lantern festivals", issue="unlicensed lantern releases",
                   resource="festival permits", unit="permit", activity="lantern release"),
        2026: dict(title="Lantern debris on high pastures", issue="lantern debris on grazing land",
                   resource="pasture clean-up capacity", unit="hectare", activity="debris collection")}),
    dict(folder="glacier-orchard-committee", name="Committee on Glacier Orchards", topics={
        2025: dict(title="Protecting orchards planted on retreating glaciers", issue="orchards on unstable ice",
                   resource="meltwater for orchards", unit="cubic metre", activity="ice-edge planting"),
        2026: dict(title="Seed vaults in the high orchards", issue="unguarded orchard seed vaults",
                   resource="stored orchard seed", unit="seed crate", activity="vault inspection")}),
]

PREFIXES = ["Republic of", "Kingdom of", "Federation of", "United Provinces of", "Commonwealth of",
            "Free State of", "Grand Duchy of"]
ROOTS = ["Northland", "Quenmark", "Tavaro", "Brelloria", "Sundmere", "Kestovia", "Larrowind", "Ombrecht",
         "Valdessa", "Pirnholt", "Geminor", "Ashfeld", "Corvanne", "Drusmark", "Elbrenia", "Marisolde"]
ORGS = ["the Concord of Nine Harbours", "the Lantern Registry Office", "the Orchard Compact Secretariat",
        "the Tidewater Forum", "the High Pasture Board", "the Fogline Observatory"]
TREATIES = ["the Fogline Convention", "the Harbour Protocol", "the Pasture Agreement",
            "the Meltwater Treaty", "the Beacon Convention"]
PROGRAMMES = ["the Shared Ledger Initiative", "the Coastal Data Exchange", "the Orchard Watch Programme",
              "the Night Sky Monitoring Network"]
LAWS = ["Clear Skies Act", "Coastal Commons Act", "Orchard Safety Act", "Harbour Lights Act"]
CURRENCY = ["crowns", "marks", "florins", "talers"]
SURNAMES = ["Tallowmere", "Vantor", "Ellingwood", "Corrimer", "Pellandine", "Quarrell", "Ostrander",
            "Brightwater", "Hollin", "Merriweather"]
PUBLISHERS = ["Nine Seas University Press", "Institute for Shared Resources", "Lantern Policy Review",
              "Journal of Imaginary Governance", "Highland Research Council"]

INTRO = [
    "The question of {title_lower} has become one of the most pressing concerns before the {committee}.",
    "Over the last {n} years, disputes over {issue} have grown in both number and intensity.",
    "Communities that depend on {resource} face rising costs and uncertain access each season.",
    "Without shared rules, the burden of {issue} falls hardest on small coastal and mountain states.",
    "Estimates published by {org} suggest that {pct} percent of affected households lack any formal protection.",
    "The {country} regards this matter as a test of whether the {committee} can turn goodwill into practice.",
    "Earlier attempts at cooperation stalled because members could not agree on how to measure {resource}.",
    "Neighbouring regions report that {issue} now delays trade, travel and local planning alike.",
]
NATIONAL = [
    "the {country} has built a registry that records every {unit} of {resource} under its authority.",
    "its government has adopted a {n}-point plan that ties local permits to independent inspection.",
    "the national legislature passed the {law} in {year}, creating penalties for unlicensed {activity}.",
    "public funding of {money} million {currency} has been reserved for training local inspectors.",
    "the {country} has ratified {treaty} and publishes a progress report every spring.",
    "provincial councils now share monthly figures on {resource} with a central office.",
    "a citizens' hotline lets residents report {issue} directly to the responsible ministry.",
]
NATIONAL_OPENINGS = ["Nationally, ", "On a national level, ", "Domestically, "]
INTERNATIONAL = [
    "the {country} has supported {treaty} since its adoption.",
    "{org} has hosted {n} rounds of talks, and the {country} has attended each of them.",
    "regional partners exchange data through {programme}, although coverage remains uneven.",
    "resolution {resno} of the {committee} invited members to pool technical expertise.",
    "the United Nations has described {issue} as an emerging area of shared concern.",
    "joint inspections with two neighbouring states were completed without a single dispute.",
    "the {country} has offered its inspectors to train officials from smaller delegations.",
]
INTERNATIONAL_OPENINGS = ["Internationally, ", "On the international level, ", "Beyond its borders, "]
RESOLUTIONS = [
    "the {country} proposes the creation of a shared ledger of {resource} open to every member.",
    "it recommends that the {committee} establish an independent panel to settle disputes within {n} months.",
    "the delegation urges members to implement common safety standards before the next season.",
    "it calls upon donor states to fund training centres in the most affected regions.",
    "the {country} proposes a review conference every {n} years to measure progress.",
    "it recommends a public dashboard so that citizens can follow how {resource} is allocated.",
    "the delegation proposes the establishment of a rapid response fund for {issue}.",
    "it urges the {committee} to create a common licence for {activity} recognised by all members.",
]
RESOLUTION_OPENINGS = ["To address this issue, ", "Moving forward, ", "Looking ahead, "]
# Plain, repetitive sentences: papers that use many of them have low lexical diversity.
FILLER = [
    "This issue is very important for the {country}.",
    "The {country} thinks that this issue is important.",
    "This is a big problem for many countries.",
    "The {country} wants to help with this problem.",
    "Many countries have this problem too.",
]
TITLES = ["A survey of {resource} in the northern provinces", "{treaty_title}: a ten-year review",
          "Measuring {issue}", "Local rules for {activity}", "Shared registries and their critics",
          "Costs of {issue} for small states", "Inspection practice in {org_title}"]


def fill(template, slots):
    return template.format(**slots)


def sentences(rng, pool, count, richness, slots, openings=None):
    """count sentences: each is a varied template with probability richness, otherwise a filler line."""
    chosen, varied = [], rng.sample(pool, len(pool))
    for i in range(count):
        if rng.random() < richness and varied:
            text = fill(varied.pop(), slots)
            text = text[0].upper() + text[1:]
        else:
            text = fill(rng.choice(FILLER), slots)
        chosen.append(text)
    if openings:  # the section splitter reads "Nationally, ..." etc. as the start of a section
        first = fill(varied.pop() if varied else rng.choice(pool), slots)
        chosen.insert(0, rng.choice(openings) + first)
    return chosen


def references(rng, count, slots):
    entries = []
    for i in range(count):
        title = fill(rng.choice(TITLES), dict(slots, treaty_title=rng.choice(TREATIES)[4:],
                                              org_title=rng.choice(ORGS)[4:]))
        slug = re.sub(r"[^a-z]+", "-", title.lower()).strip("-")
        entries.append(f"{rng.choice(SURNAMES)}, {rng.choice('ABCDEFGHJKLMNPRST')}. ({rng.randint(2010, 2024)}). "
                       f"{title[0].upper() + title[1:]}. {rng.choice(PUBLISHERS)}. https://example.org/{slug}-{i + 1}")
    return entries


def make_paper(rng, committee, year, country, delegate):
    """One invented paper: header, four rubric paragraphs, optional references, and its features."""
    topic = committee["topics"][year]
    effort = rng.random()  # hidden: drives length, sources and vocabulary, each with its own noise
    richness = min(1.0, max(0.0, effort + rng.gauss(0, 0.2)))
    slots = dict(country=country, committee=committee["name"], title_lower=topic["title"][0].lower() + topic["title"][1:],
                 issue=topic["issue"], resource=topic["resource"], unit=topic["unit"], activity=topic["activity"],
                 org=rng.choice(ORGS), treaty=rng.choice(TREATIES), programme=rng.choice(PROGRAMMES),
                 law=rng.choice(LAWS), currency=rng.choice(CURRENCY), n=rng.randint(3, 12),
                 pct=rng.randint(15, 70), year=rng.randint(2012, year - 1), money=rng.randint(2, 90),
                 resno=f"{rng.randint(10, 99)}/{rng.randint(1, 9)}")

    def count(low, high):
        return max(low, min(high, round(low + (high - low) * effort + rng.gauss(0, 1))))
    paragraphs = [
        " ".join(sentences(rng, INTRO, count(3, 8), richness, slots)),
        " ".join(sentences(rng, NATIONAL, count(2, 6), richness, slots, NATIONAL_OPENINGS)),
        " ".join(sentences(rng, INTERNATIONAL, count(2, 6), richness, slots, INTERNATIONAL_OPENINGS)),
        " ".join(sentences(rng, RESOLUTIONS, count(2, 7), richness, slots, RESOLUTION_OPENINGS)),
    ]
    sources = references(rng, max(0, min(12, round(10 * effort + rng.gauss(0, 2)))), slots)
    body = " ".join(paragraphs)
    body_words = len(body.split())
    proposals = len(re.findall(r"\b(?:propos\w*|recommend\w*|urge\w*|calls upon|establish\w*|creat\w*|implement\w*)",
                               paragraphs[3], re.I))
    # The invented score: partly the features, partly noise. Its scale only resembles a 100-point rubric.
    score = 30 + 0.06 * body_words + 1.0 * len(sources) + 1.0 * proposals + 12 * richness + rng.gauss(0, 6)
    score = round(min(98.0, max(20.0, score)) * 2) / 2
    header = [NOTICE, f"Country Name: {country}", f"Name of Committee: {committee['name']}",
              f"Name of Topic: {topic['title']}", f"Delegate ID: {delegate}"]
    style = dict(font="Times New Roman" if rng.random() < 0.7 else "Calibri", justified=rng.random() < 0.7)
    return dict(header=header, paragraphs=paragraphs, sources=sources, score=score, style=style,
                body_words=body_words, proposals=proposals)


# ---------- a minimal but valid Word file, with fixed timestamps so the bytes never change ----------

WNS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
    '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    '</Types>')
ROOT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" '
    'Target="docProps/core.xml"/></Relationships>')
DOCUMENT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
    'Target="styles.xml"/></Relationships>')
CORE = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Synthetic sample paper (invented, not real)</dc:title>'
    '<dc:creator>scripts/make_sample.py</dc:creator></cp:coreProperties>')


def word_xml(paper):
    font = paper["style"]["font"]
    run = f'<w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/><w:sz w:val="24"/></w:rPr>'
    align = '<w:jc w:val="both"/>' if paper["style"]["justified"] else ""

    def para(text, body=False):
        ppr = (align if body else "") + '<w:spacing w:after="0" w:line="240" w:lineRule="auto"/>'
        return f'<w:p><w:pPr>{ppr}</w:pPr><w:r>{run}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
    blank = '<w:p/>'
    parts = [para(line) for line in paper["header"]] + [blank]
    for text in paper["paragraphs"]:
        parts += [para(text, body=True), blank]
    if paper["sources"]:
        parts += [para("References:")] + [para(entry) for entry in paper["sources"]]
    margins = '<w:sectPr><w:pgMar w:top="1440" w:bottom="1440" w:left="1440" w:right="1440"/></w:sectPr>'
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {WNS}><w:body>{"".join(parts)}{margins}</w:body></w:document>'


def styles_xml(paper):
    font = paper["style"]["font"]
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles {WNS}><w:docDefaults><w:rPrDefault>'
            f'<w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}"/><w:sz w:val="24"/></w:rPr></w:rPrDefault>'
            '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
            '</w:docDefaults></w:styles>')


def write_docx(path, paper):
    parts = [("[Content_Types].xml", CONTENT_TYPES), ("_rels/.rels", ROOT_RELS),
             ("word/_rels/document.xml.rels", DOCUMENT_RELS), ("docProps/core.xml", CORE),
             ("word/document.xml", word_xml(paper)), ("word/styles.xml", styles_xml(paper))]
    with ZipFile(path, "w") as archive:
        for name, content in parts:
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 0  # zipfile writes the host OS here; pin it so every platform gives the same bytes
            archive.writestr(info, content.encode("utf-8"))


def generate(output, seed=SEED):
    """Write the sample into output; returns the score rows. Same seed, same bytes."""
    rng = random.Random(seed)
    output = Path(output)
    rows = []
    for year in YEARS:
        for c, committee in enumerate(COMMITTEES):
            folder = output / str(year) / committee["folder"]
            folder.mkdir(parents=True, exist_ok=True)
            for old in folder.glob("*.docx"):  # a rerun replaces the sample, never mixes two
                old.unlink()
            names = [f"{rng.choice(PREFIXES)} {root}" for root in rng.sample(ROOTS, PAPERS_PER_COMMITTEE_YEAR)]
            for i, country in enumerate(names, 1):
                paper = make_paper(rng, committee, year, country, f"SAMPLE-{year}-{c + 1}{i:02d}")
                stem = re.sub(r"[^a-z]+", "-", country.lower()).strip("-")
                write_docx(folder / f"{stem}.docx", paper)
                rows.append(dict(year=year, committee=committee["name"], folder=f"{year}/{committee['folder']}",
                                 paper=stem, score=paper["score"], body_words=paper["body_words"],
                                 references=len(paper["sources"]), synthetic="yes"))
    with open(output / "scores.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", default="sample")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    rows = generate(args.output, args.seed)
    print(f"Wrote {len(rows)} synthetic papers in {len({r['folder'] for r in rows})} committee-years to "
          f"{args.output}/ and their invented scores to {args.output}/scores.csv. The data is synthetic.")


if __name__ == "__main__":
    main()
