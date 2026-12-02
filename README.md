# FoundIt — Campus Lost & Found Platform

**FoundIt** is a Django-based campus lost-and-found platform built with **privacy-first ownership verification**, **automatic EXIF GPS sanitization**, and a **supervised 6-digit OTP custody handover workflow**.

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
- **Responsive UI & Dark Mode:**
  - Collapsible sidebar with animated toggle, `⌘K` / `Ctrl+K` Command Palette, and persistent Dark / Light theme toggle.
  - Mobile-first layouts across the board, detail view, activity portal, and security desk.
- **PostgreSQL (Neon) + SQLite Fallback:** Reads `DATABASE_URL` from `.env` using `psycopg` v3, or falls back to local `db.sqlite3` when `DATABASE_URL` is unset.

---

## Tech Stack

- **Backend:** Python 3, Django 6.1, `psycopg[binary]` (PostgreSQL), `Pillow` (image processing & EXIF stripping)
- **Frontend:** Django Templates, Tailwind CSS (CDN), shadcn-inspired UI components, vanilla JavaScript
- **Database:** PostgreSQL (Neon) / SQLite

---

## Project Structure

```text
Found-IT-/
├── accounts/              # CustomUser (student / security / admin roles), auth, My Activity
├── items/                 # Item, Category, PrivateDetail, Public Board, Report, Matcher
├── custody/               # Claim, HandoverRecord, OTP verification, Owner feedback
├── templates/             # Responsive Tailwind templates & reusable includes
│   ├── base.html
│   ├── includes/
│   ├── accounts/
│   ├── items/
│   └── custody/
├── foundit/               # Django project settings & root URL configuration
├── .env.example           # Sample environment variables
├── README_POSTGRES.md     # Neon PostgreSQL setup guide
├── requirements.txt       # Python dependencies
└── manage.py
```

---

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/DeepanshuNegi123/Found-IT-.git
cd Found-IT-
```

### 2. Install Dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Environment Variables (Optional for PostgreSQL)

Copy `.env.example` to `.env` and set your Neon PostgreSQL `DATABASE_URL` (see [README_POSTGRES.md](README_POSTGRES.md) for details). If omitted, Django uses local SQLite (`db.sqlite3`).

```powershell
Copy-Item .env.example .env
```

### 4. Apply Migrations & Seed Demo Data

```powershell
python manage.py migrate
python manage.py seed_data
```

### 5. Run the Development Server

```powershell
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

---

## Key Routes

| Route | Description |
|---|---|
| `/` | Public Lost & Found Board + Attachments Calendar |
| `/report/` | Report a Lost or Found Item |
| `/accounts/login/` | Sign In |
| `/accounts/register/` | Create Campus Account |
| `/accounts/my-activity/` | Track Claims, Pickup OTPs, Reports & Handover Feedback |
| `/custody/security/queue/` | Security Officer Custody & OTP Handover Desk |
| `/admin/` | Django Admin Console |

---

## License & Credits

- UI micro-interactions adapted from [Uiverse.io](https://uiverse.io) with MIT attribution comments preserved in template source files.
