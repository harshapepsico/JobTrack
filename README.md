JobTrack

A simple and minimalistic web application to track your job applications in one place.

JobTrack helps you keep track of the companies you've applied to, the roles you're pursuing, application dates, and the current status of each application.

Features

Dashboard: View your job application overview in one place.

Total Applications: Quickly see the total number of applications tracked.

Recent Applications: View your latest applications in an organized table.

Add Application: Add a new job application through a simple modal form.

Application Status: Track the progress of each application.

Tech Stack

Flask with server-rendered Jinja2 templates, vanilla CSS/JS, and Lucide icons (CDN). Fonts: Inter and Newsreader.

Project Structure

app.py: Flask app and dashboard route (reads from SQLite).

database/db.py: SQLite connection, schema creation, seed data and queries. The database file `jobtrack.db` is created automatically on first run.

templates/base.html: Shared layout with header (brand and profile avatar).

templates/dashboard.html: Landing page with total applications and recent applications table.

static/css/base.css, static/css/dashboard.css: Design tokens, layout, table and status badges (Applied, Interview, Rejected, Screening).

static/js/app.js: Initializes Lucide icons.

Running Locally

pip install flask
python app.py

Then open http://127.0.0.1:5000/.

Note: The Add Application modal is not implemented yet.