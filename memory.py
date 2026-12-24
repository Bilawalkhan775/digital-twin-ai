"""Redis conversation persistence with bounded, atomic writes."""

import json
import uuid
from functools import lru_cache

from core.config import SESSION_TTL, history_max_messages, redis_credentials


@lru_cache(maxsize=1)
def _client():
    # Lazy initialization allows imports/offline tests without credentials.
    from upstash_redis import Redis

    url, token = redis_credentials()
    return Redis(url=url, token=token)


class _LazyRedis:
    def __getattr__(self, name):
        return getattr(_client(), name)


# Preserve the public redis object used by the router and existing scripts.
redis = _LazyRedis()

# Append and trim in one atomic command, then refresh the existing TTL.
_SAVE_SCRIPT = """
redis.call('RPUSH', KEYS[1], unpack(ARGV, 3))
redis.call('LTRIM', KEYS[1], -tonumber(ARGV[2]), -1)
redis.call('EXPIRE', KEYS[1], tonumber(ARGV[1]))
return 1
"""


def create_conversation():
    return str(uuid.uuid4())


def _assistant_metadata(provider, sources):
    """Keep only bounded display metadata, never the retrieved passage text."""
    result = {}
    if isinstance(provider, str) and provider in ("Groq", "Gemini", "OpenRouter", "firewall"):
        result["provider"] = provider
    if isinstance(sources, list):
        clean = []
        for item in sources[:20]:
            if not isinstance(item, dict):
                continue
            section, source = item.get("section"), item.get("source")
            if (isinstance(section, str) and section.strip()
                    and isinstance(source, str) and source.strip()):
                clean.append({"section": section.strip()[:300], "source": source.strip()[:250]})
        if clean:
            result["sources"] = clean
    return result


def _serialize(role, content, *, provider=None, sources=None):
    if role not in {"user", "assistant"} or not isinstance(content, str):
        raise ValueError("Invalid conversation message.")
    message = {"role": role, "content": content}
    if role == "assistant":
        message.update(_assistant_metadata(provider, sources))
    return json.dumps(message)


def _append(conversation_id, messages):
    redis.eval(
        _SAVE_SCRIPT,
        keys=[f"chat:{conversation_id}"],
        args=[str(SESSION_TTL), str(history_max_messages()), *messages],
    )


def save_message(conversation_id, role, content):
    """Compatibility function for existing scripts; prefer save_turn."""
    _append(conversation_id, [_serialize(role, content)])


def save_turn(conversation_id, question, answer, *, provider=None, sources=None):
    """Persist a complete user/assistant turn atomically."""
    _append(conversation_id, [
        _serialize("user", question),
        _serialize("assistant", answer, provider=provider, sources=sources),
    ])


def get_history(conversation_id):
    # Limit reads even for older sessions that predate the write cap.
    messages = redis.lrange(f"chat:{conversation_id}", -history_max_messages(), -1)
    history = []
    for raw in messages:
        try:
            message = json.loads(raw) if isinstance(raw, (str, bytes)) else raw
        except (ValueError, TypeError):
            continue
        if (
            isinstance(message, dict)
            and message.get("role") in ("user", "assistant")
            and isinstance(message.get("content"), str)
        ):
            clean = {"role": message["role"], "content": message["content"]}
            if clean["role"] == "assistant":
                clean.update(_assistant_metadata(message.get("provider"), message.get("sources")))
            history.append(clean)
    return history


def delete_conversation(conversation_id):
    redis.delete(f"chat:{conversation_id}", f"chat:{conversation_id}:provider")
