from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
FIXED_NOW = "2027-01-05T00:00:00Z"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture
def api(tmp_path):
    port = _free_port()
    env = os.environ.copy()
    env["CHARGENEST_DB_PATH"] = str(tmp_path / "visible.db")
    env["CHARGENEST_NOW"] = FIXED_NOW
    log_path = tmp_path / "server.log"
    log_stream = open(log_path, "wb")
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        cwd=BACKEND_DIR,
        env=env,
        stdout=log_stream,
        stderr=subprocess.STDOUT,
    )
    base_url = f"http://127.0.0.1:{port}"
    deadline = time.time() + 25
    ready = False
    while time.time() < deadline:
        if process.poll() is not None:
            break
        try:
            if httpx.get(base_url + "/api/health", timeout=0.8).status_code == 200:
                ready = True
                break
        except Exception:
            pass
        time.sleep(0.12)
    if not ready:
        process.terminate()
        process.wait(timeout=5)
        log_stream.close()
        pytest.fail(log_path.read_text(encoding="utf-8", errors="replace"))
    try:
        with httpx.Client(base_url=base_url, timeout=20) as client:
            yield client
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except Exception:
            process.kill()
            process.wait(timeout=5)
        log_stream.close()
