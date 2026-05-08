# REBELQ

REBELQ is a FastAPI question-bank app for creating and managing clinical revision questions.

## Features

- Landing page with a shared red theme
- User signup, login, logout, and account page
- Password hashing with PBKDF2
- Admin-only question creation and dashboard
- PostgreSQL database via SQLAlchemy
- Jinja2 templates and shared CSS

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Then update `.env` with your real database URL and secrets.

## Database

Initialise missing tables:

```powershell
python -m app.backend.init_db
```

`create_all()` creates missing tables, but it does not migrate existing tables after model changes.

## Run Locally

```powershell
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/
```

## Admin Access

Users can add questions when their `users.is_admin` field is set to true in the database.

The legacy admin password route is still available at `/admin/login` using `ADMIN_PASSWORD` from `.env`.
