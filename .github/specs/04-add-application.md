# Spec: Add Application

## Overview
Let a logged-in user record a new job application (company, role, applied date, status) through a form. Until now applications only exist as seed data; this step makes the tracker usable by letting users create their own entries, which then appear on the dashboard and the applications list.

## Depends on
- Step 01 — Database Setup (`applications` table, `get_db()`).
- Step 02 — Registration and Step 03 — Login and Logout (`session["user_id"]`, `current_user`, `auth.css`).

## Routes
- `GET /applications/new` — render the add-application form — logged-in (redirects to `/login` otherwise)
- `POST /applications/new` — validate input, insert the application for the current user, redirect to `/applications` — logged-in

## Database changes
No schema changes. Uses the existing `applications` table (status CHECK IN `'Applied','Screening','Interview','Rejected'`).

New function in `database/db.py`:
- `create_application(user_id, company, role, applied_date, status)` — parameterised `INSERT`, explicit `commit()`, returns the new row id.
- `STATUSES` constant (tuple of the four allowed statuses) for reuse by validation and the form.

## Templates
- **Create:** `templates/add_application.html` — extends `base.html`; form with company, role, applied date (`type="date"`, defaults to today) and status select; inline field errors; Cancel link back to `/applications`.
- **Modify:**
  - `templates/applications.html` — add an "Add application" button linking to `url_for('add_application')`.
  - `templates/dashboard.html` — optional "Add application" link, shown only when `current_user` is set.

## Files to change
- `app.py` — add `GET/POST /applications/new`, `validate_application()`, import `create_application` and `STATUSES`
- `database/db.py` — add `STATUSES` and `create_application()`
- `templates/applications.html`
- `templates/dashboard.html`
- `static/css/auth.css` (or a small `form` addition) — only if existing form styles are insufficient
- `README.md` — mention the new route
- `.github/copilot-instructions.md` — note the add-application feature

## Files to create
- `templates/add_application.html`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (no password handling changes here)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Require `session["user_id"]`; visitors (including the demo-user fallback) must be redirected to `/login` and can never insert data
- Always insert with the session's `user_id`; never accept a user id from the form
- Strip company and role; both required, max 100 characters
- `applied_date` must parse as ISO `YYYY-MM-DD` and must not be in the future
- `status` must be one of `STATUSES`; reject anything else with a validation error (do not rely on the DB CHECK)
- On validation failure re-render with HTTP 400, retaining entered values and showing per-field errors
- On success redirect to `url_for("applications")`
- Use `contextlib.closing(get_db())` and explicit `commit()`
- Follow `.github/skills/jobtrack-ui-designer/SKILL.md` for the visual style

## Definition of done
- [ ] `python app.py` starts without errors
- [ ] Visiting `/applications/new` logged out redirects to `/login`
- [ ] Logged in, `/applications/new` shows company, role, date and status fields; date defaults to today
- [ ] Submitting valid data redirects to `/applications` and the new row appears with a formatted date and correct status badge
- [ ] The new application also appears on the dashboard and increases the total count
- [ ] Empty company or role shows a field error with status 400 and keeps other entered values
- [ ] An invalid or future date and an invalid status are rejected with errors
- [ ] A new application is visible only to the user who created it
- [ ] POSTing without a session does not create a row
- [ ] The "Add application" button is present on `/applications`
- [ ] New CSS contains no hardcoded hex colours; the page extends `base.html`
