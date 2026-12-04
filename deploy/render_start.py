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
import shutil
import sys
import time
import urllib.request
from pathlib import Path

REPO = os.environ.get("PAPERRANKER_HF_REPO", "marczeenny/paperranker-encoder")
FILES = ["config.json", "spm.model", "tokenizer_config.json", "model.safetensors"]
FOLDER = Path.home() / "encoder"


def fetch():
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        print("render_start: HF_TOKEN is not set; the API will rank with the ridge", flush=True)
        return
    FOLDER.mkdir(parents=True, exist_ok=True)
    try:
        for name in FILES:
            started = time.monotonic()
            print(f"render_start: downloading {name} from {REPO}", flush=True)
            request = urllib.request.Request(f"https://huggingface.co/{REPO}/resolve/main/{name}",
                                             headers={"Authorization": f"Bearer {token}"})
            part = FOLDER / f"{name}.part"
            with urllib.request.urlopen(request, timeout=60) as response, open(part, "wb") as out:
                shutil.copyfileobj(response, out, 1 << 20)
            part.replace(FOLDER / name)
            print(f"render_start: {name} done, {(FOLDER / name).stat().st_size:,} bytes in "
                  f"{time.monotonic() - started:.0f} s", flush=True)
    except Exception as error:  # any failure leaves the ridge in charge, with the reason on /health
        print(f"render_start: could not download the encoder from {REPO}: {error}", flush=True)


if __name__ == "__main__":
    print("render_start: starting", flush=True)
    fetch()
    os.environ["PAPERRANKER_ENCODER"] = str(FOLDER)
    port = os.environ.get("PORT", "10000")
    os.execvp(sys.executable, [sys.executable, "-m", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", port,
                               "--no-access-log"])
