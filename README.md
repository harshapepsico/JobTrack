# JobTrack

A simple, minimalistic web app to track your job applications in one place.

Keep tabs on the companies you've applied to, the roles you're pursuing, application dates, and the current status of each application.

## Features

- **Dashboard** – your job search overview at a glance
- **Total Applications** – how many applications you're tracking
- **Recent Applications** – your latest applications in a clean table
- **Application Status** – Applied, Screening, Interview or Rejected
- **Per-user data** – every application belongs to a user (SQLite-backed)
- **Registration** – create an account at `/register` (hashed passwords, session login)
- **Login / Logout** – sign in at `/login`; sign out via the profile menu (`POST /logout`)
- **Add Application** – modal form *(coming soon)*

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
├── app.py                  # Flask app, dashboard and registration routes
├── database/
│   └── db.py               # Connection, schema, seed data, queries
├── templates/
│   ├── base.html           # Shared layout (brand, profile avatar)
│   ├── dashboard.html      # Total applications and recent table
│   ├── login.html          # Sign-in form
│   └── register.html       # Registration form
└── static/
    ├── css/
    │   ├── base.css        # Design tokens and layout
    │   ├── dashboard.css   # Table and status badges
    │   └── auth.css        # Auth form styles
    └── js/app.js           # Initializes Lucide icons
```

## Database

`jobtrack.db` is created and seeded automatically on first run.

- **users** – `id`, `name`, `email` (unique), `password_hash`, `created_at`
- **applications** – `id`, `user_id`, `company`, `role`, `applied_date`, `status`, `created_at`

A demo user (`demo@jobtrack.com`) is seeded with sample applications until login is added.

## Getting Started

```bash
pip install flask
python app.py
```

Then open <http://127.0.0.1:5000/>.