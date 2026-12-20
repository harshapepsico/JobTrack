# JobTrack

A simple, minimalistic web app to track your job applications in one place.

Keep tabs on the companies you've applied to, the roles you're pursuing, application dates, and the current status of each application.

## Features

- **Dashboard** – your job search overview at a glance
- **Total Applications** – how many applications you're tracking
- **Recent Applications** – your latest 5 applications in a clean table
- **All Applications** – full list at `/applications` ("View all" on the dashboard)
- **Application Status** – Applied, Screening, Interview or Rejected
- **Per-user data** – every application belongs to a user (SQLite-backed)
- **Registration** – create an account at `/register` (hashed passwords, session login)
- **Add Application** – logged-in users add applications at `/applications/new`
- **Login / Logout** – sign in at `/login`; sign out via the profile menu (`POST /logout`)
- **Sidebar layout** – left nav (Dashboard, Applications, Analytics); visitors see a "Get started" menu (Register / Login) top right
- **Analytics** – placeholder "Coming soon" page at `/analytics`
- **Application details** – a three-dot menu on each row opens "View more" (`/applications/<id>`) showing salary, location and an optional resume (PDF/DOC/DOCX, max 5 MB, stored in `uploads/`, downloadable at `/applications/<id>/resume`)

## Tech Stack

| Layer    | Technology                                          |
| -------- | --------------------------------------------------- |
| Backend  | Flask, Jinja2 templates                             |
| Database | SQLite (standard library `sqlite3`, no ORM)         |
| Frontend | Vanilla CSS/JS, Lucide icons (CDN)                  |
| Fonts    | Inter, Newsreader                                   |

## Project Structure

```
JobTracking/
├── app.py                  # Flask app and routes (dashboard, applications, auth)
├── database/
│   └── db.py               # Connection, schema, seed data, queries
├── templates/
│   ├── base.html           # Shared layout (brand, profile menu)
│   ├── dashboard.html      # Total applications and recent table
│   ├── applications.html   # Full applications list
│   ├── _applications_table.html  # Table shared by dashboard and list
│   ├── add_application.html  # Add-application form (with optional salary, location, resume)
│   ├── application_detail.html  # "View more" details page
│   ├── login.html          # Sign-in form
│   └── register.html       # Registration form
└── static/
    ├── css/
    │   ├── base.css        # Design tokens and layout
    │   ├── dashboard.css   # Table and status badges
    │   ├── application_detail.css  # Details page styles
    │   └── auth.css        # Auth form styles
    └── js/app.js           # Lucide icons and dropdown/row menus
```

Uploaded resumes are saved to `uploads/` (git-ignored, created on first upload).

## Database

`jobtrack.db` is created and seeded automatically on first run.

- **users** – `id`, `name`, `email` (unique), `password_hash`, `created_at`
- **applications** – `id`, `user_id`, `company`, `role`, `applied_date`, `status`, `created_at`, plus optional `salary`, `location`, `resume_filename`, `resume_path`

Existing databases are migrated automatically on startup: missing columns are added and existing rows are kept.

A demo user (`demo@jobtrack.com` / `demo1234`) is seeded with sample applications. Visitors who aren't logged in see the demo user's data.

## Getting Started

```bash
pip install flask
python app.py
```

Then open <http://127.0.0.1:5000/>.

## AI Workflow (Copilot CLI)

Project skills live in `.github/skills/<name>/SKILL.md` and custom agents in `.github/agents/`.

| Command                          | What it does                                                        |
| -------------------------------- | ------------------------------------------------------------------- |
| `/create-spec`                   | Write a feature spec in `.github/specs/`                            |
| `/test-feature <spec>`           | Test-writer agent writes `tests/test_<spec>.py` (underscores), then test-runner runs it |
| `/code-review-feature <spec>`    | Security and quality reviewer agents run in parallel, then a combined report |
| `/ship-feature`                  | Commit, push, open and squash-merge the PR, clean up branches       |
| `/update-notes`                  | Add an entry to `notes.txt`                                         |
| `/seed-applications`             | Seed dummy applications for a user                                  |

Agents: `JobTrack-test-writer`, `JobTrack-test-runner`, `JobTrack-security-reviewer`, `JobTrack-quality-reviewer`.

Testing needs `pip install pytest`.