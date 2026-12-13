# Expense Tracker API

This is a small FastAPI project for tracking income and expenses. It saves data in PostgreSQL using SQLAlchemy.

You can register, log in, and add, view, update, or delete your own transactions. You can filter them by type, category, minimum amount, and maximum amount. Passwords are hashed. Login gives you a JWT token.

## Setup and run

Use Python 3.11 or newer. Open PowerShell in the project folder:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` if you do not already have one. Create an online PostgreSQL database. Put its external connection URL in `DATABASE_URL`.

Run this to make a secret key:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the result into `SECRET_KEY` in `.env`. Keep this file private.

Start the app:

```powershell
.venv\Scripts\python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs. Register an account, then use **Authorize** to log in and try the transaction routes.

## Tests

```powershell
.venv\Scripts\python -m pytest -q
```

Tests use temporary SQLite databases. They do not change your online database.

## Run on Render

Create a Python Web Service from your repository. Add `DATABASE_URL` and `SECRET_KEY` in its environment settings. Use your PostgreSQL connection URL.

Build command: `pip install -r requirements.txt`

Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

After deployment, open `/docs` on your service URL.
