import os
import sqlite3
from datetime import datetime

from flask import Flask, redirect, render_template, request, session, url_for

from database.db import (
    DEMO_EMAIL,
    create_user,
    get_recent_applications,
    get_total_applications,
    get_user_by_email,
    get_user_by_id,
    init_db,
    seed_db,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")

init_db()
seed_db()


@app.context_processor
def inject_current_user():
    user_id = session.get("user_id")
    return {"current_user": get_user_by_id(user_id) if user_id else None}


def format_date(iso_date):
    return datetime.strptime(iso_date, "%Y-%m-%d").strftime("%d %b %Y")


@app.route("/")
def dashboard():
    # Logged-in users see their own data; visitors fall back to the seeded demo user.
    user_id = session.get("user_id") or get_user_by_email(DEMO_EMAIL)["id"]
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


def validate_registration(name, email, password, confirm):
    errors = {}
    if not name:
        errors["name"] = "Name is required."
    local, _, domain = email.partition("@")
    if not local or not domain or "@" in domain:
        errors["email"] = "Enter a valid email address."
    if len(password) < 8:
        errors["password"] = "Password must be at least 8 characters."
    elif password != confirm:
        errors["confirm"] = "Passwords do not match."
    return errors


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "GET":
        return render_template("register.html", name="", email="", errors={})

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm", "")

    errors = validate_registration(name, email, password, confirm)
    if not errors:
        try:
            user_id = create_user(name, email, password)
        except sqlite3.IntegrityError:
            errors["email"] = "An account with this email already exists."
    if errors:
        return render_template(
            "register.html", name=name, email=email, errors=errors
        ), 400

    session.clear()
    session["user_id"] = user_id
    return redirect(url_for("dashboard"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("register"))


if __name__ == "__main__":
    app.run(debug=True)
