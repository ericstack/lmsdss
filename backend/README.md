# LMSDSS — Django + DRF Backend

Migration of the legacy PHP Library Management & Decision Support System to a
Django REST Framework API. Pairs with a React (Vite) frontend (`../frontend`, TBD).

## Stack
- Django 5.1 + Django REST Framework
- JWT auth (`djangorestframework-simplejwt`)
- MySQL (prod) / SQLite (local dev)
- pandas + scikit-learn for the DSS analytics layer

## Apps
| App | Replaces (legacy tables) |
|-----|--------------------------|
| `members` | `users`, `students`, `faculty`, `departments`, `courses` |
| `catalog` | `book`, `authors`, `publishers`, `catalogue`, `libraries` |
| `circulation` | `borrow_book`, `borrow_details`, `book_request`, `over_due`, `logs` |
| `engagement` | `announcements`, `feedback`, `notification`, `message_board` |
| `dss` | analytics/reporting (new — was vaporware in the PHP app) |

## Quick start
```bash
cd backend
python -m venv .venv && source .venv/Scripts/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                     # then edit

# Local dev with SQLite (no MySQL needed):
DB_ENGINE=django.db.backends.sqlite3 python manage.py migrate
DB_ENGINE=django.db.backends.sqlite3 python manage.py createsuperuser
DB_ENGINE=django.db.backends.sqlite3 python manage.py runserver
```

## Key API endpoints
- `POST /api/auth/login/` → `{access, refresh}` (JWT)
- `POST /api/auth/refresh/`
- `/api/books/`, `/api/students/`, `/api/faculty/`, `/api/users/`,
  `/api/borrowings/`, `/api/book-requests/`, `/api/announcements/` … (full CRUD)
- `POST /api/borrowings/{id}/return_book/` — mark a borrowing returned
- `GET /api/dss/summary/` — dashboard KPIs
- `GET /api/dss/popular-books/?days=90` — usage trends
- `GET /api/dss/recommendations/` — acquisition recommendations (demand vs. stock)

## Tests
```bash
DB_ENGINE=django.db.backends.sqlite3 python manage.py test
```
19 API tests cover JWT auth + legacy-MD5 upgrade, the faculty auto-user and
request/feedback notification signals, book/student CRUD with ID search, the
issue → availability-check → return / reserve circulation flow, the maintenance
singleton, and the DSS summary/popular endpoints.

## Security improvements over the legacy app
- ORM everywhere → no SQL injection (legacy: raw string concatenation)
- Real password hashing (PBKDF2); legacy MD5 hashes verified once then
  auto-upgraded on first login (`apps/members/hashers.py`)
- JWT + DRF permission classes enforced server-side (legacy: auth bypass via URL params)
- Secrets in `.env`, never in source (legacy: DB root password & SMS key hardcoded)
- `ImageField` upload validation (legacy: unrestricted `move_uploaded_file`)

## Data migration (legacy db_lms → new models)
The `etl_legacy` management command migrates the old PHP MySQL database into the
new models. Point it at the legacy DB with `LEGACY_DB_*` vars in `.env`, then:

```bash
python manage.py migrate                 # build the new schema first
python manage.py etl_legacy --dry-run    # preview counts, roll back
python manage.py etl_legacy              # migrate for real
python manage.py etl_legacy --only books # re-run a single step
python manage.py etl_legacy --flush      # wipe target rows, then import
```

It is **idempotent** (re-running matches on natural keys and updates in place)
and handles the legacy schema's quirks:
- comma-separated `book.author` ids → `Book.authors` M2M
- repeated `borrow_no` rows in `borrow_book` → one `Borrowing` header + `BorrowItem` lines,
  joined with `borrow_details` for member/lifecycle
- legacy MD5 `users.password` → stored as `unsalted_md5$…` so users log in and get
  auto-upgraded to PBKDF2 on first successful login
- typo columns (`contacs`, `maintenace`) and image-path prefixes normalized

Steps tolerate missing tables/columns and report what they skip rather than aborting.
