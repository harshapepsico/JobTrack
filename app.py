import os
import sqlite3
from datetime import date, datetime

from flask import Flask, redirect, render_template, request, session, url_for

from database.db import (
    DEMO_EMAIL,
    STATUSES,
    authenticate_user,
    create_application,
    create_user,
    get_all_applications,
    get_recent_applications,
    get_total_applications,
    get_user_by_email,
    get_user_by_id,
    init_db,
    seed_db,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

init_db()
seed_db()


@app.context_processor
def inject_current_user():
    user_id = session.get("user_id")
    return {"current_user": get_user_by_id(user_id) if user_id else None}


def format_date(iso_date):
    return datetime.strptime(iso_date, "%Y-%m-%d").strftime("%d %b %Y")


def shape_applications(rows):
    return [
        {
            "company": row["company"],
            "role": row["role"],
            "date": format_date(row["applied_date"]),
            "status": row["status"],
        }
        for row in rows
    ]


def effective_user_id():
    # Logged-in users see their own data; visitors fall back to the seeded demo user.
    return session.get("user_id") or get_user_by_email(DEMO_EMAIL)["id"]


@app.route("/")
def dashboard():
    user_id = effective_user_id()
    return render_template(
        "dashboard.html",
        total=get_total_applications(user_id),
        applications=shape_applications(get_recent_applications(user_id)),
    )


@app.route("/applications")
def applications():
    user_id = effective_user_id()
    return render_template(
        "applications.html",
        total=get_total_applications(user_id),
        applications=shape_applications(get_all_applications(user_id)),
    )


@app.route("/analytics")
def analytics():
    # Placeholder page; real analytics are planned for a later step.
    return render_template("analytics.html")


def validate_application(company, role, applied_date, status):
    errors = {}
    if not company:
        errors["company"] = "Company is required."
    elif len(company) > 100:
        errors["company"] = "Company must be 100 characters or fewer."
    if not role:
        errors["role"] = "Role is required."
    elif len(role) > 100:
        errors["role"] = "Role must be 100 characters or fewer."
    try:
        parsed = datetime.strptime(applied_date, "%Y-%m-%d").date()
        if parsed > date.today():
            errors["applied_date"] = "Applied date cannot be in the future."
    except ValueError:
        errors["applied_date"] = "Enter a valid date."
    if status not in STATUSES:
        errors["status"] = "Choose a valid status."
    return errors


@app.route("/applications/new", methods=["GET", "POST"])
def add_application():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    today = date.today().isoformat()
    form = {"company": "", "role": "", "applied_date": today, "status": STATUSES[0]}
    if request.method == "GET":
        return render_template(
            "add_application.html", form=form, errors={}, statuses=STATUSES, today=today
        )

    form = {
        "company": request.form.get("company", "").strip(),
        "role": request.form.get("role", "").strip(),
        "applied_date": request.form.get("applied_date", "").strip(),
        "status": request.form.get("status", ""),
    }
    errors = validate_application(**form)
    if errors:
        return render_template(
            "add_application.html", form=form, errors=errors, statuses=STATUSES, today=today
        ), 400

    create_application(user_id, **form)
    return redirect(url_for("applications"))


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


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "GET":
        return render_template("login.html", email="", error=None)

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        return render_template(
            "login.html", email=email, error="Email and password are required."
        ), 400

    user = authenticate_user(email, password)
    if user is None:
        return render_template(
            "login.html", email=email, error="Invalid email or password."
        ), 401

    session.clear()
    session["user_id"] = user["id"]
    return redirect(url_for("dashboard"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1")
