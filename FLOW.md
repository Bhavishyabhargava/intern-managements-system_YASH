# FLOW.md - System Architecture & Request Flows

This document details the layer-by-layer request execution flows, architectural patterns, and sequence interactions within the **Intern Management System (IMS)** backend and frontend.

---

## 1. Architectural Layers Architecture

```
                                  +-----------------------+
                                  |    Client / Frontend  |
                                  |  (React 18 + Vite UI) |
                                  +-----------+-----------+
                                              |
                                      HTTP / REST (JSON)
                                              |
                                              v
                                  +-----------------------+
                                  |   FastAPI APIRouter   |
                                  |   (app/api/v1/...)    |
                                  +-----------+-----------+
                                              |
                                     FastAPI Dependencies
                                     (JWT & RBAC Check)
                                              |
                                              v
                                  +-----------------------+
                                  |    Service Layer      |
                                  |  (app/services/...)   |
                                  +-----+-----------+-----+
                                        |           |
                           Business Logic           External Integrations
                                        |           (SMTP / Gemini AI)
                                        v           |
                                  +-----------+     v
                                  |Repository |  +--------------------+
                                  |   Layer   |  | Google Gemini API  |
                                  +-----+-----+  |  (Flash / Pro Vision)
                                        |        +--------------------+
                               SQLAlchemy Queries
                                        |
                                        v
                                  +-----------+
                                  |PostgreSQL |
                                  +-----------+
```

---

## 2. Key Sequence Flows

### 2.1 Authentication & Profile Fetching Flow
1. Client calls `POST /api/v1/auth/login` with email and password.
2. `AuthService.authenticate_user` retrieves `User` by email, verifies bcrypt hash using `passlib`.
3. If valid and `is_active == True`, `create_access_token` generates JWT signed with `HS256`.
4. Client includes token in HTTP header: `Authorization: Bearer <token>`.
5. Protected endpoints pass token to `get_current_user` -> `decode_access_token` -> role check dependency (`get_current_admin`, `get_current_manager`, or `get_current_intern`).

### 2.2 Manager Intern Registration & SMTP Email Flow
1. Manager submits intern details via `POST /api/v1/manager/interns`.
2. `ManagerService.register_intern` validates email uniqueness, hashes password, creates base `User` (`role=INTERN`, `is_active=True`), and creates `Intern` profile with `manager_id`.
3. Calls `EmailService.send_welcome_intern_email(...)` which compiles the official **YASH Technologies** HTML template with custom credentials and dispatches via Gmail SMTP (`smtp.gmail.com:587`).
4. Intern receives personalized welcome mail with direct login link.

### 2.3 Task Creation & Actual Name Rendering Flow
1. Manager creates task via `POST /api/v1/manager/tasks` selecting Project and Intern from dropdowns.
2. `TaskService.create_task_manager` creates task linked to `project_id` and `intern_id`.
3. On `GET /api/v1/manager/tasks`, `TaskResponse` schema serializes `intern: InternTaskInfoSchema` containing `user.full_name`.
4. Frontend UI directly renders the registered intern's full name (e.g. **Adarsh Pillai**, **Bhavishya Bhargava**) replacing generic IDs.

### 2.4 Leave Application & Attendance Sync Flow
1. Intern submits leave request via `POST /api/v1/intern/leaves` (`start_date`, `end_date`, `reason`). Initial status = `PENDING`.
2. Manager lists pending leave applications via `GET /api/v1/manager/leaves`.
3. Manager approves leave via `PATCH /api/v1/manager/leaves/{leave_id}` with `status="APPROVED"`.
4. `LeaveService.process_leave_manager` validates manager supervision, updates leave status to `APPROVED`, and iterates over date range `[start_date, end_date]`, automatically creating/updating `Attendance` records with `status = LEAVE`.

### 2.5 Intern Deletion Flow
1. Manager clicks **Remove** button in `InternsPage.jsx` and confirms deletion.
2. Calls `DELETE /api/v1/manager/interns/{intern_id}`.
3. `ManagerService.delete_intern` checks supervision permissions and calls `InternRepository.delete(db, intern)`.
4. Deletes the base `User` record from PostgreSQL, which triggers database cascade deletion for linked attendance, task assignments, and leave records.

---

## 3. AI Feature Request & Processing Flows (Upcoming)

### 3.1 Resume Analyzer Flow (Feature #8)
```
[Manager/Intern] Uploads Resume (PDF/Image)
       │
       ▼
[Frontend: ResumeUploader.jsx] Encodes file & sends POST /api/v1/ai/resume/analyze
       │
       ▼
[Backend: AIResumeService] Validates MIME type, formats payload for Gemini Vision API
       │
       ▼
[Google Gemini Pro Vision] Extracts structured JSON:
   - Personal details (name, email, phone)
   - Education (college, major, GPA)
   - Technical & Soft Skills
   - Resume Quality Score (1-10)
       │
       ▼
[Frontend: ResumeAnalysisResult.jsx] Displays extracted badges & auto-populates registration form.
```

### 3.2 Task Difficulty Predictor Flow (Feature #1)
```
[Manager] Types Task Title & Description in Modal
       │
       ▼
[Frontend: AITaskDifficultyBadge.jsx] Triggers debounced POST /api/v1/ai/tasks/predict-difficulty
       │
       ▼
[Backend: AITaskService] Calls Gemini Flash with task requirements & technical domain
       │
       ▼
Returns { complexity: "MEDIUM", estimated_hours: 12, reasoning: "Requires JWT + DB schema changes" }
       │
       ▼
UI dynamically renders difficulty badge & suggested completion timeframe.
```
