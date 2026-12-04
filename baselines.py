"""Reproducible PaperRanker baselines with committee-held-out evaluation."""

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.linalg import eigh, solve
from scipy.stats import pearsonr, rankdata


TARGETS = [
    "crit1_intro",
    "crit2_national",
    "crit3_international",
    "crit4_resolutions",
    "crit5_format",
    "total",
]
SECTION_NAMES = ["introduction", "national", "international", "resolutions"]
WORD_RE = re.compile(r"\b[^\W_]+(?:['’-][^\W_]+)*\b", re.UNICODE)
SENTENCE_RE = re.compile(r"[.!?]+(?:\s|$)")
URL_RE = re.compile(r"(?:https?://|www\.)", re.I)
TREATY_RE = re.compile(r"\b(?:treaty|treaties|convention|protocol|agreement|resolution\s+\d+)\b", re.I)
UN_RE = re.compile(
    r"\b(?:united nations|u\.?n\.?|unsc|unga|unhrc|unodc|unicef|unesco|who|ilo|imf|world bank)\b",
    re.I,
)
PROPOSAL_RE = re.compile(
    r"\b(?:propos(?:e|es|ed|al)|recommend(?:s|ed|ation)?|urge(?:s|d)?|call(?:s|ed)? upon|"
    r"establish(?:es|ed|ing|ment)?|creat(?:e|es|ed|ing|ion)|implement(?:s|ed|ing|ation)?)\b",
    re.I,
)


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def words(text):
    return WORD_RE.findall(text or "")


def lexical_diversity(tokens):
    """Root type-token ratio, less tied to document length than the raw ratio."""
    if not tokens:
        return 0.0
    return len({token.casefold() for token in tokens}) / math.sqrt(len(tokens))


def extract_features(record):
    sections = record.get("sections") or {}
    body = "\n\n".join(sections.get(name, "") for name in SECTION_NAMES)
    body_words = words(body)
    references = sections.get("references", "") or record.get("references", "") or ""
    result = {}
    for name in SECTION_NAMES:
        section_words = words(sections.get(name, ""))
        result[f"words_{name}"] = len(section_words)
    result.update(
        word_count=len(body_words),
        sentence_count=len(SENTENCE_RE.findall(body)),
        mean_word_length=(sum(map(len, body_words)) / len(body_words)) if body_words else 0.0,
        lexical_diversity=lexical_diversity(body_words),
        digit_count=sum(character.isdigit() for character in body),
        treaty_mentions=len(TREATY_RE.findall(body)),
        un_body_mentions=len(UN_RE.findall(body)),
        proposal_mentions=len(PROPOSAL_RE.findall(sections.get("resolutions", ""))),
        reference_word_count=len(words(references)),
        reference_url_count=len(URL_RE.findall(references)),
        reference_entries=sum(bool(line.strip()) for line in references.splitlines()),
    )
    return result


def balanced_group_folds(groups, n_splits, seed):
    counts = Counter(groups)
    if len(counts) < n_splits:
        raise ValueError(f"Need at least {n_splits} committees; found {len(counts)}")
    rng = np.random.default_rng(seed)
    shuffled = list(counts)
    rng.shuffle(shuffled)
    shuffled.sort(key=counts.get, reverse=True)
    folds = [[] for _ in range(n_splits)]
    sizes = [0] * n_splits
    for group in shuffled:
        choices = [index for index, size in enumerate(sizes) if size == min(sizes)]
        target = int(rng.choice(choices))
        folds[target].append(group)
        sizes[target] += counts[group]
    return folds


def center_by_group(values, groups):
    centered = np.asarray(values, dtype=float).copy()
    for group in sorted(set(groups)):
        mask = np.asarray(groups) == group
        centered[mask] -= centered[mask].mean(axis=0)
    return centered


def fit_ridge(x, y, weights, alpha):
    weights = np.sqrt(np.asarray(weights, dtype=float))
    xw, yw = x * weights[:, None], y * weights
    if alpha > 0 and x.shape[1] > x.shape[0]:
        return xw.T @ solve(xw @ xw.T + np.eye(x.shape[0]) * alpha,
                            yw, assume_a="pos")
    penalty = np.eye(x.shape[1]) * alpha
    return solve(xw.T @ xw + penalty, xw.T @ yw, assume_a="pos")


def standardize(train, test):
    mean, scale = train.mean(axis=0), train.std(axis=0)
    scale[scale < 1e-12] = 1.0
    return (train - mean) / scale, (test - mean) / scale


def spearman(x, y):
    return pearsonr(rankdata(x), rankdata(y)).statistic


def within_committee_permutation_test(rows, truth, prediction, seed, replicates):
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[row["committee"]].append(index)
    eligible = [indices for indices in groups.values() if len(indices) >= 3]

    prepared = []
    for indices in eligible:
        actual = rankdata(truth[indices]).astype(float)
        predicted = rankdata(prediction[indices]).astype(float)
        actual -= actual.mean()
        predicted -= predicted.mean()
        denominator = np.sqrt(np.sum(actual * actual) * np.sum(predicted * predicted))
        if denominator > 1e-12:
            prepared.append((actual, predicted, denominator))
    if not prepared:
        return float("nan"), float("nan"), float("nan"), float("nan")
    observed = float(np.mean([np.sum(actual * predicted) / denominator
                              for actual, predicted, denominator in prepared]))
    if not replicates:
        return observed, float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    null = np.zeros(replicates)
    for actual, predicted, denominator in prepared:
        permutations = np.asarray([rng.permutation(actual) for _ in range(replicates)])
        null += (permutations @ predicted) / denominator
    null /= len(prepared)
    low, high = np.quantile(null, [0.025, 0.975])
    p_value = (1 + sum(value >= observed for value in null)) / (replicates + 1)
    return observed, float(low), float(high), float(p_value)


def metrics_by_committee(rows, truth, prediction, minimum=3):
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[row["committee"]].append(index)
    output = []
    for committee, indices in sorted(groups.items()):
        if len(indices) < minimum:
            continue
        actual, predicted = truth[indices], prediction[indices]
        if np.std(actual) < 1e-12 or np.std(predicted) < 1e-12:
            pearson = spearman_value = float("nan")
        else:
            pearson = pearsonr(actual, predicted).statistic
            spearman_value = spearman(actual, predicted)
        output.append(
            dict(
                committee=committee,
                n_papers=len(indices),
                pearson=pearson,
                spearman=spearman_value,
                rmse=float(np.sqrt(np.mean((actual - predicted) ** 2))),
            )
        )
    return output


def choose_alpha(x, y, weights, groups, candidates, seed):
    unique = sorted(set(groups))
    inner_splits = min(4, len(unique))
    if inner_splits < 2:
        return candidates[0]
    folds = balanced_group_folds(groups, inner_splits, seed)
    losses = {alpha: [] for alpha in candidates}
    group_array = np.asarray(groups)
    for held_groups in folds:
        validation = np.isin(group_array, held_groups)
        training = ~validation
        train_x, validation_x = standardize(x[training], x[validation])
        # Reuse a single eigendecomposition for all penalties in wide models.
        if train_x.shape[1] > 64 and min(candidates) > 0:
            root_weight = np.sqrt(weights[training])
            xw = train_x * root_weight[:, None]
            yw = y[training] * root_weight
            dual = xw.shape[1] > xw.shape[0]
            gram = xw @ xw.T if dual else xw.T @ xw
            eigenvalues, basis = eigh(gram)
            eigenvalues = np.maximum(eigenvalues, 0)
            projection = basis.T @ (yw if dual else xw.T @ yw)
            validation_basis = validation_x @ (xw.T @ basis if dual else basis)
            for alpha in candidates:
                prediction = validation_basis @ (projection / (eigenvalues + alpha))
                losses[alpha].append(np.average((y[validation] - prediction) ** 2,
                                                weights=weights[validation]))
            continue
        for alpha in candidates:
            coefficients = fit_ridge(train_x, y[training], weights[training], alpha)
            loss = np.average((y[validation] - validation_x @ coefficients) ** 2, weights=weights[validation])
            losses[alpha].append(loss)
    return min(candidates, key=lambda alpha: (np.mean(losses[alpha]), alpha))


# Gradient-boosted trees: shallow trees and a slow learning rate suit about 550 training papers.
GBM_DEPTHS = (2, 3)
GBM_ROUNDS = (50, 100, 200, 300)


def fit_gbm(x, y, weights, depth, seed, rounds=max(GBM_ROUNDS)):
    from sklearn.ensemble import GradientBoostingRegressor
    model = GradientBoostingRegressor(learning_rate=0.05, n_estimators=rounds, max_depth=depth,
                                      min_samples_leaf=20, random_state=seed)
    return model.fit(x, y, sample_weight=weights)


def choose_gbm(x, y, weights, groups, seed):
    """Pick tree depth and rounds by inner committee-held-out validation, like choose_alpha.

    One fit per depth scores every round count through staged predictions.
    """
    folds = balanced_group_folds(groups, min(4, len(set(groups))), seed)
    losses = {(depth, rounds): [] for depth in GBM_DEPTHS for rounds in GBM_ROUNDS}
    group_array = np.asarray(groups)
    for held_groups in folds:
        validation = np.isin(group_array, held_groups)
        for depth in GBM_DEPTHS:
            model = fit_gbm(x[~validation], y[~validation], weights[~validation], depth, seed)
            for rounds, prediction in enumerate(model.staged_predict(x[validation]), start=1):
                if rounds in GBM_ROUNDS:
                    losses[(depth, rounds)].append(np.average((y[validation] - prediction) ** 2,
                                                              weights=weights[validation]))
    return min(losses, key=lambda key: (np.mean(losses[key]), key))


def special_predictions(model, train_x, test_x, y_train, weights, groups, alphas, seed):
    """Proposal baselines that are not one ridge per criterion."""
    if model == "handcrafted_gbm":
        predictions, chosen = [], []
        for target_index in range(len(TARGETS)):
            depth, rounds = choose_gbm(train_x, y_train[:, target_index], weights, groups, seed + target_index)
            fitted = fit_gbm(train_x, y_train[:, target_index], weights, depth, seed + target_index, rounds)
            predictions.append(fitted.predict(test_x))
            chosen.append(f"depth{depth}_rounds{rounds}")
        return np.asarray(predictions).T, chosen
    # total_reused: one ridge for the total; each criterion gets it, rescaled on the training papers.
    total = TARGETS.index("total")
    alpha = choose_alpha(train_x, y_train[:, total], weights, groups, alphas, seed + total)
    coefficients = fit_ridge(train_x, y_train[:, total], weights, alpha)
    fitted = train_x @ coefficients
    slopes = [np.sum(weights * fitted * y_train[:, i]) / max(np.sum(weights * fitted ** 2), 1e-12)
              for i in range(len(TARGETS))]
    return np.column_stack([slope * (test_x @ coefficients) for slope in slopes]), [alpha] * len(TARGETS)


SPECIAL_MODELS = ["handcrafted_gbm", "total_reused"]


def bootstrap_interval(values_by_committee, seed, replicates=2000):
    values = np.asarray([value for value in values_by_committee if np.isfinite(value)], dtype=float)
    if not len(values):
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    samples = rng.choice(values, size=(replicates, len(values)), replace=True).mean(axis=1)
    return tuple(np.quantile(samples, [0.025, 0.975]))


def write_csv(path, rows, fields):
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def paired_slm_metrics(metric_rows, seed):
    grouped = defaultdict(dict)
    for row in metric_rows:
        if row["model"] in ("handcrafted", "slm_features", "handcrafted_slm"):
            key = (row["target"], row["committee"], row["repeat"], row["fold"])
            grouped[key][row["model"]] = row
    differences = defaultdict(lambda: defaultdict(list))
    for (target, committee, _, _), models in grouped.items():
        baseline = models["handcrafted"]
        for model in ("slm_features", "handcrafted_slm"):
            for metric in ("spearman", "rmse"):
                delta = models[model][metric] - baseline[metric]
                if np.isfinite(delta):
                    differences[target, model, metric][committee].append(delta)
    results = []
    for target, model, metric in sorted(differences):
        changes = [np.mean(deltas) for deltas in differences[target, model, metric].values()]
        low, high = bootstrap_interval(changes, seed) if len(changes) >= 2 else (float("nan"),) * 2
        results.append(dict(target=target, model=model, metric=metric, committees=len(changes),
                            delta=np.mean(changes), low=low, high=high))
    return results


def padding_rank_changes(scores, shifts, committees):
    """Rank each changed paper against unchanged peers. Re-centering adds a common offset."""
    changes = []
    for committee in sorted(set(committees)):
        mask = committees == committee
        if mask.sum() < 3:
            continue
        clean = scores[mask]
        peers = ~np.eye(len(clean), dtype=bool)
        before = 1 + ((clean[None, :] > clean[:, None]) & peers).sum(axis=1)
        after = 1 + ((clean[None, :] > (clean + shifts[mask])[:, None]) & peers).sum(axis=1)
        changes.append(dict(committee=committee, papers=len(clean),
                            mean_percentile_gain=100 * (before - after).mean() / (len(clean) - 1),
                            mean_absolute_percentile_move=100 * np.abs(before - after).mean() / (len(clean) - 1),
                            entered_top3=int(((before > 3) & (after <= 3)).sum())))
    return changes


def own_section_features(embedding_names, metadata, handcrafted):
    """Map each content target to its actual section block in the artifact."""
    sections = metadata.get("sections", [])
    dimension = metadata.get("dimension", 0)
    if (set(sections) != set(SECTION_NAMES) or len(sections) != 4
            or not isinstance(dimension, int) or dimension < 1
            or len(embedding_names) != len(sections) * dimension):
        raise ValueError("Section-specific evaluation requires four valid section blocks")
    mapped = {}
    for target, section in zip(TARGETS[:4], SECTION_NAMES):
        start = sections.index(section) * dimension
        mapped[target] = embedding_names[start:start + dimension]
    return {"own_section_embeddings": mapped,
            "own_section_embeddings_handcrafted": {
                target: handcrafted + names for target, names in mapped.items()}}


def run(args):
    if args.repeats < 1 or args.folds < 2 or args.permutations < 0:
        raise ValueError("Need positive repeats, at least two folds, and nonnegative permutations")
    input_bytes = Path(args.input).read_bytes()
    records = [json.loads(line) for line in input_bytes.decode("utf-8").splitlines() if line.strip()]
    total_records = len(records)
    if args.eligibility == "reviewed":
        records = [record for record in records if record.get("training_ready")]
    elif args.eligibility == "section-cleared":
        # Keep the automatic validation decision aligned with the reviewer's queue.
        # Importing here avoids making feature extraction depend on the web app.
        from review_app import manual_check_reasons
        records = [record for record in records if not manual_check_reasons(record)]
    if not records:
        raise ValueError("No eligible papers for the selected eligibility mode.")
    committees = [record["committee"] for record in records]
    if len(set(committees)) < args.folds:
        raise ValueError(f"Only {len(set(committees))} eligible committees; reduce --folds or review more papers.")

    feature_rows = [extract_features(record) for record in records]
    all_feature_names = list(feature_rows[0])
    feature_sets = {
        "committee_mean": [],
        "length": ["word_count"],
        "handcrafted": all_feature_names,
    }
    if not getattr(args, "skip_proposal_baselines", False):
        feature_sets.update({model: all_feature_names for model in SPECIAL_MODELS})
    x_all = np.asarray([[row[name] for name in all_feature_names] for row in feature_rows], dtype=float)
    slm_path = getattr(args, "slm_features", None)
    padding_deltas = None
    if slm_path:
        from slm_features import FEATURES, load_features, padded_resolutions
        values, padded = load_features(slm_path, records)
        x_all = np.column_stack([x_all, values])
        all_feature_names = all_feature_names + FEATURES
        feature_sets["slm_features"] = FEATURES
        feature_sets["handcrafted_slm"] = all_feature_names
        if padded is not None:
            changed_counts = [list(extract_features(dict(
                r, sections=dict(r["sections"], resolutions=padded_resolutions(r)))).values()) for r in records]
            changed = x_all.copy()
            changed[:, :len(feature_rows[0])] = changed_counts
            changed[:, all_feature_names.index("slm_actionable_recommendation")] = padded
            padding_deltas = changed - x_all
    if getattr(args, "citations", None):
        from citations import FEATURES as CITATION_FEATURES, load_citations
        citation_rows = load_citations(args.citations, records)
        x_all = np.column_stack([x_all, [[row[name] for name in CITATION_FEATURES] for row in citation_rows]])
        feature_sets["citations"] = list(CITATION_FEATURES)
        feature_sets["handcrafted_citations"] = all_feature_names + list(CITATION_FEATURES)
        all_feature_names = all_feature_names + list(CITATION_FEATURES)
    embedding_metadata = None
    target_feature_sets = {}
    if getattr(args, "section_specific", False) and not getattr(args, "embeddings", None):
        raise ValueError("--section-specific requires --embeddings")
    if getattr(args, "embeddings", None):
        from embeddings import load_embeddings
        vectors, embedding_metadata = load_embeddings(args.embeddings, records)
        embedding_names = [f"embedding_{i}" for i in range(vectors.shape[1])]
        x_all = np.column_stack([x_all, vectors])
        feature_sets["embeddings"] = embedding_names
        feature_sets["embeddings_handcrafted"] = all_feature_names + embedding_names
        if getattr(args, "section_specific", False):
            target_feature_sets = own_section_features(embedding_names, embedding_metadata,
                                                       all_feature_names)
            for model in target_feature_sets:
                feature_sets[model] = feature_sets[
                    "embeddings_handcrafted" if model.endswith("handcrafted") else "embeddings"]
        all_feature_names = all_feature_names + embedding_names
    x_all = center_by_group(x_all, committees)
    y_all = np.asarray([[record["targets"][target] for target in TARGETS] for record in records], dtype=float)
    y_all = center_by_group(y_all, committees)
    weights = np.asarray([float(record.get("weight", 1.0)) for record in records])
    group_array = np.asarray(committees)
    alphas = [float(value) for value in args.alphas.split(",")]
    if not alphas or not all(np.isfinite(a) and a > 0 for a in alphas):
        raise ValueError("Ridge penalties must be finite and positive")

    predictions = []
    metric_rows = []
    padding_rows = []
    feature_indices = {name: index for index, name in enumerate(all_feature_names)}
    for repeat in range(args.repeats):
        print(f"Evaluation repeat {repeat + 1}/{args.repeats}: {len(records)} papers", flush=True)
        outer_folds = balanced_group_folds(committees, args.folds, args.seed + repeat)
        for fold, held_groups in enumerate(outer_folds):
            test = np.isin(group_array, held_groups)
            train = ~test
            for model, names in feature_sets.items():
                if not names:
                    model_predictions = np.zeros((test.sum(), len(TARGETS)))
                    chosen = [None] * len(TARGETS)
                else:
                    indices = [feature_indices[name] for name in names]
                    train_x, test_x = standardize(x_all[train][:, indices], x_all[test][:, indices])
                    model_predictions, chosen = [], []
                    if model in SPECIAL_MODELS:
                        model_predictions, chosen = special_predictions(
                            model, train_x, test_x, y_all[train], weights[train], group_array[train], alphas,
                            args.seed + 1000 * repeat + 10 * fold)
                    for target_index in range(len(TARGETS) if model not in SPECIAL_MODELS else 0):
                        target = TARGETS[target_index]
                        if model in target_feature_sets:
                            target_names = target_feature_sets[model].get(target)
                            if target_names is None:
                                model_predictions.append(np.full(test.sum(), np.nan))
                                chosen.append(None)
                                continue
                            indices = [feature_indices[name] for name in target_names]
                            train_x, test_x = standardize(x_all[train][:, indices], x_all[test][:, indices])
                        alpha = choose_alpha(
                            train_x,
                            y_all[train, target_index],
                            weights[train],
                            group_array[train],
                            alphas,
                            args.seed + 1000 * repeat + 10 * fold + target_index,
                        )
                        coefficients = fit_ridge(train_x, y_all[train, target_index], weights[train], alpha)
                        prediction = test_x @ coefficients
                        model_predictions.append(prediction)
                        if (padding_deltas is not None and repeat == 0 and target == "total"
                                and model in ("handcrafted", "slm_features", "handcrafted_slm")):
                            scale = x_all[train][:, indices].std(axis=0)
                            scale[scale < 1e-12] = 1.0
                            shifts = padding_deltas[test][:, indices] @ (coefficients / scale)
                            padding_rows.extend(dict(row, model=model) for row in padding_rank_changes(
                                prediction, shifts, group_array[test]))
                        chosen.append(alpha)
                    if model not in SPECIAL_MODELS:
                        model_predictions = np.asarray(model_predictions).T
                test_indices = np.flatnonzero(test)
                for local_index, record_index in enumerate(test_indices):
                    for target_index, target in enumerate(TARGETS):
                        if model in target_feature_sets and target not in target_feature_sets[model]:
                            continue
                        predictions.append(
                            dict(
                                repeat=repeat,
                                fold=fold,
                                model=model,
                                target=target,
                                paper_id=records[record_index]["paper_id"],
                                committee=committees[record_index],
                                actual_centered=y_all[record_index, target_index],
                                predicted_centered=model_predictions[local_index, target_index],
                                alpha=chosen[target_index] if chosen[target_index] is not None else "",
                            )
                        )
                held_rows = [records[index] for index in test_indices]
                for target_index, target in enumerate(TARGETS):
                    if model in target_feature_sets and target not in target_feature_sets[model]:
                        continue
                    for metric in metrics_by_committee(
                        held_rows, y_all[test, target_index], model_predictions[:, target_index]
                    ):
                        metric_rows.append(dict(repeat=repeat, fold=fold, model=model, target=target, **metric))

    summary_rows = []
    grouped = defaultdict(list)
    predicted_by_paper = defaultdict(list)
    for row in predictions:
        predicted_by_paper[(row["model"], row["target"], row["paper_id"])].append(
            float(row["predicted_centered"])
        )
    for row in metric_rows:
        grouped[(row["model"], row["target"], row["committee"])].append(row)
    for model in feature_sets:
        for target_index, target in enumerate(TARGETS):
            if model in target_feature_sets and target not in target_feature_sets[model]:
                continue
            committee_metrics = []
            for committee in sorted(set(committees)):
                rows = grouped.get((model, target, committee), [])
                if rows:
                    averaged = {}
                    for key in ["pearson", "spearman", "rmse"]:
                        values = [row[key] for row in rows if np.isfinite(row[key])]
                        averaged[key] = float(np.mean(values)) if values else float("nan")
                    committee_metrics.append(averaged)
            summary = dict(model=model, target=target, papers=len(records), committees=len(set(committees)),
                           evaluated_committees=len(committee_metrics), repeats=args.repeats,
                           provisional=args.eligibility != "reviewed")
            for metric_name in ["pearson", "spearman", "rmse"]:
                values = [row[metric_name] for row in committee_metrics]
                finite = [value for value in values if np.isfinite(value)]
                summary[f"mean_{metric_name}"] = float(np.mean(finite)) if finite else float("nan")
                low, high = bootstrap_interval(values, args.seed + 100 * target_index + len(summary_rows))
                summary[f"{metric_name}_low"] = low
                summary[f"{metric_name}_high"] = high
            aggregate_prediction = np.asarray([
                np.mean(predicted_by_paper[(model, target, record["paper_id"])]) for record in records
            ])
            observed, null_low, null_high, p_value = within_committee_permutation_test(
                records, y_all[:, target_index], aggregate_prediction,
                args.seed + 10000 * target_index + len(summary_rows), args.permutations,
            )
            summary["aggregate_spearman"] = observed
            summary["permutation_low"] = null_low
            summary["permutation_high"] = null_high
            summary["permutation_p"] = p_value
            summary_rows.append(summary)

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "features.csv", [dict(paper_id=r["paper_id"], committee=r["committee"], **f)
                                         for r, f in zip(records, feature_rows)],
              ["paper_id", "committee"] + list(feature_rows[0]))
    write_csv(output / "predictions.csv", predictions,
              ["repeat", "fold", "model", "target", "paper_id", "committee",
               "actual_centered", "predicted_centered", "alpha"])
    write_csv(output / "committee_metrics.csv", metric_rows,
              ["repeat", "fold", "model", "target", "committee", "n_papers", "pearson", "spearman", "rmse"])
    summary_fields = list(summary_rows[0])
    write_csv(output / "summary.csv", summary_rows, summary_fields)
    if slm_path:
        paired = paired_slm_metrics(metric_rows, args.seed)
        write_csv(output / "slm_comparison.csv", paired,
                  ["target", "model", "metric", "committees", "delta", "low", "high"])
        if padding_rows:
            write_csv(output / "slm_padding.csv", padding_rows,
                      ["model", "committee", "papers", "mean_percentile_gain",
                       "mean_absolute_percentile_move", "entered_top3"])
    metadata = {
        "input": str(Path(args.input)),
        "input_sha256": hashlib.sha256(input_bytes).hexdigest(),
        "eligible_paper_ids_sha256": hashlib.sha256(
            "\n".join(record["paper_id"] for record in records).encode("utf-8")
        ).hexdigest(),
        "output": str(output),
        "papers": len(records),
        "excluded_papers": total_records - len(records),
        "committees": len(set(committees)),
        "eligibility": args.eligibility,
        "reviewed_only": args.eligibility == "reviewed",
        "provisional": args.eligibility != "reviewed",
        "folds": args.folds,
        "repeats": args.repeats,
        "seed": args.seed,
        "alphas": alphas,
        "permutations": args.permutations,
        "feature_sets": feature_sets,
        "target_feature_sets": target_feature_sets,
        "embeddings": embedding_metadata,
        "citations_sha256": (hashlib.sha256(Path(args.citations).read_bytes()).hexdigest()
                             if getattr(args, "citations", None) else None),
        "notes": [
            "Every outer test fold contains whole committees absent from model fitting and alpha selection.",
            "Features and targets are centered within committee; test labels are used only to center evaluation targets and compute metrics.",
            "Section-cleared mode excludes the reviewer's unresolved manual-check queue but includes automatically redacted papers without privacy approval.",
            "Format is included as a diagnostic prediction target; fixed document-format rules remain future work.",
        ],
    }
    if slm_path:
        metadata["slm_features_sha256"] = hashlib.sha256(Path(slm_path).read_bytes()).hexdigest()
    (output / "run.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    totals = [row for row in summary_rows if row["target"] == "total"]
    print(json.dumps(totals, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="artifacts/dataset/candidates.jsonl")
    parser.add_argument("--output", default="artifacts/baselines/section_cleared")
    parser.add_argument("--eligibility", choices=["reviewed", "section-cleared", "all"],
                        default="section-cleared")
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--seed", type=int, default=20261026)
    parser.add_argument("--alphas", default="0.01,0.1,1,10,100,1000")
    parser.add_argument("--permutations", type=int, default=1000)
    parser.add_argument("--embeddings", help="Frozen embedding .npz generated by embeddings.py")
    parser.add_argument("--citations", help="Endnote placement features generated by citations.py")
    parser.add_argument("--slm-features", help="Quote-backed features generated by slm_features.py")
    parser.add_argument("--skip-proposal-baselines", action="store_true",
                        help="Leave out the gradient-boosted and reused-total baselines (faster)")
    parser.add_argument("--section-specific", action="store_true",
                        help="Also test each content criterion's own section, with/without hand-crafted features")
    args = parser.parse_args()
    if args.embeddings:
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1):
            run(args)
    else:
        run(args)


if __name__ == "__main__":
    main()
