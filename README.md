# V2Adventure – Trekking Management Application (TMA)

A full-stack web application built with **Flask** (REST API) + **Vue.js** (SPA frontend).

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | Flask 3, Flask-JWT-Extended, Flask-SQLAlchemy |
| Database | SQLite (auto-created on first run) |
| Frontend | Vue 3, Vue Router, Pinia, Bootstrap 5 |
| Cache | Redis |
| Background Jobs | Celery + Redis |
| Email | Flask-Mail (SMTP) |

---

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- Redis (optional – app works without it, caching is skipped gracefully)

### 1. Backend Setup

```bash
cd backend
uv sync
uv run run.py
```

Backend runs at **http://localhost:5000**

**Default Admin credentials:**
- Email: `admin@tma.com`
- Password: `Admin@123`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at **http://localhost:5173**

### 3. Celery (optional – for background jobs)

Start Redis first, then:

```bash
# Worker
celery -A run.celery worker --loglevel=info -P solo

# Beat scheduler (separate terminal)
celery -A run.celery beat --loglevel=info
```

---

## Roles & Access

| Role | Login | Registration | Dashboard |
|------|-------|-------------|-----------|
| Admin | ✅ | ❌ (pre-seeded) | `/admin` |
| Staff | ✅ | ❌ (created by admin) | `/staff` |
| User | ✅ | ✅ | `/dashboard` |

---

## Features

### Admin
- Dashboard with stats (treks, users, staff, bookings)
- Create / Edit / Delete trek routes
- Add and manage trek staff
- Assign staff to treks (auto-approves trek)
- View all bookings
- Activate / Deactivate / Blacklist users and staff
- Reports & analytics (status distribution, monthly bookings)

### Trek Staff
- View assigned treks
- Update available slots and trek status (Open/Closed/Completed)
- View participant list per trek
- Mark trek as completed (auto-completes all bookings)

### User (Trekker)
- Register and login
- Browse and search/filter open treks (difficulty, location, duration)
- Book treks (with slot availability check, duplicate prevention)
- Cancel bookings
- View booking history
- Export booking history as CSV
- Edit profile

---

## API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | User registration |
| POST | `/api/auth/login` | Login (all roles) |
| GET | `/api/auth/me` | Get current user |
| PUT | `/api/auth/profile` | Update profile |

### Treks (Public)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/treks/` | List treks (filterable) |
| GET | `/api/treks/:id` | Trek details |

### Admin (`/api/admin/*`)
- Dashboard, CRUD treks, staff management, user management, bookings, reports

### Staff (`/api/staff/*`)
- Dashboard, assigned treks, update trek, participants, mark complete

### User (`/api/user/*`)
- Dashboard, bookings, cancel, export CSV, history

---

## Environment Variables (backend/.env)

```
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
REDIS_URL=redis://localhost:6379/0
ADMIN_EMAIL=admin@tma.com
ADMIN_PASSWORD=Admin@123
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

---

## Background Jobs

| Job | Trigger | Description |
|-----|---------|-------------|
| Daily Reminders | Daily 8:00 AM UTC | Email users about treks starting in 3 days |
| Monthly Report | 1st of month 7:00 AM UTC | HTML activity report to admin |
| CSV Export | User-triggered | Async booking history export via email |
