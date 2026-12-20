"""Tests for spec 06 - Application Details (.github/specs/06-application-details.md).

Spec requirement IDs used in docstrings:
  R1  Details page GET /applications/<id> shows company, role, date, status,
      salary, location, resume; 404 if missing / other user's
  R2  Visitors see only demo user's applications
  R3  Resume route: attachment, original filename; 404 if not visible / no resume
  R4  Add form accepts optional salary, location, resume; all-empty succeeds
  R5  Validation: salary <= 50, location <= 100 -> 400 with values kept
  R6  Upload rules: pdf/doc/docx (case-insensitive) ok; other types and > 5 MB rejected, no file saved
  R7  Missing values render "Not provided"
  R8  List pages: three-dot menu with "View more" link; resume never shown
  R9  DB: new nullable columns, idempotent migration, rows preserved
  R10 /applications/new is logged-in only
  R11 Details page has back link to /applications
"""
import io
import os
import sqlite3

import pytest

from database import db

MB = 1024 * 1024


@pytest.fixture
def upload_dir(tmp_path, monkeypatch):
    import app as app_module

    path = tmp_path / "uploads"
    monkeypatch.setattr(app_module, "UPLOAD_DIR", str(path))
    return path


@pytest.fixture
def other_client(client):
    """A second, logged-in user with their own session."""
    import app as app_module

    second = app_module.app.test_client()
    second.post(
        "/register",
        data={
            "name": "Other User",
            "email": "other@example.com",
            "password": "otherpass123",
            "confirm": "otherpass123",
        },
    )
    second.post("/login", data={"email": "other@example.com", "password": "otherpass123"})
    return second


def valid_form(**overrides):
    data = {
        "company": "Acme Corp",
        "role": "QA Engineer",
        "applied_date": "2026-01-15",
        "status": "Applied",
        "salary": "",
        "location": "",
    }
    data.update(overrides)
    return data


def post_new(client, resume=None, **overrides):
    data = valid_form(**overrides)
    if resume is not None:
        data["resume"] = resume
    return client.post("/applications/new", data=data, content_type="multipart/form-data")


def pdf(name="cv.pdf", content=b"%PDF-1.4 hello"):
    return (io.BytesIO(content), name)


def rows_for(company):
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute("SELECT * FROM applications WHERE company = ?", (company,)).fetchall()
    finally:
        conn.close()


def demo_app_id():
    conn = sqlite3.connect(db.DB_PATH)
    try:
        return conn.execute(
            "SELECT a.id FROM applications a JOIN users u ON u.id = a.user_id "
            "WHERE u.email = ? ORDER BY a.id LIMIT 1",
            (db.DEMO_EMAIL,),
        ).fetchone()[0]
    finally:
        conn.close()


def uploaded_files(upload_dir):
    return list(upload_dir.iterdir()) if upload_dir.exists() else []


def create_with_resume(client, company="ResumeCo", name="my cv.pdf", content=b"%PDF-1.4 data"):
    resp = post_new(client, resume=pdf(name, content), company=company)
    assert resp.status_code in (200, 302)
    return rows_for(company)[0]["id"]


# ---------------------------------------------------------------- R10 auth guard
def test_add_application_get_requires_login_redirects_visitor(client):
    """R10: /applications/new is logged-in only."""
    resp = client.get("/applications/new")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_add_application_post_requires_login_and_creates_nothing(client, upload_dir):
    """R10: anonymous POST must not create a row or file."""
    resp = post_new(client, resume=pdf(), company="AnonCo")
    assert resp.status_code == 302
    assert rows_for("AnonCo") == []
    assert uploaded_files(upload_dir) == []


# ---------------------------------------------------------------- R4 form
def test_add_form_shows_optional_salary_location_resume_fields(client, login):
    """R4: form has salary, location, resume inputs, multipart, no required."""
    login()
    html = client.get("/applications/new").get_data(as_text=True)
    assert 'name="salary"' in html
    assert 'name="location"' in html
    assert 'name="resume"' in html
    assert "multipart/form-data" in html
    assert ".pdf,.doc,.docx" in html
    assert "5 MB" in html


def test_add_application_all_optional_fields_empty_succeeds(client, login, upload_dir):
    """R4: submitting with salary/location/resume empty succeeds."""
    login()
    resp = post_new(client, company="EmptyOptCo")
    assert resp.status_code == 302
    rows = rows_for("EmptyOptCo")
    assert len(rows) == 1
    assert rows[0]["salary"] is None
    assert rows[0]["location"] is None
    assert rows[0]["resume_filename"] is None
    assert rows[0]["resume_path"] is None
    assert uploaded_files(upload_dir) == []


def test_add_application_empty_file_input_means_no_resume(client, login, upload_dir):
    """R4/R6: an empty file input means no resume."""
    login()
    resp = post_new(client, resume=(io.BytesIO(b""), ""), company="NoFileCo")
    assert resp.status_code == 302
    assert rows_for("NoFileCo")[0]["resume_filename"] is None
    assert uploaded_files(upload_dir) == []


def test_add_application_with_values_and_pdf_shown_on_details(client, login, upload_dir):
    """R4/R1: salary, location and resume are saved and shown on details page."""
    login()
    resp = post_new(
        client, resume=pdf("resume.pdf"), company="FullCo", salary="₹18 LPA", location="Remote"
    )
    assert resp.status_code == 302
    app_id = rows_for("FullCo")[0]["id"]
    html = client.get(f"/applications/{app_id}").get_data(as_text=True)
    for expected in ("FullCo", "QA Engineer", "Applied", "₹18 LPA", "Remote", "resume.pdf"):
        assert expected in html
    assert len(uploaded_files(upload_dir)) == 1


def test_add_application_trims_whitespace_in_salary_and_location(client, login):
    """R5: text fields are trimmed."""
    login()
    post_new(client, company="TrimCo", salary="  $100  ", location="  Pune  ")
    row = rows_for("TrimCo")[0]
    assert row["salary"] == "$100"
    assert row["location"] == "Pune"


def test_add_application_whitespace_only_salary_stored_as_null(client, login):
    """R4/R9: blank values are stored as NULL."""
    login()
    post_new(client, company="BlankCo", salary="   ", location="   ")
    row = rows_for("BlankCo")[0]
    assert row["salary"] is None
    assert row["location"] is None


# ---------------------------------------------------------------- R5 validation
@pytest.mark.parametrize("length,ok", [(50, True), (51, False)])
def test_salary_length_boundary(client, login, length, ok):
    """R5: salary max 50 characters."""
    login()
    resp = post_new(client, company="SalaryCo", salary="9" * length)
    assert (resp.status_code == 302) is ok
    if not ok:
        assert resp.status_code == 400
        assert rows_for("SalaryCo") == []


@pytest.mark.parametrize("length,ok", [(100, True), (101, False)])
def test_location_length_boundary(client, login, length, ok):
    """R5: location max 100 characters."""
    login()
    resp = post_new(client, company="LocCo", location="L" * length)
    assert (resp.status_code == 302) is ok
    if not ok:
        assert resp.status_code == 400
        assert rows_for("LocCo") == []


def test_overlength_values_return_400_and_keep_entered_values(client, login, upload_dir):
    """R5: 400, inline error, entered text values retained, no file saved."""
    login()
    salary = "S" * 51
    location = "Z" * 101
    resp = post_new(client, resume=pdf(), company="KeepCo", salary=salary, location=location)
    assert resp.status_code == 400
    html = resp.get_data(as_text=True)
    assert salary in html
    assert location in html
    assert "KeepCo" in html
    assert "QA Engineer" in html
    assert rows_for("KeepCo") == []
    assert uploaded_files(upload_dir) == []


# ---------------------------------------------------------------- R6 uploads
@pytest.mark.parametrize("name", ["a.pdf", "a.doc", "a.docx", "A.PDF", "b.DocX"])
def test_allowed_resume_extensions_accepted(client, login, upload_dir, name):
    """R6: pdf/doc/docx accepted, case-insensitive."""
    login()
    resp = post_new(client, resume=pdf(name), company="ExtOkCo")
    assert resp.status_code == 302
    assert len(uploaded_files(upload_dir)) == 1
    assert rows_for("ExtOkCo")[0]["resume_filename"] is not None


@pytest.mark.parametrize("name", ["virus.exe", "notes.txt", "pic.png", "noextension", "x.pdf.exe"])
def test_disallowed_resume_extension_rejected_and_not_saved(client, login, upload_dir, name):
    """R6: disallowed types rejected with inline error, nothing saved."""
    login()
    resp = post_new(client, resume=pdf(name), company="BadExtCo")
    assert resp.status_code == 400
    assert "resume" in resp.get_data(as_text=True).lower()
    assert rows_for("BadExtCo") == []
    assert uploaded_files(upload_dir) == []


def test_resume_at_5mb_is_accepted(client, login, upload_dir):
    """R6: boundary - a file comfortably under/at 5 MB is accepted."""
    login()
    resp = post_new(client, resume=pdf("big.pdf", b"a" * (5 * MB - 4096)), company="FiveMbCo")
    assert resp.status_code == 302
    assert len(uploaded_files(upload_dir)) == 1


def test_resume_far_over_5mb_rejected_with_error_and_not_saved(client, login, upload_dir):
    """R6: a clearly oversized file (8 MB) is rejected, nothing saved."""
    login()
    resp = post_new(client, resume=pdf("huge.pdf", b"a" * (8 * MB)), company="HugeCo")
    assert resp.status_code in (400, 413)
    assert "5 MB" in resp.get_data(as_text=True)
    assert rows_for("HugeCo") == []
    assert uploaded_files(upload_dir) == []


def test_resume_over_5mb_rejected_with_error_and_not_saved(client, login, upload_dir):
    """R6: > 5 MB rejected with an error, no file saved, no row created."""
    login()
    resp = post_new(client, resume=pdf("huge.pdf", b"a" * (5 * MB + 1)), company="HugeCo")
    assert resp.status_code in (400, 413)
    assert "5 MB" in resp.get_data(as_text=True)
    assert rows_for("HugeCo") == []
    assert uploaded_files(upload_dir) == []


def test_stored_file_name_is_not_user_supplied_name(client, login, upload_dir):
    """Rules: stored name is server-generated, never the user-supplied name."""
    login()
    post_new(client, resume=pdf("../../evil name.pdf"), company="PathCo")
    row = rows_for("PathCo")[0]
    assert row["resume_path"] != "evil name.pdf"
    assert "/" not in row["resume_path"] and "\\" not in row["resume_path"]
    assert ".." not in row["resume_path"]
    assert row["resume_path"].lower().endswith(".pdf")
    stored = uploaded_files(upload_dir)
    assert [p.name for p in stored] == [row["resume_path"]]
    assert not (upload_dir.parent.parent / "evil name.pdf").exists()


def test_two_uploads_with_same_name_do_not_overwrite(client, login, upload_dir):
    """Rules: unique stored names."""
    login()
    post_new(client, resume=pdf("cv.pdf", b"first"), company="DupA")
    post_new(client, resume=pdf("cv.pdf", b"second"), company="DupB")
    assert len(uploaded_files(upload_dir)) == 2


def test_failed_insert_removes_saved_file(client, login, upload_dir, monkeypatch):
    """Rules: if the DB insert fails, the saved file is deleted."""
    import app as app_module

    def boom(*args, **kwargs):
        raise sqlite3.OperationalError("boom")

    monkeypatch.setattr(app_module, "create_application", boom)
    login()
    client.application.config["PROPAGATE_EXCEPTIONS"] = False
    resp = post_new(client, resume=pdf(), company="FailCo")
    assert resp.status_code == 500
    assert uploaded_files(upload_dir) == []


# ---------------------------------------------------------------- R3 download
def test_resume_download_is_attachment_with_original_filename_and_content(
    client, login, upload_dir
):
    """R3: download as attachment, original (sanitised) filename, same bytes."""
    login()
    content = b"%PDF-1.4 exact bytes \x00\x01"
    app_id = create_with_resume(client, name="my_cv.pdf", content=content)
    resp = client.get(f"/applications/{app_id}/resume")
    assert resp.status_code == 200
    disposition = resp.headers["Content-Disposition"]
    assert disposition.startswith("attachment")
    assert "my_cv.pdf" in disposition
    assert resp.data == content


def test_details_page_links_to_resume_route(client, login, upload_dir):
    """R1/R3: resume shown as a link to the resume route."""
    login()
    app_id = create_with_resume(client, name="linked.pdf")
    html = client.get(f"/applications/{app_id}").get_data(as_text=True)
    assert f"/applications/{app_id}/resume" in html
    assert "linked.pdf" in html


def test_resume_route_404_when_application_has_no_resume(client, login):
    """R3: no resume -> 404."""
    login()
    post_new(client, company="NoResumeCo")
    app_id = rows_for("NoResumeCo")[0]["id"]
    assert client.get(f"/applications/{app_id}/resume").status_code == 404


def test_resume_route_404_for_other_users_application(client, login, other_client, upload_dir):
    """R3: another user's resume URL returns 404."""
    login()
    app_id = create_with_resume(client, company="PrivateCo")
    assert client.get(f"/applications/{app_id}/resume").status_code == 200
    assert other_client.get(f"/applications/{app_id}/resume").status_code == 404


def test_resume_route_404_for_missing_id(client, login):
    """R3: unknown id -> 404."""
    login()
    assert client.get("/applications/99999/resume").status_code == 404


def test_visitor_cannot_download_logged_in_users_resume(client, login, upload_dir):
    """R3/R2: visitors only see the demo user's applications."""
    import app as app_module

    # Create a resume for a non-demo user, then try as visitor.
    other = app_module.app.test_client()
    other.post(
        "/register",
        data={"name": "V", "email": "v@example.com", "password": "pass12345", "confirm": "pass12345"},
    )
    other.post("/login", data={"email": "v@example.com", "password": "pass12345"})
    app_id = create_with_resume(other, company="VisCo")
    visitor = app_module.app.test_client()
    assert visitor.get(f"/applications/{app_id}/resume").status_code == 404
    assert visitor.get(f"/applications/{app_id}").status_code == 404


# ---------------------------------------------------------------- R1/R2 details
def test_details_page_shows_seeded_application_fields_for_demo_user(client, login):
    """R1: details page shows company, role, status, salary, location."""
    login()
    company, role, _date, status, salary, location = db.SEED_APPLICATIONS[1]
    conn = sqlite3.connect(db.DB_PATH)
    app_id = conn.execute("SELECT id FROM applications WHERE company = ?", (company,)).fetchone()[0]
    conn.close()
    html = client.get(f"/applications/{app_id}").get_data(as_text=True)
    for value in (company, role, status, salary, location):
        assert value in html


def test_details_page_has_back_link_to_applications(client, login):
    """R11: back link to /applications."""
    login()
    html = client.get(f"/applications/{demo_app_id()}").get_data(as_text=True)
    assert 'href="/applications"' in html


def test_visitor_can_open_demo_application_details(client):
    """R2: visitors can open details for demo rows."""
    resp = client.get(f"/applications/{demo_app_id()}")
    assert resp.status_code == 200


def test_details_404_for_missing_id(client, login):
    """R1: non-existent id -> 404 (visitor and logged in)."""
    assert client.get("/applications/99999").status_code == 404
    login()
    assert client.get("/applications/99999").status_code == 404


def test_visitor_details_404_for_missing_id(client):
    """R1/R2: visitor, non-existent id."""
    assert client.get("/applications/0").status_code == 404


def test_details_404_for_other_users_application(client, login, other_client):
    """R1: logged-in user requesting another user's id gets 404, no data leaked."""
    login()
    post_new(client, company="SecretCo", salary="$999,999", location="Atlantis")
    app_id = rows_for("SecretCo")[0]["id"]
    resp = other_client.get(f"/applications/{app_id}")
    assert resp.status_code == 404
    body = resp.get_data(as_text=True)
    assert "SecretCo" not in body and "$999,999" not in body


def test_new_user_cannot_see_demo_application_details(client, other_client):
    """R1: a logged-in non-demo user gets 404 for demo user's rows."""
    assert other_client.get(f"/applications/{demo_app_id()}").status_code == 404


def test_details_shows_not_provided_for_empty_fields(client, login):
    """R7: empty salary, location, resume render 'Not provided'."""
    login()
    post_new(client, company="BareCo")
    app_id = rows_for("BareCo")[0]["id"]
    html = client.get(f"/applications/{app_id}").get_data(as_text=True)
    assert html.count("Not provided") >= 3


def test_details_shows_not_provided_only_for_missing_fields(client, login):
    """R7: provided values are not replaced by 'Not provided'."""
    login()
    post_new(client, company="PartialCo", salary="$1", location="")
    app_id = rows_for("PartialCo")[0]["id"]
    html = client.get(f"/applications/{app_id}").get_data(as_text=True)
    assert "$1" in html
    assert html.count("Not provided") == 2  # location + resume


def test_details_escapes_html_in_resume_filename(client, login, upload_dir):
    """Rules: original file name is rendered escaped."""
    login()
    post_new(client, resume=pdf('<b>x</b>.pdf'), company="XssCo")
    app_id = rows_for("XssCo")[0]["id"]
    html = client.get(f"/applications/{app_id}").get_data(as_text=True)
    assert "<b>x</b>" not in html


def test_details_escapes_html_in_salary(client, login):
    """Rules: autoescaping stays on."""
    login()
    post_new(client, company="EscCo", salary="<script>1</script>")
    app_id = rows_for("EscCo")[0]["id"]
    html = client.get(f"/applications/{app_id}").get_data(as_text=True)
    assert "<script>1</script>" not in html


# ---------------------------------------------------------------- R8 list pages
@pytest.mark.parametrize("path", ["/", "/applications"])
def test_list_pages_show_three_dot_menu_with_view_more_link(client, login, path):
    """R8: each row has an actions button and a View more link."""
    login()
    html = client.get(path).get_data(as_text=True)
    company = db.SEED_APPLICATIONS[1][0]  # Microsoft
    assert f'aria-label="Actions for {company}"' in html
    assert 'aria-haspopup="menu"' in html
    assert "aria-expanded" in html
    assert "View more" in html
    assert f'href="/applications/{demo_app_id()}"' in html


def test_applications_page_has_view_more_for_every_row(client, login):
    """R8: one View more link per row."""
    login()
    html = client.get("/applications").get_data(as_text=True)
    assert html.count("View more") == len(db.SEED_APPLICATIONS)


@pytest.mark.parametrize("path", ["/", "/applications"])
def test_list_pages_visible_to_visitor_include_menu(client, path):
    """R8/R2: visitors also see the menu on demo rows."""
    html = client.get(path).get_data(as_text=True)
    assert "View more" in html


@pytest.mark.parametrize("path", ["/", "/applications"])
def test_list_pages_never_show_resume_filename(client, login, upload_dir, path):
    """R8: resume file name never appears on list pages."""
    login()
    create_with_resume(client, company="ListCo", name="secret_resume_name.pdf")
    html = client.get(path).get_data(as_text=True)
    assert "ListCo" in html or path == "/"  # dashboard shows recent rows only
    assert "secret_resume_name" not in html
    stored = rows_for("ListCo")[0]["resume_path"]
    assert stored not in html


def test_list_pages_do_not_show_salary_or_location_columns(client, login):
    """Overview: list stays minimal; salary/location live on the details page."""
    login()
    html = client.get("/applications").get_data(as_text=True)
    assert db.SEED_APPLICATIONS[0][4] not in html


# ---------------------------------------------------------------- uploads not served statically
def test_uploads_folder_not_served_by_static_route(client, login, upload_dir):
    """Rules: uploads/ must not be served by Flask's static route."""
    login()
    create_with_resume(client, company="StaticCo")
    stored = rows_for("StaticCo")[0]["resume_path"]
    assert client.get(f"/static/{stored}").status_code == 404
    assert client.get(f"/static/uploads/{stored}").status_code == 404
    assert client.get(f"/uploads/{stored}").status_code == 404


# ---------------------------------------------------------------- R9 DB
def test_db_helpers_get_application_filters_by_user_and_id(client):
    """R9: get_application returns row for owner, None otherwise."""
    conn = sqlite3.connect(db.DB_PATH)
    demo_id, owner = conn.execute(
        "SELECT a.id, a.user_id FROM applications a ORDER BY a.id LIMIT 1"
    ).fetchone(), None
    conn.close()
    app_id, user_id = demo_id
    row = db.get_application(user_id, app_id)
    assert row is not None
    assert row["id"] == app_id
    assert db.get_application(user_id + 1000, app_id) is None
    assert db.get_application(user_id, 99999) is None


def test_list_helpers_do_not_select_resume_columns(client):
    """R9: recent/all helpers omit resume columns."""
    conn = sqlite3.connect(db.DB_PATH)
    user_id = conn.execute("SELECT user_id FROM applications LIMIT 1").fetchone()[0]
    conn.close()
    for rows in (db.get_recent_applications(user_id), db.get_all_applications(user_id)):
        assert rows
        keys = set(rows[0].keys())
        assert "resume_filename" not in keys
        assert "resume_path" not in keys


def test_create_application_helper_stores_empty_strings_as_null(client):
    """R9: create_application stores '' as NULL; optional args default to None."""
    conn = sqlite3.connect(db.DB_PATH)
    user_id = conn.execute("SELECT user_id FROM applications LIMIT 1").fetchone()[0]
    conn.close()
    db.create_application(user_id, "HelperCo", "Dev", "2026-01-01", "Applied", salary="", location="")
    row = rows_for("HelperCo")[0]
    assert row["salary"] is None and row["location"] is None
    assert row["resume_filename"] is None and row["resume_path"] is None


def test_seed_rows_have_salary_and_location_and_no_resume(client):
    """R9: seed rows have salary and location, no resume."""
    conn = sqlite3.connect(db.DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM applications").fetchall()
    conn.close()
    assert len(rows) == len(db.SEED_APPLICATIONS)
    for row in rows:
        assert row["salary"]
        assert row["location"]
        assert row["resume_filename"] is None
        assert row["resume_path"] is None


def test_seed_db_remains_idempotent(client):
    """R9: re-running seed does not duplicate rows."""
    db.seed_db()
    db.seed_db()
    conn = sqlite3.connect(db.DB_PATH)
    count = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    conn.close()
    assert count == len(db.SEED_APPLICATIONS)


def _columns(path):
    conn = sqlite3.connect(path)
    try:
        return {r[1]: r for r in conn.execute("PRAGMA table_info(applications)")}
    finally:
        conn.close()


def test_fresh_db_has_nullable_new_columns(client):
    """R9: fresh DB has four nullable TEXT columns."""
    cols = _columns(db.DB_PATH)
    for name in ("salary", "location", "resume_filename", "resume_path"):
        assert name in cols
        assert cols[name][3] == 0  # notnull flag


@pytest.fixture
def old_db(tmp_path, monkeypatch):
    path = str(tmp_path / "old.db")
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            applied_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Applied'
                CHECK (status IN ('Applied','Screening','Interview','Rejected')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        INSERT INTO users (name, email, password_hash) VALUES ('Old', 'old@example.com', 'x');
        INSERT INTO applications (user_id, company, role, applied_date, status)
            VALUES (1, 'OldCo', 'Dev', '2025-05-05', 'Interview');
        INSERT INTO applications (user_id, company, role, applied_date, status)
            VALUES (1, 'OlderCo', 'Ops', '2025-04-04', 'Rejected');
        """
    )
    conn.commit()
    conn.close()
    monkeypatch.setattr(db, "DB_PATH", path)
    return path


def test_migration_adds_missing_columns_and_preserves_rows(old_db):
    """R9: init_db migrates a pre-change DB without losing data."""
    assert "salary" not in _columns(old_db)
    db.init_db()
    cols = _columns(old_db)
    for name in ("salary", "location", "resume_filename", "resume_path"):
        assert name in cols
    conn = sqlite3.connect(old_db)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM applications ORDER BY id").fetchall()
    conn.close()
    assert [(r["company"], r["role"], r["applied_date"], r["status"]) for r in rows] == [
        ("OldCo", "Dev", "2025-05-05", "Interview"),
        ("OlderCo", "Ops", "2025-04-04", "Rejected"),
    ]
    for r in rows:
        assert r["salary"] is None and r["location"] is None
        assert r["resume_filename"] is None and r["resume_path"] is None


def test_migration_is_idempotent(old_db):
    """R9: running init_db repeatedly does not fail or change data."""
    db.init_db()
    before = _columns(old_db).keys()
    db.init_db()
    db.init_db()
    assert _columns(old_db).keys() == before
    conn = sqlite3.connect(old_db)
    count = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    conn.close()
    assert count == 2


def test_migration_with_partial_columns_adds_only_missing(old_db):
    """R9: only missing columns are added (no duplicate-column error)."""
    conn = sqlite3.connect(old_db)
    conn.execute("ALTER TABLE applications ADD COLUMN salary TEXT")
    conn.execute("UPDATE applications SET salary = '$1' WHERE company = 'OldCo'")
    conn.commit()
    conn.close()
    db.init_db()
    cols = _columns(old_db)
    assert {"salary", "location", "resume_filename", "resume_path"} <= set(cols)
    conn = sqlite3.connect(old_db)
    value = conn.execute("SELECT salary FROM applications WHERE company='OldCo'").fetchone()[0]
    conn.close()
    assert value == "$1"


def test_migrated_old_row_details_show_not_provided(old_db):
    """R7/R9: a migrated row (NULL values) renders 'Not provided' on details."""
    db.init_db()
    import app as app_module

    app_module.app.config["TESTING"] = True
    c = app_module.app.test_client()
    conn = sqlite3.connect(old_db)
    conn.execute(
        "UPDATE users SET email = ?, password_hash = ? WHERE id = 1",
        (db.DEMO_EMAIL, db.generate_password_hash(db.DEMO_PASSWORD)),
    )
    conn.commit()
    conn.close()
    c.post("/login", data={"email": db.DEMO_EMAIL, "password": db.DEMO_PASSWORD})
    conn = sqlite3.connect(old_db)
    app_id = conn.execute("SELECT id FROM applications WHERE company='OldCo'").fetchone()[0]
    conn.close()
    html = c.get(f"/applications/{app_id}").get_data(as_text=True)
    assert "OldCo" in html
    assert html.count("Not provided") >= 3
