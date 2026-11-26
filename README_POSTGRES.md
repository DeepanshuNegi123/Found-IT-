# FoundIt – PostgreSQL Setup Guide (Neon)

This project uses **Django + PostgreSQL** (Track P). The database adapter
(`psycopg` v3) is already installed in the `.venv`. You only need to supply a
connection string from [Neon](https://neon.tech).

---

## 1 · Create a Neon Account & Database

1. Go to <https://console.neon.tech> and sign up (free tier is enough).
2. Click **New Project** → give it a name like `foundit`.
3. Once created, go to **Connection Details** (dashboard sidebar).
4. Select the **Connection string** tab → copy the string. It looks like:

```
postgresql://alice:supersecret@ep-cool-name-123456.us-east-2.aws.neon.tech/neondb?sslmode=require
```

---

## 2 · Configure the Project

In the `d:\foundit` folder, copy the example env file and paste your string:

```powershell
# PowerShell – run from d:\foundit
Copy-Item .env.example .env
notepad .env
```

Inside `.env`, replace the placeholder:

```dotenv
DATABASE_URL=postgresql://YOUR_USER:YOUR_PASSWORD@YOUR_HOST/YOUR_DBNAME?sslmode=require
```

> **Never commit `.env` to Git.** It is already listed in `.gitignore`.

---

## 3 · Run Migrations

Activate the virtual environment, then apply migrations:

```powershell
# PowerShell – run from d:\foundit
.\.venv\Scripts\Activate.ps1

python manage.py migrate
```

Expected output: a list of `OK` lines, one per migration, ending with
`Applying custody.0001_initial... OK`.

---

## 4 · (Optional) Seed Demo Data

```powershell
python manage.py seed_data
```

Creates demo categories, campus locations, and four users:

| Username        | Password    | Role             |
|-----------------|-------------|------------------|
| `alice`         | password123 | Student          |
| `bob`           | password123 | Student          |
| `officer_smith` | password123 | Security Officer |
| `admin`         | admin123    | Admin / superuser|

---

## 5 · Start the Dev Server

```powershell
python manage.py runserver
```

Open <http://127.0.0.1:8000> in your browser.

---

## Project Structure

```
foundit/
├── .env.example          ← copy to .env, fill in DATABASE_URL
├── .env                  ← your secrets (git-ignored)
├── requirements.txt      ← pip install -r requirements.txt
├── manage.py
├── foundit/
│   └── settings.py       ← reads DATABASE_URL from .env
├── accounts/             ← CustomUser, roles (student/security/admin)
├── items/                ← Item, Category, Location, PrivateDetail, Matcher
├── custody/              ← Claim, HandoverRecord, OTP verification
└── templates/            ← Tailwind-styled HTML templates
```

---

## How the Database Config Works (Learning Note)

`settings.py` uses **only Python standard library** – no extra packages:

```python
from urllib.parse import urlparse   # stdlib: parses the URL string
import os                            # stdlib: reads environment variables
```

The `_load_env()` function reads `.env` and feeds values into `os.environ`.
Then `urlparse(DATABASE_URL)` splits the connection string into individual
parts that Django understands:

```
postgresql://alice:secret@host/dbname?sslmode=require
              ↑user  ↑pass   ↑host  ↑dbname
```

If `DATABASE_URL` is **not set**, the project falls back to SQLite so you can
still run and test locally without a Neon account.

---

## Key Design Decisions (for your report)

| Decision | Reason |
|---|---|
| `PrivateDetail` is a **separate model** | Structurally impossible to leak it via the public board serializer/template context. The project spec requires this. |
| `PublicItemManager` on `Item` | Custom manager's `public_board()` queryset never touches `PrivateDetail`. |
| `psycopg` v3 (not `psycopg2`) | Ships as a binary wheel; no system-level `libpq` install needed on Windows. |
| `.env` loader uses stdlib only | Zero extra dependencies; easier to understand as a learning project. |
| SSL enforced for Neon | Neon requires `sslmode=require`; parsed from the URL and injected into `OPTIONS`. |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `connection refused` | Check your `DATABASE_URL` value in `.env`. |
| `SSL connection required` | Make sure `?sslmode=require` is at the end of your URL. |
| `relation does not exist` | Run `python manage.py migrate` first. |
| `Module psycopg not found` | Activate venv: `.\.venv\Scripts\Activate.ps1` |
