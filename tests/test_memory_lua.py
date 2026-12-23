"""Optional local Lua execution; install fakeredis[lua] to run."""

import importlib.util
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import memory


@unittest.skipUnless(importlib.util.find_spec("fakeredis") and importlib.util.find_spec("lupa"),
                     "Optional fakeredis[lua] dependency not installed")
class MemoryLuaTests(unittest.TestCase):
    def test_concurrent_turns_are_trimmed_and_expire(self):
        import fakeredis

        class LocalAdapter:
            def __init__(self):
                self.db = fakeredis.FakeRedis(decode_responses=True)

            def eval(self, script, *, keys, args):
                return self.db.eval(script, len(keys), *keys, *args)

            def lrange(self, *args):
                return self.db.lrange(*args)

            def delete(self, *args):
                return self.db.delete(*args)

        backend = LocalAdapter()
        with patch.object(memory, "redis", backend), patch.dict(os.environ, {"HISTORY_MAX_MESSAGES": "4"}):
            with ThreadPoolExecutor(max_workers=5) as pool:
                list(pool.map(lambda i: memory.save_turn("test", f"q{i}", f"a{i}"), range(20)))
            history = memory.get_history("test")
            self.assertEqual(len(history), 4)
            for user, assistant in zip(history[::2], history[1::2]):
                self.assertEqual((user["role"], assistant["role"]), ("user", "assistant"))
                self.assertEqual(user["content"][1:], assistant["content"][1:])
            self.assertTrue(86390 <= backend.db.ttl("chat:test") <= 86400)
            backend.db.set("chat:test:provider", "Groq")
            memory.delete_conversation("test")
            self.assertFalse(backend.db.exists("chat:test", "chat:test:provider"))


if __name__ == "__main__":
    unittest.main()
