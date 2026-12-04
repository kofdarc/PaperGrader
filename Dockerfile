# PaperRanker API: ranks one committee's position papers (api.py).
# Build:  docker build -t paperranker-api .
# Run:    docker run --rm -p 127.0.0.1:8000:8000 paperranker-api
# Built and tested on 3 December 2026 (Docker Engine 29.1.3 in WSL2 Ubuntu 24.04): image 757 MB,
# scripts/docker_smoke.py --build matched docs/expected/nine-seas-assembly_ridge.csv (WORK_LOG.md).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# A complete pinned list, installed without dependency resolution (see the file's header).
COPY requirements-api.txt .
RUN pip install --no-deps -r requirements-api.txt

# Only the code that inference imports, and the trained model. No data, no artifacts:
# without artifacts/format/run.json the API leaves out format points and lists failed checks.
# The image is ridge-only: no PyTorch and no encoder weights, so encoder_rank.py falls back to the ridge
# (M1) and /health says why ("there is no encoder weights folder at artifacts/finetune/final"). To rank
# with the fine-tuned encoder, run the API outside Docker with the weights present (README, Quick start).
COPY api.py grade.py final_model.py baselines.py pooled_eval.py format_rules.py \
     text_pipeline.py sectioning.py paperranker.py review_app.py padding_guard.py encoder_rank.py ./
COPY models/pooled_surface.json models/pooled_surface.json
COPY models/padding_guard.json models/padding_guard.json

RUN useradd --create-home --uid 10001 grader
USER grader

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import sys, urllib.request; sys.exit(urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4).status != 200)"]

# No access log: request lines and client addresses are not recorded, only api.py's counts and timings.
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
