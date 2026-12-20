"""Tests for spec .github/specs/05-sidebar-layout.md (black-box, spec-derived).

Requirement IDs
R1  Sidebar contains exactly Dashboard, Applications, Analytics (no AI Assistant/Profile)
R2  Current page's nav item is highlighted (active)
R3  Visitors: "Get started" button with Register (/register) and Login (/login) links
R4  Logged in: profile menu (name, email, Sign out) and NO "Get started"
R5  GET /analytics is public and shows "Coming soon" (visitors and logged in)
R6  /login and /register do not show the sidebar but still render
R7  "/" and "/applications": demo data for visitors, own data after login, no leakage
R8  /applications/new still redirects to /login when logged out (and renders when logged in)
R9  New CSS: no hardcoded hex colours outside :root in base.css
R10 All templates extend base.html
R11 Dropdown trigger is accessible (aria-haspopup / aria-expanded)
"""
import os
import re
from html.parser import HTMLParser

import pytest

from database import db

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(ROOT, "templates")
BASE_CSS = os.path.join(ROOT, "static", "css", "base.css")

NAV_LABELS = ["Dashboard", "Applications", "Analytics"]
BRAND = "JobTrack"


# ---------------------------------------------------------------- helpers
class _SidebarParser(HTMLParser):
    """Collect anchors that live inside a sidebar (<aside> or class containing 'sidebar')."""

    VOID = {"br", "img", "input", "meta", "link", "hr", "path", "circle", "line", "rect"}

    def __init__(self):
        super().__init__()
        self.stack = []  # (tag, is_sidebar)
        self.has_sidebar = False
        self.links = []  # dicts: href, text, attrs
        self._current = None

    def _in_sidebar(self):
        return any(flag for _, flag in self.stack)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        is_sidebar = tag == "aside" or "sidebar" in (attrs.get("class") or "").lower()
        if is_sidebar:
            self.has_sidebar = True
        if tag not in self.VOID:
            self.stack.append((tag, is_sidebar))
        if tag == "a" and self._in_sidebar():
            self._current = {"href": attrs.get("href"), "text": "", "attrs": attrs}
            self.links.append(self._current)

    def handle_endtag(self, tag):
        if tag == "a":
            self._current = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self._current is not None:
            self._current["text"] += data


def parse_sidebar(html):
    parser = _SidebarParser()
    parser.feed(html)
    for link in parser.links:
        link["text"] = " ".join(link["text"].split())
    return parser


def get_html(client, path):
    resp = client.get(path)
    assert resp.status_code == 200
    return resp.get_data(as_text=True)


def is_active(link):
    attrs = link["attrs"]
    cls = (attrs.get("class") or "").lower()
    return "active" in cls or attrs.get("aria-current") in ("page", "true")


@pytest.fixture
def registered_user(client):
    """A non-demo user with one distinctive application of their own."""
    user_id = db.create_user("Riya Sharma", "riya@example.com", "s3cretpass1")
    db.create_application(user_id, "ZetaCorpUnique", "Quant Wizard", "2026-12-01", "Applied")
    return {"email": "riya@example.com", "password": "s3cretpass1", "name": "Riya Sharma"}


# ---------------------------------------------------------------- R1 sidebar items
@pytest.mark.parametrize("path", ["/", "/applications", "/analytics"])
def test_sidebar_contains_exactly_three_nav_items_visitor(client, path):
    """R1: sidebar has exactly Dashboard, Applications, Analytics, in that order."""
    sidebar = parse_sidebar(get_html(client, path))
    assert sidebar.has_sidebar
    labels = [l["text"] for l in sidebar.links if l["text"] in NAV_LABELS]
    assert labels == NAV_LABELS
    nav_links = [l for l in sidebar.links if l["text"] and l["text"] != BRAND]
    assert [l["text"] for l in nav_links] == NAV_LABELS


@pytest.mark.parametrize("forbidden", ["AI Assistant"])
def test_sidebar_has_no_forbidden_items(client, forbidden):
    """R1: AI Assistant must not be a nav item."""
    sidebar = parse_sidebar(get_html(client, "/"))
    assert all(forbidden not in l["text"] for l in sidebar.links)


def test_sidebar_has_no_profile_item(client):
    """R1: no 'Profile' nav item in the sidebar."""
    sidebar = parse_sidebar(get_html(client, "/"))
    assert all(l["text"] != "Profile" for l in sidebar.links)


def test_sidebar_shows_brand_name(client):
    """R1: brand 'JobTrack' is present on the shell."""
    assert "JobTrack" in get_html(client, "/")


def test_sidebar_same_items_after_login(client, login):
    """R1: logged-in users also see exactly the three items."""
    login()
    sidebar = parse_sidebar(get_html(client, "/"))
    assert [l["text"] for l in sidebar.links if l["text"] and l["text"] != BRAND] == NAV_LABELS


@pytest.mark.parametrize(
    "label,href",
    [("Dashboard", "/"), ("Applications", "/applications"), ("Analytics", "/analytics")],
)
def test_sidebar_nav_links_point_to_routes(client, label, href):
    """R1: each nav item links to its route."""
    sidebar = parse_sidebar(get_html(client, "/"))
    link = next(l for l in sidebar.links if l["text"] == label)
    assert link["href"] == href


# ---------------------------------------------------------------- R2 active highlighting
@pytest.mark.parametrize(
    "path,label",
    [("/", "Dashboard"), ("/applications", "Applications"), ("/analytics", "Analytics")],
)
def test_sidebar_highlights_only_current_page(client, path, label):
    """R2: exactly the current page's item is active."""
    sidebar = parse_sidebar(get_html(client, path))
    active = [l["text"] for l in sidebar.links if l["text"] in NAV_LABELS and is_active(l)]
    assert active == [label]


# ---------------------------------------------------------------- R3 visitor Get started
def test_visitor_sees_get_started_button(client):
    """R3: 'Get started' shown to visitors."""
    assert "Get started" in get_html(client, "/")


def test_visitor_get_started_menu_links_to_register_and_login(client):
    """R3: dropdown offers Register -> /register and Login -> /login."""
    html = get_html(client, "/")
    assert re.search(r'<a[^>]+href="/register"[^>]*>.*?Register.*?</a>', html, re.S)
    assert re.search(r'<a[^>]+href="/login"[^>]*>.*?Login.*?</a>', html, re.S)


@pytest.mark.parametrize("path", ["/applications", "/analytics"])
def test_visitor_sees_get_started_on_other_pages(client, path):
    """R3: top bar is part of the shell on every page."""
    assert "Get started" in get_html(client, path)


def test_visitor_does_not_see_sign_out(client):
    """R3/R4: visitors have no profile menu / Sign out."""
    assert "Sign out" not in get_html(client, "/")


def test_get_started_trigger_is_accessible(client):
    """R11: the trigger declares aria-haspopup and aria-expanded."""
    html = get_html(client, "/")
    button = re.search(r"<button[^>]*>\s*(?:<[^>]+>\s*)*Get started", html, re.S)
    assert button, "Get started should be a button"
    assert "aria-haspopup" in button.group(0)
    assert "aria-expanded" in button.group(0)


# ---------------------------------------------------------------- R4 logged-in profile menu
def test_logged_in_has_no_get_started(client, login):
    """R4: 'Get started' replaced after login."""
    login()
    assert "Get started" not in get_html(client, "/")


def test_logged_in_profile_menu_shows_name_email_and_sign_out(client, registered_user, login):
    """R4: profile menu shows name, email, Sign out."""
    login(registered_user["email"], registered_user["password"])
    html = get_html(client, "/")
    assert registered_user["name"] in html
    assert registered_user["email"] in html
    assert "Sign out" in html


def test_sign_out_is_post_form_to_logout(client, login):
    """R4: Sign out uses POST /logout (Step 03)."""
    login()
    html = get_html(client, "/")
    assert re.search(r'<form[^>]+action="/logout"', html)
    assert re.search(r'<form[^>]+method="post"', html, re.I)


def test_logged_in_menu_trigger_is_accessible(client, login):
    """R11: the profile menu trigger declares aria-haspopup and aria-expanded."""
    login()
    html = get_html(client, "/")
    button = re.search(r"<button[^>]*aria-label=\"Profile\"[^>]*>", html)
    assert button, "profile menu trigger should be a button"
    assert "aria-haspopup" in button.group(0)
    assert "aria-expanded" in button.group(0)


def test_logged_in_menu_has_no_register_or_login_links(client, login):
    """R4: no visitor Register/Login menu after login."""
    login()
    html = get_html(client, "/")
    assert not re.search(r'<a[^>]+href="/register"', html)


def test_after_sign_out_get_started_returns(client, login):
    """R3/R4: logging out brings back visitor controls."""
    login()
    client.post("/logout")
    assert "Get started" in get_html(client, "/")


# ---------------------------------------------------------------- R5 analytics
def test_analytics_public_shows_coming_soon(client):
    """R5: visitors can open /analytics and see 'Coming soon' (no redirect)."""
    resp = client.get("/analytics")
    assert resp.status_code == 200
    assert "Coming soon" in resp.get_data(as_text=True)


def test_analytics_logged_in_shows_coming_soon(client, login):
    """R5: logged-in users also see it."""
    login()
    resp = client.get("/analytics")
    assert resp.status_code == 200
    assert "Coming soon" in resp.get_data(as_text=True)


def test_analytics_does_not_show_application_data(client):
    """R5: analytics page contains only the message, no queried data."""
    html = get_html(client, "/analytics")
    assert "Microsoft" not in html and "Atlassian" not in html


# ---------------------------------------------------------------- R6 auth pages
@pytest.mark.parametrize("path", ["/login", "/register"])
def test_auth_pages_render_without_sidebar(client, path):
    """R6: auth pages render and hide the sidebar."""
    resp = client.get(path)
    assert resp.status_code == 200
    sidebar = parse_sidebar(resp.get_data(as_text=True))
    assert not sidebar.has_sidebar
    assert not any(l["text"] in NAV_LABELS for l in sidebar.links)


def test_login_page_has_form(client):
    """R6: login page still works (form present)."""
    html = get_html(client, "/login")
    assert 'name="email"' in html and 'name="password"' in html


def test_register_page_has_form(client):
    """R6: register page still works (form present)."""
    html = get_html(client, "/register")
    assert 'name="email"' in html and 'name="password"' in html


def test_login_flow_still_works(client):
    """R6: POST /login with demo credentials redirects to dashboard."""
    resp = client.post("/login", data={"email": db.DEMO_EMAIL, "password": db.DEMO_PASSWORD})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/")


# ---------------------------------------------------------------- R7 data
@pytest.mark.parametrize("path", ["/", "/applications"])
def test_visitor_sees_demo_data(client, path):
    """R7: visitors see seeded demo applications."""
    html = get_html(client, path)
    assert "Microsoft" in html
    assert "Atlassian" in html


@pytest.mark.parametrize("path", ["/", "/applications"])
def test_logged_in_sees_own_data_only(client, registered_user, login, path):
    """R7: own data shown, demo data not leaked."""
    login(registered_user["email"], registered_user["password"])
    html = get_html(client, path)
    assert "ZetaCorpUnique" in html
    assert "Microsoft" not in html
    assert "Atlassian" not in html


def test_visitor_does_not_see_other_users_data(client, registered_user):
    """R7: a registered user's data is not visible to visitors."""
    assert "ZetaCorpUnique" not in get_html(client, "/")
    assert "ZetaCorpUnique" not in get_html(client, "/applications")


def test_new_user_sees_empty_dashboard_not_demo(client):
    """R7: a fresh user has no applications and must not see demo rows."""
    client.post(
        "/register",
        data={
            "name": "New Person",
            "email": "new@example.com",
            "password": "password123",
            "confirm": "password123",
        },
    )
    html = get_html(client, "/")
    assert "Microsoft" not in html
    assert "New Person" in html


# ---------------------------------------------------------------- R8 add application
def test_add_application_redirects_to_login_when_logged_out(client):
    """R8: still redirects visitors to /login."""
    resp = client.get("/applications/new")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_add_application_renders_when_logged_in(client, login):
    """R8: still renders for logged-in users, inside the shell."""
    login()
    resp = client.get("/applications/new")
    assert resp.status_code == 200
    assert parse_sidebar(resp.get_data(as_text=True)).has_sidebar


# ---------------------------------------------------------------- R9 CSS
def _strip_root_blocks(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i = [], 0
    while i < len(css):
        m = re.compile(r":root\s*\{").search(css, i)
        if not m:
            out.append(css[i:])
            break
        out.append(css[i:m.start()])
        depth, j = 1, m.end()
        while j < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[j], 0)
            j += 1
        i = j
    return "".join(out)


def test_base_css_has_no_hex_colours_outside_root():
    """R9: colours must come from CSS variables; hex only allowed in :root tokens."""
    with open(BASE_CSS, encoding="utf-8") as fh:
        outside = _strip_root_blocks(fh.read())
    assert re.findall(r"#[0-9a-fA-F]{3,8}\b", outside) == []


def test_base_css_defines_root_tokens():
    """R9: tokens live in :root."""
    with open(BASE_CSS, encoding="utf-8") as fh:
        assert ":root" in fh.read()


# ---------------------------------------------------------------- R10 templates
def _page_templates():
    # Files starting with "_" are partials included by pages, not pages themselves.
    return sorted(
        f for f in os.listdir(TEMPLATES_DIR) if f.endswith(".html") and not f.startswith("_")
        and f != "base.html"
    )


@pytest.mark.parametrize("name", _page_templates())
def test_page_templates_extend_base(name):
    """R10: every page template extends base.html (directly or via base_bare.html)."""
    with open(os.path.join(TEMPLATES_DIR, name), encoding="utf-8") as fh:
        assert re.search(r"{%\s*extends\s+[\"']base(_bare)?\.html[\"']\s*%}", fh.read())


def test_analytics_template_exists():
    """R5/R10: templates/analytics.html exists."""
    assert "analytics.html" in _page_templates()
