# Local setup and verification

This guide covers the existing native development workflow. For a container-based setup, see [Docker development and CI](docker.md). The previous Oracle Cloud backend is no longer hosted; public redeployment is a separate step.

## Prerequisites

- Python with virtual environment and pip support. Python 3.12 is a suggested starting environment; compatibility with the pinned dependencies must be verified.
- Node.js and npm compatible with the Vite/ESLint versions in `frontend/package-lock.json`.
- Upstash Redis REST URL and token from a development database.
- An API key for at least one of Groq, Gemini or OpenRouter.
- Internet access for dependency and pretrained model downloads and external services.

## Backend setup

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell equivalents for activation and copying:

```powershell
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
```

Edit `.env` locally. The committed requirements file is a pinned environment snapshot; if a clean install fails, record the Python version, operating system and dependency resolution error rather than silently changing versions.

### Backend configuration

| Variable | Required? | Notes |
| --- | --- | --- |
| `UPSTASH_REDIS_REST_URL` | Yes | Upstash REST HTTPS URL |
| `UPSTASH_REDIS_REST_TOKEN` | Yes | Development database token |
| `CONVERSATION_SECRET` | Yes for web API | Random secret, at least 32 characters; generate below |
| `GROQ_API_KEY` | Provider-dependent | Enable Groq |
| `GEMINI_API_KEY` | Provider-dependent | Enable Gemini |
| `GEMINI_MODEL` | If Gemini enabled | Model supported by your Gemini account |
| `OPENROUTER_API_KEY` | Provider-dependent | Enable OpenRouter |
| `FRONTEND_ORIGINS` | Optional | Comma-separated browser origins; defaults to local Vite origins |
| `GROQ_MODEL` | Optional | Separate evaluator model, not the default router model |
| `SIMULATE_GROQ_FAILURE` | Optional | Development fault injection; default false |
| `HISTORY_MAX_MESSAGES` | Optional | Even count, default 40 (20 turns); recent writes trimmed and reads bounded |
| `HISTORY_CONTEXT_MAX_CHARS` | Optional | Default 24000 characters of complete previous turns sent as model history |
| `CHAT_RATE_LIMIT_PER_MINUTE` | Optional | 12 requests per client per worker |
| `CHAT_GLOBAL_RATE_LIMIT_PER_MINUTE` | Optional | 60 chat requests per worker |
| `HISTORY_RATE_LIMIT_PER_MINUTE` | Optional | 60 requests per client per worker |
| `HISTORY_GLOBAL_RATE_LIMIT_PER_MINUTE` | Optional | 300 history requests per worker |

Generate the signing secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the generated value into your local file. Do not reuse an example value or commit actual credentials. Changing the secret invalidates previously issued conversation tokens.

### Index professional knowledge

Review the public Markdown files under `knowledge/` before indexing. Remove any private data from your local knowledge source and do not publish private knowledge files.

```bash
python -m rag.vector_store
```

The initial run downloads an embedding model and creates `data/chroma/`; startup also loads a cross-encoder. Rebuild the index from the root when knowledge changes, with the application stopped. The rebuild replaces records in the local collection.

### Start the API

```bash
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Check http://127.0.0.1:8000/api/health and the interactive docs at http://127.0.0.1:8000/docs. The health route reports index initialization; it does not validate all external services.

## Frontend setup

In a second terminal from the repository root:

```bash
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

On PowerShell use `Copy-Item .env.example .env.local`. Visit the local Vite URL printed by npm. Check `VITE_API_BASE_URL` if requests are sent to a different backend. If the frontend port changes, update `FRONTEND_ORIGINS` with its actual browser origin and restart FastAPI. Never put secrets in frontend variables.

## API smoke checks

Use a development provider account and Redis instance. These commands send a question to an external LLM and may use quota.

```bash
curl http://127.0.0.1:8000/api/health
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What projects has Bilawal worked on?"}'
```

Expect a nonempty `answer`, `conversation_id`, `access_token`, `provider` and `sources` array. To test restoration, copy the returned access token locally and replace the placeholder:

```bash
curl http://127.0.0.1:8000/api/history \
  -H "Authorization: Bearer YOUR_LOCAL_ACCESS_TOKEN"
```

Never share real session tokens in logs, screenshots or issues. Alternatively, use the interactive API docs to inspect requests and responses.

### Optional terminal interface

Run from the root after indexing:

```bash
python main.py
```

The CLI now uses the same request scope guard as the web API; the HTTP request quota and signed tokens are web-only.

## Testing

Offline checks (no external service calls):

```bash
python -m unittest tests.test_llm_firewall tests.test_core_reliability tests.test_api_contract -v
python -m compileall -q api.py main.py memory.py llm_router.py llm_firewall.py rag tests
```

The repository contains additional integration and evaluation scripts; several require network access, a built index, working credentials and third-party services. Some execute operations at import time (notably `tests/test_groq.py` and `tests/test_memory.py`). Review them individually before execution. Do not use general test discovery or production credentials until these have been isolated.

Frontend validation:

```bash
cd frontend
npm ci
npm run lint
npm test
npm run build
```

Core tests mock Redis and provider calls. Optionally install the local emulator (development-only) and run the Lua execution test:

```bash
python -m pip install 'fakeredis[lua]'
python -m unittest tests.test_memory_lua -v
```

The emulator does not verify the hosted Upstash service; separately verify it with a development database. A successful syntax check or unit test does not establish that the full application or all providers work. Verify startup, chat, session history, source display and provider failover separately. For new conversations, verify that provider and retrieved references also restore on refresh. Older stored messages do not have this metadata and cannot recover it retroactively.

## Common problems

| Symptom | What to check |
| --- | --- |
| Startup says to set a strong secret | Set `CONVERSATION_SECRET` with a random value of at least 32 characters |
| Missing or empty Chroma collection | Build the vector store before launching the API |
| Model loading stalls/fails | Check available disk, memory and access to model downloads |
| Dependency installation fails | Verify Python/Node versions, package availability and platform support |
| Browser reports a CORS error | Match actual frontend URL in `FRONTEND_ORIGINS` |
| Chat/history returns HTTP 429 | Wait for the Retry-After interval; check the per-worker quota and trusted proxy client identity |
| Chat returns HTTP 503 | Check local backend logs, index readiness, Redis access and provider credentials/quotas |
| Conversation returns 401 or 410 | Start a new chat; token or Redis history may have expired |
| Frontend works locally but not after deployment | Check build-time API origin and HTTPS/CORS configuration |

## Deployment notes

A static production frontend can be built using `npm run build`; serve the output in `frontend/dist/`. Configure the backend separately with the generated vector store, model dependencies and private environment variables. Persist the index as needed. Use an HTTPS endpoint, appropriate resource limits and staging validation. The application quota is process-local and resets on worker restart. Configure trusted proxy handling at the serving layer, plus shared rate limiting at the gateway for multiple workers. See [the Docker and CI guide](docker.md) for the portable container setup. Hosting-specific configuration and public deployment remain future work.
