"""Local, frozen section embeddings with source-checked reusable artifacts."""

import argparse
import hashlib
import json
import importlib.metadata
from pathlib import Path

import numpy as np

from baselines import SECTION_NAMES, read_jsonl

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
# Pin model weights and tokenizer, rather than a moving main branch.
REVISION = "c9745ed1d9f207416be6d2e6f8de32d1f16199bf"


def section_hash(record):
    text = json.dumps([record.get("sections", {}).get(s, "") for s in SECTION_NAMES],
                      ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def token_chunks(text, tokenizer, limit):
    """Slice by original character offsets; no decode/re-tokenize truncation."""
    encoded = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True,
                        truncation=False, verbose=False)
    offsets = encoded["offset_mapping"]
    for start in range(0, len(offsets), limit):
        stop = min(start + limit, len(offsets))
        yield text[offsets[start][0]:offsets[stop - 1][1]], stop - start


def load_embeddings(path, records):
    with np.load(path, allow_pickle=False) as data:
        ids = data["paper_ids"].tolist()
        hashes = data["section_hashes"].tolist()
        vectors = data["vectors"]
        metadata = json.loads(str(data["metadata"]))
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate embedding paper IDs")
    lookup = {pid: i for i, pid in enumerate(ids)}
    indices = []
    for record in records:
        index = lookup.get(record["paper_id"])
        if index is None or hashes[index] != section_hash(record):
            raise ValueError(f"Missing/stale embeddings: {record['paper_id']}; rerun embeddings.py")
        indices.append(index)
    if vectors.ndim != 2 or len(vectors) != len(ids) or not np.isfinite(vectors).all():
        raise ValueError("Invalid embedding matrix")
    metadata = dict(metadata, artifact_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())
    return vectors[indices], metadata


def build(args):
    records = read_jsonl(args.input)
    if len({r["paper_id"] for r in records}) != len(records):
        raise ValueError("Duplicate input paper IDs")
    output = Path(args.output)
    if output.exists():
        try:
            _, meta = load_embeddings(output, records)
            if (meta["model"] == args.model and meta["revision"] == args.revision
                    and meta.get("schema") == 1):
                print(f"Reusing current embeddings: {output}")
                return
        except ValueError:
            pass
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(args.model, revision=args.revision,
                                cache_folder="artifacts/models", device=args.device,
                                local_files_only=args.offline, trust_remote_code=False)
    model.eval()
    import torch
    torch.set_num_threads(args.threads)
    # Leave room for special tokens and boundary re-tokenization.
    limit = model.max_seq_length - model.tokenizer.num_special_tokens_to_add() - 8
    if limit < 1:
        raise ValueError("Encoder token limit is too small")
    texts, lengths, owners = [], [], []
    for i, record in enumerate(records):
        for j, section in enumerate(SECTION_NAMES):
            for text, count in token_chunks(record.get("sections", {}).get(section, ""),
                                            model.tokenizer, limit):
                actual = len(model.tokenizer(text, add_special_tokens=True)["input_ids"])
                if actual > model.max_seq_length:
                    raise ValueError("Chunk exceeds encoder limit")
                texts.append(text)
                lengths.append(count)
                owners.append((i, j))
    if not texts:
        raise ValueError("No section text to embed")
    encoded = model.encode(texts, batch_size=args.batch_size, show_progress_bar=True,
                           convert_to_numpy=True, normalize_embeddings=True)
    pooled = np.zeros((len(records), len(SECTION_NAMES), encoded.shape[1]), dtype=np.float64)
    for vector, count, (i, j) in zip(encoded, lengths, owners):
        pooled[i, j] += vector * count
    norms = np.linalg.norm(pooled, axis=2, keepdims=True)
    pooled /= np.maximum(norms, 1e-12)
    metadata = dict(schema=1, model=args.model, revision=args.revision, sections=SECTION_NAMES,
                    pooling="token-weighted chunk mean, normalized per section, concatenated",
                    chunk_token_limit=limit, chunks=len(texts), dimension=encoded.shape[1],
                    frozen=True, packages={name: importlib.metadata.version(name) for name in
                                           ["sentence-transformers", "transformers", "torch", "numpy"]})
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".tmp.npz")
    np.savez_compressed(temporary, vectors=pooled.reshape(len(records), -1).astype(np.float32),
                        paper_ids=np.asarray([r["paper_id"] for r in records]),
                        section_hashes=np.asarray([section_hash(r) for r in records]),
                        metadata=json.dumps(metadata))
    temporary.replace(output)
    print(f"Saved {len(records)} papers to {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--output", default="artifacts/embeddings/minilm.npz")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--revision", default=REVISION)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--offline", action="store_true")
    build(parser.parse_args())


if __name__ == "__main__":
    main()
