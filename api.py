"""FastAPI HTTP entry point (uvicorn api:app)."""

import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from core.config import load_api_settings
from core.conversation import ConversationTokenError, ConversationTokens
from core.rate_limit import SlidingWindowLimiter
from llm_firewall import inspect_message
from memory import create_conversation, get_history, save_turn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("digital_twin_api")

settings = load_api_settings()
tokens = ConversationTokens(settings.conversation_secret)
chat_limiter = SlidingWindowLimiter(settings.chat_per_client, settings.chat_global)
history_limiter = SlidingWindowLimiter(settings.history_per_client, settings.history_global)
rag_service = None


def create_access_token(conversation_id):
    return tokens.create(conversation_id)


def verify_access_token(authorization):
    try:
        return tokens.verify(authorization)
    except ConversationTokenError as error:
        raise HTTPException(status_code=401, detail=str(error)) from None


def _check_quota(request, limiter):
    # Use ASGI client identity, not untrusted forwarding headers.
    client = request.client.host if request.client else "unknown"
    retry = limiter.retry_after(client)
    if retry is not None:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please try again shortly.",
            headers={"Retry-After": str(retry)},
        )


def check_chat_quota(request: Request):
    _check_quota(request, chat_limiter)


def check_history_quota(request: Request):
    _check_quota(request, history_limiter)


def generate_answer(question, conversation_id, rag):
    # Delay model and provider imports until needed.
    from main import generate_answer as generate
    return generate(question=question, conversation_id=conversation_id, rag=rag)


@asynccontextmanager
async def lifespan(app: FastAPI):
    global rag_service
    from rag.context import RAGService

    logger.info("Loading Digital Twin RAG...")
    rag_service = RAGService()
    logger.info("Digital Twin API ready.")
    try:
        yield
    finally:
        rag_service = None


app = FastAPI(title="Digital Twin AI API", version="1.3.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.frontend_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
    expose_headers=["Retry-After"],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class SourceInfo(BaseModel):
    section: str
    source: str


class ChatResponse(BaseModel):
    answer: str
    conversation_id: str
    access_token: str
    provider: str
    sources: list[SourceInfo]


class HistoryMessage(BaseModel):
    role: str
    content: str
    provider: str | None = None
    sources: list[SourceInfo] = Field(default_factory=list)


class HistoryResponse(BaseModel):
    conversation_id: str
    access_token: str
    messages: list[HistoryMessage]


@app.get("/api/health")
def health_check():
    return {
        "status": "ready" if rag_service is not None else "initializing",
        "service": "Digital Twin AI",
    }


@app.get("/api/history", response_model=HistoryResponse, dependencies=[Depends(check_history_quota)])
def get_conversation_history(authorization: str | None = Header(default=None)):
    conversation_id = verify_access_token(authorization)
    try:
        messages = get_history(conversation_id)
    except Exception as error:
        logger.warning("History request failed (%s).", type(error).__name__)
        raise HTTPException(status_code=503, detail="Unable to restore conversation. Please try again.") from None
    if not messages:
        raise HTTPException(status_code=410, detail="Conversation history expired.")
    return HistoryResponse(
        conversation_id=conversation_id,
        access_token=create_access_token(conversation_id),
        messages=messages,
    )


@app.post("/api/chat", response_model=ChatResponse, dependencies=[Depends(check_chat_quota)])
def chat(request: ChatRequest, authorization: str | None = Header(default=None)):
    if rag_service is None:
        raise HTTPException(status_code=503, detail="AI service is not ready.")
    question = request.message.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Message cannot be empty.")

    try:
        if authorization:
            conversation_id = verify_access_token(authorization)
            if not get_history(conversation_id):
                raise HTTPException(status_code=410, detail="Conversation expired.")
        else:
            conversation_id = create_conversation()

        decision = inspect_message(question)
        if not decision.allowed:
            logger.info("Firewall blocked request: %s", decision.reason)
            answer, provider, sources = decision.response, "firewall", []
        else:
            result = generate_answer(question, conversation_id, rag_service)
            answer, provider = result["answer"], result["provider"]
            sources = [
                SourceInfo(section=source.get("section", "Unknown"), source=source.get("source", "Unknown"))
                for source in result["sources"]
            ]

        save_turn(
            conversation_id, question, answer,
            provider=provider, sources=[source.model_dump() for source in sources],
        )
        return ChatResponse(
            answer=answer,
            conversation_id=conversation_id,
            access_token=create_access_token(conversation_id),
            provider=provider,
            sources=sources,
        )
    except HTTPException:
        raise
    except Exception as error:
        # Avoid logging raw exceptions, request content, tokens or provider bodies.
        logger.warning("Chat request failed (%s).", type(error).__name__)
        raise HTTPException(status_code=503, detail="Unable to generate a response. Please try again.") from None
