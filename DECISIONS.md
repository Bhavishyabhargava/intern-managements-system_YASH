# DECISIONS.md - Architectural Decisions Log

This document serves as an immutable decision log detailing the architectural choices, database designs, security decisions, and technology stack selections made during the development of the **Intern Management System (IMS)**.

---

## 1. Technology Stack & Framework Selection

### 1.1 Web Framework: FastAPI
- **Decision**: Selected **FastAPI** over Django / Flask.
- **Rationale**:
  - Native asynchronous (`async`/`await`) support and high performance (built on Starlette & Pydantic).
  - Automatic OpenAPI (`/docs`) generation directly from Pydantic schemas.
  - Native dependency injection system (`Depends`), enabling clean layer separation (Database -> Repository -> Service -> Endpoint).

### 1.2 Database & ORM: PostgreSQL + SQLAlchemy 2.0 + Alembic
- **Decision**: PostgreSQL declarative models using SQLAlchemy ORM 2.0, with Alembic schema migrations.
- **Rationale**:
  - Relational integrity required for user roles (Admin, Manager, Intern), projects, tasks, attendance, leave requests, activity logs, and notifications.
  - Alembic ensures zero-downtime database schema evolution through versioned migration scripts (`001` to `011_intern_mgr_nullable`).

### 1.3 Authentication & Authorization: JWT + Bcrypt
- **Decision**: JSON Web Tokens (JWT) via `PyJWT` with `HS256` signing and password hashing via `passlib[bcrypt]`.
- **Rationale**:
  - Stateless authentication allows seamless horizontal scaling.
  - Password strength validation enforced during registration (minimum 8 characters, uppercase, lowercase, number, special character).

---

## 2. Database Schema & Relational Design Decisions

### 2.1 Role Representation: Separate Profile Tables with Base User Link
- **Decision**: Store authentication credentials (`id`, `email`, `password_hash`, `role`, `is_active`) in a central `users` table, and extend profiles using separate tables (`admins`, `managers`, `interns`).
- **Rationale**:
  - Avoids sparse columns in a monolithic `users` table.
  - Enforces strict foreign key constraints.

### 2.2 Foreign Key Cascades & Restraints
- **User Deletion**: Base `users` deletion triggers cascade deletion of `admins`, `managers`, `interns` profile records.
- **Manager-Intern Assignment**: `interns.manager_id` made nullable (`011_intern_mgr_nullable`) to support self-registered unassigned interns.
- **Project Ownership**: `projects.manager_id` uses `ON DELETE CASCADE`.
- **Task Cascade**: `tasks.project_id` uses `ON DELETE CASCADE`, while `tasks.intern_id` uses `ON DELETE SET NULL` to preserve task records if an intern is removed.
- **Attendance & Leaves**: `attendance.intern_id` and `leave_requests.intern_id` use `ON DELETE CASCADE`.
- **Activity Logs**: `activity_logs.user_id` uses `ON DELETE SET NULL` to preserve audit logs.

### 2.3 Attendance & Leave Integration Decision
- **Decision**: Duplicate attendance records are prevented using `UNIQUE (intern_id, date)`. Upon approval of a leave request by a manager, the system automatically creates or updates attendance records across the leave date range with `status = LEAVE`.

---

## 3. Email & Notification System Decisions

### 3.1 SMTP Integration & Official YASH Template
- **Decision**: Standard Python `smtplib` + `email.mime` configured with Gmail SMTP (`smtp.gmail.com:587` with TLS).
- **Rationale**: Zero external paid SaaS dependencies; reliable transaction email delivery directly from `.env` credentials.

---

## 4. AI Engine Architecture Decisions (8-Feature AI Roadmap)

### 4.1 AI Provider: Google Gemini API (`google-generativeai`)
- **Decision**: Selected Google Gemini as the core AI engine.
- **Rationale**:
  - **Gemini Flash (`gemini-1.5-flash`)**: High speed, ultra-low cost ($0.075/1M tokens) for text-heavy features (Task Difficulty #1, Performance Insights #2, Skill Gap #3, Email Composer #4, Team Matcher #5, Workload Forecast #7).
  - **Gemini Pro Vision (`gemini-1.5-pro`)**: Multimodal vision capabilities for complex PDF & image OCR parsing (Resume Analyzer #8).

### 4.2 Modular AI Service Architecture
- **Decision**: Isolate AI logic under `backend/app/services/ai/` (`AIBaseService`, `AITaskService`, `AIResumeService`, etc.) rather than mixing into core business services.
- **Rationale**:
  - Ensures core IMS functionality (tasks, login, attendance) operates seamlessly even if the AI service encounters external rate limits or network outages (graceful fallback).

### 4.3 Clean Pydantic Strict Output Schemas
- **Decision**: All AI responses must be parsed and strictly validated into Pydantic models before being returned to the frontend.
