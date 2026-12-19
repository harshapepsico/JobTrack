from datetime import datetime

from flask import Flask, render_template

from database.db import (
    DEMO_EMAIL,
    get_recent_applications,
    get_total_applications,
    get_user_by_email,
    init_db,
    seed_db,
)

app = Flask(__name__)

init_db()
seed_db()


def format_date(iso_date):
    return datetime.strptime(iso_date, "%Y-%m-%d").strftime("%d %b %Y")


@app.route("/")
def dashboard():
    # No login yet: show the seeded demo user's data until authentication is added.
    user_id = get_user_by_email(DEMO_EMAIL)["id"]
    applications = [
        {
            "company": row["company"],
            "role": row["role"],
            "date": format_date(row["applied_date"]),
            "status": row["status"],
        }
        for row in get_recent_applications(user_id)
    ]
    return render_template(
        "dashboard.html",
        total=get_total_applications(user_id),
        applications=applications,
    )


if __name__ == "__main__":
    app.run(debug=True)
