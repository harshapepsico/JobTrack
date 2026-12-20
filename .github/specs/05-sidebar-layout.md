# Spec: Sidebar Layout

## Overview
Replace the current top-header layout with an app shell: a left sidebar (brand mark + nav items Dashboard, Applications, Analytics) and a top bar with a "Get started" button on the right for visitors. Visitors who open the app see the Dashboard populated with the seeded demo data; clicking "Get started" reveals a small menu offering Register or Login. After login the dashboard keeps its current content and design, now inside the new shell. A new Analytics page shows a "Coming soon" message. The Applications page (full list) stays and becomes a sidebar item. The layout follows the reference image (blue active pill, brand mark on the left, Lucide outline icons), restricted to three items for now (no AI Assistant or Profile).

## Depends on
- Step 01 — Database Setup (demo user and seed data)
- Step 02 — Registration and Step 03 — Login and Logout (`session["user_id"]`, `current_user`, `/register`, `/login`, `POST /logout`)
- Step 04 — Add Application (Applications page and add button)

## Routes
- `GET /analytics` — render a page with a "Coming soon" message — public (visitors and logged-in users)
- `GET /` and `GET /applications` — unchanged behaviour (demo data for visitors, own data when logged in), rendered in the new shell

## Database changes
No database changes.

## Templates
- **Create:** `templates/analytics.html` — extends `base.html`; centred "Coming soon" empty state (Lucide `bar-chart-3` icon, heading, one line of muted text).
- **Modify:**
  - `templates/base.html` — replace header with sidebar + top bar. Sidebar: brand (mark + "JobTrack"), nav links Dashboard (`layout-dashboard`), Applications (`briefcase-business`), Analytics (`bar-chart-3`), active item highlighted via `request.endpoint`. Top bar right: if `current_user` is None, a "Get started" button toggling a dropdown with "Register" and "Login" links; if logged in, the existing avatar/profile menu with name, email and Sign out.
  - `templates/dashboard.html`, `templates/applications.html`, `templates/add_application.html`, `templates/login.html`, `templates/register.html` — only adjust markup if the new shell requires it (e.g. wrapper classes); dashboard content and design stay the same. Auth pages must still render correctly (they may hide the sidebar via a block).

## Files to change
- `app.py` — add `/analytics` route
- `templates/base.html`
- `static/css/base.css` — sidebar, top bar, dropdown, responsive layout, using existing tokens
- `static/js/app.js` — generalise the dropdown toggle (Get started / profile menu): click to open, outside click and Escape to close, update `aria-expanded`
- `templates/dashboard.html`, `templates/applications.html`, `templates/add_application.html`, `templates/login.html`, `templates/register.html` — only if required
- `static/css/dashboard.css`, `static/css/auth.css` — only if required
- `README.md` — mention the Analytics route and the new layout
- `.github/copilot-instructions.md` — note the app shell and `/analytics`

## Files to create
- `templates/analytics.html`
- `static/css/analytics.css` (only if base.css is not sufficient)

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug (no password handling changes)
- Use CSS variables — never hardcode hex values; add tokens to `base.css` if a needed colour (e.g. sidebar active blue) is missing
- All templates extend `base.html`
- Follow `.github/skills/jobtrack-ui-designer/SKILL.md`: minimal, 8px grid, subtle borders, no frameworks, Lucide icons only
- Only three nav items (Dashboard, Applications, Analytics); do not add AI Assistant or Profile
- "Get started" is shown only to visitors; logged-in users see the profile menu instead
- Dropdown must be keyboard accessible (`aria-haspopup`, `aria-expanded`, Escape closes)
- Sidebar collapses to a compact/top layout on small screens; tables stay usable
- The dashboard must keep showing demo data for visitors and the user's own data after login; no per-user data leakage
- Analytics page contains only the "Coming soon" message, no queries or charts

## Definition of done
- [ ] `python app.py` starts without errors
- [ ] Opening `/` logged out shows the sidebar and the dashboard with demo data
- [ ] Sidebar contains exactly Dashboard, Applications and Analytics; the current page is highlighted
- [ ] Logged out, a "Get started" button is at the top right; clicking it shows Register and Login options linking to `/register` and `/login`
- [ ] The dropdown closes on outside click and on Escape
- [ ] After registering or logging in, the dashboard shows the user's own data with the same design as before, and "Get started" is replaced by the profile menu with Sign out
- [ ] `/applications` shows the full list in the new layout
- [ ] `/analytics` shows a "Coming soon" message and works for visitors and logged-in users
- [ ] `/login`, `/register` and `/applications/new` still render and work
- [ ] The layout is usable at mobile width (≈375px)
- [ ] New CSS contains no hardcoded hex colours; all templates extend `base.html`
