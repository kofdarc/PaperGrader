"""Classify each paper's top-right emblem with a local CLIP model: coat of arms, flag, logo or other.

Uses the emblem boxes found by format_rules.py. Runs on CPU; nothing is uploaded. Predictions are
for review: in the 2026 cohort every "flag" prediction was checked by eye and none was a flag.
"""

import argparse
import csv
import json
from pathlib import Path

MODEL = "openai/clip-vit-base-patch32"
REVISION = "3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268"
LABELS = {"coat_of_arms": "a national coat of arms or state emblem", "flag": "a national flag",
          "logo": "a company, TV news or football club logo", "page": "a page of text", "photo": "a photograph"}


def crops(checks, pdf_dir, out_dir):
    import pymupdf
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {}
    for row in checks:
        if row.get("top_right_image_box"):
            page = pymupdf.open(Path(pdf_dir) / f"{row['paper_id']}.pdf")[0]
            path = out_dir / f"{row['paper_id']}.png"
            page.get_pixmap(clip=pymupdf.Rect(json.loads(row["top_right_image_box"])), dpi=150).save(path)
            paths[row["paper_id"]] = path
    return paths


def classify(paths, cache_dir, batch=32):
    import torch
    from PIL import Image
    from transformers import CLIPModel, CLIPProcessor
    model = CLIPModel.from_pretrained(MODEL, revision=REVISION, cache_dir=cache_dir).eval()
    processor = CLIPProcessor.from_pretrained(MODEL, revision=REVISION, cache_dir=cache_dir)
    items, rows = sorted(paths.items()), []
    with torch.no_grad():
        for start in range(0, len(items), batch):
            chunk = items[start:start + batch]
            images = [Image.open(path).convert("RGB") for _, path in chunk]
            output = model(**processor(text=list(LABELS.values()), images=images, return_tensors="pt", padding=True))
            for (pid, _), probabilities in zip(chunk, output.logits_per_image.softmax(-1).tolist()):
                scores = dict(zip(LABELS, probabilities))
                rows.append(dict(paper_id=pid, prediction=max(scores, key=scores.get),
                                 **{f"p_{k}": round(v, 4) for k, v in scores.items()}))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checks", default="artifacts/format/checks.csv")
    parser.add_argument("--pdf-dir", default="data/pdfs")
    parser.add_argument("--output", default="artifacts/format")
    parser.add_argument("--cache-dir", default="artifacts/models")
    args = parser.parse_args()
    with open(args.checks, encoding="utf-8", newline="") as stream:
        checks = list(csv.DictReader(stream))
    output = Path(args.output)
    rows = classify(crops(checks, args.pdf_dir, output / "crops"), args.cache_dir)
    with (output / "coat_of_arms.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    counts = {}
    for row in rows:
        counts[row["prediction"]] = counts.get(row["prediction"], 0) + 1
    print(json.dumps(dict(model=MODEL, revision=REVISION, images=len(rows), predictions=counts), indent=2))


if __name__ == "__main__":
    main()
