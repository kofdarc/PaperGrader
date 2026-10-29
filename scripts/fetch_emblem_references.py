"""Download one official emblem image per sovereign state from Wikimedia Commons, via Wikidata.

The coat of arms (Wikidata P94), or the seal (P158) where no coat of arms is recorded, is saved as
a 256-pixel PNG named by the country name that coat_of_arms.py uses. Only public images are
fetched; no paper data leaves the machine. Sources are listed in manifest.csv.
"""

import argparse
import csv
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from coat_of_arms import canonical_country  # noqa: E402

QUERY = """SELECT ?item ?name ?arms ?seal WHERE { ?item wdt:P31 wd:Q3624078 . ?item rdfs:label ?name .
FILTER(LANG(?name)="en") OPTIONAL { ?item wdt:P94 ?arms } OPTIONAL { ?item wdt:P158 ?seal } }"""
AGENT = "PaperGrader/0.1 (local research tool)"


def get(url, accept=None, attempts=4):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, **({"Accept": accept} if accept else {})})
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            # Commons rate-limits bursts of thumbnail requests; wait and retry.
            if error.code != 429 or attempt == attempts - 1:
                raise
            time.sleep(10 * 2 ** attempt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="artifacts/emblem_references")
    args = parser.parse_args()
    from PIL import Image
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode(dict(query=QUERY))
    rows = json.loads(get(url, "application/sparql-results+json"))["results"]["bindings"]
    chosen = {}
    for row in sorted(rows, key=lambda r: r["item"]["value"]):
        image = row.get("arms", row.get("seal", {})).get("value")
        country = canonical_country(row["name"]["value"])
        if image and country and country not in chosen:
            chosen[country] = dict(country=country, wikidata=row["item"]["value"], source=image,
                                   kind="coat_of_arms" if "arms" in row else "seal")
    manifest = []
    for country, entry in sorted(chosen.items()):
        if (output / f"{country}.png").is_file():
            manifest.append(entry)
            continue
        try:
            data = get(entry["source"] + "?width=256")
            Image.open(BytesIO(data)).convert("RGBA").save(output / f"{country}.png")
            manifest.append(entry)
        except Exception as exc:  # one missing image should not stop the set
            print(f"skipped {country}: {type(exc).__name__}")
        time.sleep(1)
    with (output / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["country", "kind", "wikidata", "source"])
        writer.writeheader()
        writer.writerows(manifest)
    print(f"Saved {len(manifest)} reference emblems to {output}")


if __name__ == "__main__":
    main()
