# Spec: Login and Logout

## Overview
Let an existing user sign in with email and password and sign out again. Step 02 already creates sessions on registration and a minimal `POST /logout` exists (it redirects to `/register`); this step adds the missing login flow, points logout at the login page, and links the two auth pages together. It completes the authentication loop so the dashboard can rely on a real logged-in user.

## Depends on
- Step 01 — Database Setup (`users` table, `get_db()`, `get_user_by_email()`).
- Step 02 — Registration (`session["user_id"]`, `SECRET_KEY`, `auth.css`, `current_user` context processor, profile menu in `base.html`).

## Routes
- `GET /login` — render the login form — public (redirects to `/` if already logged in)
- `POST /login` — validate credentials, start a session, redirect to `/` — public
- `POST /logout` — already exists; change the redirect target from `/register` to `/login` — logged-in (harmless if no session)

## Database changes
No schema changes. Uses the existing `users` table.

New function in `database/db.py`:
- `authenticate_user(email, password)` — parameterised lookup including `password_hash`, verifies with `check_password_hash`, returns `{id, name, email}` or `None` (keeps the hash inside the DB layer; `get_user_by_email()` does not select it).

## Templates
- **Create:** `templates/login.html` — extends `base.html`; form with email and password fields, a generic inline error, and a "Don't have an account? Create one" link to `/register`.
- **Modify:**
  - `templates/register.html` — turn the plain-text "Already have an account? Log in" into a link to `url_for('login')`.
  - `templates/base.html` — in the logged-out profile menu add a "Sign in" item linking to `url_for('login')` alongside "Create account".

## Files to change
- `app.py` — add the `/login` route (using `authenticate_user`); change `logout()` to redirect to `login`
- `database/db.py` — add `authenticate_user()`
- `templates/register.html`
- `templates/base.html`
- `README.md` — mention the login/logout routes
- `.github/copilot-instructions.md` — update the auth note (login/logout implemented)

## Files to create
- `templates/login.html`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (verify with `check_password_hash`; never compare plain text)
- Use CSS variables — never hardcode hex values; reuse `static/css/auth.css` (add styles there only if needed)
- All templates extend `base.html`
- Strip and lowercase the email before lookup
- Use a single generic error ("Invalid email or password.") for both unknown email and wrong password; do not reveal which failed
- On failure re-render the form with HTTP 401, keeping the email but never the password
- Reject empty email or password with a validation message and no database lookup
- On success call `session.clear()` then set `session["user_id"]` to the user id only
- `logout` stays `POST`-only and calls `session.clear()`
- Do not store or log plain-text passwords
- Do not add an open redirect; always redirect to `url_for("dashboard")` after login
- Follow `.github/skills/jobtrack-ui-designer/SKILL.md` for the visual style

## Definition of done
- [ ] `python app.py` starts without errors
- [ ] `GET /login` renders the form with email and password fields
- [ ] Logging in as `demo@jobtrack.com` / `demo1234` redirects to `/` and shows the demo user's applications
- [ ] Email matching is case- and whitespace-insensitive
- [ ] A wrong password and an unknown email both show the same "Invalid email or password." error with status 401
- [ ] Empty fields show a validation error
- [ ] After a failed login the email is retained and the password field is empty
- [ ] After login `session["user_id"]` equals the user's id
- [ ] Visiting `/login` while logged in redirects to `/`
- [ ] The profile menu "Sign out" clears the session and lands on `/login`
- [ ] `GET /logout` returns 405
- [ ] A user registered in step 02 can log out and log back in with the same credentials
- [ ] `/register` links to `/login` and `/login` links to `/register`; the logged-out profile menu shows "Sign in" and "Create account"
- [ ] New CSS contains no hardcoded hex colours; the page extends `base.html`
