Review Changes
create a minimal readme for this project, but make sure everything is presented in the readme.md file




# Notification System
A Django REST API for scheduling, sending, retrying, and cancelling user notifications with JWT authentication and a background processing scheduler.
## Tech Stack
- **Django 6.0** + **Django REST Framework**
- **PostgreSQL** — primary database
- **SimpleJWT** — token-based authentication (access + refresh)
- **APScheduler** — background job that processes pending notifications every 10 seconds
- **django-cors-headers** — cross-origin request handling
- **python-decouple** — environment variable management
## Setup
### 1. Clone & install dependencies
```bash
git clone <repo-url>
cd Notification_system
pip install django djangorestframework djangorestframework-simplejwt django-cors-headers python-decouple psycopg2-binary APScheduler
```
### 2. Configure environment
Create a `.env` file inside `notification_system/` (next to `manage.py`):
```env
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_NAME=notification_db
DATABASE_USER=postgres
DATABASE_PASSWORD=your-password
DATABASE_HOST=localhost
DATABASE_PORT=5432
```
### 3. Create the database
```bash
createdb notification_db
```
### 4. Run migrations & start the server
```bash
cd notification_system
python manage.py migrate
python manage.py createsuperuser   # optional
python manage.py runserver
```
The background scheduler starts automatically with the server.
## API Endpoints
### Authentication (`/api/auth/`)
|
 Method 
|
 Endpoint 
|
 Description 
|
 Auth 
|
|
--------
|
----------
|
-------------
|
------
|
|
 POST 
|
`/api/auth/register/`
|
 Register a new user 
|
 No 
|
|
 POST 
|
`/api/auth/login/`
|
 Login and receive JWT tokens 
|
 No 
|
|
 POST 
|
`/api/auth/token/refresh/`
|
 Refresh an access token 
|
 No 
|
**Register request body:**
```json
{
  "username": "john",
  "email": "john@example.com",
  "password": "securepass",
  "password2": "securepass"
}
```
**Login request body:**
```json
{
  "username": "john",
  "password": "securepass"
}
```
Both return user info and `access` / `refresh` tokens.
### Notifications (`/api/notifications/`)
All notification endpoints require a Bearer token in the `Authorization` header.
|
 Method 
|
 Endpoint 
|
 Description 
|
|
--------
|
----------
|
-------------
|
|
 GET 
|
`/api/notifications/`
|
 List your notifications (paginated, filterable by 
`?status=`
) 
|
|
 POST 
|
`/api/notifications/`
|
 Create a scheduled notification 
|
|
 GET 
|
`/api/notifications/<uuid>/`
|
 Get notification details 
|
|
 POST 
|
`/api/notifications/<uuid>/retry/`
|
 Retry a failed notification 
|
|
 POST 
|
`/api/notifications/<uuid>/cancel/`
|
 Cancel a pending notification 
|
**Create notification request body:**
```json
{
  "title": "Meeting Reminder",
  "message": "Team standup in 15 minutes",
  "scheduled_time": "2026-05-24T10:00:00Z"
}
```
**Notification statuses:** `PENDING` → `SENDING` → `SENT` | `FAILED` → `PERMANENTLY_FAILED`
## Background Scheduler
APScheduler runs a background job every **10 seconds** that:
1. Picks up all `PENDING` notifications whose `scheduled_time` has passed
2. Attempts delivery (simulated with a 20% random failure rate)
3. On failure, increments `retry_count` and marks as `FAILED`
4. After **3 failed attempts**, marks as `PERMANENTLY_FAILED`
Users can manually retry `FAILED` notifications via the retry endpoint.
## Project Structure
```
Notification_system/
├── .env
├── .gitignore
├── README.md
└── notification_system/
    ├── manage.py
    ├── logs/
    │   └── app.log
    ├── notification_system/      # project config
    │   ├── settings.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    ├── accounts/                 # auth app
    │   ├── serializers.py        # register & login validation
    │   ├── views.py              # register & login endpoints
    │   └── urls.py
    └── notifications/            # core app
        ├── models.py             # Notification model (UUID pk, status enum, retry logic)
        ├── serializers.py        # create & list serializers with validation
        ├── views.py              # CRUD + retry + cancel endpoints
        ├── services.py           # send logic, retry handling, simulated delivery
        ├── scheduler.py          # APScheduler background job
        ├── admin.py              # admin registration
        └── apps.py               # auto-starts scheduler on server boot
```
## Logging
Logs are written to both the console and `notification_system/logs/app.log`. The `notifications` and `accounts` loggers capture registration events, send attempts, retries, and failures.
