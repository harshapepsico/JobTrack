# Spec: Database Setup

## Overview
Introduce a SQLite persistence layer for JobTrack, replacing the hardcoded placeholder data in `app.py` (`TOTAL_APPLICATIONS`, `RECENT_APPLICATIONS`). This step creates the `database/db.py` module with connection handling, schema creation and seed data, and wires the existing dashboard to read from the database. It is the foundation for later steps (Add Application modal, status updates, etc.).

## Depends on
Nothing. This is the first step. The existing static dashboard (`templates/dashboard.html`, `static/css/*`) is already in place.

## Routes
No new routes. The existing `GET /` (dashboard, public) now reads its data from the database.

## Database changes
New SQLite database file `jobtrack.db` (project root, git-ignored). `database/db.py` does not exist yet, so everything below is new.

Table `users` (no routes use it yet; created for later auth steps):
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `name` TEXT NOT NULL
- `email` TEXT UNIQUE NOT NULL
- `password_hash` TEXT NOT NULL
- `created_at` TEXT DEFAULT (datetime('now'))

Table `applications`:
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `user_id` INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE — each application belongs to one user; all queries filter by `user_id`
- `company` TEXT NOT NULL
- `role` TEXT NOT NULL
- `applied_date` TEXT NOT NULL (ISO format `YYYY-MM-DD`)
- `status` TEXT NOT NULL DEFAULT 'Applied' with `CHECK (status IN ('Applied','Screening','Interview','Rejected'))`
- `created_at` TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP

Functions in `database/db.py`:
- `get_db()` — opens a connection with `row_factory = sqlite3.Row` and `PRAGMA foreign_keys = ON`
- `init_db()` — creates tables with `CREATE TABLE IF NOT EXISTS`
- `seed_db()` — if no users exist, inserts a demo user (`demo@jobtrack.com`, password hashed with werkzeug) and the five sample applications owned by that user
- `get_user_by_email(email)` — returns the user row or None
- `get_total_applications(user_id)` — returns the row count for that user
- `get_recent_applications(user_id, limit=5)` — returns that user's latest applications ordered by `applied_date DESC, id DESC`

## Templates
- **Create:** none
- **Modify:** `templates/dashboard.html` — only if needed so that dates (stored as ISO) render as `19 Dec 2026`; prefer formatting in Python before passing to the template so markup stays unchanged.

## Files to change
- `app.py` — remove placeholder constants; import from `database.db`; call `init_db()` and `seed_db()` on startup; dashboard route uses `get_total_applications()` and `get_recent_applications()`; format dates for display
- `.gitignore` — add `jobtrack.db`
- `README.md` — update project structure, and remove the "database integration not implemented" note

## Files to create
- `database/__init__.py` (empty)
- `database/db.py`

## New dependencies
No new dependencies (uses the standard library `sqlite3`).

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (not used in this step; no user/password storage yet)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Use `sqlite3` from the standard library only
- `init_db()` and `seed_db()` must be idempotent; restarting the app must not duplicate rows
- Close connections after use (use `try/finally` or `contextlib.closing`)
- Keep the dashboard's visual output identical to the current placeholder version
- Database path resolved relative to the project root, not the current working directory

## Definition of done
- [ ] `python app.py` starts without errors and creates `jobtrack.db` in the project root
- [ ] `jobtrack.db` is listed in `.gitignore` and does not appear in `git status`
- [ ] The `users` table exists with the columns above; inserting two users with the same email fails
- [ ] The `applications` table exists with the columns and CHECK constraint above (verify with `sqlite3 jobtrack.db ".schema applications"`)
- [ ] The dashboard at `http://127.0.0.1:5000/` shows the five seeded applications and a total of 5
- [ ] Restarting the app does not create duplicate seed rows
- [ ] Inserting a row with an invalid status (e.g. `'Foo'`) is rejected by the database
- [ ] Adding a row directly via `sqlite3` and refreshing the dashboard shows it, and the total increases
- [ ] A second user's applications never appear on the demo user's dashboard
- [ ] No hardcoded application data remains in `app.py`
- [ ] Dashboard looks identical to before (dates display as e.g. `19 Dec 2026`, status badges unchanged)
