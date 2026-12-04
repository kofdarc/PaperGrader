"""Start the PaperRanker API on Render with the fine-tuned encoder (M4).

The weights are not in the repository or the image. At start this downloads them, with the pinned tokenizer
files, from a private Hugging Face model repo (HF_TOKEN, a read token, set as a secret on the service) into
the container's home folder, points encoder_rank at that folder and starts uvicorn on Render's $PORT.
If the token is missing or the download fails, the API still starts and ranks with the ridge (M1); /health
says why. encoder_rank checks the weights' SHA-256 against models/encoder_m4.json either way.

Environment:  HF_TOKEN (required for M4), PAPERRANKER_HF_REPO (default marczeenny/paperranker-encoder),
              PORT (set by Render, default 10000)
"""

import os
import sys
from pathlib import Path

REPO = os.environ.get("PAPERRANKER_HF_REPO", "marczeenny/paperranker-encoder")
FILES = ["model.safetensors", "config.json", "spm.model", "tokenizer_config.json"]
FOLDER = Path.home() / "encoder"


def fetch():
    if not os.environ.get("HF_TOKEN"):
        print("render_start: HF_TOKEN is not set; the API will rank with the ridge", flush=True)
        return
    try:
        from huggingface_hub import snapshot_download
        snapshot_download(REPO, allow_patterns=FILES, local_dir=FOLDER)
        print(f"render_start: downloaded the encoder from {REPO}", flush=True)
    except Exception as error:  # any failure leaves the ridge in charge, with the reason on /health
        print(f"render_start: could not download the encoder from {REPO}: {error}", flush=True)


if __name__ == "__main__":
    fetch()
    os.environ["PAPERRANKER_ENCODER"] = str(FOLDER)
    port = os.environ.get("PORT", "10000")
    os.execvp(sys.executable, [sys.executable, "-m", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", port,
                               "--no-access-log"])
