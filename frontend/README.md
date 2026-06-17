# LMSDSS — React Frontend

React (Vite) SPA for the migrated Library Management & Decision Support System.
Talks to the Django REST API in `../backend` via JWT.

## Stack
- React 18 + React Router 6
- Vite 6 (dev server proxies `/api` and `/media` to the Django backend on :8000)
- Plain `fetch` API client with automatic JWT refresh (`src/api/client.js`)

## Pages
| Route | Purpose |
|-------|---------|
| `/login` | JWT sign-in |
| `/` | Dashboard — DSS KPI cards + most-borrowed table |
| `/books` | Searchable, paginated book catalog |
| `/students` | Student directory |
| `/borrowings` | Active/returned borrowings with a "Return" action |
| `/recommendations` | DSS acquisition recommendations |

## Run
```bash
cd frontend
npm install
npm run dev          # http://localhost:5173  (proxies API to :8000)
```
Make sure the backend is running on `http://127.0.0.1:8000` (see `../backend/README.md`).

## Auth flow
`login()` stores `access`/`refresh` tokens in `localStorage`. The `api()` wrapper
attaches the access token and, on a 401, transparently refreshes once before
failing. Protected routes redirect to `/login` when no token is present.

## Notes / next steps
- Create/edit forms are not yet wired (lists + return action only) — add modal
  forms posting to the same DRF endpoints.
- Consider TanStack Query for caching and React Hook Form for the forms.
