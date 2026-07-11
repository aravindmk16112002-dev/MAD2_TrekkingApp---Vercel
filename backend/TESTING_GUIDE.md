# Manual Testing Guide - TMA Backend

Complete checklist to verify all functionalities are working correctly.

## Prerequisites Setup

### 1. Verify Services Running
```bash
# Check Redis
redis-cli ping
# Expected: PONG

# Check Flask Backend
curl http://localhost:5000/api/treks/stats
# Expected: JSON response with trek counts

# Check Celery Worker
# Look for: "[tasks] . jobs.tasks.send_daily_reminders" in worker console

# Check Celery Beat
# Look for: "Scheduler: Sending due task daily-trek-reminders" in beat console
```

### 2. Verify Database Initialized
```bash
# Check admin created
sqlite3 tma.db "SELECT email, role FROM users WHERE role='admin';"
# Expected: admin@tma.com|admin
```

---

## 1. AUTHENTICATION TESTING

### A. User Registration (Trekker Only)
```bash
# Test successful registration
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Test User\",\"email\":\"user@test.com\",\"password\":\"Test@123\",\"phone\":\"1234567890\"}"
# Expected: 201, returns token + user object

# Test duplicate email
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Test2\",\"email\":\"user@test.com\",\"password\":\"Test@123\"}"
# Expected: 409, "Email already registered"

# Test weak password
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Test3\",\"email\":\"user2@test.com\",\"password\":\"weak\"}"
# Expected: 400, password validation error
```

### B. Login (All Roles)
```bash
# Admin login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@tma.com\",\"password\":\"Admin@123\"}"
# Expected: 200, returns token
# SAVE TOKEN: export ADMIN_TOKEN="<token_here>"

# User login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@test.com\",\"password\":\"Test@123\"}"
# Expected: 200, returns token
# SAVE TOKEN: export USER_TOKEN="<token_here>"

# Test wrong password
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@tma.com\",\"password\":\"wrong\"}"
# Expected: 401, "Invalid email or password"
```

### C. Profile Access
```bash
# Get current user profile
curl http://localhost:5000/api/auth/me \
  -H "Authorization: Bearer $USER_TOKEN"
# Expected: 200, user details

# Update profile
curl -X PUT http://localhost:5000/api/auth/profile \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Updated Name\",\"phone\":\"9876543210\"}"
# Expected: 200, updated user
```

---

## 2. ADMIN FUNCTIONALITY TESTING

### A. Dashboard
```bash
curl http://localhost:5000/api/admin/dashboard \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, stats (total_treks, total_users, total_staff, total_bookings, popular_treks)
```

### B. Trek Management
```bash
# Create trek
curl -X POST http://localhost:5000/api/admin/treks \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Himalayan Trek\",\"location\":\"Nepal\",\"difficulty\":\"Hard\",\"duration\":7,\"total_slots\":20,\"price\":5000,\"start_date\":\"2026-08-01\",\"end_date\":\"2026-08-07\"}"
# Expected: 201, trek created
# SAVE TREK_ID from response

# List all treks
curl "http://localhost:5000/api/admin/treks" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, array of treks

# Search treks
curl "http://localhost:5000/api/admin/treks?search=Himalayan" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, filtered results

# Update trek
curl -X PUT http://localhost:5000/api/admin/treks/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"status\":\"Open\",\"price\":6000}"
# Expected: 200, trek updated

# Test date validation (past date)
curl -X POST http://localhost:5000/api/admin/treks \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Past Trek\",\"location\":\"Test\",\"difficulty\":\"Easy\",\"duration\":3,\"total_slots\":10,\"start_date\":\"2020-01-01\"}"
# Expected: 400, "Start date cannot be in the past"

# Delete trek
curl -X DELETE http://localhost:5000/api/admin/treks/999 \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 404 or 200 if exists
```

### C. Staff Management
```bash
# Create staff
curl -X POST http://localhost:5000/api/admin/staff \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Staff One\",\"email\":\"staff@test.com\",\"password\":\"Staff@123\",\"phone\":\"1111111111\",\"expertise\":\"Mountain Guide\",\"years_experience\":5}"
# Expected: 201, staff created
# SAVE STAFF_ID from response

# List staff
curl http://localhost:5000/api/admin/staff \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, array of staff

# Assign staff to trek
curl -X POST http://localhost:5000/api/admin/treks/1/assign-staff \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"staff_id\":1}"
# Expected: 200, staff assigned

# Update staff
curl -X PUT http://localhost:5000/api/admin/staff/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Updated Staff\",\"years_experience\":6}"
# Expected: 200, staff updated

# Deactivate staff
curl -X POST http://localhost:5000/api/admin/staff/1/toggle-active \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, "Staff deactivated"

# Re-activate staff
curl -X POST http://localhost:5000/api/admin/staff/1/toggle-active \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, "Staff activated"

# Blacklist staff
curl -X POST http://localhost:5000/api/admin/staff/1/toggle-blacklist \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, "Staff blacklisted"
```

### D. User Management
```bash
# List users
curl http://localhost:5000/api/admin/users \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, array of users

# Search users
curl "http://localhost:5000/api/admin/users?search=Test" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, filtered users

# Deactivate user
curl -X POST http://localhost:5000/api/admin/users/2/toggle-active \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, "User deactivated"

# Blacklist user
curl -X POST http://localhost:5000/api/admin/users/2/toggle-blacklist \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, "User blacklisted"

# Test blacklisted user login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@test.com\",\"password\":\"Test@123\"}"
# Expected: 403, "Account is blacklisted"
```

### E. View All Bookings
```bash
# List all bookings
curl http://localhost:5000/api/admin/bookings \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, array of bookings

# Filter by trek
curl "http://localhost:5000/api/admin/bookings?trek_id=1" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, filtered bookings

# Filter by status
curl "http://localhost:5000/api/admin/bookings?status=Booked" \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, active bookings
```

### F. Reports
```bash
curl http://localhost:5000/api/admin/reports/stats \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200, trek_status, monthly_bookings, difficulty_distribution
```

---

## 3. STAFF FUNCTIONALITY TESTING

### A. Staff Login & Dashboard
```bash
# Login as staff
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"staff@test.com\",\"password\":\"Staff@123\"}"
# SAVE TOKEN: export STAFF_TOKEN="<token_here>"

# Get staff dashboard
curl http://localhost:5000/api/staff/dashboard \
  -H "Authorization: Bearer $STAFF_TOKEN"
# Expected: 200, staff profile + assigned_treks with registered_users count
```

### B. Manage Assigned Treks
```bash
# View assigned treks
curl http://localhost:5000/api/staff/treks \
  -H "Authorization: Bearer $STAFF_TOKEN"
# Expected: 200, array of assigned treks

# Update trek status
curl -X PUT http://localhost:5000/api/staff/treks/1 \
  -H "Authorization: Bearer $STAFF_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"status\":\"Open\"}"
# Expected: 200, trek updated

# Update available slots
curl -X PUT http://localhost:5000/api/staff/treks/1 \
  -H "Authorization: Bearer $STAFF_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"available_slots\":15}"
# Expected: 200, slots updated

# View participants
curl http://localhost:5000/api/staff/treks/1/participants \
  -H "Authorization: Bearer $STAFF_TOKEN"
# Expected: 200, trek info + participants array

# Mark trek as completed
curl -X POST http://localhost:5000/api/staff/treks/1/complete \
  -H "Authorization: Bearer $STAFF_TOKEN"
# Expected: 200, "Trek marked as completed"
```

### C. Test Access Control
```bash
# Try to update unassigned trek (should fail)
curl -X PUT http://localhost:5000/api/staff/treks/999 \
  -H "Authorization: Bearer $STAFF_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"status\":\"Closed\"}"
# Expected: 404 or 403, "You are not assigned to this trek"
```

---

## 4. USER (TREKKER) FUNCTIONALITY TESTING

### A. Reactivate Test User First
```bash
# Unblacklist and activate user
curl -X POST http://localhost:5000/api/admin/users/2/toggle-blacklist \
  -H "Authorization: Bearer $ADMIN_TOKEN"
curl -X POST http://localhost:5000/api/admin/users/2/toggle-active \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# Login again
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@test.com\",\"password\":\"Test@123\"}"
# SAVE TOKEN: export USER_TOKEN="<new_token>"
```

### B. User Dashboard
```bash
curl http://localhost:5000/api/user/dashboard \
  -H "Authorization: Bearer $USER_TOKEN"
# Expected: 200, total_bookings, active_bookings, completed_treks, open_treks, recent_bookings
```

### C. Browse & Search Treks
```bash
# Public trek listing (no auth needed)
curl http://localhost:5000/api/treks/
# Expected: 200, only "Open" status treks

# Search treks
curl "http://localhost:5000/api/treks/?search=Himalayan"
# Expected: 200, filtered treks

# Filter by difficulty
curl "http://localhost:5000/api/treks/?difficulty=Hard"
# Expected: 200, hard treks only

# Get single trek details
curl http://localhost:5000/api/treks/1
# Expected: 200, trek details

# Public stats
curl http://localhost:5000/api/treks/stats
# Expected: 200, open_treks, total_treks, total_bookings
```

### D. Book Trek
```bash
# Book a trek
curl -X POST http://localhost:5000/api/user/bookings \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"trek_id\":1,\"participants\":2,\"notes\":\"Excited for this trek!\"}"
# Expected: 201, booking created
# SAVE BOOKING_ID from response

# Test duplicate booking (should fail)
curl -X POST http://localhost:5000/api/user/bookings \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"trek_id\":1,\"participants\":1}"
# Expected: 409, "You have already booked this trek"

# Test booking closed trek (should fail)
# First, close the trek as admin
curl -X PUT http://localhost:5000/api/admin/treks/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"status\":\"Closed\"}"

# Try booking
curl -X POST http://localhost:5000/api/user/bookings \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"trek_id\":1,\"participants\":1}"
# Expected: 400, "Trek is not open for booking"

# Re-open trek
curl -X PUT http://localhost:5000/api/admin/treks/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"status\":\"Open\"}"
```

### E. View & Manage Bookings
```bash
# View all bookings
curl http://localhost:5000/api/user/bookings \
  -H "Authorization: Bearer $USER_TOKEN"
# Expected: 200, array of bookings

# Filter by status
curl "http://localhost:5000/api/user/bookings?status=Booked" \
  -H "Authorization: Bearer $USER_TOKEN"
# Expected: 200, active bookings

# Cancel booking
curl -X POST http://localhost:5000/api/user/bookings/1/cancel \
  -H "Authorization: Bearer $USER_TOKEN"
# Expected: 200, "Booking cancelled" (slots returned to trek)

# Verify slots returned
curl http://localhost:5000/api/treks/1
# Expected: available_slots increased by participants count
```

### F. Trekking History
```bash
# View completed treks only
curl http://localhost:5000/api/user/history \
  -H "Authorization: Bearer $USER_TOKEN"
# Expected: 200, array of completed bookings
```

### G. Export Booking History
```bash
# Direct CSV download
curl http://localhost:5000/api/user/bookings/export \
  -H "Authorization: Bearer $USER_TOKEN" \
  -o bookings.csv
# Expected: CSV file downloaded
# Verify: Check bookings.csv contains booking data

# Async export (via email)
curl -X POST http://localhost:5000/api/user/bookings/export-async \
  -H "Authorization: Bearer $USER_TOKEN"
# Expected: 202, "Export started. You will receive an email when ready."
# Verify: Check email inbox for CSV attachment
```

---

## 5. CORE BUSINESS LOGIC TESTING

### A. Prevent Overbooking
```bash
# Create trek with 2 slots
curl -X POST http://localhost:5000/api/admin/treks \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Small Trek\",\"location\":\"Local\",\"difficulty\":\"Easy\",\"duration\":1,\"total_slots\":2,\"status\":\"Open\"}"
# SAVE TREK_ID

# Book 2 slots
curl -X POST http://localhost:5000/api/user/bookings \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"trek_id\":2,\"participants\":2}"
# Expected: 201, booking successful

# Try booking more (should fail)
# Create second user first
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"User Two\",\"email\":\"user2@test.com\",\"password\":\"Test@123\"}"
# SAVE USER2_TOKEN

curl -X POST http://localhost:5000/api/user/bookings \
  -H "Authorization: Bearer $USER2_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"trek_id\":2,\"participants\":1}"
# Expected: 400, "Only 0 slots available"
```

### B. Prevent Duplicate Bookings
```bash
# Already tested above in section 4.D
# Verify unique constraint: Same user cannot book same trek twice (unless cancelled and rebooked)
```

### C. Staff Access Control
```bash
# Staff can only manage assigned treks (tested in section 3.C)
```

### D. Date Validations
```bash
# Test past date (tested in section 2.B)
# Test end < start
curl -X POST http://localhost:5000/api/admin/treks \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Bad Dates\",\"location\":\"Test\",\"difficulty\":\"Easy\",\"duration\":3,\"total_slots\":10,\"start_date\":\"2026-08-10\",\"end_date\":\"2026-08-05\"}"
# Expected: 400, "End date must be after or equal to start date"
```

---

## 6. CELERY JOBS TESTING

### A. Verify Celery is Running
```bash
# Check worker
celery -A celery_worker.celery inspect active
# Expected: Empty list (no active tasks) or current running tasks

# Check beat schedule
celery -A celery_worker.celery inspect scheduled
# Expected: Shows upcoming scheduled tasks
```

### B. Test Daily Reminders
```bash
# Create trek starting in 2 days
curl -X POST http://localhost:5000/api/admin/treks \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Upcoming Trek\",\"location\":\"Test\",\"difficulty\":\"Easy\",\"duration\":2,\"total_slots\":5,\"status\":\"Open\",\"start_date\":\"2026-07-13\",\"meeting_point\":\"City Square\",\"what_to_bring\":\"Water, Snacks\"}"

# Book the trek
curl -X POST http://localhost:5000/api/user/bookings \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"trek_id\":3,\"participants\":1}"

# Manually trigger reminder task
celery -A celery_worker.celery call jobs.tasks.send_daily_reminders

# Check email inbox for reminder
# Expected: Email with trek details, meeting point, what to bring
```

### C. Test Monthly Report
```bash
# Manually trigger monthly report
celery -A celery_worker.celery call jobs.tasks.send_monthly_report

# Check admin email inbox
# Expected: HTML email with:
#   - Treks conducted
#   - Users participated
#   - Popular treks table
#   - Month label
```

### D. Verify Scheduled Execution
```bash
# Check Celery Beat console for:
# "Scheduler: Sending due task daily-trek-reminders" at 8:00 AM UTC
# "Scheduler: Sending due task monthly-activity-report" on 1st day at 7:00 AM UTC
```

---

## 7. CACHING TESTING

### A. Redis Cache Verification
```bash
# Check Redis is caching
redis-cli

# Inside redis-cli:
KEYS *
# Expected: See keys like "treks:*", "trek:*"

# Check a specific key
GET "treks:public_stats"
# Expected: JSON string with stats

# Exit redis-cli
EXIT
```

### B. Cache Invalidation
```bash
# Get trek (cached)
curl http://localhost:5000/api/treks/1
# Expected: 200

# Update trek (should invalidate cache)
curl -X PUT http://localhost:5000/api/admin/treks/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"price\":7000}"

# Check Redis - trek cache should be cleared
redis-cli KEYS "trek:1"
# Expected: Empty (cache cleared)

# Get trek again (fresh data)
curl http://localhost:5000/api/treks/1
# Expected: 200, price updated to 7000
```

---

## 8. FRONTEND INTEGRATION TESTING

If you have the Vue frontend running:

### A. User Flow
1. Register new account
2. Login
3. Browse treks
4. Search/filter treks
5. View trek details
6. Book a trek
7. View bookings
8. Cancel booking
9. Export booking history
10. Update profile

### B. Admin Flow
1. Login as admin
2. View dashboard
3. Create trek
4. Create staff
5. Assign staff to trek
6. View bookings
7. Search users/staff
8. Deactivate/blacklist user
9. View reports

### C. Staff Flow
1. Login as staff
2. View dashboard
3. See assigned treks
4. Update trek slots
5. Mark trek as started/completed
6. View participants

---

## Quick Verification Checklist

- [ ] Redis running (redis-cli ping → PONG)
- [ ] Flask backend running (port 5000)
- [ ] Celery worker running
- [ ] Celery beat running
- [ ] Admin account exists (admin@tma.com)
- [ ] User can register
- [ ] User can login
- [ ] Admin can create treks
- [ ] Admin can create staff
- [ ] Admin can assign staff to trek
- [ ] Staff can update assigned treks
- [ ] User can book open treks
- [ ] Duplicate booking prevented
- [ ] Overbooking prevented
- [ ] Booking closed trek prevented
- [ ] User can cancel booking
- [ ] Slots returned on cancellation
- [ ] User can export CSV
- [ ] Email reminders sent
- [ ] Monthly report sent to admin
- [ ] Cache working (check Redis keys)
- [ ] Search/filter working
- [ ] Admin can blacklist users
- [ ] Blacklisted user cannot login

---

## Common Issues & Solutions

**Email not sending:**
- Check .env MAIL_USERNAME and MAIL_PASSWORD
- Ensure Gmail App Password is used (not regular password)
- Check spam/junk folder

**Celery not executing tasks:**
- Ensure Redis is running
- Check Celery worker console for errors
- Verify CELERY_BROKER_URL in config

**Cache not working:**
- Verify Redis connection
- Check app.py cache_get/cache_set functions
- Look for Redis connection errors in console

**Slots not updating:**
- Check booking participants count
- Verify trek.available_slots updated in database
- Check for transaction rollbacks

---

**Testing Complete!** 
All functionalities verified manually. Document any failures or issues found.
