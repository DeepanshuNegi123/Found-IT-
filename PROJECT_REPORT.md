# FoundIt Project Report

**Report date:** 26 November 2026

## 1. Project Summary

FoundIt is a campus lost-and-found platform built with Django and PostgreSQL. It manages the complete item lifecycle: public reporting, automated lost/found matching, ownership verification, security review, and OTP-controlled physical handover.

The repository is currently on the `feature/your-feature` branch. It contains 57 tracked files and has one recorded commit: `fa02c8e — initiated a project found it`.

## 2. Work Completed

### Application setup

- Created a Django project named `foundit`.
- Configured the Django app structure with three business modules:
  - `accounts`
  - `items`
  - `custody`
- Added custom role-based authentication through `CustomUser`.
- Configured Django Admin for users, categories, locations, items, claims, private details, and handovers.
- Added PostgreSQL support for Neon using `psycopg` v3.
- Added SQLite fallback for local development.
- Added a `.env` loader and secret-file protection.
- Added migration files for all core models.

### Public lost-and-found board

- Built a public item board for active reports and pending claims.
- Added search by title, public description, and location detail.
- Added category, campus-location, and item-type filters.
- Added public item-detail pages.
- Added lost/found item reporting through authenticated forms.
- Added photo upload support.

### Data privacy and ownership verification

- Separated public item data from `PrivateDetail`.
- Kept secret questions, secret answers, and officer notes outside public board and detail contexts.
- Added a claim form for found items.
- Restricted users from claiming items they reported finding.
- Prevented duplicate active claims by the same user for the same item.
- Added security review actions for approving or rejecting claims.

### Matching engine

- Implemented a multi-attribute matcher for lost and found items.
- Scoring combines:
  - Same category: 40 points
  - Same location: 25 points
  - Date within seven days: 15 points
  - Keyword overlap: up to 20 points
- Categorizes suggestions as High, Medium, or Low confidence.
- Redirected reporting users to a match-results page when suggestions are found.

### Custody and handover workflow

- Implemented claim statuses: Pending, Approved, Rejected, and Completed.
- Implemented item statuses: Reported, Claim Pending, Handover Ready, Resolved, and Disposed.
- Added 6-digit handover OTP generation.
- Added a security queue for pending claims, approved claims, and recent completed handovers.
- Added in-person OTP verification and custody notes.
- Updated item and claim statuses after successful handover.

### User roles and dashboards

- Added student/campus-member role.
- Added campus security role.
- Added campus administrator role.
- Added registration, login, logout, and personal activity pages.
- Added role-aware navigation.
- Added a security-only desk in the interface.

### User interface

- Built 12 responsive HTML templates.
- Used Tailwind CSS through the CDN.
- Added flash messages for success, warning, error, and informational actions.
- Created dedicated pages for reporting, matching, claiming, reviewing, and handover verification.

### Demo data and setup documentation

- Added `seed_data` management command.
- Seeded five categories and five campus locations.
- Seeded demo users for student, security, and admin roles.
- Added sample lost items, found items, private details, and a pending claim.
- Added `README_POSTGRES.md` with Neon, SQLite fallback, migration, seeding, and troubleshooting instructions.

### Automated tests

Test coverage is present in `items/tests.py` for:

- Public-board secret-answer redaction.
- Public-detail secret-answer and security-note redaction.
- High-confidence lost/found matching.
- Full claim and OTP handover workflow.
- Found-item reporting with private details.
- Lost-item reporting.

The `accounts` and `custody` test modules currently contain only Django placeholders.

## 3. Repository Structure

- `accounts/` — custom users, registration, login, and activity.
- `custody/` — claims, security review, handover records, and OTP verification.
- `items/` — public inventory, private ownership details, matching engine, and demo seed command.
- `foundit/` — Django settings, root URLs, ASGI, and WSGI setup.
- `templates/` — shared and app-specific interface templates.
- `manage.py` — Django command entry point.
- `requirements.txt` — Django and database/image dependencies.
- `README_POSTGRES.md` — setup and database guide.

## 4. Current Status

The project has progressed from initial setup to a functional end-to-end campus lost-and-found prototype. The main implementation paths are complete:

1. Report a lost or found item.
2. Search the public board or receive match suggestions.
3. Submit an ownership claim.
4. Review the claim as security personnel.
5. Generate and verify a pickup OTP.
6. Mark the item as resolved.

## 5. Validation Status

- The repository and application structure are complete enough for Django validation.
- Automated test cases are included.
- Django system checks and tests could not be executed in this environment because no Python executable was available through the `python` command.
- The next validation step should activate a project virtual environment or configure Python, then run:

```powershell
python manage.py check
python manage.py test
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
