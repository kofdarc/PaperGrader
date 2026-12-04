"""Start PaperRanker's grading page on Render with the fine-tuned encoder (M4).

The weights are not in the repository or the image. At start this downloads them, with the pinned tokenizer
files, from a private Hugging Face model repo (HF_TOKEN, a read token, set as a secret on the service) into
the container's home folder and points encoder_rank at that folder. render_ui.py calls fetch() after it has
opened Render's port, so a slow download never fails the deploy. If the token is missing or the download fails,
the page ranks with the ridge (M1) and says why. encoder_rank checks the weights' SHA-256 against models/encoder_m4.json either way.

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
ATTEMPTS = 3


def fetch():
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        print("render_start: HF_TOKEN is not set; the page will rank with the ridge", flush=True)
        return
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        for attempt in range(1, ATTEMPTS + 1):
            started = time.monotonic()
            print(f"render_start: downloading {name} from {REPO} (attempt {attempt})", flush=True)
            request = urllib.request.Request(f"https://huggingface.co/{REPO}/resolve/main/{name}",
                                             headers={"Authorization": f"Bearer {token}"})
            part = FOLDER / f"{name}.part"
            try:
                with urllib.request.urlopen(request, timeout=60) as response, open(part, "wb") as out:
                    shutil.copyfileobj(response, out, 1 << 20)
            except Exception as error:  # after the last attempt the ridge ranks, with the reason on the page
                print(f"render_start: {name} failed: {error}", flush=True)
                continue
            part.replace(FOLDER / name)
            print(f"render_start: {name} done, {(FOLDER / name).stat().st_size:,} bytes in "
                  f"{time.monotonic() - started:.0f} s", flush=True)
            break
        else:
            print(f"render_start: could not download the encoder from {REPO}", flush=True)
            return


if __name__ == "__main__":
    os.execvp(sys.executable, [sys.executable, "render_ui.py"])
