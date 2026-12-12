"""Loopback-only demo launch. The process has zero live attempts by default."""
import argparse
from functools import partial
import os
from pathlib import Path
from threading import Lock


def limited_transport(transport, limit):
    lock = Lock()

    def send(**body):
        nonlocal limit
        with lock:
            if limit <= 0:
                raise RuntimeError("local_c2_budget_exhausted")
            limit -= 1
        return transport(**body)
    return send


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=0, help="Approved attempts for this process")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    os.environ.update(APP_ENV="local", ALLOWED_CLIENTS="demo", DEFAULT_CLIENT_ID="demo",
                      DEFAULT_LLM_MODEL="qwen3.8-flash-next", QWEN_ENABLE_THINKING="0",
                      D2_CLIENTS_ROOT=str(root / "clients"), D2_FULL_AUDIT_LOG="0",
                      D2_DIALOGUE_DB_PATH=str(root / "logs/local-c2/d2_dialogue.sqlite"))
    from app import app
    from core import d2_http_adapter
    from core.demo_c2 import DemoC2Provider, selectel

    d2_http_adapter.local_demo_provider = partial(
        DemoC2Provider, transport=limited_transport(selectel, args.calls))
    app.run(host="127.0.0.1", port=9012, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
