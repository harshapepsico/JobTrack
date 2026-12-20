import os
import sqlite3
from contextlib import closing

from werkzeug.security import check_password_hash, generate_password_hash

DEMO_NAME = "Demo User"
DEMO_EMAIL = "demo@jobtrack.com"
DEMO_PASSWORD = "demo1234"

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "jobtrack.db"
)

STATUSES = ("Applied", "Screening", "Interview", "Rejected")

SEED_APPLICATIONS = [
    ("Googlee", "Software Engineer", "2026-12-19", "Applied"),
    ("Microsoft", "Software Developer", "2026-12-17", "Interview"),
    ("Amazon", "SDE I", "2026-12-15", "Rejected"),
    ("Adobe", "Frontend Engineer", "2026-12-12", "Applied"),
    ("Atlassian", "Backend Engineer", "2026-12-10", "Screening"),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with closing(get_db()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT NOT NULL,
                email         TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at    TEXT DEFAULT (datetime('now'))
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                company      TEXT NOT NULL,
                role         TEXT NOT NULL,
                applied_date TEXT NOT NULL,
                status       TEXT NOT NULL DEFAULT 'Applied'
                             CHECK (status IN ('Applied','Screening','Interview','Rejected')),
                created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def seed_db():
    with closing(get_db()) as conn:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
            return
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (DEMO_NAME, DEMO_EMAIL, generate_password_hash(DEMO_PASSWORD)),
        )
        user_id = cursor.lastrowid
        conn.executemany(
            "INSERT INTO applications (user_id, company, role, applied_date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            [(user_id, *row) for row in SEED_APPLICATIONS],
        )
        conn.commit()


def get_user_by_email(email):
    with closing(get_db()) as conn:
        return conn.execute(
            "SELECT id, name, email FROM users WHERE email = ?", (email,)
        ).fetchone()


def get_user_by_id(user_id):
    with closing(get_db()) as conn:
        return conn.execute(
            "SELECT id, name, email FROM users WHERE id = ?", (user_id,)
        ).fetchone()


def authenticate_user(email, password):
    with closing(get_db()) as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    if row is None or not check_password_hash(row["password_hash"], password):
        return None
    return {"id": row["id"], "name": row["name"], "email": row["email"]}


def create_user(name, email, password):
    with closing(get_db()) as conn:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, generate_password_hash(password)),
        )
        conn.commit()
        return cursor.lastrowid


def get_total_applications(user_id):
    with closing(get_db()) as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM applications WHERE user_id = ?", (user_id,)
        ).fetchone()[0]


def get_recent_applications(user_id, limit=5):
    with closing(get_db()) as conn:
        return conn.execute(
            "SELECT id, company, role, applied_date, status FROM applications "
            "WHERE user_id = ? ORDER BY applied_date DESC, id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()


def get_all_applications(user_id):
    with closing(get_db()) as conn:
        return conn.execute(
            "SELECT id, company, role, applied_date, status FROM applications "
            "WHERE user_id = ? ORDER BY applied_date DESC, id DESC",
            (user_id,),
        ).fetchall()


def create_application(user_id, company, role, applied_date, status):
    with closing(get_db()) as conn:
        cursor = conn.execute(
            "INSERT INTO applications (user_id, company, role, applied_date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, company, role, applied_date, status),
        )
        conn.commit()
        return cursor.lastrowid
