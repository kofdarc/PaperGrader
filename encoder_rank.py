"""Which model ranks a committee: the fine-tuned text encoder (M4) when its tested weights are here, else the
ridge (M1).

The encoder is used only when all of these hold; otherwise the tool falls back to the ridge, exactly as before,
and says why:
  - the ridge was not asked for (grade.py --ridge, grade_app.py --ridge, or PAPERRANKER_RIDGE_ONLY=1);
  - the weights folder exists (default artifacts/finetune/final; --encoder or PAPERRANKER_ENCODER to change it)
    with model.safetensors and config.json in it, and models/encoder_m4.json can be read;
  - PyTorch, transformers and sentencepiece are installed (looked up without importing them);
  - the pinned tokenizer files are present and match their recorded SHA-256;
  - model.safetensors has the SHA-256 of the file scored on the final test on 28 November 2026
    (docs/runs/2026-11-27-finetuned-encoder/final_test_confirmation.json). A retrained file has a different
    hash and no test behind it, so it is not used.
The model itself is loaded on first use, once per run or per server, so a ridge-only run never imports
PyTorch. If loading or scoring fails, the run falls back to the ridge and the reason is reported.

The encoder predicts the total only. Its raw score is standardised within the committee and multiplied by
one fitted slope (models/encoder_m4.json, written by pooled_finetune.py calibrate from development
out-of-fold scores), so its deviations are in 2026 rubric points like the ridge's, and the likely rank range
and the model-versus-dais flag use the encoder's own typical error. Criterion ranks still come from the
ridge's criterion targets.
"""

import hashlib
import importlib.util
import json
import os
from pathlib import Path

import numpy as np

DEFAULT_FOLDER = "artifacts/finetune/final"
DEFAULT_SPEC = "models/encoder_m4.json"
TOKENIZER_CACHE = "artifacts/models/models--microsoft--deberta-v3-small/snapshots"
# The project was called PaperGrader until 4 December 2026: a PAPERGRADER_* variable still works when
# its PAPERRANKER_* twin is not set. api.py, grade.py and grade_app.py all import this module first.
for _name, _value in list(os.environ.items()):
    if _name.startswith("PAPERGRADER_"):
        os.environ.setdefault("PAPERRANKER_" + _name[len("PAPERGRADER_"):], _value)

ENV_FOLDER = "PAPERRANKER_ENCODER"
ENV_RIDGE = "PAPERRANKER_RIDGE_ONLY"
LIBRARIES = ("torch", "transformers", "sentencepiece")
TOKENIZER_FILES = ("spm.model", "tokenizer_config.json")

ENCODER_SHORT = "M4 fine-tuned encoder"
RIDGE_SHORT = "M1 ridge"
ENCODER_NAME = "M4, the fine-tuned text encoder (microsoft/deberta-v3-small)"
RIDGE_NAME = "M1, the ridge on 15 surface features"


def file_sha256(path, chunk=1 << 22):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        while block := stream.read(chunk):
            digest.update(block)
    return digest.hexdigest()


def missing_libraries():
    """Libraries the encoder needs that are not installed. find_spec looks them up without importing them."""
    return [name for name in LIBRARIES if importlib.util.find_spec(name) is None]


def hit_text(entry, note=""):
    """'94% [84, 100] of development committee-years' from a pooled_awards interval (fractions)."""
    return (f"{entry['mean']:.0%} [{100 * entry['low']:.0f}, {100 * entry['high']:.0f}] of development "
            f"committee-years{note}")


class Ranker:
    """The model that ranks: the encoder (spec set, reason None) or the ridge (reason says why)."""

    def __init__(self, spec=None, folder=None, tokenizer_folder=None, scorer=None, reason=None):
        self.spec, self.folder, self.tokenizer_folder = spec, folder, tokenizer_folder
        self._scorer = scorer
        self.reason = reason
        self.loaded = scorer is not None

    @property
    def uses_encoder(self):
        return self.spec is not None and self.reason is None

    @property
    def short(self):
        return ENCODER_SHORT if self.uses_encoder else RIDGE_SHORT

    @property
    def name(self):
        return ENCODER_NAME if self.uses_encoder else RIDGE_NAME

    def note(self):
        """Empty while the encoder ranks; otherwise why the ridge ranked."""
        return "" if self.uses_encoder or not self.reason else f"fell back to the ridge: {self.reason}"

    def error(self, ridge_error):
        """The typical within-committee error, in points, of the model that ranks."""
        return float(self.spec["typical_error"]["total"]) if self.uses_encoder else ridge_error

    def award_hit(self, ridge_hit):
        """The award reading list's development hit rate for the model that ranks."""
        if not self.uses_encoder:
            return ridge_hit
        entry = self.spec["award_reading_list"]["hit_rate"]
        text = hit_text(entry, " (the encoder's own out-of-fold scores, one repeat of the folds)")
        if entry["low"] < 0.80:
            text += (f"; its lower bound, {100 * entry['low']:.0f}%, is under the 80% that rule R8 required when the "
                     "40% share was fixed for the ridge")
        return text

    def opening(self):
        """The sentence that names the ranking model, for the report and the page."""
        if self.uses_encoder:
            return (f"by {ENCODER_NAME}, the tested weights (SHA-256 {self.spec['weights_sha256'][:12]}...). "
                    f"Criterion ranks come from the ridge (M1); the encoder predicts the total only.")
        if self.reason:
            return f"by {RIDGE_NAME}; the fine-tuned encoder was not used because {self.reason}."
        return f"by {RIDGE_NAME}."

    def describe(self):
        """JSON-ready summary for the API and the page."""
        return dict(ranked_by=self.short, ranking_model=self.name, fallback_reason=None if self.uses_encoder
                    else self.reason, encoder_loaded=bool(self.uses_encoder and self.loaded),
                    encoder_weights_sha256=self.spec["weights_sha256"] if self.uses_encoder else None)

    def fall_back(self, reason):
        """Switch to the ridge for this and later runs, keeping the reason."""
        self.reason, self._scorer, self.loaded = reason, None, False

    def _load(self):
        """Tokenizer and model, once, on the CPU, by pooled_finetune's own functions."""
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
        import torch
        try:  # the weight-loading progress bar is noise in a report or a server window
            from transformers.utils import logging as transformers_logging
            transformers_logging.disable_progress_bar()
        except ImportError:
            pass
        from pooled_finetune import MAX_TOKENS, load_model, load_tokenizer, score, tokenize
        if MAX_TOKENS != self.spec["max_tokens"]:
            raise ValueError(f"token limit {MAX_TOKENS} differs from the recorded {self.spec['max_tokens']}")
        tokenizer = load_tokenizer(self.tokenizer_folder)
        model = load_model(self.folder).to("cpu").eval()
        device = torch.device("cpu")

        def scorer(texts):
            ids, _ = tokenize(tokenizer, texts)
            return score(model, ids, device, tokenizer.pad_token_id)
        return scorer

    def deviations(self, records):
        """Total deviations in 2026 points for one committee's records, or None after falling back.

        Each paper's body text (the four sections, as pooled_finetune.body_text builds it for training) is
        scored one at a time; the scores are standardised within the committee and multiplied by the slope.
        """
        from pooled_finetune import body_text
        try:
            if self._scorer is None:
                self._scorer = self._load()
                self.loaded = True
            raw = np.asarray(self._scorer([body_text(r["sections"]) for r in records]), dtype=float)
            if raw.shape != (len(records),) or not np.isfinite(raw).all():
                raise ValueError("the encoder did not return one finite score per paper")
        except Exception as error:  # any failure: rank with the ridge and say why
            self.fall_back(f"the encoder could not score this committee ({type(error).__name__}: {error})")
            return None
        spread = raw.std()
        z = (raw - raw.mean()) / spread if spread > 1e-12 else np.zeros(len(raw))
        return (float(self.spec["calibration"]["slope_points_per_z"]) * z).tolist()


def choose(folder=None, force_ridge=False, spec_path=DEFAULT_SPEC, scorer=None, tokenizer_folder=None):
    """Decide which model ranks, cheapest checks first. scorer replaces the real model (tests): with it, the
    library and tokenizer checks are skipped, but the folder, calibration file and hash checks still run."""
    if force_ridge or os.environ.get(ENV_RIDGE, "").strip() not in ("", "0"):
        return Ranker(reason="the ridge was asked for (--ridge or PAPERRANKER_RIDGE_ONLY)")
    folder = Path(folder or os.environ.get(ENV_FOLDER) or DEFAULT_FOLDER)
    if not folder.is_dir():
        return Ranker(reason=f"there is no encoder weights folder at {folder.as_posix()}")
    missing = [name for name in ("model.safetensors", "config.json") if not (folder / name).is_file()]
    if missing:
        return Ranker(reason=f"{' and '.join(missing)} {'is' if len(missing) == 1 else 'are'} missing from "
                             f"{folder.as_posix()}")
    try:
        spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
        spec["weights_sha256"], spec["calibration"]["slope_points_per_z"], spec["typical_error"]["total"]
    except (OSError, ValueError, KeyError, TypeError):
        return Ranker(reason=f"the encoder's calibration file {Path(spec_path).as_posix()} is missing or unreadable")
    if scorer is None:
        missing = missing_libraries()
        if missing:
            return Ranker(reason=f"{', '.join(missing)} {'is' if len(missing) == 1 else 'are'} not installed")
        if tokenizer_folder is None:
            here = all((folder / name).is_file() for name in TOKENIZER_FILES)
            tokenizer_folder = folder if here else Path(TOKENIZER_CACHE) / spec.get("encoder_revision", "")
        tokenizer_folder = Path(tokenizer_folder)
        for name in TOKENIZER_FILES:
            path = tokenizer_folder / name
            if not path.is_file():
                return Ranker(reason=f"the tokenizer file {name} is missing from {tokenizer_folder.as_posix()}")
            if file_sha256(path) != spec.get("tokenizer_files", {}).get(name):
                return Ranker(reason=f"the tokenizer file {path.as_posix()} does not match its recorded SHA-256")
    actual = file_sha256(folder / "model.safetensors")
    if actual != spec["weights_sha256"]:
        return Ranker(reason=f"the weight file in {folder.as_posix()} has SHA-256 {actual[:12]}..., not the tested "
                             f"model's {spec['weights_sha256'][:12]}... (a retrained or changed file is not the "
                             "model that was tested)")
    return Ranker(spec=spec, folder=folder, tokenizer_folder=tokenizer_folder, scorer=scorer)
