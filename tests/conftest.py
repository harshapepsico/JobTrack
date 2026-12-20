import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from database import db  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Flask test client backed by a temporary SQLite DB (never the real jobtrack.db)."""
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test_jobtrack.db"))
    db.init_db()
    db.seed_db()

    import app as app_module  # imported after DB_PATH is patched

    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as test_client:
        yield test_client


@pytest.fixture
def login(client):
    """Log in through the public /login form."""

    def _login(email=db.DEMO_EMAIL, password=db.DEMO_PASSWORD):
        return client.post("/login", data={"email": email, "password": password})

    return _login
