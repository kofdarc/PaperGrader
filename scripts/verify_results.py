"""Re-derive the study's headline results from the records committed in docs/runs/, with no private data.

    python scripts/verify_results.py

Reads only committed files: the per-committee-year Spearman values of the 26 November study
(development_committee_scores.csv, final_test_results.json), the fine-tuned encoder's records
(results.json, final_test_confirmation.json), models/, README.md and docs/decision_case.md. It runs no
model and reads no paper. It recomputes each mean and each 95% family-bootstrap interval with
pooled_eval.family_interval, the function that wrote them (2,000 resamples, seed 20261126, whole
committee families resampled, pooled_data.family), and prints one row per check:

    check | recorded | recomputed | tolerance | PASS / FAIL / DERIVED / INFO

The exit status is 1 if any check fails. DERIVED rows are new summaries computed today (2 December 2026)
from recorded values (no model run, no paper read); INFO rows are recorded values that cannot be
recomputed from what is committed.

Why the procedure can be reproduced exactly: pooled_eval.py averages each committee-year's Spearman over
the ten repeats first (mean_scores), and only then bootstraps those per-committee-year means
(summarise -> family_interval). The CSV holds exactly those means, so the same seed draws the same
families in the same order. The only difference is rounding: the records store 4 decimals.

Tolerances, each from its cause:
- ROUNDED_INPUTS (1e-4): a mean or bootstrap percentile of per-committee-year values stored to 4
  decimals moves by at most 0.00005 (each input is off by at most that, and a mean or an order
  statistic of shifted values shifts by at most the largest shift), and the recorded result is itself
  rounded to 4 decimals (another 0.00005).
- ROUNDED_DIFFERENCES (1.5e-4): a paired difference of two rounded inputs is off by at most 0.0001,
  plus 0.00005 for rounding the recorded result.
- ONE_SIDE_ROUNDED (1e-4): the encoder's final-test M4 - M1, where M1 was read from the 4-decimal record
  when it was computed, so only M4's rounding (0.00005) and the result's (0.00005) remain.
- Quoted text: a value quoted to p decimals matches a 4-decimal record r when |quote - r| <= 0.5 x 10^-p
  + 0.00005, i.e. when the quote is a correct rounding of some value that rounds to r.
No Monte Carlo allowance is needed: the bootstrap draws are the same draws (same generator, seed, number
of resamples and family order), so any difference beyond rounding is a real discrepancy.
"""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pooled_data import family  # noqa: E402
from pooled_eval import family_interval  # noqa: E402

STUDY = "docs/runs/2026-11-26-pooled-strategy"
ENCODER = "docs/runs/2026-11-27-finetuned-encoder"
ROUNDED_INPUTS = 1e-4
ROUNDED_DIFFERENCES = 1.5e-4
ONE_SIDE_ROUNDED = 1e-4
EPS = 1e-9  # floating-point slack on top of each tolerance
DERIVED_ON = "2 December 2026"


# ---------- reading the records ----------

def load_records(root=ROOT):
    root = Path(root)
    with open(root / STUDY / "development_committee_scores.csv", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    read = lambda path: json.loads((root / path).read_text(encoding="utf-8"))  # noqa: E731
    return dict(
        dev_rows=rows,
        dev=read(f"{STUDY}/development_results.json"),
        final=read(f"{STUDY}/final_test_results.json"),
        enc_dev=read(f"{ENCODER}/results.json"),
        enc_final=read(f"{ENCODER}/final_test_confirmation.json"),
        enc_spec=read("models/encoder_m4.json"),
        surface=read("models/pooled_surface.json"),
        surface_bytes=(root / "models/pooled_surface.json").read_bytes(),
        timing_encoder=read(f"{ENCODER}/timing_with_encoder.json"),
        readme=(root / "README.md").read_text(encoding="utf-8"),
        decision=(root / "docs/decision_case.md").read_text(encoding="utf-8"))


def family_of(committee_year):
    """'2025|United Nations Human Rights Council I' -> 'United Nations Human Rights Council'."""
    return family(committee_year.split("|", 1)[1])


def interval(scores, groups):
    """pooled_eval.summarise for one {committee-year: value} dict: all, 2025 and 2026."""
    result = {}
    for label, chosen in (("all", groups), ("2025", [g for g in groups if g.startswith("2025")]),
                          ("2026", [g for g in groups if g.startswith("2026")])):
        if chosen:
            result[label] = family_interval([scores[g] for g in chosen], [family_of(g) for g in chosen])
    return result


# ---------- one row of the table ----------

def fmt(value):
    if isinstance(value, dict) and "mean" in value:
        return f"{value['mean']:+.4f} [{value['low']:+.4f}, {value['high']:+.4f}]"
    if isinstance(value, dict):
        return f"{len(value)} values"
    if isinstance(value, tuple):
        return ", ".join(str(v) if not isinstance(v, list) else f"{len(v)} names" for v in value)
    if isinstance(value, set):
        return ", ".join(v[:16] + "..." if len(v) == 64 else v for v in sorted(value))
    if isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value):
        return value[:16] + "..."
    if isinstance(value, float):
        return f"{value:+.4f}"
    return str(value)


def row(check, recorded, recomputed, tolerance, status, note=""):
    return dict(check=check, recorded=fmt(recorded), recomputed=fmt(recomputed),
                tolerance=tolerance if isinstance(tolerance, str) else f"{tolerance:g}", status=status, note=note)


def compare(check, recorded, recomputed, tolerance, note=""):
    """recorded / recomputed: a number or a {mean, low, high} interval."""
    keys = ("mean", "low", "high") if isinstance(recorded, dict) else (None,)
    gap = max(abs((recorded[k] if k else recorded) - (recomputed[k] if k else recomputed)) for k in keys)
    return row(check, recorded, recomputed, tolerance, "PASS" if gap <= tolerance + EPS else "FAIL", note)


def equal(check, recorded, recomputed, note=""):
    return row(check, recorded, recomputed, "exact", "PASS" if recorded == recomputed else "FAIL", note)


def compare_many(check, pairs, tolerance, note=""):
    """One summary row for many (recorded, recomputed) intervals: the largest gap of all."""
    gaps = [max(abs(a[k] - b[k]) for k in ("mean", "low", "high")) for a, b in pairs]
    status = "PASS" if max(gaps) <= tolerance + EPS else "FAIL"
    return row(check, f"{len(pairs)} intervals", f"largest gap {max(gaps):.5f}", tolerance, status, note)


# ---------- 1. development comparison ----------

def development_checks(rec):
    rows_ = rec["dev_rows"]
    groups = [r["committee_year"] for r in rows_]
    arms = [name for name in rows_[0] if name not in ("committee_year", "papers")]
    scores = {arm: {r["committee_year"]: float(r[arm]) for r in rows_} for arm in arms}
    recorded = rec["dev"]["spearman"]
    out = []
    for arm, label in (("B0 length only", "B0"), ("M1 pooled", "M1"), ("M3 pooled", "M3")):
        out.append(compare(f"Development {label} mean Spearman, all 31 c-y", recorded[arm]["all"],
                           interval(scores[arm], groups)["all"], ROUNDED_INPUTS))
    m1_b0 = rec["dev"]["differences"]["R1 M1 pooled - B0"]["all"]
    out.append(compare("Development M1 - B0, paired family bootstrap", m1_b0,
                       interval({g: scores["M1 pooled"][g] - scores["B0 length only"][g] for g in groups},
                                groups)["all"], ROUNDED_DIFFERENCES))
    # Every other arm and difference in development_results.json, overall and by year.
    pairs = [(recorded[arm][part], value) for arm in arms for part, value in interval(scores[arm], groups).items()]
    out.append(compare_many("Development: every arm, all/2025/2026", pairs, ROUNDED_INPUTS))
    names = {"B0": "B0 length only"}
    pairs = []
    for label, result in rec["dev"]["differences"].items():
        first, second = [part.strip() for part in re.sub(r"^R\d ", "", label).split(" - ")]
        first, second = (resolve_arm(first, arms, names), resolve_arm(second, arms, names))
        diff = interval({g: scores[first][g] - scores[second][g] for g in groups}, groups)
        pairs += [(result[part], diff[part]) for part in result]
    out.append(compare_many("Development: every paired difference, all/2025/2026", pairs, ROUNDED_DIFFERENCES))
    return out


def resolve_arm(text, arms, names):
    """The difference labels shorten arm names ('B0', 'M1 centred target', 'M1 z target')."""
    if text in arms:
        return text
    if text in names:
        return names[text]
    if text == "M1 centred target":
        return "M1 pooled, centred target"
    if text == "M1 z target":
        return "M1 pooled"
    raise KeyError(f"Unknown arm in a difference label: {text}")


# ---------- 2. final test ----------

def final_checks(rec):
    final = rec["final"]
    per = final["per_committee_year"]
    groups = sorted(final["test_committee_years"])
    out = []
    for arm in per:
        recomputed = interval(per[arm], groups)
        for part in final["spearman"][arm]:
            out.append(compare(f"Final test {arm.split()[0]} mean Spearman, {part}", final["spearman"][arm][part],
                               recomputed[part], ROUNDED_INPUTS))
    for label, result in final["differences"].items():
        first, second = [part.strip() for part in label.split(" - ")]
        first = "B0 length only" if first == "B0" else first
        second = "B0 length only" if second == "B0" else second
        diff = interval({g: per[first][g] - per[second][g] for g in groups}, groups)
        for part in result:
            out.append(compare(f"Final test {label}, paired, {part}", result[part], diff[part], ROUNDED_DIFFERENCES))
    # Two paired differences no record holds, derived like the recorded ones (all, 2025, 2026).
    derived = interval({g: per["M1"][g] - per["B0 length only"][g] for g in groups}, groups)
    for part, value in derived.items():
        out.append(row(f"Final test M1 - B0, paired family bootstrap, {part}", "none recorded", value, "-",
                       "DERIVED", f"derived on {DERIVED_ON} from the recorded per-committee-year values "
                       "(final_test_results.json); not a new run of the final test"))
    m4 = rec["enc_final"]["per_committee_year"]["M4"]
    same = equal("Final test committee-years: confirmation = 26 Nov final test", f"{len(groups)} committee-years",
                 f"{len(m4)} committee-years" + ("" if sorted(m4) == groups else ", different names"))
    out.append(same)
    if same["status"] == "PASS":
        derived = interval({g: m4[g] - per["B0 length only"][g] for g in groups}, groups)
        for part, value in derived.items():
            out.append(row(f"Final test M4 - B0, paired family bootstrap, {part}", "none recorded", value, "-",
                           "DERIVED", f"derived on {DERIVED_ON} from the recorded per-committee-year values (M4: "
                           "final_test_confirmation.json, B0: final_test_results.json); not a new run of the final "
                           "test"))
    return out


# ---------- 3. fine-tuned encoder (M4) ----------

def encoder_checks(rec):
    dev, conf = rec["enc_dev"], rec["enc_final"]
    out = []
    # Development: only means and intervals are committed, no per-committee values.
    for label, (first, second) in (("M4 - M1", ("M4", "M1")), ("M5 - M1", ("M5", "M1")), ("M5 - M4", ("M5", "M4"))):
        for part in ("all", "2025", "2026"):
            recomputed = dev["spearman"][first][part]["mean"] - dev["spearman"][second][part]["mean"]
            out.append(compare(f"Encoder development {label} mean = difference of means, {part}",
                               dev["differences"][label][part]["mean"], round(recomputed, 4), ROUNDED_DIFFERENCES,
                               "consistency of the record only"))
    out.append(row("Encoder development intervals (M4, M1, M4 - M1)",
                   fmt(dev["differences"]["M4 - M1"]["all"]), "not recomputable", "-", "INFO",
                   "results.json holds no per-committee values, so these intervals cannot be redone here"))
    out.append(equal("Encoder R9 gain = recorded M4 - M1", dev["r9"]["M4"]["spearman_gain"],
                     dev["differences"]["M4 - M1"]["all"]))
    # Final-test confirmation: per-committee values are committed, so redo it.
    per = conf["per_committee_year"]
    groups = sorted(per["M4"])
    out.append(equal("Encoder final test: M1 values = 26 Nov final test M1", per["M1"],
                     {g: rec["final"]["per_committee_year"]["M1"][g] for g in groups}))
    for part, result in conf["spearman"]["M4"].items():
        out.append(compare(f"Encoder final test M4 mean Spearman, {part}", result,
                           interval(per["M4"], groups)[part], ROUNDED_INPUTS))
    diff = interval({g: per["M4"][g] - per["M1"][g] for g in groups}, groups)
    for part, result in conf["differences"]["M4 - M1"].items():
        out.append(compare(f"Encoder final test M4 - M1, paired, {part}", result, diff[part], ONE_SIDE_ROUNDED))
    ahead = sum(per["M4"][g] > per["M1"][g] for g in groups)
    out.append(equal("Encoder final test: committee-years with M4 ahead (README: 5 of 9)", "5 of 9",
                     f"{ahead} of {len(groups)}"))
    return out


# ---------- 4. split integrity ----------

def split_checks(rec):
    dev_groups = [r["committee_year"] for r in rec["dev_rows"]]
    test_groups = rec["final"]["test_committee_years"]
    dev_families, test_families = {family_of(g) for g in dev_groups}, {family_of(g) for g in test_groups}
    surface, dev, final = rec["surface"], rec["dev"], rec["final"]
    dev_papers = sum(int(r["papers"]) for r in rec["dev_rows"])
    out = [
        equal("Families in both development and final test", "none",
              ", ".join(sorted(dev_families & test_families)) or "none"),
        equal("Committee-years in both parts", "none", ", ".join(sorted(set(dev_groups) & set(test_groups))) or "none"),
        equal("Development committee-years (CSV rows = results)", dev["committee_years"], len(dev_groups)),
        equal("Development families (pooled_data.family on CSV)", dev["families"], len(dev_families)),
        equal("Development papers (sum of CSV 'papers')", dev["papers"], dev_papers),
        equal("Development papers by year add up", dev["papers"], sum(dev["papers_by_year"].values())),
        equal("Final-test training papers = development papers", final["training_papers"], dev_papers),
        equal("Final-test committee-years", final["spearman"]["M1"]["all"]["committee_years"], len(test_groups)),
        equal("Final-test families (pooled_data.family)", final["spearman"]["M1"]["all"]["families"],
              len(test_families)),
        equal("Development + final-test papers = model's papers", surface["papers"], dev_papers + final["test_papers"]),
        equal("Development + final-test committee-years = model's", surface["committee_years"],
              len(dev_groups) + len(test_groups)),
        equal("Development + final-test families = model's", surface["families"],
              len(dev_families) + len(test_families)),
        equal("Encoder development data = study's development part",
              (rec["enc_dev"]["data"]["papers"], rec["enc_dev"]["data"]["committee_years"],
               rec["enc_dev"]["data"]["families"]), (dev_papers, len(dev_groups), len(dev_families))),
        equal("Encoder final test = study's final test",
              (rec["enc_final"]["test_papers"], rec["enc_final"]["committee_years"], rec["enc_final"]["families"],
               sorted(rec["enc_final"]["per_committee_year"]["M4"])),
              (final["test_papers"], len(test_groups), len(test_families), sorted(test_groups))),
    ]
    return out


# ---------- 5. model identity ----------

def sha256_variants(data):
    """SHA-256 of the file with LF and with CRLF line endings (Git may convert them on a Windows checkout)."""
    lf = data.replace(b"\r\n", b"\n")
    return dict(LF=hashlib.sha256(lf).hexdigest(), CRLF=hashlib.sha256(lf.replace(b"\n", b"\r\n")).hexdigest())


def identity_checks(rec):
    out = []
    quoted = re.search(r"`models/pooled_surface\.json`, SHA-256 `([0-9a-f]{64})`", rec["decision"])
    on_disk = hashlib.sha256(rec["surface_bytes"]).hexdigest()
    variants = sha256_variants(rec["surface_bytes"])
    if not quoted:
        out.append(row("Ridge SHA-256 quoted in docs/decision_case.md", "not found", on_disk, "exact", "FAIL"))
    else:
        match = [name for name, value in variants.items() if value == quoted.group(1)]
        note = (f"file as on disk: {on_disk[:16]}...; LF bytes (as stored in Git): {variants['LF'][:16]}...; "
                f"CRLF bytes: {variants['CRLF'][:16]}...")
        if match:
            note = f"the quoted hash is the file's SHA-256 with {match[0]} line endings; " + note
        out.append(row("Ridge models/pooled_surface.json = decision_case.md hash", quoted.group(1)[:16] + "...",
                       variants[match[0]][:16] + "..." if match else on_disk[:16] + "...", "exact (LF or CRLF)",
                       "PASS" if match else "FAIL", note))
    encoder = rec["enc_spec"]["weights_sha256"]
    out.append(equal("Encoder hash: models/encoder_m4.json = final_test_confirmation.json",
                     rec["enc_final"]["model_sha256"], encoder))
    out.append(equal("Encoder hash: timing_with_encoder.json", find_key(rec["timing_encoder"], "weights_sha256"),
                     encoder))
    in_readme = set(re.findall(r"\b[0-9a-f]{64}\b", rec["readme"]))
    out.append(equal("Every SHA-256 quoted in README.md = encoder hash", {encoder}, in_readme or {"none found"}))
    m4_quote = re.search(r"model\.safetensors` \(568 MB, kept outside git\), SHA-256 `([0-9a-f]{64})`", rec["decision"])
    out.append(equal("Encoder hash quoted in docs/decision_case.md", m4_quote.group(1) if m4_quote else "not found",
                     encoder))
    return out


def find_key(value, key):
    if isinstance(value, dict):
        if key in value:
            return value[key]
        for item in value.values():
            found = find_key(item, key)
            if found is not None:
                return found
    return None


# ---------- 6. README against the records ----------

NUMBER = r"[+\-−]?\d+\.\d+"


def quoted_numbers(text):
    """Numbers as written, with their number of decimals."""
    return [(float(n.replace("−", "-")), len(n.split(".")[1])) for n in re.findall(NUMBER, text)]


def matches(quote, decimals, recorded):
    return abs(quote - recorded) <= 0.5 * 10 ** -decimals + 0.00005 + EPS


def triple(result):
    return [result["mean"], result["low"], result["high"]]


def doc_check(check, text, recorded, readme):
    """text: the exact words looked for in README.md; recorded: the numbers they should quote, in order."""
    # A table row is read on its own line; a sentence may wrap, so prose is read with line breaks removed.
    source = readme.splitlines() if text.startswith("|") else [" ".join(readme.split())]
    line = next((line for line in source if text in line), None)
    if line is None:
        return row(check, "quote not found in README.md", " ".join(f"{v:.4f}" for v in recorded), "-", "FAIL",
                   f"looked for: {text!r}")
    found = quoted_numbers(line[line.index(text):])[:len(recorded)]
    ok = len(found) == len(recorded) and all(matches(q, d, r) for (q, d), r in zip(found, recorded))
    return row(check, " ".join(f"{v:.4f}" for v in recorded), " ".join(f"{q:.{d}f}" for q, d in found),
               "printed precision", "PASS" if ok else "FAIL", f"README.md: {text!r}")


def readme_checks(rec):
    readme, dev, final = rec["readme"], rec["dev"], rec["final"]
    ds, dd, fs, fd = dev["spearman"], dev["differences"], final["spearman"], final["differences"]
    enc, conf = rec["enc_dev"], rec["enc_final"]
    checks = [
        ("Results table: B0 row", "| B0, paper length only |", triple(ds["B0 length only"]["all"]) + triple(fs["B0 length only"]["all"])),
        ("Results table: M1 row", "| M1, ridge on 15 surface features |", triple(ds["M1 pooled"]["all"]) + triple(fs["M1"]["all"])),
        ("Results table: M2 row", "| M2, ridge on MiniLM embeddings and features |", triple(ds["M2 pooled"]["all"])),
        ("Results table: M3 row", "| M3, M1 and MiniLM averaged by rank |", triple(ds["M3 pooled"]["all"]) + triple(fs["M3"]["all"])),
        ("Results table: model minus length", "| Model minus length |",
         triple(dd["R1 M1 pooled - B0"]["all"]) + triple(fd["M3 - B0"]["all"])),
        ("Results table: M3 minus M1", "| M3 minus M1 |", triple(dd["R3 M3 pooled - M1 pooled"]["all"]) + triple(fd["M3 - M1"]["all"])),
        ("R2 pooled minus same year", "Pooled minus same-year-only is", triple(dd["R2 M1 pooled - M1 same year only"]["all"])),
        ("R3 M2 minus M1", "M2 failed (", triple(dd["R3 M2 pooled - M1 pooled"]["all"])),
        ("R4 centred minus z", "No difference (", triple(dd["R4 M1 centred target - M1 z target"]["all"])),
        ("Across years: other year minus length", "M1 trained only on the other year still beats length by",
         triple(dd["M1 other year only - B0"]["all"]) + [ds["M1 other year only"]["all"]["mean"], ds["M1 same year only"]["all"]["mean"]]),
        ("Encoder development accuracy", "- **More accurate:** mean Spearman",
         triple(enc["spearman"]["M4"]["all"]) + triple(enc["spearman"]["M5"]["all"])),
        ("Encoder development: ridge and M4 - M1", "against 0.582",
         triple(enc["spearman"]["M1"]["all"]) + triple(enc["differences"]["M4 - M1"]["all"])),
        ("Encoder final-test check", "final-test committee-years (271 papers):",
         triple(conf["spearman"]["M4"]["all"]) + triple(conf["spearman"]["M1"]["all"])),
        ("Encoder final-test paired difference", "ridge, a paired difference of", triple(conf["differences"]["M4 - M1"]["all"])),
    ]
    out = [doc_check(name, text, values, readme) for name, text, values in checks]
    header = next((line for line in readme.splitlines() if line.startswith("| | Development (")), "")
    counts = re.findall(r"\d[\d,]*", header)
    expected = [str(dev["papers"]), str(dev["committee_years"]), str(dev["families"]), str(final["test_papers"]),
                str(final["spearman"]["M1"]["all"]["committee_years"]), str(final["spearman"]["M1"]["all"]["families"])]
    out.append(equal("Results table header: papers, committee-years, families", " ".join(expected),
                     " ".join(c.replace(",", "") for c in counts) or "header not found"))
    return out


# ---------- the table ----------

GROUPS = [("1. Development comparison", development_checks), ("2. Final test", final_checks),
          ("3. Fine-tuned encoder (M4)", encoder_checks), ("4. Split integrity", split_checks),
          ("5. Model identity", identity_checks), ("6. README against the records (the recomputed column holds the numbers README.md quotes)", readme_checks)]


def run_checks(rec=None):
    rec = rec or load_records()
    return [(title, function(rec)) for title, function in GROUPS]


def print_table(results):
    widths = dict(check=62, recorded=33, recomputed=33, tolerance=18)
    for title, rows_ in results:
        print(f"\n{title}")
        print("  " + " | ".join(name.ljust(width) for name, width in widths.items()) + " | status")
        for r in rows_:
            print("  " + " | ".join(str(r[name])[:width].ljust(width) for name, width in widths.items())
                  + f" | {r['status']}")
            for name in ("recorded", "recomputed"):
                if len(str(r[name])) > widths[name]:
                    print(f"      {name}: {r[name]}")
            if r["note"]:
                print(f"      note: {r['note']}")


def main():
    results = run_checks()
    print("Recorded results re-derived from the committed records (no model is run, no paper is read).")
    print_table(results)
    statuses = [r["status"] for _, rows_ in results for r in rows_]
    failed = statuses.count("FAIL")
    print(f"\n{statuses.count('PASS')} passed, {failed} failed, {statuses.count('DERIVED')} derived, "
          f"{statuses.count('INFO')} not recomputable.")
    print("Tolerances: 1e-4 for means and intervals of 4-decimal values, 1.5e-4 for paired differences of two "
          "4-decimal values, 1e-4 for the encoder's final-test M4 - M1 (M1 was already rounded when it was "
          "computed). Quotes match at their printed precision. See this file's docstring for the reasons.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
