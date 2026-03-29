from __future__ import annotations

import os
from pathlib import Path


def get_database_url() -> str:
    """
    Returns the database connection URL.

    Defaults to a local sqlite file so the app (and tests) can run without an external Postgres instance.
    """

    env_url = os.getenv("DATABASE_URL")
    if env_url:
        return env_url

    # Project root = .../developer-joi-delivery-python
    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "joi_delivery.db"
    return f"sqlite:///{db_path}"

