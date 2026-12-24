FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/home/app/.cache/huggingface \
    OMP_NUM_THREADS=2 \
    MKL_NUM_THREADS=2 \
    PORT=8000

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1000 app \
    && useradd --uid 1000 --gid app --create-home app
COPY requirements-api.txt requirements-runtime.txt ./
# Install from the official CPU wheel index, not the default CUDA-enabled Linux package.
RUN python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.14.1 \
    && python -m pip install -r requirements-runtime.txt \
    && python -m pip check \
    && python -c "import torch; assert torch.version.cuda is None, 'CPU torch required'"

COPY --chown=app:app api.py main.py memory.py llm_router.py llm_firewall.py ./
COPY --chown=app:app core/ core/
COPY --chown=app:app rag/ rag/
COPY --chown=app:app knowledge/ knowledge/
COPY --chown=app:app scripts/container_start.py scripts/preload_models.py scripts/
COPY --chown=app:app docs/model-notices.md /app/model-notices/README.md
RUN cp /usr/share/common-licenses/Apache-2.0 /app/model-notices/Apache-2.0 \
    && chown -R app:app /app/model-notices
RUN mkdir -p /app/data/chroma "$HF_HOME" && chown -R app:app /app/data /home/app/.cache

USER app
# Preloading is opt-in; normal local Compose keeps its existing cache volumes.
ARG PRELOAD_MODELS=false
RUN if [ "$PRELOAD_MODELS" = "true" ]; then \
      HF_HUB_DISABLE_IMPLICIT_TOKEN=1 python -m scripts.preload_models; \
    fi
EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=5s --start-period=5m --retries=5 \
    CMD python -c "import json, os, urllib.request; assert json.load(urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8000') + '/api/health', timeout=3))['status'] == 'ready'"
CMD ["python", "-m", "scripts.container_start"]
