"""Offline startup regression tests; no container daemon or models required."""

import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from scripts import container_start


class ContainerStartupTests(unittest.TestCase):
    def test_startup_rebuilds_index_and_starts_one_worker(self):
        with patch.dict(os.environ, {"CONVERSATION_SECRET": "x" * 32, "PORT": "7860"}, clear=True), \
                patch.object(container_start.subprocess, "run") as index, \
                patch.object(container_start.os, "execv") as launch:
            container_start.main()
        index.assert_called_once_with([sys.executable, "-m", "rag.vector_store"], check=True)
        launch.assert_called_once_with(sys.executable, [
            sys.executable, "-m", "uvicorn", "api:app",
            "--host", "0.0.0.0", "--port", "7860", "--workers", "1", "--no-proxy-headers",
        ])

    def test_invalid_config_does_not_start_index(self):
        with patch.dict(os.environ, {"CONVERSATION_SECRET": "x" * 32, "PORT": "invalid"}, clear=True), \
                patch.object(container_start.subprocess, "run") as index, \
                patch.object(container_start.os, "execv") as launch:
            with self.assertRaises(ValueError):
                container_start.main()
        index.assert_not_called()
        launch.assert_not_called()

    def test_index_failure_prevents_api_launch(self):
        with patch.dict(os.environ, {"CONVERSATION_SECRET": "x" * 32}, clear=True), \
                patch.object(container_start.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "index")), \
                patch.object(container_start.os, "execv") as launch:
            with self.assertRaises(subprocess.CalledProcessError):
                container_start.main()
        launch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
