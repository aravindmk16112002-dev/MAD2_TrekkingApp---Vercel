# Trekking Management Application - Backend

Flask-based REST API for managing trekking tours, bookings, users, and staff.

## Prerequisites

- Python 3.9+
- Redis Server
- SMTP email account (Gmail recommended)

## Installation

### 1. Install Redis

**Windows:**
```bash
# Download Redis from https://github.com/tporadowski/redis/releases
# Or use WSL/Docker
docker run -d -p 6379:6379 redis:latest
```

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# macOS
brew install redis
brew services start redis
```

### 2. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
# OR if using uv
uv pip install -r requirements.txt
```

### 3. Configure Environment Variables

Edit `.env` file with your settings:

```env
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
REDIS_URL=redis://localhost:6379/0

# Admin Credentials (created automatically)
ADMIN_EMAIL=admin@tma.com
ADMIN_PASSWORD=Admin@123

# Email Configuration (required for Celery tasks)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=noreply@tma.com
```

**Gmail Setup:**
1. Enable 2FA on your Google account
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Use the generated password in `MAIL_PASSWORD`

## Running the Application

### 1. Start Redis (if not running)
```bash
redis-server
```

### 2. Start Flask Backend
```bash
python app.py
# OR
flask run
```
Backend runs on: http://localhost:5000

### 3. Start Celery Worker
Open a new terminal:
```bash
cd backend
celery -A celery_worker.celery worker --loglevel=info --pool=solo
```

### 4. Start Celery Beat (Scheduler)
Open another terminal:
```bash
cd backend
celery -A celery_worker.celery beat --loglevel=info
```

## Default Admin Account

After first run, admin is created automatically:
- **Email:** admin@tma.com (or from .env)
- **Password:** Admin@123 (or from .env)

## API Endpoints

### Authentication (`/api/auth`)
- `POST /register` - User registration (trekkers only)
- `POST /login` - Login (all roles)
- `GET /me` - Get current user profile
- `PUT /profile` - Update own profile

### Admin (`/api/admin`)
- `GET /dashboard` - Admin dashboard stats
- `GET /treks` - List all treks
- `POST /treks` - Create trek
- `PUT /treks/<id>` - Update trek
- `DELETE /treks/<id>` - Delete trek
- `POST /treks/<id>/assign-staff` - Assign staff to trek
- `GET /staff` - List all staff
- `POST /staff` - Create staff
- `PUT /staff/<id>` - Update staff
- `DELETE /staff/<id>` - Delete staff
- `POST /staff/<id>/toggle-active` - Activate/deactivate staff
- `POST /staff/<id>/toggle-blacklist` - Blacklist/unblacklist staff
- `GET /users` - List all users
- `POST /users/<id>/toggle-active` - Activate/deactivate user
- `POST /users/<id>/toggle-blacklist` - Blacklist/unblacklist user
- `GET /bookings` - View all bookings
- `GET /reports/stats` - Statistics report

### Staff (`/api/staff`)
- `GET /dashboard` - Staff dashboard
- `GET /treks` - View assigned treks
- `PUT /treks/<id>` - Update trek slots/status
- `GET /treks/<id>/participants` - View participants
- `POST /treks/<id>/complete` - Mark trek as completed

### User (`/api/user`)
- `GET /dashboard` - User dashboard
- `GET /bookings` - View my bookings
- `POST /bookings` - Book a trek
- `POST /bookings/<id>/cancel` - Cancel booking
- `GET /bookings/export` - Download booking history CSV
- `POST /bookings/export-async` - Async CSV export via email
- `GET /history` - View completed treks

### Treks (`/api/treks`)
- `GET /` - List treks (public, with filters)
- `GET /<id>` - Get trek details
- `GET /stats` - Public statistics

## Celery Scheduled Jobs

### Daily Reminders (8:00 AM UTC)
- Sends email reminders for treks starting in next 3 days
- Includes trek details, meeting point, what to bring

### Monthly Report (1st day, 7:00 AM UTC)
- Generates HTML report of previous month activity
- Sent to admin email
- Includes: treks conducted, users participated, popular treks

### User-Triggered CSV Export
- Async job for booking history export
- CSV sent via email when ready

## Redis Caching

Caching is enabled for:
- Trek lists (180s TTL)
- Individual treks (300s TTL)
- Public stats (120s TTL)

Cache automatically invalidates on trek updates.

## Database

SQLite database: `tma.db` (auto-created on first run)

**Schema:**
- `users` - All users (admin, staff, trekkers)
- `staff_profiles` - Extended staff information
- `treks` - Trek routes
- `bookings` - User trek bookings

## Testing Email/Celery

```bash
# Test Celery connection
celery -A celery_worker.celery inspect ping

# Trigger daily reminder manually
celery -A celery_worker.celery call jobs.tasks.send_daily_reminders

# Trigger monthly report manually
celery -A celery_worker.celery call jobs.tasks.send_monthly_report
```

## Troubleshooting

### Redis Connection Error
- Ensure Redis is running: `redis-cli ping` (should return PONG)
- Check REDIS_URL in .env

### Email Not Sending
- Verify Gmail App Password
- Check firewall/antivirus blocking port 587
- Test SMTP: `telnet smtp.gmail.com 587`

### Celery Worker Not Starting
- Windows: Use `--pool=solo` flag
- Ensure Redis is running
- Check for port conflicts

### Admin Not Created
- Check console output for "[SEED] Admin created"
- Verify database file `tma.db` exists
- Manually query: `sqlite3 tma.db "SELECT * FROM users WHERE role='admin';"`

## Security Notes

- Change SECRET_KEY and JWT_SECRET_KEY in production
- Use environment variables, never commit .env
- Admin password should be changed after first login
- Enable HTTPS in production
- Set strong CORS policies for production

## Project Structure

```
backend/
├── app.py              # Flask app initialization
├── config.py           # Configuration
├── extensions.py       # Flask extensions
├── models.py           # Database models
├── celery_worker.py    # Celery entry point
├── routes/             # API endpoints
│   ├── auth.py
│   ├── admin.py
│   ├── staff.py
│   ├── user.py
│   └── treks.py
└── jobs/               # Celery tasks
    ├── celery_app.py
    └── tasks.py
```

## Support

For issues, check logs in:
- Flask console
- Celery worker console
- Celery beat console
- Redis logs
