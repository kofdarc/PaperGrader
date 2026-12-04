# PaperRanker's grading page (grade_app.py) for Render, with the fine-tuned encoder (M4). The same image as ../Dockerfile built with
# WITH_ENCODER=1, except that deploy/render_start.py downloads the weights from a private Hugging Face repo
# at start (HF_TOKEN secret) instead of them being mounted, and uvicorn listens on Render's $PORT.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# A complete pinned list, installed without dependency resolution (see the file's header).
COPY requirements-api.txt .
RUN pip install --no-deps -r requirements-api.txt

# WITH_ENCODER=1 adds what the fine-tuned encoder (M4) needs to run: PyTorch (CPU-only build, no CUDA
# libraries) and the tested versions of the encoder stack, with requirements-api.txt as constraints so
# nothing installed above moves. 2.24 GB instead of 757 MB (built in CI). The weights (568 MB) are not in the
# image: mount the archive's artifacts/ folder at run time (README, "The API").
ARG WITH_ENCODER=1
RUN if [ "$WITH_ENCODER" = "1" ]; then \
        pip install -c requirements-api.txt --extra-index-url https://download.pytorch.org/whl/cpu \
            "torch==2.15.0+cpu" && \
        pip install -c requirements-api.txt transformers==5.24.1 sentencepiece==0.2.3 tokenizers==0.23.3 \
            safetensors==0.8.0 huggingface_hub==2.4.0 protobuf==7.36.2 ; \
    fi

# Only the code that inference imports, and the trained models. No data, no artifacts:
# without artifacts/format/run.json the API leaves out format points and lists failed checks.
# Without the encoder weights (always so in the default image, which has no PyTorch either),
# encoder_rank.py falls back to the ridge (M1) and /health says why. With WITH_ENCODER=1 and the weights
# mounted at /app/artifacts, the API ranks with M4 and /health says so.
COPY api.py grade.py final_model.py baselines.py pooled_eval.py format_rules.py \
     text_pipeline.py sectioning.py paperranker.py review_app.py padding_guard.py encoder_rank.py \
     pooled_finetune.py ./
COPY models/pooled_surface.json models/pooled_surface.json
COPY models/padding_guard.json models/padding_guard.json
COPY models/encoder_m4.json models/encoder_m4.json
COPY grade_app.py ./
COPY grade_ui/ grade_ui/
COPY deploy/render_start.py deploy/render_ui.py ./

RUN useradd --create-home --uid 10001 grader
USER grader

EXPOSE 10000
# The encoder is loaded on the first batch, so the page answers as soon as the server is up.
CMD ["python", "render_start.py"]
