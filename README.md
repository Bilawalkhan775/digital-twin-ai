# Digital Twin AI

An AI-powered professional portfolio assistant that lets recruiters and collaborators explore Muhammad Bilawal Khan's skills, experience and projects through a conversational interface.

[Portfolio](https://bilawalkhan775.github.io/) · [LinkedIn](https://www.linkedin.com/in/muhammad-bilawal-khan-ba7653376/) · [Previously hosted frontend](https://digital-twin-ai-3gv.pages.dev/) · [Architecture](docs/architecture.md) · [Setup guide](docs/setup.md)

> Project status: source implementation under active development. The original Oracle Cloud backend is no longer hosted; the hosted frontend may not have a working API. A replacement host has not yet been selected. Voice conversation is planned, not implemented.

## About the developer

Muhammad Bilawal Khan is an ERP Developer and Project Coordinator at Top Tier Ventures (October 2026–present, owner-confirmed December 2026). His public professional scope includes Odoo 18 ERP development and QA, alongside prior backend, mobile, web and independent AI projects. The assistant’s knowledge base intentionally excludes private client and company details.

## Why this project exists

A conventional portfolio presents static information. Digital Twin AI combines a public professional knowledge base with conversational retrieval so visitors can ask specific questions about technical experience, projects and skills. It is designed to stay within that scope instead of behaving as a general-purpose assistant.

## Key capabilities

| Capability | Implementation |
| --- | --- |
| Conversational portfolio | React interface backed by FastAPI and Markdown knowledge |
| Hybrid retrieval | BM25 lexical search and ChromaDB vector similarity |
| Retrieval quality | Reciprocal Rank Fusion and cross-encoder reranking |
| Multi-provider resilience | Groq, Gemini and OpenRouter with per-conversation provider preference and automatic fallback |
| Session memory | Upstash Redis with atomic turn writes, bounded recent history and a 24-hour message expiration |
| Conversation access | Signed, expiring bearer tokens for chat continuity and history |
| Scope guard | Deterministic request filtering before web and CLI retrieval and generation |
| Request quotas | Per-worker sliding-window limits on chat and history requests |
| Source transparency | Retrieved knowledge section and file metadata returned with answers and retained in new conversation history |

These mechanisms improve relevance and reliability; they do not guarantee that generated answers are factual or that prompt injection is impossible. Separate claim extraction and answer-verification experiments are included but are **not** invoked by the current answer-generation path.

## Architecture

```mermaid
flowchart TD
    UI["React + Vite"] --> API["FastAPI"]
    API --> Guard["Request scope guard"]
    Guard -->|Allowed| Gen["Answer generation"]
    Guard -->|Blocked| API
    Gen --> RAG["Hybrid retrieval"]
    KB["Markdown knowledge"] --> Index["Offline ingestion and embeddings"]
    Index --> Chroma["ChromaDB"]
    Chroma --> RAG
    RAG --> Rank["BM25 + vector search<br/>RRF + cross-encoder"]
    Rank --> Gen
    Gen <-->|History| Redis["Upstash Redis"]
    Gen --> Router["Provider router"]
    Router --> Groq["Groq"]
    Router --> Gemini["Gemini"]
    Router --> OpenRouter["OpenRouter"]
    Router --> Gen
    Gen --> API
    API <-->|Session storage| Redis
    API --> UI
```

See [architecture details](docs/architecture.md) for retrieval, memory and failover behavior.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, Vite, React Markdown |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Retrieval | ChromaDB, Sentence Transformers, rank-bm25, NumPy |
| LLMs | Groq SDK, Google Gen AI SDK, OpenRouter HTTP API |
| Session storage | Upstash Redis REST API |
| Validation | Python unittest, manual integration and evaluation scripts |

## Run locally with Docker

With Docker Desktop / Compose v2, configure a local `.env` using `.env.example`, then run:

```bash
docker compose up --build --wait --wait-timeout 600
```

Open http://localhost:5173 (API readiness: http://localhost:8000/api/health). The first start downloads CPU retrieval models and builds the index. See the [Docker and CI guide](docs/docker.md) for details, health checks, and native Windows PowerShell instructions. The existing native setup is still supported.

For an optional manual cloud deployment and secret-free image publication, see [Google Cloud Run deployment](docs/cloud-run.md).

## Run locally without Docker

You need Python and a virtual environment, a Node.js version compatible with the pinned frontend dependencies, npm, an Upstash Redis database, and at least one supported LLM provider API key. An initial model download and local disk space for the vector store are also required.

From a terminal:

```bash
git clone https://github.com/Bilawalkhan775/digital-twin-ai.git
cd digital-twin-ai
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1` and use `Copy-Item .env.example .env` instead of `cp`.

Fill in the backend `.env` using your own credentials. Generate a strong conversation-signing secret locally:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy its output into `CONVERSATION_SECRET`. Do not commit it or your provider/Redis credentials.

Build the knowledge index before the first launch:

```bash
python -m rag.vector_store
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```bash
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

Open the Vite URL displayed in the terminal (normally http://localhost:5173). API documentation is available at http://127.0.0.1:8000/docs when the backend is running.

See the [complete setup guide](docs/setup.md) for configuration, API checks, troubleshooting and test limitations. Clean installation and end-to-end execution should be verified in your environment; this documentation does not claim that all dependency versions or external providers are currently available.

## Repository layout

```text
digital-twin-ai/
├── api.py                 # FastAPI endpoints
├── core/                  # Configuration, tokens, history and rate limiting
├── main.py                # Answer generation and terminal chat
├── llm_firewall.py        # Deterministic request scope guard
├── llm_router.py          # Provider selection and fallback
├── memory.py              # Redis session storage
├── rag/                   # Retrieval, ingestion and evaluation
├── experiments/           # Standalone RAG demonstrations
├── knowledge/             # Professional Markdown knowledge
├── frontend/              # React application
├── tests/                 # Unit tests and integration/evaluation scripts
├── scripts/               # Container startup
├── Dockerfile             # CPU-only backend image
├── compose.yaml           # Local backend and frontend stack
├── .github/workflows/     # Automated CI checks
├── docs/                  # Technical documentation
├── .env.example           # Backend configuration template
└── requirements.txt       # Python dependency snapshot
```

## Testing

The firewall and core reliability tests do not require credentials or model downloads:

```bash
python -m pip install -r requirements-test.txt
python -m unittest tests.test_llm_firewall tests.test_core_reliability tests.test_api_contract tests.test_memory_lua tests.test_container_start -v
python -m compileall -q api.py main.py memory.py llm_router.py llm_firewall.py rag tests
```

The remaining test modules include live provider calls, Redis operations and retrieval/evaluation scripts. Do **not** run unrestricted test discovery against production credentials. See [testing notes](docs/setup.md#testing) for details.

For the frontend:

```bash
cd frontend
npm ci
npm run lint
npm test
npm run build
```

## Security and privacy

- Use public, consented professional knowledge only. Markdown files in this repository are public.
- Chat messages and retrieved context may be sent to the selected third-party LLM provider; session messages are stored via Upstash Redis.
- Never commit `.env` files, API keys, signing secrets or generated vector indexes.
- Conversation tokens protect access to a session but are not user authentication.
- Chat and history have process-local request quotas; production still needs shared gateway/distributed rate limits across workers, HTTPS, monitoring and a data retention review.

## Roadmap

- Expand automated regression and integration test coverage.
- Validate the container setup on the eventual replacement hosting platform.
- Add distributed request quotas and stronger session protections.
- Evaluate optional answer verification in the live generation flow.
- Implement and test voice interaction.

## Author

Muhammad Bilawal Khan — software engineer focused on backend systems, ERP, AI integration and business automation.

[GitHub](https://github.com/Bilawalkhan775) · [LinkedIn](https://www.linkedin.com/in/muhammad-bilawal-khan-ba7653376/)

No license file is currently supplied.
