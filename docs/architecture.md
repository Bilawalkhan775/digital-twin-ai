# Technical architecture

Digital Twin AI is a scoped professional portfolio assistant. The source currently has two entry points: a FastAPI web service (`api.py`) and a terminal interface (`main.py`).

## Web request lifecycle

1. The React client sends a text message to `POST /api/chat`, optionally including a signed conversation bearer token.
2. FastAPI validates message length and non-empty content. It verifies an existing token or creates a new conversation identifier.
3. The request scope guard (`llm_firewall.py`) filters clearly unrelated tasks and some instruction-override attempts. Blocked requests return a predefined answer without using RAG or an LLM.
4. The generation service loads relevant evidence and previous conversation history.
5. The provider router attempts configured providers, starting with the session's last successful provider when present.
6. The API atomically stores user/assistant messages with bounded assistant provider and source display metadata, then returns the answer, provider, retrieved source metadata and renewed access token. Older history records without that metadata still restore their text. Only role and content are used as conversation context for subsequent LLM calls.

The terminal entry point uses the same request scope guard but does not require HTTP rate limiting or conversation tokens.

## Knowledge ingestion and retrieval

```mermaid
flowchart LR
    MD["knowledge/*.md"] --> Chunk["Section-aware chunks"]
    Chunk --> Embed["Sentence Transformer"]
    Embed --> Store["ChromaDB"]
    Q["Question"] --> BM["BM25 search"]
    Q --> Vec["Vector search"]
    Store --> BM
    Store --> Vec
    BM --> Fusion["Reciprocal Rank Fusion"]
    Vec --> Fusion
    Fusion --> Cross["Cross-encoder reranking"]
    Cross --> Top["Top passages + file/section metadata"]
```

- `rag/ingest.py` discovers Markdown files and creates source-labeled chunks.
- `rag/vector_store.py` rebuilds the persistent ChromaDB collection using `sentence-transformers/all-MiniLM-L6-v2`.
- `rag/retriever.py` combines matched BM25 candidates and embedding similarity via reciprocal rank fusion, then reranks using `cross-encoder/ms-marco-MiniLM-L6-v2`.
- `rag/context.py` formats retrieved text and the professional-scope system prompt.
- `main.py` supplies the top five retrieved results and conversation history to the selected LLM.

The returned source metadata identifies **retrieved passages** in retrieval order, not an independent verification of each generated claim. There are additional claim extraction, answer guard and faithfulness evaluator modules; they are not part of the default generation path. Standalone embedding, hybrid search and reranking demos live in [experiments](../experiments/README.md), with compatibility entry points in rag/.

The vector store is generated locally and excluded from Git. Rebuild it after editing knowledge. Stop the running application before rebuilding so readers do not use inconsistent cached documents while the collection is replaced.

## Provider routing

| Provider | Model selection |
| --- | --- |
| Groq | `openai/gpt-oss-20b` in the current router |
| Gemini | Configured by `GEMINI_MODEL` |
| OpenRouter | `openrouter/free` in the current router |

Default order is Groq → Gemini → OpenRouter. Providers with no API key are skipped. The last successful provider is cached in Redis for the conversation and preferred on subsequent requests. A failed or empty response causes the next configured provider to be attempted. If all providers fail, the web API responds with a service error. Failover depends on each account's accessible models and quotas.

## Session memory and access

- Conversation IDs use UUIDs; stored messages use the `chat:{conversation_id}` Redis key.
- A signed timed token prevents clients from selecting arbitrary conversation IDs without a valid token.
- The history TTL is 24 hours after a stored message; the provider preference has its own 24-hour TTL.
- History requests validate the bearer token and return HTTP 410 for expired/empty sessions.
- Tokens are renewed on successful chat/history responses; the client stores the token locally.
- The storage layer atomically appends a complete turn, trims to the last 40 messages by default, and refreshes TTL using a single Redis Lua operation. Legacy sessions are bounded on read. The prior-message context includes only newest complete turns within the configurable character budget (default 24,000); this budget excludes system and retrieved context.

Chat and history have separate sliding-window limits, checked before provider or Redis calls on accepted endpoint requests. Default chat quotas are 12 per client and 60 per worker per minute; history quotas are 60 and 300 respectively. Rejected requests return HTTP 429 and Retry-After. Client identity comes from the ASGI request, not arbitrary forwarded headers. Per-worker quotas are not shared between processes/replicas; configure a trusted proxy and a shared gateway limiter for production. Concurrent requests to one conversation may still generate using overlapping prior history.

## API surface

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Reports whether RAG initialized; it is not a complete external-service health probe |
| POST | `/api/chat` | Accepts `{"message":"..."}` and optionally an existing bearer token |
| GET | `/api/history` | Restores session messages with a valid bearer token |
| GET | `/docs` | Interactive FastAPI schema |

## Operational considerations

The index, Python dependencies and pretrained model weights must be available at startup. The application's current architecture also depends on Upstash Redis and at least one external provider. Configure HTTPS, restricted frontend origins, resource limits, shared gateway rate limiting, provider budgets and non-production evaluation credentials before exposing it publicly.

The guard is a first-line request filter rather than proof against adversarial input. Use a separate, reviewed public knowledge set and avoid collecting private visitor data in the assistant.
