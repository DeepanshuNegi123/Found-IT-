# FoundIt — Campus Lost & Found Platform

**FoundIt** is a mobile-responsive Django campus lost-and-found platform built with **privacy-first ownership verification**, **automatic EXIF GPS sanitization**, and a **supervised 6-digit OTP custody handover workflow**.

---

## Key Features

- **Zero-Leak Public Board:** Public listings never expose private identifying traits (`PrivateDetail` is isolated in a separate model and excluded from public queries).
- **3D Flip Item Cards:** Interactive flip cards showing item details on the front and uploaded photos on the back.
- **Attachments Calendar & Preview:** Interactive monthly calendar filtering reports by upload date or incident date, with a photo-only liquid toggle and hover/modal image preview.
- **Ownership Verification & Security Desk:**
  - Claimants answer hidden trait challenges set by the finder.
  - Security officers review claims in the Custody Queue (`/custody/security/queue/`).
  - Approved claims generate a 6-digit pickup OTP verified in person via a shadcn-style `InputOTP` interface.
- **Owner Experience Feedback:** After a completed handover, owners can submit a 1–5 star rating and review from **My Activity & OTPs** (`/accounts/my-activity/`).
- **Mobile-First Responsive UI & Dark Mode:**
  - Collapsible sidebar with animated toggle, `⌘K` / `Ctrl+K` Command Palette, and persistent Dark / Light theme toggle.
  - Mobile card views for audit logs and responsive forms across all devices.
- **PostgreSQL (Neon) + SQLite Fallback:** Reads `DATABASE_URL` from `.env` using `psycopg` v3, or falls back to local `db.sqlite3` when `DATABASE_URL` is unset.

---

## Local Development

```powershell
git clone https://github.com/DeepanshuNegi123/Found-IT-.git
cd Found-IT-
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # Optional: paste Neon DATABASE_URL
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

---

## Production Deployment (Railway / PythonAnywhere / Docker)

### Option A: Railway (Fastest HTTPS URL for Mobile)
1. Go to <https://railway.app> → **New Project** → **Deploy from GitHub repo** → select `DeepanshuNegi123/Found-IT-` (branch `feature/your-feature`).
2. Add environment variables in Railway **Variables**:
   - `DATABASE_URL` = your Neon PostgreSQL connection string (`postgresql://...?sslmode=require`)
   - `SECRET_KEY` = a strong random string
   - `DEBUG` = `False`
3. Railway automatically detects the `Procfile` / `Dockerfile`, runs migrations + `collectstatic`, and gives you a live `https://...up.railway.app` URL that works on any mobile browser.

### Option B: PythonAnywhere (Free Tier)
1. Upload/clone the repo on <https://www.pythonanywhere.com>, create a virtualenv, and run `pip install -r requirements.txt`.
2. Set `DATABASE_URL`, `SECRET_KEY`, `DEBUG=False` in `.env`.
3. Run `python manage.py migrate` and `python manage.py collectstatic`.
4. Point the WSGI config to `foundit.wsgi.application` and map `/static/` to `staticfiles/` and `/media/` to `media/`.

### Option C: Docker / VPS
```bash
docker build -t foundit .
docker run -p 8000:8000 -e DATABASE_URL="postgresql://..." -e SECRET_KEY="..." -e DEBUG=False foundit
```
