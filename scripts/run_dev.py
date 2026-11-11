"""Run the API + dashboard locally. Creates a gitignored .env with a random
dev secret and a dev user on first run (local development only)."""
from __future__ import annotations

import json
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".env"
sys.path.insert(0, str(ROOT / "src"))


def ensure_env() -> None:
    if ENV.exists():
        return
    from tasico_shasta.config import password_context

    password = secrets.token_urlsafe(9)
    users = [{
        "username": "operator1",
        "password_hash": password_context.hash(password),
        "role": "operator",
        "factories": ["F1-PAPER"],
    }]
    ENV.write_text(
        f"JWT_SECRET={secrets.token_urlsafe(48)}\nJWT_EXPIRE_MINUTES=60\n"
        f"AUTH_USERS_JSON={json.dumps(users)}\n"
        f"# dev login: operator1 / {password}\n",
        encoding="utf-8",
    )
    print(f"Created {ENV} (dev login: operator1 / {password})")


def load_env() -> None:
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k, v)


if __name__ == "__main__":
    ensure_env()
    load_env()
    import uvicorn

    uvicorn.run("tasico_shasta.api:app", host="127.0.0.1", port=int(os.environ.get("API_PORT", "8765")))
