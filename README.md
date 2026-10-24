# CampusTrack — Smart Internship & Placement Management System

CampusTrack is a modern, production-grade Django web application designed for university career centers, placement cells, students, and recruiters. It replaces fragmented spreadsheets and legacy portals with a centralized platform featuring live analytics, automated eligibility calculation, AI-driven resume analysis, intelligent job-fit scoring, recruitment funnel tracking, and real-time notifications.

---

## 🌟 Key Features

### 👨‍🎓 1. Student Portal & Intelligent Resume Suite
- **Rich Student Profiles**: Personal details, department, batch, CGPA, technical skills (with proficiency tags), live project links, certifications, and work experience.
- **Smart Resume Upload & Manager**:
  - Multi-resume support (PDF & DOCX) with 1-click primary resume designation.
  - Automated resume parsing and text extraction using `pypdf` and `python-docx`.
- **AI-Powered Resume Analyzer & ATS Scoring**:
  - **Automated Skill Extraction**: Scans uploaded resumes against a comprehensive taxonomy of 100+ technical skills across Languages, Web/Frameworks, Databases, Cloud/DevOps, AI/ML, and Core CS Fundamentals.
  - **Profile Skill Auto-Sync**: Automatically synchronizes detected technical skills directly to the student's profile without manual entry.
  - **ATS Readiness Score (0-100)**: Evaluates formatting, contact info, structure, technical keyword density, and quantifiable impact metrics.
  - **Technical Domain Categorization**: Classifies student proficiencies into core domains (e.g., Backend, Frontend, Cloud & DevOps, Data Science & ML).
- **Interactive Role Fit & Gap Analyzer (`/student/resume-analyzer/`)**:
  - Live job-profile comparison against open recruitment drives.
  - **Skill Alignment Breakdown**: Clear visual distinction of **Matched Skills** vs. **Missing Skills Gap**.
  - **Actionable Tailoring Suggestions**: Real-time advice on what projects or keywords to highlight to boost selection odds.
  - Live AJAX switching between multiple resumes and job postings.
- **Smart Opportunity Discovery**:
  - Dynamic **% Match Badges** (e.g. `92% Match`, `Top Match`) on every job card.
  - Skill tag highlights directly showing which required skills are satisfied by the student's resume.
  - Quick filter for **"Top Resume Matches (60%+)"** alongside traditional filters (Job Type, CGPA, Stipend).
- **Automated Eligibility Engine**: Real-time check of CGPA, backlogs, department, and graduation year with visual checklist badges.
- **Recruitment Funnel & Tracking**: Stage tracker (`Applied` → `Shortlisted` → `OA / Test` → `Technical Interview` → `Selected / Placed` / `Rejected`).
- **Interview Alerts**: Venue details, timing, and direct video conference links.

### 👔 2. Placement Officer Portal
- **Executive Analytics Dashboard**:
  - Live KPI cards: Total Students, Placement Rate %, Active Drives, Total Offers, and Average CTC.
  - Interactive Chart.js analytics: Department-wise placement breakdown, hiring timeline trends, and candidate status funnels.
- **Recruitment Drive Management**: Full CRUD for job & internship postings, stipend/CTC packages, deadlines, department restrictions, and automated notification triggers.
- **Candidate Pipeline & Applicant Review**: Bulk status updates (`Shortlist`, `Schedule Interview`, `Mark Placed`), resume downloads, and note-taking.
- **Company Directory**: Detailed records of corporate partners, HR contact points, past hiring stats, and active drives.
- **Verified Placement Registry**: Official records of student offers, offer letters, packages, and verification workflow.

### ⚙️ 3. Admin & Security
- **Role-Based Access Control (RBAC)**: Custom user authentication with strict decorators (`@student_required`, `@officer_required`, `@admin_required`).
- **Notification Engine**: In-app notifications with read/unread tracking and direct action links.
- **RESTful API**: Clean JSON endpoints for mobile or external integrations.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10+, Django 5.x, Django REST Framework (DRF)
- **Document Processing**: `pypdf>=5.0.0` (PDF text extraction), `python-docx>=1.1.0` (Word document parsing)
- **Database**: SQLite (default for local development) / PostgreSQL ready
- **Frontend**: Django Templates, Vanilla CSS Design System, Tailwind CSS utility layer, Lucide Icons, Chart.js
- **Typography**: Inter & JetBrains Mono

---

## 🚀 Quick Start & Installation

### 1. Clone & Set Up Environment
```bash
# Navigate to project directory
cd mini-project

# Create a virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS / Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies (including pypdf and python-docx)
pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env` (or configure your environment variables):
```bash
cp .env.example .env
```

Default `.env` configuration:
```env
DEBUG=True
SECRET_KEY=django-insecure-campustrack-super-secret-key-change-in-prod
ALLOWED_HOSTS=127.0.0.1,localhost
DATABASE_URL=sqlite:///db.sqlite3
```

### 3. Run Migrations & Load Data
```bash
# Apply database migrations
python manage.py migrate

# (Optional) Run system sanity check
python manage.py check
```

### 4. Start the Development Server
```bash
python manage.py runserver 127.0.0.1:8000
```
Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

---

## 🔑 Demo Accounts

The pre-populated database includes sample users ready for demonstration:

| Role | Email | Password | Dashboard URL |
| :--- | :--- | :--- | :--- |
| **Placement Officer** | `officer@example.com` | `password123` | `/portal/officer/dashboard/` |
| **Student** | `student@example.com` | `password123` | `/student/dashboard/` |
| **Admin** | `admin@example.com` | `password123` | `/admin-panel/` |

> *Note: Multiple additional sample student accounts (e.g. `riya.singh2@college.edu`, `dhruv.bhat3@college.edu`, etc.) with varying CGPAs and branches are also available for testing.*

---

## 📂 Project Architecture

```text
mini-project/
├── accounts/          # Custom User model, RBAC decorators, auth forms & views
├── analytics/         # Officer KPI calculations, Chart.js services & directory views
├── api/               # Django REST Framework API views & serializers
├── applications/      # Student job applications, stage workflow & interview updates
├── campustrack/       # Django core settings, WSGI/ASGI, root URL routing
├── companies/         # Recruiter & corporate partner directory
├── core/              # Landing page, public routes & admin portal dashboard
├── notifications/     # Notification model & real-time notification dispatch service
├── opportunities/     # Job/Internship postings, eligibility engine, matching service & filtering
├── placements/        # Verified placement records, offer tracking & statistics
├── static/            # Static assets (CSS design system, JS helpers, icons)
├── students/          # Student profiles, skills, projects, certifications, resume analyzer & models
│   └── services/
│       └── resume_analyzer.py  # Taxonomy parser, ATS scorer, & skill sync engine
├── templates/         # Clean, human-crafted responsive HTML templates
└── manage.py          # Django management script
```

---

## 📡 API & Key Routes Overview

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/student/resume-analyzer/` | Interactive Resume & Job Fit Gap Analyzer | Student |
| `GET` | `/student/api/job-match/` | AJAX endpoint for dynamic resume vs job match calculations | Student |
| `POST` | `/student/resumes/` | Upload PDF/DOCX resume & auto-extract skills | Student |
| `POST` | `/student/resumes/analyze/<id>/` | Re-run full ATS analysis and profile skill sync | Student |
| `GET` | `/api/opportunities/` | List all open job & internship postings | Yes |
| `GET` | `/api/opportunities/<id>/eligibility/` | Get student eligibility status & criteria match | Student |
| `GET` | `/api/applications/` | List applications for current user | Yes |
| `GET` | `/api/stats/overview/` | Summary metrics for placement officer portal | Officer / Admin |

---

## 🧪 Testing

Run Django's built-in test suite:
```bash
python manage.py test
```
