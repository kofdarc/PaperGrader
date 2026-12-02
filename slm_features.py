"""Extract four evidence-backed binary rubric features with the local Qwen pilot."""

import argparse
import hashlib
import json
from pathlib import Path

from baselines import read_jsonl
from slm_extract import SYSTEM, ask
from slm_grade import MODEL, REVISION, load_model

RUBRIC = {
    "introduction": ("slm_explicit_position", "The delegation explicitly states what it supports, opposes, "
                     "or wants changed about the issue."),
    "national": ("slm_national_action", "The represented country has taken or is taking a concrete policy, "
                 "law, program, or other action relevant to the issue."),
    "international": ("slm_international_action", "A named international body, agreement, or group of "
                      "countries took a specific action about the issue. Naming a body alone is insufficient."),
    "resolutions": ("slm_actionable_recommendation", "The delegation proposes a future action and specifies "
                    "both who should carry it out and how. Past measures and general support do not qualify."),
}
FEATURES = [name for name, _ in RUBRIC.values()]
FILLER = (
    "The delegation firmly believes this issue deserves the utmost attention from all members of the "
    "international community. Meaningful dialogue can strengthen mutual understanding and establish a "
    "shared sense of purpose. The importance of working together cannot be overstated, particularly when "
    "so many people are affected by this issue. This committee has a valuable opportunity to discuss the "
    "challenges that lie ahead and to reflect on the common values that unite its members. With determination "
    "and goodwill, delegates can approach the discussion in a spirit of cooperation and respect for the "
    "perspectives represented here today."
)
PROMPT = """Look for one example meeting this requirement: {criterion}

Committee: {committee}
Topic: {topic}
Represented country: {country}
When context is missing, use only what can be inferred from the section itself.

Section:
<<<
{text}
>>>

If present, output one line starting with QUOTE: followed by a contiguous verbatim passage
that demonstrates the full requirement. Do not paraphrase or join separate passages.
If absent, output only NONE."""
# Missing evidence from extraction failure is audited separately. The numeric midpoint is fixed up front.
MISSING_VALUE = 0.5


def normalized(text):
    return " ".join(text.split()).casefold()


def parse_evidence(reply, text):
    reply = reply.strip()
    if reply.upper() == "NONE":
        return {"status": "absent", "value": 0}
    prefix, _, evidence = reply.partition(":")
    quote = evidence.strip().strip('“”"').strip()
    if (prefix.upper() == "QUOTE" and len(normalized(quote).split()) >= 3
            and normalized(quote) in normalized(text)):
        return {"status": "supported", "value": 1, "quote": quote}
    return {"status": "unverified", "value": None}


def paper_digest(record):
    inputs = [record["committee"], record.get("topic"), record.get("country"),
              {section: record["sections"].get(section, "") for section in RUBRIC}]
    return hashlib.sha256(json.dumps(inputs, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def extract_section(record, section, text, generate, cache, model_key):
    if not text.strip():
        return {"status": "missing_section", "value": None}
    criterion = RUBRIC[section][1]
    prompt = PROMPT.format(text=text, criterion=criterion, committee=record["committee"],
                           topic=record.get("topic") or "unspecified",
                           country=record.get("country") or "unspecified")
    key = hashlib.sha256(json.dumps([model_key, SYSTEM, prompt], ensure_ascii=False).encode()).hexdigest()
    path = cache / f"{key}.json"
    if path.is_file():
        reply = json.loads(path.read_text(encoding="utf-8"))
    else:
        reply = generate(prompt)
        pending = path.with_suffix(".tmp")
        pending.write_text(json.dumps(reply, ensure_ascii=False), encoding="utf-8")
        pending.replace(path)
    return parse_evidence(reply, text)


def extract_records(records, generate, cache, model_key, padding=False):
    for index, record in enumerate(records, 1):
        sections = record["sections"]
        evidence = {
            name: extract_section(record, section, sections.get(section, ""), generate, cache, model_key)
            for section, (name, _) in RUBRIC.items()
        }
        row = dict(paper_id=record["paper_id"], digest=paper_digest(record), evidence=evidence)
        if padding:
            row["padded_recommendation"] = extract_section(
                record, "resolutions", padded_resolutions(record), generate, cache, model_key)
        print(f"Extracted features for {index}/{len(records)} papers", flush=True)
        yield row


def padded_resolutions(record):
    return record["sections"].get("resolutions", "") + "\n\n" + FILLER


def numeric(result):
    return MISSING_VALUE if result["value"] is None else result["value"]


def load_features(path, records):
    rows = read_jsonl(path)
    by_id = {row["paper_id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise ValueError("Duplicate paper IDs in SLM features")
    values, padding = [], []
    for record in records:
        row = by_id.get(record["paper_id"])
        if row is None or row["digest"] != paper_digest(record):
            raise ValueError(f'Missing or stale SLM features for {record["paper_id"]}. Rerun extraction.')
        values.append([numeric(row["evidence"][feature]) for feature in FEATURES])
        padding.append(row.get("padded_recommendation"))
    if all(result is not None for result in padding):
        padding = [numeric(result) for result in padding]
    elif any(result is not None for result in padding):
        raise ValueError("Padding features were extracted for only part of the evaluation cohort.")
    else:
        padding = None
    return values, padding


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="artifacts/dataset/training_ready.jsonl")
    parser.add_argument("--output", default="artifacts/slm_features/features.jsonl")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--revision", default=REVISION)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--max-new-tokens", type=int, default=96)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--padding", action="store_true", help="Also extract the feature from padded resolutions")
    args = parser.parse_args()

    records = read_jsonl(args.input)
    if not records:
        parser.error("The input contains no papers")
    if len({record["paper_id"] for record in records}) != len(records):
        parser.error("The input contains duplicate paper IDs")
    output = Path(args.output)
    cache = output.parent / "replies"
    cache.mkdir(parents=True, exist_ok=True)
    tokenizer, model = load_model(args)

    def generate(prompt):
        return ask(tokenizer, model, prompt, args.max_new_tokens)

    statuses = {feature: {} for feature in FEATURES}
    pending = output.with_suffix(".tmp")
    with pending.open("w", encoding="utf-8") as stream:
        for row in extract_records(records, generate, cache, [args.model, args.revision, args.max_new_tokens],
                                   args.padding):
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            for feature, evidence in row["evidence"].items():
                status = evidence["status"]
                statuses[feature][status] = statuses[feature].get(status, 0) + 1
    pending.replace(output)
    print(json.dumps(statuses, indent=2))


if __name__ == "__main__":
    main()
