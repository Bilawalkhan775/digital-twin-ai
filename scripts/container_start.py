"""Initialize the container's local knowledge index, then run one API worker."""

import os
import subprocess
import sys

from core.config import int_setting, load_api_settings


def main():
    # Validate configuration before downloading embeddings or touching the index.
    load_api_settings()
    port = int_setting("PORT", 8000, 1024, 65535)

    # Rebuild from the current image's Markdown sources every startup.
    # A separate process releases indexing model memory before the API loads.
    subprocess.run([sys.executable, "-m", "rag.vector_store"], check=True)

    # Keep process-local quotas coherent, and do not trust arbitrary forwarded IPs.
    os.execv(sys.executable, [
        sys.executable, "-m", "uvicorn", "api:app",
        "--host", "0.0.0.0", "--port", str(port),
        "--workers", "1", "--no-proxy-headers",
    ])


if __name__ == "__main__":
    main()
