# Copilot Instructions — JobTrack

JobTrack is a minimalistic Flask + SQLite job-application tracker (server-rendered Jinja2, vanilla CSS/JS). There is no build step or linter; tests are written per feature with pytest (see below).

## Run

```bash
pip install flask
python app.py        # http://127.0.0.1:5000/, debug mode
```

`jobtrack.db` is created and seeded on import of `app.py` (`init_db()` + `seed_db()` run at module level). It is git-ignored; delete it to reset data.

## Architecture

- `app.py` — Flask app and routes. Routes stay thin: call `database.db` functions, shape rows into dicts/format dates in Python (e.g. `format_date` turns ISO `YYYY-MM-DD` into `19 Dec 2026`), then `render_template`.
- `database/db.py` — the only place that touches SQLite (stdlib `sqlite3`, **no ORM**). Holds schema (`init_db`), seed data (`seed_db`), and query helpers. DB path is resolved relative to the project root, not the cwd.
- `templates/` — every page extends `base.html` and uses `{% block title %}`, `{% block head %}` (page-specific stylesheet) and `{% block content %}`.
- `static/css/base.css` holds design tokens (CSS variables) and layout; each page adds its own stylesheet (e.g. `dashboard.css`) via the `head` block. `static/js/app.js` just initialises Lucide icons (loaded from CDN).

Schema: `users(id, name, email UNIQUE, password_hash, created_at)` and `applications(id, user_id → users ON DELETE CASCADE, company, role, applied_date, status CHECK IN ('Applied','Screening','Interview','Rejected'), created_at)`.

## Conventions

- Feature work is spec-driven: specs live in `.github/specs/NN-feature-slug.md` (see `01-database-setup.md` for the format) on a `feature/<slug>` branch. The `create-spec` skill generates them; implement strictly per the spec's "Rules for implementation" and "Definition of done".
- Parameterised SQL only (`?` placeholders); never build queries with string formatting.
- Open connections with `contextlib.closing(get_db())` and `commit()` explicitly for writes. `get_db()` sets `row_factory = sqlite3.Row` and `PRAGMA foreign_keys = ON`.
- Every application query must filter by `user_id`; one user's data must never appear for another.
- Passwords are hashed with werkzeug (`generate_password_hash` / `check_password_hash`); never store plain text.
- `init_db()`/`seed_db()` must stay idempotent (`CREATE TABLE IF NOT EXISTS`, seed only when no users exist).
- Use CSS variables from `base.css`; do not hardcode hex values in new CSS. Status badges use `badge--<status lowercased>` classes.
- Icons: Lucide via `<i data-lucide="name">`. UI design guidance (palette, spacing, radii, tables, forms) is in `.github/skills/jobtrack-ui-designer/SKILL.md`; no frontend frameworks (React/Tailwind/Bootstrap).
- Auth: `GET/POST /register` and `GET/POST /login` validate input and store only `session["user_id"]` (secret key from `SECRET_KEY` env var; `session.clear()` first). `POST /logout` clears the session and redirects to `/login`. Login failures return one generic "Invalid email or password." (401). A context processor injects `current_user` into templates. The dashboard shows the logged-in user's data, falling back to the seeded demo user (`demo@jobtrack.com`, `DEMO_EMAIL` in `db.py`) for visitors.
- Add application: `GET/POST /applications/new` (logged-in only, else redirect to `/login`) validates via `validate_application()` (400 on errors) and inserts with `create_application()` using the session `user_id`; allowed statuses are `STATUSES` in `db.py`.
- `GET /applications` lists all of the user's applications (`_applications_table.html` partial shared with the dashboard); `shape_applications()` and `effective_user_id()` in `app.py` are the shared helpers for shaping rows and picking the session/demo user.
- App shell: `base.html` renders a sidebar (Dashboard/Applications/Analytics, active state via `request.endpoint`) plus a top bar with a "Get started" menu for visitors or the profile menu when logged in. Pages that must hide the shell (`login.html`, `register.html`) extend `base_bare.html` instead (which itself extends `base.html`). Dropdowns use `data-menu-toggle` + `aria-controls` (handled in `app.js`). `GET /analytics` is a public "Coming soon" page.
- Application details: rows have a three-dot menu (`data-menu-toggle data-menu-floating`, fixed-positioned by `app.js` to avoid table clipping) linking to `GET /applications/<id>` (`application_detail`, scoped by `effective_user_id()`, 404 otherwise). `applications` also has optional `salary`, `location`, `resume_filename`, `resume_path`; `init_db()` adds missing columns via `ALTER TABLE`. Resumes (pdf/doc/docx, ≤5 MB) are saved under git-ignored `uploads/` with a uuid name and served by `GET /applications/<id>/resume`; the module constant `UPLOAD_DIR` in `app.py` can be monkeypatched in tests.
- Error colours live in `base.css` as `--error` / `--error-bg`; form styles are in `static/css/auth.css`.

## Skills and agents

- Skills: `.github/skills/<name>/SKILL.md` (folder name must not end in `.md`). Available: `create-spec`, `test-feature`, `code-review-feature`, `ship-feature`, `update-notes`, `seed-applications`, `jobtrack-ui-designer`.
- Agents: `.github/agents/` — `JobTrack-test-writer`, `JobTrack-test-runner`, `JobTrack-security-reviewer`, `JobTrack-quality-reviewer`.
- Specs are read from `.github/specs/<spec>.md`. Tests go in `tests/test_<spec>.py` with hyphens converted to underscores (e.g. `test_05_backend_connection.py`), use a temporary SQLite DB (never `jobtrack.db`), and run with `python -m pytest tests/test_<slug>.py -v` (needs `pytest`).
- `/test-feature` writes tests from the spec, not the implementation, and never fixes code. `/code-review-feature` is read-only until the user approves the action plan. `/ship-feature` never commits on `main` and uses squash merge.
