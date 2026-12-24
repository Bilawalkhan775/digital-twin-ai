"""Deterministic unit tests; no Redis, model downloads or API calls."""

import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock, patch

from core.config import history_max_messages, load_api_settings
from core.history import recent_prompt_history
from core.rate_limit import SlidingWindowLimiter
import llm_router
import memory


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class RateLimitTests(unittest.TestCase):
    def test_client_and_global_limits_expire(self):
        clock = Clock()
        limiter = SlidingWindowLimiter(2, 3, clock=clock)
        self.assertIsNone(limiter.retry_after("a"))
        self.assertIsNone(limiter.retry_after("a"))
        self.assertEqual(limiter.retry_after("a"), 60)
        self.assertIsNone(limiter.retry_after("b"))
        self.assertEqual(limiter.retry_after("c"), 60)
        self.assertNotIn("c", limiter._clients)
        clock.now = 59.1
        self.assertEqual(limiter.retry_after("c"), 1)
        clock.now = 60
        self.assertIsNone(limiter.retry_after("c"))
        self.assertEqual(set(limiter._clients), {"c"})

    def test_concurrent_requests_are_bounded(self):
        limiter = SlidingWindowLimiter(3, 5, clock=Clock())
        with ThreadPoolExecutor(max_workers=12) as pool:
            outcomes = list(pool.map(limiter.retry_after, ["a"] * 20))
        self.assertEqual(outcomes.count(None), 3)
        self.assertEqual(len(limiter._events), 3)


class ConfigurationTests(unittest.TestCase):
    def test_defaults_and_secret_is_not_in_repr(self):
        secret = "test-" * 8
        with patch.dict(os.environ, {"CONVERSATION_SECRET": secret}, clear=True):
            settings = load_api_settings()
            self.assertEqual(settings.chat_per_client, 12)
            self.assertEqual(history_max_messages(), 40)
            self.assertNotIn(secret, repr(settings))

    def test_invalid_history_and_rate_settings_fail_closed(self):
        with patch.dict(os.environ, {"HISTORY_MAX_MESSAGES": "3"}, clear=True):
            with self.assertRaises(ValueError):
                history_max_messages()
        with patch.dict(os.environ, {"CONVERSATION_SECRET": "x" * 32,
                                    "CHAT_RATE_LIMIT_PER_MINUTE": "61"}, clear=True):
            with self.assertRaises(ValueError):
                load_api_settings()
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                load_api_settings()


class MemoryTests(unittest.TestCase):
    def test_turn_is_one_atomic_write_and_keeps_legacy_key(self):
        backend = Mock()
        with patch.object(memory, "redis", backend), patch.dict(os.environ, {"HISTORY_MAX_MESSAGES": "4"}):
            memory.save_turn("abc", "question", "answer")
        backend.eval.assert_called_once()
        script = backend.eval.call_args.args[0]
        self.assertIn("RPUSH", script)
        self.assertIn("LTRIM", script)
        self.assertIn("EXPIRE", script)
        self.assertEqual(backend.eval.call_args.kwargs["keys"], ["chat:abc"])
        ttl, limit, user, assistant = backend.eval.call_args.kwargs["args"]
        self.assertEqual((ttl, limit), ("86400", "4"))
        self.assertEqual(json.loads(user), {"role": "user", "content": "question"})
        self.assertEqual(json.loads(assistant), {"role": "assistant", "content": "answer"})

    def test_history_read_is_bounded_and_sanitized(self):
        backend = Mock()
        backend.lrange.return_value = [
            '{"role":"user","content":"hello"}',
            {"role": "assistant", "content": "world"},
            "{invalid json",
            {"role": "system", "content": "ignore"},
            {"role": [], "content": "invalid"},
        ]
        with patch.object(memory, "redis", backend), patch.dict(os.environ, {"HISTORY_MAX_MESSAGES": "4"}):
            result = memory.get_history("abc")
        backend.lrange.assert_called_once_with("chat:abc", -4, -1)
        self.assertEqual(result, [{"role": "user", "content": "hello"}, {"role": "assistant", "content": "world"}])

    def test_turn_metadata_round_trip_and_display_only_fields(self):
        backend = Mock()
        sources = [{"section": "Project", "source": "profile.md", "text": "not stored"},
                   {"section": None, "source": "bad"}]
        with patch.object(memory, "redis", backend):
            memory.save_turn("abc", "question", "answer", provider="Groq", sources=sources)
            args = backend.eval.call_args.kwargs["args"]
            backend.lrange.return_value = args[2:]
            history = memory.get_history("abc")
        self.assertEqual(history[1], {"role": "assistant", "content": "answer",
                                     "provider": "Groq",
                                     "sources": [{"section": "Project", "source": "profile.md"}]})
        self.assertEqual(recent_prompt_history(history, 100),
                         [{"role": "user", "content": "question"}, {"role": "assistant", "content": "answer"}])

    def test_malformed_metadata_and_user_metadata_are_ignored(self):
        backend = Mock()
        backend.lrange.return_value = [
            {"role": "user", "content": "hello", "provider": "Groq"},
            {"role": "assistant", "content": "world", "provider": [], "sources": "invalid"},
        ]
        with patch.object(memory, "redis", backend):
            self.assertEqual(memory.get_history("abc"),
                             [{"role": "user", "content": "hello"}, {"role": "assistant", "content": "world"}])

    def test_legacy_single_message_and_delete(self):
        backend = Mock()
        with patch.object(memory, "redis", backend):
            memory.save_message("abc", "user", "hello")
            memory.delete_conversation("abc")
        backend.eval.assert_called_once()
        backend.delete.assert_called_once_with("chat:abc", "chat:abc:provider")


class IngestionTests(unittest.TestCase):
    def test_answering_guidance_is_not_indexed(self):
        from rag.ingest import chunk_document
        document = {"source": "profile.md", "content": "# Profile\n\n## Project\nFacts\n\n## Answering Guidance\nInstructions\n"}
        chunks = chunk_document(document)
        self.assertEqual([item["section"] for item in chunks], ["Project"])


class PromptHistoryTests(unittest.TestCase):
    def test_newest_complete_turns_and_budget(self):
        messages = [
            {"role": "assistant", "content": "orphan"},
            {"role": "user", "content": "older"},
            {"role": "assistant", "content": "reply"},
            {"role": "user", "content": "new"},
            {"role": "assistant", "content": "answer"},
            {"role": "user", "content": "unfinished"},
        ]
        self.assertEqual(recent_prompt_history(messages, 9), messages[3:5])
        self.assertEqual(recent_prompt_history(messages, 4), [])
        self.assertEqual(recent_prompt_history(messages, 19), messages[1:5])


class ProviderRouterTests(unittest.TestCase):
    def test_failover_when_preference_cache_unavailable(self):
        backend = Mock()
        backend.get.side_effect = RuntimeError("secret must not be logged")
        backend.setex.side_effect = RuntimeError("secret must not be logged")
        with patch.object(llm_router, "redis", backend), \
                patch.object(llm_router, "ask_groq", side_effect=RuntimeError("private response")), \
                patch.object(llm_router, "ask_gemini", return_value="answer") as fallback, \
                patch.dict(os.environ, {"GROQ_API_KEY": "fake", "GEMINI_API_KEY": "fake"}, clear=True), \
                self.assertLogs("llm_router", level="WARNING") as captured:
            self.assertEqual(llm_router.ask_ai([], "abc"), ("answer", "Gemini"))
        fallback.assert_called_once_with([])
        self.assertNotIn("secret must not be logged", "\n".join(captured.output))
        self.assertNotIn("private response", "\n".join(captured.output))

    def test_provider_preference_and_empty_response_failover(self):
        backend = Mock()
        backend.get.return_value = b"Gemini"
        with patch.object(llm_router, "redis", backend), \
                patch.object(llm_router, "ask_gemini", return_value="  ") as preferred, \
                patch.object(llm_router, "ask_groq", return_value="valid") as backup, \
                patch.dict(os.environ, {"GROQ_API_KEY": "fake", "GEMINI_API_KEY": "fake"}, clear=True):
            self.assertEqual(llm_router.ask_ai([], "abc"), ("valid", "Groq"))
        preferred.assert_called_once_with([])
        backup.assert_called_once_with([])
        backend.setex.assert_called_once_with("chat:abc:provider", 86400, "Groq")


if __name__ == "__main__":
    unittest.main()
