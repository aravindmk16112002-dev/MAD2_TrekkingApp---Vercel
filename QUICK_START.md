# Quick Start Guide - TMA

## Prerequisites
1. **Python 3.9+** installed
2. **Redis** installed and running
3. **Gmail account** with App Password (for email features)

## Setup in 5 Minutes

### 1. Install Redis (Choose one)

**Option A - Docker (Recommended):**
```bash
docker run -d -p 6379:6379 redis:latest
```

**Option B - Download for Windows:**
- Download: https://github.com/tporadowski/redis/releases
- Extract and run `redis-server.exe`

### 2. Configure Email (Optional but recommended)

Edit `backend/.env`:
```env
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password-here
```

**Get Gmail App Password:**
1. Go to https://myaccount.google.com/apppasswords
2. Generate new app password
3. Copy and paste into `.env`

### 3. Run Backend

**Windows:**
```bash
cd backend
setup_and_run.bat
```

**Linux/Mac:**
```bash
cd backend
pip install flask flask-sqlalchemy flask-jwt-extended flask-cors flask-mail celery redis werkzeug

# Terminal 1: Backend
python app.py

# Terminal 2: Celery Worker
celery -A celery_worker.celery worker --loglevel=info

# Terminal 3: Celery Beat
celery -A celery_worker.celery beat --loglevel=info
```

### 4. Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173
Backend: http://localhost:5000

## Default Login

**Admin:**
- Email: `admin@tma.com`
- Password: `Admin@123`

## Test Everything Works

### Quick API Test:
```bash
# Get public stats
curl http://localhost:5000/api/treks/stats

# Admin login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@tma.com\",\"password\":\"Admin@123\"}"
```

### Full Testing:
See `backend/TESTING_GUIDE.md` for comprehensive manual testing.

## Troubleshooting

**Redis not running:**
```bash
redis-cli ping
# Should return: PONG
```

**Port already in use:**
- Kill process using port 5000 (Flask)
- Kill process using port 6379 (Redis)

**Celery worker not starting on Windows:**
- Make sure you use `--pool=solo` flag
- Ensure Redis is running first

**Admin not created:**
- Check console output for "[SEED] Admin created"
- Delete `tma.db` and restart to recreate database

## Next Steps

1. Change admin password after first login
2. Configure email for reminders and reports
3. Create staff accounts
4. Add treks
5. Test user registration and booking flow

## Documentation

- **Backend README**: `backend/README.md`
- **Testing Guide**: `backend/TESTING_GUIDE.md`
- **API Endpoints**: See backend README

## Support

Check logs in:
- Flask console (Terminal 1)
- Celery worker console (Terminal 2)
- Celery beat console (Terminal 3)
- Browser console (Frontend errors)
