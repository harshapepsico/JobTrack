from flask import Flask, render_template

app = Flask(__name__)

# Placeholder data matching the Figma design until the database is wired up.
TOTAL_APPLICATIONS = 24
RECENT_APPLICATIONS = [
    {"company": "Google", "role": "Software Engineer", "date": "19 Dec 2026", "status": "Applied"},
    {"company": "Microsoft", "role": "Software Developer", "date": "17 Dec 2026", "status": "Interview"},
    {"company": "Amazon", "role": "SDE I", "date": "15 Dec 2026", "status": "Rejected"},
    {"company": "Adobe", "role": "Frontend Engineer", "date": "12 Dec 2026", "status": "Applied"},
    {"company": "Atlassian", "role": "Backend Engineer", "date": "10 Dec 2026", "status": "Screening"},
]


@app.route("/")
def dashboard():
    return render_template(
        "dashboard.html",
        total=TOTAL_APPLICATIONS,
        applications=RECENT_APPLICATIONS,
    )


if __name__ == "__main__":
    app.run(debug=True)
