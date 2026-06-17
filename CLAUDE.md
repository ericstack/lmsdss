# CLAUDE.md — LMSDSS

Guidance for working in this repo. Keep it current when structure/conventions change.

## What this is
Library Management System + Decision Support System. The original PHP/MySQL app is
being migrated to **Django REST Framework + React (Vite)**. Migration work lives on
the `migration/django-react` branch.

## Layout
| Path | What |
|------|------|
| `backend/` | Django 5.1 + DRF API. Apps under `backend/apps/`: `members`, `catalog`, `circulation`, `engagement`, `dss`. |
| `frontend/` | React 18 + Vite SPA. Charts use Recharts. |
| `legacy/` | Original PHP app — **reference only, do not modify**. |
| `docs/` | `MIGRATION_PARITY.md` maps every legacy `action.php` handler → new endpoint. |

## Running (local dev, SQLite — no MySQL needed)
Backend:
```bash
cd backend && python -m venv .venv && .venv/Scripts/activate   # Windows
pip install -r requirements.txt
DB_ENGINE=django.db.backends.sqlite3 SECRET_KEY=dev DEBUG=True python manage.py migrate
DB_ENGINE=django.db.backends.sqlite3 SECRET_KEY=dev DEBUG=True python manage.py runserver 8001
```
Frontend:
```bash
cd frontend && npm install
VITE_API_TARGET=http://127.0.0.1:8001 npm run dev   # proxies /api to the backend
```

## Tests
```bash
cd backend && DB_ENGINE=django.db.backends.sqlite3 SECRET_KEY=test-key-long-enough-32-bytes python manage.py test
```

## Conventions & gotchas
- All Django apps live under the `apps/` package — `apps/__init__.py` **must exist**
  (without it, test discovery silently finds 0 tests).
- DB engine is env-driven (`DB_ENGINE`): MySQL in prod, `sqlite3` for dev/tests.
- Auth is JWT (`/api/auth/login/`, `/api/auth/refresh/`, `/api/auth/me/`). Members
  (faculty/student, `access >= 4`) log in through the **same** login endpoint and get
  a dedicated read-only dashboard; staff get the admin UI.
- Passwords: PBKDF2; legacy MD5 hashes verify once then auto-upgrade on login
  (`apps/members/hashers.py`). Never reintroduce raw MD5.
- Secrets come from `.env` (see `.env.example`). Never hardcode credentials/keys.
- A member's `username` is also their borrowing `member_id`; renaming a member
  cascades to `Borrowing.member_id` (see `MeView.patch`).
- SMS gateway defaults to the `console` backend (logs only); `http` backend +
  `SMS_API_KEY` for real sends. See `apps/engagement/sms.py`.
- DSS analytics endpoints back the staff dashboard charts: `/api/dss/summary/`,
  `/api/dss/trend/`, `/api/dss/categories/`, `/api/dss/popular-books/`,
  `/api/dss/recommendations/`.
- Legacy DB migration: `python manage.py etl_legacy` (idempotent; needs `LEGACY_DB_*`).
- Port 8000 may be occupied by another local app — this project uses **8001** for the
  backend; the Vite proxy target is set via `VITE_API_TARGET`.

## When adding features
- New resource → ModelViewSet + serializer + route in `config/urls.py`; add `=id` to
  `search_fields` so numeric IDs are searchable.
- New React resource page → reuse `CrudResource` + `ResourceForm` (config-driven).
- Add/extend tests under each app's `tests.py`; keep `manage.py test` green.
- Update `docs/MIGRATION_PARITY.md` when you cover a legacy action.
