# Docker development and portable deployment

The earlier Oracle Cloud VM is no longer available. This setup is independent of a hosting vendor. It does not deploy anything publicly or require changing the existing local Python virtual environment.

## Local development (Windows PowerShell or Linux)

Prerequisites: Docker Desktop with Linux containers (or Docker Engine + Compose v2), an existing Upstash REST database, at least one LLM provider key, and the backend configuration described in [setup.md](setup.md). Allow several GB of disk space and sufficient memory for both retrieval models and the CPU-only Python stack.

From the repository root, create `.env` from `.env.example` **only if it does not already exist**, and configure it as described in the setup guide. Never commit it. Stop any native development servers using ports 8000 or 5173 first.

```powershell
docker compose version
docker compose config --quiet
docker compose up --build --wait --wait-timeout 600
docker compose ps
Invoke-RestMethod http://localhost:8000/api/health
```

Open http://localhost:5173 and ask a professional question. Check sources, send a follow-up, and reload to verify history. The frontend makes requests to the backend on http://localhost:8000. The two published ports are bound to the host's loopback address only.

On the first start, the backend needs internet access to download the embedding and reranking models and construct its vector index. The readiness check waits for the initialized RAG service. If the first startup takes longer than the wait timeout, use `docker compose logs -f backend` and `docker compose ps` to inspect progress.

```powershell
docker compose logs -f backend
docker compose down
```

Named volumes retain the Hugging Face cache and generated Chroma data between container restarts. The index is rebuilt on each startup from Markdown bundled in the image, so a rebuilt image picks up knowledge changes. Only one backend instance may use this local index volume. The containers do not use the host's existing Chroma directory or Python virtual environment. Redis conversation state remains in Upstash. `docker compose down --volumes` removes the local cache and index; use it only if you intend to reset those generated files.

## Standalone backend

```powershell
docker build -t digital-twin-backend .
docker run --rm --env-file .env -e PORT=8000 -p 127.0.0.1:8000:8000 digital-twin-backend
```

The Linux backend image installs CPU-only PyTorch, runs under a non-root user, and listens on the configurable `PORT` (default 8000, 1024–65535). Configure environment variables through the selected hosting platform's secret management; do not pass credentials as build arguments. A host must support the image's Linux/AMD64 dependency stack, sufficient disk/RAM, and outbound access to the model repository, Redis and chosen LLM APIs. Persistent cache storage is optional but avoids repeated downloads on cold starts.

For a separate frontend build, set the public `VITE_API_BASE_URL` to the HTTPS backend origin, and set backend `FRONTEND_ORIGINS` to the exact frontend HTTPS origin. The Compose frontend build specifically targets localhost. For public use, configure HTTPS, trusted proxy identity, and hosting-specific network settings. The container defaults to not trusting forwarded client headers and one worker because rate quotas are process-local; behind a shared proxy, client quotas may be shared until trusted proxy handling is configured. The health endpoint confirms RAG readiness, not the availability of external Redis or LLM services.

## Continuous integration

GitHub Actions runs explicitly named offline unit/contract tests (including fake Redis/Lua and startup tests), frontend lint/build, and a secret-free Docker Compose build and readiness smoke test. The container job downloads public retrieval models but does not call live LLM providers or access Upstash. It does not publish images or deploy a live service. The existing Windows `requirements.txt` snapshot remains unchanged; the container and test requirements pin their direct dependencies to compatible project versions, not every transitive package. Full chat/failover testing still requires your own development credentials.
