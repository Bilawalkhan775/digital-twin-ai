"""Environment configuration shared by the web API, CLI and storage."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()

SESSION_TTL = 86400


def int_setting(name, default, minimum, maximum):
    raw = os.getenv(name, str(default))
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{name} must be an integer.") from None
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}.")
    return value


def history_max_messages():
    value = int_setting("HISTORY_MAX_MESSAGES", 40, 2, 200)
    if value % 2:
        raise ValueError("HISTORY_MAX_MESSAGES must be even.")
    return value


def history_context_max_chars():
    return int_setting("HISTORY_CONTEXT_MAX_CHARS", 24000, 2000, 200000)


@dataclass(frozen=True)
class APISettings:
    conversation_secret: str = field(repr=False)
    frontend_origins: tuple[str, ...]
    chat_per_client: int
    chat_global: int
    history_per_client: int
    history_global: int


def load_api_settings():
    secret = os.getenv("CONVERSATION_SECRET", "")
    if len(secret.strip()) < 32:
        raise RuntimeError(
            "Set a strong CONVERSATION_SECRET in the backend .env file."
        )
    origins = tuple(
        origin.strip()
        for origin in os.getenv(
            "FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    )
    chat_client = int_setting("CHAT_RATE_LIMIT_PER_MINUTE", 12, 1, 600)
    chat_global = int_setting("CHAT_GLOBAL_RATE_LIMIT_PER_MINUTE", 60, 1, 10000)
    history_client = int_setting("HISTORY_RATE_LIMIT_PER_MINUTE", 60, 1, 1000)
    history_global = int_setting("HISTORY_GLOBAL_RATE_LIMIT_PER_MINUTE", 300, 1, 10000)
    # Validate history settings at startup, before serving requests.
    history_max_messages()
    history_context_max_chars()
    if chat_client > chat_global or history_client > history_global:
        raise ValueError("Per-client rate limits must not exceed global rate limits.")
    return APISettings(secret, origins, chat_client, chat_global, history_client, history_global)


def redis_credentials():
    url = os.getenv("UPSTASH_REDIS_REST_URL", "")
    token = os.getenv("UPSTASH_REDIS_REST_TOKEN", "")
    if not url or not token:
        raise RuntimeError("Set UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN.")
    return url, token
