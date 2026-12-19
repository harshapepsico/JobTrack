# Spec: Registration

## Overview
Let a new visitor create a JobTrack account with name, email and password. This is the first authentication step: it uses the `users` table created in step 01, stores a werkzeug-hashed password, and logs the new user in via the Flask session so later steps (login/logout, per-user dashboard) can build on it.

## Depends on
- Step 01 — Database Setup (`users` table, `get_db()`, `init_db()`, `get_user_by_email()`).

## Routes
- `GET /register` — render the registration form — public (redirects to `/` if already logged in)
- `POST /register` — validate input, create the user, start a session, redirect to `/` — public

## Database changes
No schema changes. The existing `users` table (`id`, `name`, `email` UNIQUE, `password_hash`, `created_at`) is sufficient.

New function in `database/db.py`:
- `create_user(name, email, password)` — hashes the password with `generate_password_hash`, inserts with a parameterised query, commits, returns the new user id. Raises `sqlite3.IntegrityError` on a duplicate email (the route handles it).

## Templates
- **Create:** `templates/register.html` — extends `base.html`; form with name, email, password and confirm-password fields, inline error messages, and a "Already have an account? Log in" line (plain text, no link target until the login step).
- **Modify:** `templates/base.html` — no change required unless needed for page-specific styles (use the existing `head` block from `register.html`).

## Files to change
- `app.py` — set `app.secret_key` (from the `SECRET_KEY` env var with a dev fallback); import `request`, `session`, `redirect`, `url_for`; add the `/register` route
- `database/db.py` — add `create_user()`
- `README.md` — mention the registration route and project structure additions
- `.github/copilot-instructions.md` — update the note that auth is not implemented

## Files to create
- `templates/register.html`
- `static/css/auth.css` — form and error styles

## New dependencies
No new dependencies (Flask `session` and werkzeug are already available).

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Server-side validation: name non-empty; email contains `@` with text on both sides; password at least 8 characters; password equals confirm password
- Strip and lowercase the email before lookup and insert
- A duplicate email shows a friendly error, not a 500 (catch `sqlite3.IntegrityError`)
- On validation error re-render the form with HTTP 400, keeping name and email but never the password
- Never store or log plain-text passwords
- Store only `user_id` in `session["user_id"]`; call `session.clear()` before setting it
- Open connections with `contextlib.closing`, matching existing `db.py` style
- Follow `.github/skills/jobtrack-ui-designer/SKILL.md` for the visual style

## Definition of done
- [ ] `python app.py` starts without errors
- [ ] `GET /register` renders the form with name, email, password and confirm fields
- [ ] Submitting valid data creates a row in `users` and redirects to `/`
- [ ] The stored `password_hash` is a werkzeug hash, not the plain password, and `check_password_hash` verifies it
- [ ] Registering with an already-used email (any letter case) shows an error and creates no second row
- [ ] Empty name, invalid email, password shorter than 8 characters, or mismatched confirmation each show a specific error and create no user
- [ ] After a failed submit, name and email are retained and the password fields are empty
- [ ] After successful registration `session["user_id"]` equals the new user's id
- [ ] Visiting `/register` while logged in redirects to `/`
- [ ] The demo user and seeded applications are unaffected
- [ ] New CSS contains no hardcoded hex colours; the page extends `base.html`
