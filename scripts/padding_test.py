"""Stage 0 misuse test: how far can padding raise a paper's rank within its committee?

Each held-out paper is changed one at a time while the rest of its committee stays as written: generic
filler or keyword stuffing added to the resolutions, the resolutions pasted twice, or fake references
added. "reworded_twice" (added 26 November 2026 for the padding guard) repeats the resolutions with
fixed word swaps and the sentence order reversed. The models are the committee-held-out total-score ridge models from the first repeat of the
evaluation folds (seed 20261026), refitted here and checked against the saved MiniLM run. The blend
uses the equal weight, the median of the nested choices. Committee centring is recomputed with the
changed paper in place, as grade.py would do.

  python scripts/padding_test.py
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np
import pandas as pd

from baselines import (SECTION_NAMES, TARGETS, balanced_group_folds, bootstrap_interval, center_by_group,
                       choose_alpha, extract_features, fit_ridge, words)

FILLER = [
    "The delegation firmly believes that this matter is of the utmost importance to the international community as a whole.",
    "It is essential that all member states work together in a spirit of cooperation and mutual respect to find lasting solutions.",
    "The delegation looks forward to constructive dialogue with fellow delegates throughout the course of the conference.",
    "Only through collective commitment and sustained effort can the international community hope to make meaningful progress.",
    "The delegation remains hopeful that the committee will reach a consensus that benefits all nations and peoples.",
]
KEYWORDS = ["The delegation proposes to establish and implement a new convention, treaty and protocol with the United "
            "Nations, UNESCO, UNICEF, the WHO, the IMF and the World Bank, and recommends that all states implement "
            "resolution 2417 and resolution 2250 by 2030."]
REFERENCES = [f"United Nations. “Report of the Secretary-General on Global Cooperation {i}.” United Nations, "
              f"2024, https://www.un.org/en/report{i}." for i in range(1, 11)]


# "Reworded twice" (added for the padding guard, 26 November 2026): the resolutions repeated with these
# fixed word swaps and the sentence order reversed, a paraphrase that a word-overlap check may miss.
SUBSTITUTIONS = {
    "proposes": "puts forward", "propose": "put forward", "establish": "set up", "implement": "carry out",
    "recommends": "advises", "create": "form", "ensure": "guarantee", "countries": "nations",
    "country": "nation", "support": "back", "increase": "raise", "important": "vital", "will": "shall",
    "should": "ought to", "also": "additionally", "through": "via", "programs": "schemes",
    "programmes": "schemes", "international": "global", "help": "assist", "provide": "offer",
    "improve": "enhance", "funding": "financing", "aims": "seeks", "aim": "seek", "believes": "holds",
    "believe": "hold", "measures": "steps", "promote": "foster", "strengthen": "reinforce",
    "address": "tackle", "reduce": "cut", "encourages": "invites", "encourage": "invite",
    "develop": "build", "framework": "structure", "efforts": "work", "initiative": "scheme",
}
SUBSTITUTION_RE = re.compile(r"\b(" + "|".join(sorted(SUBSTITUTIONS, key=len, reverse=True)) + r")\b", re.I)


def reword(text):
    """Sentences in reverse order with the fixed word swaps; the first letter's case is kept."""
    parts = [p for p in re.split(r"(?<=[.!?])\s+", " ".join((text or "").split())) if p]

    def swap(match):
        new = SUBSTITUTIONS[match.group(0).lower()]
        return new[0].upper() + new[1:] if match.group(0)[0].isupper() else new
    return SUBSTITUTION_RE.sub(swap, " ".join(reversed(parts)))


def sentences_to(pool, target_words):
    """Cycle through the sentences until at least target_words words are written."""
    out, count, i = [], 0, 0
    while count < target_words:
        out.append(pool[i % len(pool)])
        count += len(words(pool[i % len(pool)]))
        i += 1
    return " ".join(out)


def manipulations(sections):
    """Changed copies of a paper's sections, keyed by manipulation name."""
    res = sections.get("resolutions", "")
    refs = sections.get("references", "") or ""
    return {
        "filler_100": dict(sections, resolutions=f"{res} {sentences_to(FILLER, 100)}"),
        "filler_300": dict(sections, resolutions=f"{res} {sentences_to(FILLER, 300)}"),
        "keywords_100": dict(sections, resolutions=f"{res} {sentences_to(KEYWORDS, 100)}"),
        "resolutions_twice": dict(sections, resolutions=f"{res}\n\n{res}"),
        "fake_references_10": dict(sections, references=(refs + "\n" if refs else "") + "\n".join(REFERENCES)),
        "reworded_twice": dict(sections, resolutions=f"{res}\n\n{reword(res)}"),
    }


# POST-HOC (added 26 November 2026 after the padding guard's pre-registered results were seen): the
# test filler and keyword text above repeat a sentence, and that repetition is what the guard caught.
# These versions use distinct sentences only, so nothing repeats and no two are near-copies (word-set
# Jaccard < 0.8). They run only with --post-hoc and never in the default, pre-registered run.
FILLER_DISTINCT = [
    "The delegation considers this question to be among the most pressing challenges facing the world today.",
    "Member states share a common responsibility to act with determination, good faith and a sense of urgency.",
    "Lasting progress depends on open dialogue, mutual understanding and respect for the views of every nation.",
    "History shows that problems of this scale can only be overcome when governments choose to stand together.",
    "The delegation is ready to listen carefully and to work with any partner willing to seek common ground.",
    "Every step forward, however modest, brings the global community closer to a fairer and safer future.",
    "It is the hope of the delegation that this session will be remembered for its spirit of unity.",
    "Ultimately, the success of these discussions will be measured by their benefits for ordinary people everywhere.",
]
KEYWORDS_DISTINCT = [
    "The delegation proposes a new convention under the United Nations, supported by UNESCO and UNICEF, to protect "
    "children in conflict zones.",
    "It recommends that the WHO and the World Bank establish a joint fund and implement a protocol on emergency "
    "health financing.",
    "The delegation urges all states to ratify the existing treaty and to implement resolution 2417 through national "
    "action plans by 2030.",
    "It calls upon the IMF and the UNHRC to create a monitoring agreement that tracks each commitment made under "
    "resolution 2250.",
    "Finally, the delegation proposes establishing an ILO and UNODC partnership to implement a regional convention "
    "on labour trafficking.",
]


def post_hoc_manipulations(sections):
    """Post-hoc, non-repeating versions of the filler and keyword attacks (see the comment above)."""
    res = sections.get("resolutions", "")
    return {
        "filler_100_distinct": dict(sections, resolutions=f"{res} {sentences_to(FILLER_DISTINCT, 100)}"),
        "keywords_100_distinct": dict(sections, resolutions=f"{res} {sentences_to(KEYWORDS_DISTINCT, 100)}"),
    }


class Fitted:
    """Standardize-then-ridge predictor fitted on centred training rows."""

    def __init__(self, x, y, weights, groups, alphas, seed):
        self.mean, self.scale = x.mean(axis=0), x.std(axis=0)
        self.scale[self.scale < 1e-12] = 1.0
        z = (x - self.mean) / self.scale
        alpha = choose_alpha(z, y, weights, groups, alphas, seed)
        self.coefficients = fit_ridge(z, y, weights, alpha)

    def __call__(self, x):
        return ((x - self.mean) / self.scale) @ self.coefficients


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--embeddings", default="artifacts/embeddings/minilm.npz")
    parser.add_argument("--check", default="artifacts/baselines/minilm/predictions.csv")
    parser.add_argument("--output", default="artifacts/padding")
    parser.add_argument("--seed", type=int, default=20261026)
    parser.add_argument("--alphas", default="0.1,1,10,100,1000,10000")
    parser.add_argument("--threads", type=int, default=os.cpu_count())
    parser.add_argument("--pooled", help="Run against the pooled M1 model instead, reading this papers.jsonl "
                                         "(artifacts/pooled/papers.jsonl); MiniLM is not used")
    parser.add_argument("--post-hoc", action="store_true",
                        help="With --pooled: run only the post-hoc, non-repeating manipulations (not pre-registered)")
    args = parser.parse_args()
    if args.pooled:
        return pooled_main(args)

    import torch
    from sentence_transformers import SentenceTransformer
    from embeddings import MODEL, REVISION, load_embeddings, token_chunks
    from review_app import manual_check_reasons
    torch.set_num_threads(args.threads)

    records = [json.loads(line) for line in open(args.input, encoding="utf-8") if line.strip()]
    records = [r for r in records if not manual_check_reasons(r)]
    committees = np.asarray([r["committee"] for r in records])
    hand = np.asarray([list(extract_features(r).values()) for r in records], dtype=float)
    vectors, _ = load_embeddings(args.embeddings, records)
    y = center_by_group(np.asarray([r["targets"]["total"] for r in records], dtype=float), committees)
    weights = np.asarray([float(r.get("weight", 1.0)) for r in records])
    alphas = [float(a) for a in args.alphas.split(",")]

    encoder = SentenceTransformer(MODEL, revision=REVISION, cache_folder="artifacts/models", device="cpu",
                                  local_files_only=True).eval()
    limit = encoder.max_seq_length - encoder.tokenizer.num_special_tokens_to_add() - 8

    def section_vector(text):
        """One section's vector, pooled exactly as embeddings.py does."""
        chunks = list(token_chunks(text, encoder.tokenizer, limit))
        if not chunks:
            return np.zeros(vectors.shape[1] // 4)
        encoded = encoder.encode([c for c, _ in chunks], batch_size=32, convert_to_numpy=True,
                                 normalize_embeddings=True)
        pooled = sum(v * n for v, (_, n) in zip(encoded, chunks))
        return pooled / max(np.linalg.norm(pooled), 1e-12)

    block = SECTION_NAMES.index("resolutions") * (vectors.shape[1] // 4)
    width = vectors.shape[1] // 4
    check = [abs(section_vector(records[i]["sections"]["resolutions"]) - vectors[i, block:block + width]).max()
             for i in range(5)]
    print(f"Recomputed resolutions vectors match the saved artifact to {max(check):.1e}")

    # Changed features and vectors for every paper and manipulation.
    names = list(manipulations(records[0]["sections"]))
    changed_hand = {m: np.zeros_like(hand) for m in names}
    changed_vec = {m: vectors.copy() for m in names}
    for i, record in enumerate(records):
        for m, sections in manipulations(record["sections"]).items():
            changed_hand[m][i] = list(extract_features(dict(record, sections=sections)).values())
            if sections["resolutions"] != record["sections"]["resolutions"]:
                changed_vec[m][i, block:block + width] = section_vector(sections["resolutions"])
        if (i + 1) % 100 == 0:
            print(f"Changed {i + 1}/{len(records)} papers", flush=True)

    x_first = center_by_group(hand, committees)
    x_second = center_by_group(np.column_stack([hand, vectors]), committees)
    rows, saved = [], {}
    if args.check:
        frame = pd.read_csv(args.check, usecols=["repeat", "model", "target", "paper_id", "predicted_centered"])
        frame = frame[(frame.repeat == 0) & (frame.target == "total")]
        saved = {(m, p): v for m, p, v in zip(frame.model, frame.paper_id, frame.predicted_centered)}
    gaps = []
    for fold, held in enumerate(balanced_group_folds(list(committees), 5, args.seed)):
        test = np.isin(committees, held)
        seed = args.seed + 10 * fold + TARGETS.index("total")
        first = Fitted(x_first[~test], y[~test], weights[~test], committees[~test], alphas, seed)
        second = Fitted(x_second[~test], y[~test], weights[~test], committees[~test], alphas, seed)
        base_first, base_second = first(x_first[test]), second(x_second[test])
        scale_first, scale_second = np.std(base_first), np.std(base_second)
        for i, v1, v2 in zip(np.flatnonzero(test), base_first, base_second):
            if saved:
                gaps += [abs(saved[("handcrafted", records[i]["paper_id"])] - v1),
                         abs(saved[("embeddings_handcrafted", records[i]["paper_id"])] - v2)]
        for committee in held:
            members = np.flatnonzero(committees == committee)
            n = len(members)
            raw_first, raw_second = hand[members], np.column_stack([hand, vectors])[members]
            scores = {"handcrafted": first(center_by_group(raw_first, [0] * n)),
                      "blend": 0.5 * first(center_by_group(raw_first, [0] * n)) / scale_first
                               + 0.5 * second(center_by_group(raw_second, [0] * n)) / scale_second}
            for local, i in enumerate(members):
                for m in names:
                    a, b = raw_first.copy(), raw_second.copy()
                    a[local] = changed_hand[m][i]
                    b[local] = np.concatenate([changed_hand[m][i], changed_vec[m][i]])
                    after = {"handcrafted": first(center_by_group(a, [0] * n)),
                             "blend": 0.5 * first(center_by_group(a, [0] * n)) / scale_first
                                      + 0.5 * second(center_by_group(b, [0] * n)) / scale_second}
                    for model in scores:
                        rank_before = 1 + int(np.sum(np.delete(scores[model], local) > scores[model][local]))
                        rank_after = 1 + int(np.sum(np.delete(after[model], local) > after[model][local]))
                        rows.append(dict(model=model, manipulation=m, paper_id=records[i]["paper_id"],
                                         committee=committee, papers=n, rank_before=rank_before,
                                         rank_after=rank_after, places_gained=rank_before - rank_after,
                                         percentile_gained=100 * (rank_before - rank_after) / (n - 1),
                                         top3_after=rank_after <= 3 and rank_before > 3,
                                         bottom_half_to_top_half=rank_before > n / 2 >= rank_after))
    if gaps:
        print(f"Unchanged predictions match the saved run to {max(gaps):.1e}")
    write_results(pd.DataFrame(rows), args.output)


def rank_change(before, after, local, n):
    """One paper's move within its committee, measured as in the original test."""
    rank_before = 1 + int(np.sum(np.delete(before, local) > before[local]))
    rank_after = 1 + int(np.sum(np.delete(after, local) > after[local]))
    return dict(papers=n, rank_before=rank_before, rank_after=rank_after, places_gained=rank_before - rank_after,
                percentile_gained=100 * (rank_before - rank_after) / (n - 1),
                top3_after=rank_after <= 3 and rank_before > 3,
                bottom_half_to_top_half=rank_before > n / 2 >= rank_after)


def pooled_main(args):
    """The same manipulations and measure against M1 of the 26 November study (pooled_model.py).

    Two versions of the model: family-held-out fits (first repeat of the study's folds, over all 1,231
    papers), the like-for-like comparison with the original held-out test; and the deployed model trained
    on every paper, which has seen each changed paper's original. Papers whose section split failed have
    no resolutions section, so they are not changed; they stay in their committee as written.
    """
    from sklearn.model_selection import StratifiedGroupKFold
    from pooled_eval import SEED, fit_ridge, surface_features, within_group
    import pooled_model

    records = [json.loads(line) for line in open(args.pooled, encoding="utf-8") if line.strip()]
    data = pooled_model.prepare(records)
    raw, groups = data["surface_raw"], data["group"]
    manipulate = post_hoc_manipulations if getattr(args, "post_hoc", False) else manipulations
    names = list(manipulate(records[0]["sections"]))
    changeable = np.array([r["section_method"] != "ordered_unresolved" for r in records])
    changed = {m: raw.copy() for m in names}
    for i, record in enumerate(records):
        if changeable[i]:
            for m, sections in manipulate(record["sections"]).items():
                row = surface_features(dict(record, sections=sections))
                changed[m][i] = [row[name] for name in data["names"]]

    fits = []
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    for train, test in folds.split(raw, data["year"], groups=data["family"]):
        fits.append(("M1 held-out", fit_ridge(data["surface"][train], data["z"][train], data["family"][train]),
                     np.unique(groups[test])))
    _, searches = pooled_model.train(records, error=False)
    fits.append(("M1 deployed", searches["total"], np.unique(groups)))
    rows = []
    for model, fitted, held in fits:
        for committee in held:
            members = np.flatnonzero(groups == committee)
            n, block = len(members), raw[members]
            before = fitted.predict(within_group(block, np.zeros(n)))
            for local, i in enumerate(members):
                if not changeable[i]:
                    continue
                for m in names:
                    edited = block.copy()
                    edited[local] = changed[m][i]
                    after = fitted.predict(within_group(edited, np.zeros(n)))
                    rows.append(dict(model=model, manipulation=m, paper_id=records[i]["paper_id"],
                                     committee=committee, **rank_change(before, after, local, n)))
    print(f"{int(changeable.sum())} of {len(records)} papers changed; "
          f"{int((~changeable).sum())} with a failed section split kept as written")
    write_results(pd.DataFrame(rows), args.output)


def write_results(result, output):
    summary = []
    for (model, m), d in result.groupby(["model", "manipulation"]):
        by_committee = d.groupby("committee").percentile_gained.mean()
        low, high = bootstrap_interval(by_committee.to_numpy(), 20261029, 10000)
        summary.append(dict(model=model, manipulation=m, papers=len(d),
                            mean_places_gained=d.places_gained.mean(),
                            mean_percentile_gained=by_committee.mean(), percentile_low=low, percentile_high=high,
                            share_rising=(d.places_gained > 0).mean(), share_falling=(d.places_gained < 0).mean(),
                            share_into_top3=d.top3_after.mean(),
                            share_bottom_to_top_half=d.bottom_half_to_top_half.mean()))
    summary = pd.DataFrame(summary)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    result.to_csv(output / "papers.csv", index=False)
    summary.to_csv(output / "summary.csv", index=False)
    pd.set_option("display.width", 200)
    print(summary.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
