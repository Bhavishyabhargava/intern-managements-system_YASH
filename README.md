# Intern Management System (IMS) Backend

Production-grade, enterprise-ready **FastAPI** backend for the **Intern Management System (IMS)**, built with Python 3.10+, PostgreSQL, SQLAlchemy 2.0, Pydantic v2, and Alembic migrations.

---

## 🚀 Features & Modules

- **Authentication & RBAC**: JWT stateless auth, password hashing with bcrypt, role-based access control (`ADMIN`, `MANAGER`, `INTERN`).
- **Admin Management**: Bootstrap initial admin CLI, register managers, list managers with pagination & search, manager activation/deactivation.
- **Manager Workflows**: Profile management, intern registration & assignment, project CRUD, task creation & assignment to interns.
- **Intern Workflows**: Profile access, task progress tracking (with non-decreasing progress rule), daily attendance check-in/out, leave application submission.
- **Attendance System**: Daily check-in/out, duplicate attendance prevention (`UNIQUE(intern_id, date)`), auto-calculated status (`PRESENT`, `HALF_DAY`, `ABSENT`, `LEAVE`).
- **Leave Management**: Intern leave applications, manager approval/rejection workflow, automated leave-attendance status synchronization.
- **Dashboards & Analytics**: Role-tailored aggregate metrics for Admin (platform stats), Manager (department & team metrics), and Intern (personal progress & attendance).
- **Activity Logging & Audit Trail**: System event logging and admin audit log inspection (`GET /api/v1/admin/audit-logs`).
- **Notification System**: User in-app notifications (`GET /api/v1/notifications`, `PATCH /api/v1/notifications/{id}/read`).

---

## 🛠 Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic (`001` through `010`)
- **Authentication**: PyJWT + Passlib (bcrypt)
- **Validation**: Pydantic v2
- **Testing**: Pytest + TestClient (in-memory SQLite fixture)

---

## 🏃 Quick Start Guide

### 1. Prerequisites & Virtual Environment Setup
```bash
cd backend
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env`:
```env
PROJECT_NAME="Intern Management System"
API_V1_STR="/api/v1"
SECRET_KEY="your-super-secret-key-change-in-production"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/ims_db"
ENVIRONMENT="development"
CORS_ORIGINS=["http://localhost:3000","http://localhost:8000"]
```

### 3. Database Migrations & Initial Admin Creation
```bash
# Run database migrations
alembic upgrade head

# Bootstrap initial Admin user via CLI
python scripts/create_initial_admin.py --email admin@ims.com --password AdminPassword123! --name "System Administrator"
```

### 4. Running Development Server
```bash
uvicorn app.main:app --reload --port 8000
```
- Swagger Interactive Documentation: `http://localhost:8000/docs`
- ReDoc Documentation: `http://localhost:8000/redoc`

### 5. Running Automated Tests
```bash
pytest
```

---

## 📚 API Endpoint Reference

| Method | Endpoint | Description | Auth Role |
|---|---|---|---|
| `GET` | `/health` | API Health Check | Public |
| `POST` | `/api/v1/auth/register` | Register new Manager/Intern account | Public |
| `POST` | `/api/v1/auth/login` | Authenticate user & get JWT token | Public |
| `GET` | `/api/v1/auth/me` | Fetch currently logged-in user profile | Authenticated |
| `GET` | `/api/v1/admin/dashboard` | Platform summary metrics | Admin |
| `GET` | `/api/v1/admin/audit-logs` | View system activity audit trail | Admin |
| `POST` | `/api/v1/admin/managers` | Admin create manager account | Admin |
| `GET` | `/api/v1/admin/managers` | List managers with filters & pagination | Admin |
| `GET` | `/api/v1/admin/managers/{id}` | Get manager profile details | Admin |
| `PATCH` | `/api/v1/admin/managers/{id}/activate` | Activate manager account | Admin |
| `PATCH` | `/api/v1/admin/managers/{id}/deactivate` | Deactivate manager account | Admin |
| `GET` | `/api/v1/manager/dashboard` | Department summary metrics | Manager |
| `GET` | `/api/v1/manager/profile` | View manager profile | Manager |
| `POST` | `/api/v1/manager/interns` | Manager register new intern | Manager |
| `GET` | `/api/v1/manager/interns` | List assigned interns | Manager |
| `GET` | `/api/v1/manager/interns/{id}` | View intern details | Manager |
| `PATCH` | `/api/v1/manager/interns/{id}` | Update intern profile | Manager |
| `POST` | `/api/v1/manager/projects` | Create new project | Manager |
| `GET` | `/api/v1/manager/projects` | List manager projects | Manager |
| `GET` | `/api/v1/manager/projects/{id}` | Get project details | Manager |
| `PATCH` | `/api/v1/manager/projects/{id}` | Update project details/status | Manager |
| `DELETE` | `/api/v1/manager/projects/{id}` | Delete project | Manager |
| `POST` | `/api/v1/manager/tasks` | Create & assign task to intern | Manager |
| `GET` | `/api/v1/manager/tasks` | List department tasks | Manager |
| `PATCH` | `/api/v1/manager/tasks/{id}` | Update task details/status | Manager |
| `GET` | `/api/v1/manager/interns/{id}/attendance` | View intern attendance history | Manager |
| `GET` | `/api/v1/manager/leaves` | List intern leave requests | Manager |
| `PATCH` | `/api/v1/manager/leaves/{id}` | Approve/Reject leave request | Manager |
| `GET` | `/api/v1/intern/dashboard` | Personal summary metrics | Intern |
| `GET` | `/api/v1/intern/tasks` | View assigned tasks | Intern |
| `GET` | `/api/v1/intern/tasks/{id}` | View task details | Intern |
| `PATCH` | `/api/v1/intern/tasks/{id}` | Update task progress (%) & status | Intern |
| `POST` | `/api/v1/intern/attendance` | Mark daily check-in / check-out | Intern |
| `GET` | `/api/v1/intern/attendance` | View personal attendance history | Intern |
| `POST` | `/api/v1/intern/leaves` | Submit leave application | Intern |
| `GET` | `/api/v1/intern/leaves` | View submitted leave applications | Intern |
| `GET` | `/api/v1/notifications` | List user notifications | Authenticated |
| `PATCH` | `/api/v1/notifications/{id}/read` | Mark notification as read | Authenticated |
