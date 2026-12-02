"""Run/check the development worker with the same private configuration as the API."""
import os
from pathlib import Path
import sys

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / "backend" / ".env", override=False)
os.environ.setdefault("REDIS_URL", "redis://127.0.0.1:6379/0")
os.environ.setdefault("QDRANT_URL", "http://127.0.0.1:6333")


def main():
    from services.celery_app import app

    if "--check" in sys.argv:
        workers = app.control.inspect(timeout=3).active_queues() or {}
        ready = any(
            name.startswith("trackflow-codespace@")
            and any(queue.get("name") == "reporting" for queue in queues)
            for name, queues in workers.items()
        )
        print("RFP worker ready." if ready else "RFP worker is not ready.")
        return 0 if ready else 1
    app.worker_main([
        "worker", "--loglevel=info", "--concurrency=1",
        "--queues=reporting", "--hostname=trackflow-codespace@%h",
    ])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
