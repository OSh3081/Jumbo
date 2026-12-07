# FastAPI deployment preparation

Create a separate Vercel project from this repository with root directory `backend`, production branch `main`, and the Python framework preset when offered. The existing `index.py` exports the existing FastAPI app. Vercel detects the dependencies from `pyproject.toml`; `requires-python` sets the minimum supported version and `.python-version` selects Python 3.12. No Vercel rewrite, frontend build command, or output directory is needed.

## Vercel environment variables

Set these in the backend Vercel project's Production environment:

| Variable | Value |
| --- | --- |
| `APP_ENV` | `production` |
| `DATABASE_URL` | Neon pooled PostgreSQL URL; use the provider's pooled hostname and retain its query parameters, including `sslmode=require` |
| `ALLOWED_ORIGINS` | `https://jumbo-lifting-solutions.vercel.app`; add the exact Hostinger origin later, comma-separated |
| `SMTP_HOST` | Existing SMTP provider host |
| `SMTP_PORT` | Provider port, currently defaulted to `587` |
| `SMTP_USERNAME` | Provider username, if authentication is required; otherwise leave empty |
| `SMTP_PASSWORD` | Provider password, if authentication is required; otherwise leave empty |
| `SMTP_USE_TLS` | `true` for STARTTLS (default), or `false` if the provider explicitly requires plaintext SMTP |
| `EMAIL_FROM` | Verified sender address from the SMTP provider |
| `BUSINESS_EMAIL` | Enquiry recipient address |
| `LOG_LEVEL` | Optional; defaults to `INFO` |

`DIRECT_URL` is not needed by the running API. Keep the Neon direct connection string locally for Alembic; do not expose it to frontend builds or use it for runtime traffic. Never commit either database URL.

The SQLAlchemy URL keeps Neon query parameters and selects the installed psycopg 3 driver only when the URL omits a driver. The serverless engine pool is limited to one connection per function instance with no overflow.

## Migrations

After reviewing the migration and configuring the direct URL in a local, untracked `backend/.env`, run this from the repository root:

```sh
cd backend && export DIRECT_URL="$(.venv/bin/python -c 'from dotenv import dotenv_values; print(dotenv_values(".env").get("DIRECT_URL", ""))')" && test -n "$DIRECT_URL" && .venv/bin/alembic upgrade head
```

This reads `DIRECT_URL` from the local, untracked `.env`, stops if it is empty, and Alembic uses it in preference to the pooled runtime URL. This command performs a production schema change; run it only after confirming the configured `DIRECT_URL` points to the intended Neon production branch. No migration has been run as part of this preparation.

## Frontend

After the backend deployment exists, set `VITE_API_BASE_URL` in the existing frontend Vercel project to the backend's origin. A value ending in `/api` is accepted too. Leave it empty for local same-origin/proxy setups. Vite variables are public and must not contain secrets.

## Readiness

`GET /health` returns `{ "status": "ok", "database": "ok" }` when the app can run `SELECT 1`; on database failure it returns HTTP 503 with a generic database status. It exposes no connection details. Enquiry persistence remains the first step; SMTP notification follows it.

Production CORS defaults to the existing frontend origin and rejects wildcard, localhost, and non-HTTPS origin configuration. Add the exact custom frontend origin to `ALLOWED_ORIGINS` once known.
