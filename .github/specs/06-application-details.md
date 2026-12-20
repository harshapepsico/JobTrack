# Spec: Application Details

## Overview
Each row in the applications table gets a three-dot actions menu at the end. Opening it shows a "View more" option that leads to a details page for that application, showing the extra information that is not part of the list: salary, location and the resume used. To support this, the `applications` table gains `salary`, `location` and resume-file columns, and the Add Application form gets matching fields, including an optional resume file upload. All three are optional, and the resume is never shown in the normal list views. This keeps the list minimal while letting users keep richer per-application records.

## Depends on
- Step 01 — Database Setup (`applications` table, seed data)
- Step 03 — Login and Logout (`session["user_id"]`)
- Step 04 — Add Application (`/applications/new`, `validate_application()`, `create_application()`)
- Step 05 — Sidebar Layout (app shell, dropdown toggle in `app.js`, `_applications_table.html` shared partial)

## Routes
- `GET /applications/<int:application_id>` — render the details page for one application (company, role, applied date, status, salary, location, resume) — public: logged-in users see only their own applications, visitors only the seeded demo user's (via `effective_user_id()`); returns 404 if the application does not exist or belongs to another user
- `GET /applications/<int:application_id>/resume` — download the uploaded resume as an attachment — same access rules as the details page; 404 if the application is not visible to the user or has no resume
- `GET/POST /applications/new` — existing route, extended to accept optional `salary`, `location` text fields and an optional `resume` file upload (`multipart/form-data`) — logged-in only

## Database changes
Add four nullable columns to `applications`:
- `salary TEXT` — optional free text (e.g. "₹18 LPA", "$120,000")
- `location TEXT` — optional free text (e.g. "Bengaluru, India" or "Remote")
- `resume_filename TEXT` — original (sanitised) file name shown to the user
- `resume_path TEXT` — server-generated unique stored file name inside the uploads folder (never the user-supplied name)

Uploaded files are saved on disk in an `uploads/` folder at the project root (created on demand, added to `.gitignore`), not in the database.

Rules:
- Update the `CREATE TABLE IF NOT EXISTS applications` statement to include the new columns for fresh databases.
- Existing databases must be migrated in `init_db()` idempotently: read `PRAGMA table_info(applications)` and run `ALTER TABLE applications ADD COLUMN ...` only for missing columns. Existing rows keep `NULL` values and no data is lost.
- `seed_db()` stays idempotent; extend `SEED_APPLICATIONS` so demo rows have salary and location (seed rows have no resume file).
- New query helper `get_application(user_id, application_id)` returns the full row filtered by both `id` and `user_id`, or `None`.
- `create_application()` accepts optional `salary`, `location`, `resume_filename`, `resume_path` (default `None`); empty strings are stored as `NULL`.
- `get_recent_applications()` / `get_all_applications()` must not select the resume columns.

## Templates
- **Create:** `templates/application_detail.html` — extends `base.html`; back link to `/applications`; header with company, role and status badge; a card with a definition-style grid: Applied date, Salary, Location, Resume. Resume shows the original file name as a download link (Lucide `file-text` icon) to the resume route. Missing values render as a muted "Not provided".
- **Modify:**
  - `templates/_applications_table.html` — add a final (header-less, narrow) actions column with a three-dot button (Lucide `more-horizontal`, `aria-label="Actions for <company>"`, `aria-haspopup="menu"`, `aria-expanded`) that toggles a small dropdown containing one "View more" link to `url_for('application_detail', application_id=app.id)`.
  - `templates/add_application.html` — form gets `enctype="multipart/form-data"`; add optional Salary, Location inputs and a Resume file input (`accept=".pdf,.doc,.docx"`, hint "PDF, DOC or DOCX, up to 5 MB"), all labelled "optional", with error display and text value retention (file inputs cannot be re-populated); no `required` attribute.
  - `templates/dashboard.html`, `templates/applications.html` — only if needed for the shared partial (rows must carry `id`).

## Files to change
- `database/db.py` — schema, migration, seed data, `get_application()`, extended `create_application()`
- `app.py` — `shape_applications()` includes `id`; new `application_detail` route; `add_application` reads and validates the new fields; `validate_application()` length checks
- `templates/_applications_table.html`
- `templates/add_application.html`
- `static/css/base.css` — row-actions dropdown styles (if shared); details page styles may live in the new stylesheet
- `static/js/app.js` — reuse the existing `data-menu-toggle` handling for row menus (only extend if required, e.g. positioning inside a scrolling `.table-wrap`)
- `.gitignore` — ignore `uploads/`
- `README.md` — mention the new routes and fields
- `.github/copilot-instructions.md` — note the new columns, route and details page

## Files to create
- `templates/application_detail.html`
- `static/css/application_detail.css` — loaded through the `head` block
- `tests/test_06_application_details.py` (created later by `/test-feature`, not during implementation)

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (no password handling changes)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Follow `.github/skills/jobtrack-ui-designer/SKILL.md`: minimal, 8px grid, subtle borders, Lucide icons, no frameworks
- Salary, location and resume are all optional; text validation only enforces max lengths (salary ≤ 50, location ≤ 100) and trims whitespace
- Resume upload rules: allowed extensions `.pdf`, `.doc`, `.docx` only (case-insensitive); max 5 MB (set `MAX_CONTENT_LENGTH` and add a 413 handler or equivalent that re-renders the form with an error); an empty file input means "no resume"
- Sanitise the original name with `werkzeug.utils.secure_filename`; store the file under a generated unique name (e.g. `uuid4().hex` + extension) in `uploads/`; never use the user-supplied name as a path; serve downloads with `send_from_directory` and `as_attachment=True`
- Save the file only after text validation passes; if the DB insert fails, delete the saved file
- The resume must not appear on the dashboard or `/applications` list pages
- `uploads/` is git-ignored and must not be served by Flask's static route
- `get_application()` must filter by `user_id` as well as `id`; another user's application id must return 404, never its data
- Jinja autoescaping must stay on; the original file name is always rendered escaped
- Row menu must be keyboard accessible (button focusable, Escape and outside click close it, `aria-expanded` updated) and must not be clipped by the table's scroll container
- `init_db()`/`seed_db()` stay idempotent and safe to run on an existing `jobtrack.db`
- Details page works at mobile width (≈375px)

## Definition of done
- [ ] `python app.py` starts without errors, including against an existing pre-change `jobtrack.db`
- [ ] The `applications` table has nullable `salary`, `location`, `resume_filename` and `resume_path` columns, and existing rows are preserved
- [ ] Every row on `/` and `/applications` shows a three-dot button at the end; clicking it opens a menu with "View more"
- [ ] The menu closes on outside click and on Escape
- [ ] "View more" opens `/applications/<id>` showing company, role, status badge, applied date, salary, location and resume
- [ ] Fields with no value display "Not provided"
- [ ] The resume is not visible in the dashboard or applications list
- [ ] `/applications/new` shows optional Salary, Location and a Resume file upload; submitting with all three empty succeeds
- [ ] Submitting with values and a PDF saves them; the details page shows them and the resume link downloads the same file under its original name
- [ ] Uploading a disallowed type (e.g. `.exe`) or a file over 5 MB is rejected with an inline error and no file is saved
- [ ] Another user's resume URL returns 404; an application without a resume returns 404 on the resume route
- [ ] Over-length values return 400 with an inline error and keep the entered values
- [ ] A logged-in user requesting another user's application id gets 404
- [ ] Visitors can open details for demo rows; a non-existent id returns 404
- [ ] The details page has a back link to `/applications` and is usable at mobile width
- [ ] New CSS contains no hardcoded hex colours; all templates extend `base.html`
