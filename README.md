# Jumbo Lifting Solutions

Jumbo is a website for a crane rental and lifting solutions business. It is simple, neat and useful. This repository contains a React 19/Vite single-page frontend and a Python 3.11+/FastAPI API backed by PostgreSQL.

## Project layout

- `frontend/` — React application, Vite configuration, assets, and pnpm lockfile
- `backend/app/` — FastAPI startup, routes, request schemas, SQLAlchemy models, database configuration and enquiry/email services
- `backend/migrations/` — Alembic database migrations
- `.github/workflows/` — frontend and backend CI checks
- `CHANGELOG.md` — significant project milestones

## Local development

### 1. Start PostgreSQL

Use a local PostgreSQL installation or a local container. Create a database and user matching `backend/.env.example`, or edit `DATABASE_URL` in your local `backend/.env`. Do not commit `.env` files.

### 2. Configure and start the API

```bash
cd backend
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
alembic upgrade head
uvicorn app.main:app --reload
```

The API listens at `http://localhost:8000`; interactive API docs are available at `http://localhost:8000/docs`. Backend settings are loaded from environment variables, with `python-dotenv` reading the local `backend/.env` file for development. SMTP and business email values are placeholders in the example. With placeholders, enquiries are still saved and the email notification is recorded as failed until a real provider is configured.

### 3. Start the frontend

In another terminal:

```bash
cd frontend
pnpm install --frozen-lockfile
cp .env.example .env.local
pnpm dev
```

The frontend uses same-origin `/api` by default. For separate local hosts, set `VITE_API_BASE_URL=http://localhost:8000` in `frontend/.env.local`. The API's `ALLOWED_ORIGINS` must include the exact frontend origin, including scheme and port.

## API

### `GET /health`

Returns `{"status":"ok"}`. It does not expose database or service credentials.

### `POST /api/enquiries`

Accepts JSON and returns HTTP 201 after the enquiry is saved:

```json
{
  "name": "Asha Kumar",
  "company": "Acme Construction",
  "email": "asha@example.com",
  "phone": "+91 98765 43210",
  "requirements": "Mobile crane for rooftop HVAC installation",
  "location": "Pune",
  "details": "Site access is available from the east gate.",
  "website": ""
}
```

`name` (2–120 chars), `email` (valid email, max 254 chars), and `requirements` (5–2,000 chars) are required. `company` (160), `phone` (40; international digits and common punctuation), `location` (200), and `details` (4,000) are optional. `website` is a hidden spam honeypot. Requests are limited to five per minute per client IP. Validation errors return a generic 422 response; save failures return a generic 503 response. SMTP failure does not undo a saved enquiry; its `notification_status` is marked `failed` and an ID-only warning is logged. The API intentionally has no public enquiry listing/read route.

## Environment variables

Copy `backend/.env.example` to `backend/.env` and `frontend/.env.example` to `frontend/.env.local`.

| Variable | Used by | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | API/migrations | PostgreSQL SQLAlchemy URL, e.g. `postgresql+psycopg://user:password@host:5432/database` |
| `ALLOWED_ORIGINS` | API | Comma-separated exact frontend origins |
| `SMTP_HOST`, `SMTP_PORT` | API | Email provider SMTP server and port |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | API | Email provider credentials |
| `SMTP_USE_TLS` | API | Upgrade SMTP connection with STARTTLS |
| `EMAIL_FROM` | API | Verified sender address |
| `BUSINESS_EMAIL` | API | Destination for new enquiry notifications |
| `APP_ENV`, `LOG_LEVEL` | API | Runtime environment label and log verbosity |
| `VITE_API_BASE_URL` | Frontend build | API origin when frontend and API are on different hosts; empty for same-origin routing |

The business email, SMTP provider, and hosting provider remain deployment-time decisions. Never put SMTP or database credentials in `frontend/` or any `VITE_` variable. The root `.gitignore` excludes real `.env` files while allowing `.env.example` templates.

When `APP_ENV=production`, the API refuses to start with the example database, local CORS origin, or placeholder SMTP addresses. Set `DATABASE_URL`, `ALLOWED_ORIGINS`, `SMTP_HOST`, `EMAIL_FROM`, and `BUSINESS_EMAIL` to production values. SMTP username and password must either both be configured or both be omitted for providers that do not require authentication.

## Checks

Frontend, from `frontend/`:

```bash
pnpm lint
pnpm build
```

Backend, from `backend/` with the development dependencies installed:

```bash
pytest
```

The backend tests use an isolated in-memory SQLite database and mock SMTP; they do not require PostgreSQL or send email. To verify PostgreSQL integration locally, run migrations against the configured database and submit an enquiry through `/docs` or the frontend.

## Deployment prerequisites

The service is a standard ASGI application and can run on AWS or a Hostinger plan that supports Python 3.11+, ASGI/uvicorn processes, environment variables, and PostgreSQL connectivity. Before deployment, choose a hosting plan and email provider; provision PostgreSQL with backups and network access restricted to the API; configure secrets in the host's secret manager; set the production `ALLOWED_ORIGINS`; configure the frontend's `VITE_API_BASE_URL` at build time or route `/api` to the API on the same origin; and run `alembic upgrade head` as a release step. Use HTTPS and a production SMTP sender domain. No cloud resources are provisioned by this repository.

The current rate limiter uses per-process memory, suitable for a single API process. Multi-process or multi-instance deployments should also enforce shared edge/API-gateway rate limits. Failed email notifications remain visible in the database status and logs, but this initial implementation does not automatically retry them.

## Git workflow

- `main` is the stable branch.
- Use Conventional Commit messages and keep changes focused.
- Run relevant checks and review `git diff` before committing.
- Push feature branches and use pull requests for review before merging into `main`.
- Never force-push, rewrite shared history, or commit secrets.
