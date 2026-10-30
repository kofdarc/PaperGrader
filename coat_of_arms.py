"""Review each paper's top-right emblem with a local CLIP model. Runs on CPU; nothing is uploaded.

1. Classify the emblem: coat of arms, flag, logo or other. In the 2026 cohort every "flag" prediction
   was checked by eye and none was a flag.
2. Match it to the country named in the header. Each emblem is compared with every other paper's emblem
   and with one reference image per country (scripts/fetch_emblem_references.py). When the most similar
   emblem belongs to another country, the paper is flagged for review. This is never a scored rule.

Uses the emblem boxes found by format_rules.py and saves the reference bank that grade.py uses.
"""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np

MODEL = "openai/clip-vit-base-patch32"
REVISION = "3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268"
LABELS = {"coat_of_arms": "a national coat of arms or state emblem", "flag": "a national flag",
          "logo": "a company, TV news or football club logo", "page": "a page of text", "photo": "a photograph"}
# Special committees name a news outlet, club or representation instead of a country; those names are
# kept as written and compared only with other papers, never with country references.
COUNTRY_LABEL = re.compile(r"(?<![A-Za-z])(?P<label>country\s*(?:name)?|name\s*of\s*country|news\s*outlet|outlet|"
                           r"club|delegation|representation)\s*(?:name)?\s*:\s*(?P<value>[^\n]+)", re.I)
# Spellings and long forms seen in 2026 headers and Wikidata labels; longer keys are tried first.
ALIAS = {"argentina": "Argentina", "argentine": "Argentina", "turkiye": "Turkey", "trkiye": "Turkey",
         "trkye": "Turkey", "turkey": "Turkey", "great britain and northern ireland": "United Kingdom",
         "great britan and northern ireland": "United Kingdom", "great britian and northern ireland": "United Kingdom",
         "united kingdom": "United Kingdom", "northern ireland": "United Kingdom", "united states of america": "United States",
         "united state of america": "United States", "united states": "United States",
         "united mexican states": "Mexico", "united mexican state": "Mexico", "estados unidos mexicanos": "Mexico",
         "mexico": "Mexico", "hellenic": "Greece", "greece": "Greece", "swiss confederation": "Switzerland",
         "switzerland": "Switzerland", "democratic people s republic of korea": "North Korea",
         "north korea": "North Korea", "korea": "South Korea", "china": "China", "netherlands": "Netherlands",
         "french": "France", "france": "France", "italian": "Italy", "italy": "Italy", "portuguese": "Portugal",
         "portugal": "Portugal", "lebanese": "Lebanon", "lebanon": "Lebanon", "syrian arab": "Syria",
         "syria": "Syria", "arab republic of egypt": "Egypt", "arabs republic of egypt": "Egypt", "egypt": "Egypt",
         "kyrgyz": "Kyrgyzstan", "slovak": "Slovakia", "czech": "Czech Republic", "oriental republic of uruguay": "Uruguay",
         "bolivia": "Bolivia", "venezuela": "Venezuela", "democratic republic of the congo": "DR Congo",
         "republic of the congo": "Republic of the Congo", "congo": "DR Congo", "south sudan": "South Sudan",
         "sudan": "Sudan", "russian federation": "Russia", "russia": "Russia", "vietnam": "Vietnam",
         "viet nam": "Vietnam", "united arab emirates": "United Arab Emirates", "philippines": "Philippines",
         "tanzania": "Tanzania", "bosnia and herzegovina": "Bosnia and Herzegovina", "romania": "Romania",
         "australia": "Australia", "canada": "Canada", "brazil": "Brazil", "federave": "Brazil",
         "ethiopia": "Ethiopia", "nepal": "Nepal", "sri lanka": "Sri Lanka", "algeria": "Algeria",
         "bangladesh": "Bangladesh", "germany": "Germany", "nigeria": "Nigeria", "somalia": "Somalia",
         "malaysia": "Malaysia", "yemen": "Yemen", "iran": "Iran", "pakistan": "Pakistan", "georgia": "Georgia",
         "kazakhstan": "Kazakhstan", "ireland": "Ireland", "spain": "Spain", "japan": "Japan", "india": "India",
         "the gambia": "Gambia", "gambia": "Gambia", "bahamas": "Bahamas", "micronesia": "Micronesia"}
PREFIX = re.compile(r"^(the )?(common ?wealth|dominion|kingdom|republic|state|independent state|principality|"
                    r"grand duchy|sultanate|hashemite kingdom|islamic republic|federal republic|federation|"
                    r"socialist republic|plurinational state|democratic republic|people s republic|"
                    r"peoples republic|federal democratic republic|union) of ")


def clean_name(text):
    """ASCII words only; PDF text can lose a space before a capital ("ofAustralia")."""
    value = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text or "").encode("ascii", "ignore").decode()
    value = re.sub(r"\(.*?\)|name of committee.*", "", value, flags=re.I)
    return re.sub(r"\s+", " ", re.sub(r"[^A-Za-z ]", " ", value)).strip()


def canonical_country(text):
    """One name per country from a header value or a Wikidata label; None when nothing is left."""
    value = clean_name(text).lower()
    # Whole words, so "Arirang TV" is not Iran; longer keys win ("south sudan" before "sudan").
    for key in sorted(ALIAS, key=len, reverse=True):
        if re.search(rf"\b{key}\b", value):
            return ALIAS[key]
    value = re.sub(r"^(kingdom|republic|state) of ", "", re.sub(r"^the ", "", PREFIX.sub("", value)))
    return value.title() or None


def header_country(page):
    """The country (or news outlet, club or delegation) named in the top 30% of page 1, or None."""
    import pymupdf
    text = page.get_text(clip=pymupdf.Rect(0, 0, page.rect.width, page.rect.height * .3))
    match = COUNTRY_LABEL.search(text)
    if not match:
        return None
    # A delegation or representation usually is a country; outlets and clubs are kept as written.
    if re.match(r"country|name|delegation|representation", match["label"], re.I):
        return canonical_country(match["value"])
    return clean_name(match["value"]).title() or None


def emblem_image(page, box):
    import pymupdf
    from PIL import Image
    pixmap = page.get_pixmap(clip=pymupdf.Rect(box), dpi=150)
    return Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)


def on_white(image):
    """Transparent reference images would otherwise turn black."""
    from PIL import Image
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        background = Image.new("RGBA", image.size, "white")
        return Image.alpha_composite(background, image).convert("RGB")
    return image.convert("RGB")


def load_clip(cache_dir):
    from transformers import CLIPModel, CLIPProcessor
    model = CLIPModel.from_pretrained(MODEL, revision=REVISION, cache_dir=cache_dir).eval()
    return model, CLIPProcessor.from_pretrained(MODEL, revision=REVISION, cache_dir=cache_dir)


def embed(images, clip, batch=32):
    """Unit-length CLIP image embeddings."""
    import torch
    model, processor = clip
    output = []
    with torch.no_grad():
        for start in range(0, len(images), batch):
            pixels = processor(images=[on_white(i) for i in images[start:start + batch]], return_tensors="pt")
            vectors = model.visual_projection(model.vision_model(pixel_values=pixels["pixel_values"]).pooler_output)
            output.append(torch.nn.functional.normalize(vectors, dim=-1).numpy())
    return np.concatenate(output) if output else np.zeros((0, 512))


def classify(images, clip, batch=32):
    import torch
    model, processor = clip
    rows = []
    with torch.no_grad():
        for start in range(0, len(images), batch):
            chunk = [on_white(i) for i in images[start:start + batch]]
            output = model(**processor(text=list(LABELS.values()), images=chunk, return_tensors="pt", padding=True))
            for probabilities in output.logits_per_image.softmax(-1).tolist():
                scores = dict(zip(LABELS, probabilities))
                rows.append(dict(prediction=max(scores, key=scores.get),
                                 **{f"p_{k}": round(v, 4) for k, v in scores.items()}))
    return rows


def country_match(vector, country, bank_vectors, bank_countries, exclude=None):
    """Rank countries by their most similar bank emblem; flag when another country's emblem is closest."""
    similarity = bank_vectors @ vector
    if exclude is not None:
        similarity[exclude] = -np.inf
    best = {}
    for value, name in zip(similarity, bank_countries):
        if name and np.isfinite(value) and value > best.get(name, -np.inf):
            best[name] = float(value)
    order = sorted(best, key=best.get, reverse=True)
    result = dict(country=country or "", nearest_country=order[0] if order else "",
                  nearest_similarity=best[order[0]] if order else float("nan"),
                  own_rank="", own_similarity="", emblem_flag="")
    if not country:
        result["emblem_status"] = "no country label"
    elif country not in best:
        result["emblem_status"] = "no reference for this country"
    else:
        result.update(own_rank=order.index(country) + 1, own_similarity=best[country])
        result["emblem_status"] = "matches" if order[0] == country else "review"
        if order[0] != country:
            result["emblem_flag"] = f"the emblem looks closest to {order[0]}'s, not {country}'s"
    return result


def load_bank(path):
    data = np.load(path, allow_pickle=False)
    return data["vectors"], [str(c) for c in data["countries"]]


def review_new(pdf, box, bank, clip):
    """Emblem review for a new paper, against the saved bank."""
    import pymupdf
    page = pymupdf.open(pdf)[0]
    vector = embed([emblem_image(page, box)], clip)[0]
    return country_match(vector, header_country(page), *bank)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checks", default="artifacts/format/checks.csv")
    parser.add_argument("--pdf-dir", default="data/pdfs")
    parser.add_argument("--references", default="artifacts/emblem_references",
                        help="Folder of <Country>.png reference emblems; skipped when missing")
    parser.add_argument("--output", default="artifacts/format")
    parser.add_argument("--cache-dir", default="artifacts/models")
    args = parser.parse_args()
    import pymupdf
    with open(args.checks, encoding="utf-8", newline="") as stream:
        checks = [r for r in csv.DictReader(stream) if r.get("top_right_image_box")]
    output = Path(args.output)
    (output / "crops").mkdir(parents=True, exist_ok=True)
    images, countries, rows = [], [], []
    for row in checks:
        page = pymupdf.open(Path(args.pdf_dir) / f"{row['paper_id']}.pdf")[0]
        image = emblem_image(page, json.loads(row["top_right_image_box"]))
        image.save(output / "crops" / f"{row['paper_id']}.png")
        images.append(image)
        countries.append(header_country(page))
        rows.append(dict(paper_id=row["paper_id"], committee=row["committee"]))
    clip = load_clip(args.cache_dir)
    for row, label in zip(rows, classify(images, clip)):
        row.update(label)
    vectors = embed(images, clip)
    references = sorted(Path(args.references).glob("*.png")) if Path(args.references).is_dir() else []
    from PIL import Image
    reference_vectors = embed([Image.open(p) for p in references], clip)
    bank_vectors = np.concatenate([vectors, reference_vectors])
    bank_countries = [c or "" for c in countries] + [p.stem for p in references]
    for i, row in enumerate(rows):
        # Leave the paper's own emblem out; every other paper and every reference stays in.
        row.update(country_match(vectors[i], countries[i], bank_vectors, bank_countries, exclude=i))
    with (output / "coat_of_arms.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    # The bank for new papers keeps references and the 2026 emblems that matched their country.
    keep = [i for i, r in enumerate(rows) if r["emblem_status"] == "matches"] + \
           list(range(len(rows), len(bank_countries)))
    np.savez(output / "emblem_bank.npz", vectors=bank_vectors[keep],
             countries=np.asarray([bank_countries[i] for i in keep]),
             sources=np.asarray([rows[i]["paper_id"] if i < len(rows) else "reference" for i in keep]))
    summary = dict(model=MODEL, revision=REVISION, emblems=len(rows), references=len(references),
                   predictions=dict(Counter(r["prediction"] for r in rows)),
                   emblem_status=dict(Counter(r["emblem_status"] for r in rows)), bank=len(keep))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
