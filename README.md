<div align="center">
  <h1>🎓 SkillTurn</h1>
  <p><strong>Connecting Students, Faculty &amp; Recruiters — One Platform.</strong></p>
  <p>
    <a href="#-features">Features</a> •
    <a href="#-tech-stack">Tech Stack</a> •
    <a href="#-getting-started">Getting Started</a> •
    <a href="#-environment-variables">Environment Variables</a> •
    <a href="#-project-structure">Project Structure</a> •
    <a href="#-api-reference">API Reference</a> •
    <a href="#-contributing">Contributing</a>
  </p>
</div>

---

## 📋 Overview

**SkillTurn** is a full-stack academic and career portal that bridges the gap between **students**, **faculty**, and **recruiters**. Students can discover opportunities, manage applications, verify GitHub projects with AI, and generate PDF resumes. Faculty can verify student skills/projects within their institution and post academic research projects. Recruiters can publish roles, review applicants with AI match scores, manage hiring stages, and explore analytics — all from a single platform.

---

## ✨ Features

| Role | Capabilities |
| --- | --- |
| **🎒 Student** | Browse & filter opportunities (`Project`, `Internship`, `Job`), apply/withdraw applications, bookmark jobs, manage skills & projects, run AI GitHub project analysis, view faculty remarks, and export an AI-generated PDF resume |
| **👨‍🏫 Faculty** | Institution-scoped dashboard, verify/reject student skills & projects with feedback remarks, post academic/research/capstone projects |
| **💼 Recruiter** | Company onboarding & registration, post/edit/close/delete opportunities, filter applicants by branch/skills/GPA/AI match score, update application stages, view candidate resumes, and inspect hiring analytics |

**Shared & Platform Features**
- 🔐 **JWT Authentication** (Argon2 password hashing, role-based access & ownership checks)
- 🔑 **OTP Password Reset** via Gmail SMTP (`STARTTLS`) — HMAC-SHA256 hashed 6-digit OTPs, 10-min MongoDB TTL expiry, 60s resend cooldown, per-email/per-IP rate limits, 5-attempt lockout, and multi-account email support
- 🤖 **AI Matching & Verification** — Gemini embeddings (`gemini-embedding-001`) with local cosine-similarity fallback, plus GitHub repo static + Gemini feature verification
- 📊 **Analytics** — MongoDB aggregation pipelines rendered with Recharts
- 📄 **PDF Resume Export** — client-side rendering with `html2canvas` & `jspdf`
- 🌗 **Light / Dark Mode**, responsive glassmorphism UI, Framer Motion transitions, and toast notifications

---

## 🛠️ Tech Stack

### Frontend
| Technology | Purpose |
| --- | --- |
| **Next.js 16** | React framework (App Router) |
| **React 19** | UI library |
| **TypeScript** | Type safety |
| **Tailwind CSS 4** | Utility-first styling & custom CSS variables |
| **Framer Motion** | Animations & page transitions |
| **Recharts** | Recruiter analytics charts |
| **html2canvas + jsPDF** | PDF resume generation & download |
| **react-hot-toast** | Toast notifications |
| **next-themes** | Dark / Light theme support |

### Backend
| Technology | Purpose |
| --- | --- |
| **FastAPI** | Python REST API framework |
| **MongoDB Atlas** | Cloud NoSQL database (5 logical DBs) |
| **PyMongo** | MongoDB driver with `certifi` TLS |
| **Pydantic v2** | Request/response validation |
| **python-jose** | JWT token signing & verification |
| **Passlib (Argon2)** | Secure password hashing |
| **Google Generative AI** | Embeddings & project feature checks |
| **smtplib (Gmail SMTP)** | OTP password reset email delivery |

---

## 🚀 Getting Started

### Prerequisites
- **Node.js** 18+
- **Python** 3.10+ (tested on Python 3.13)
- **Git**
- A **MongoDB Atlas** cluster (or local MongoDB instance)

### 1 · Clone the Repository

```bash
git clone https://github.com/omkhapekar13/SkillTurn.git
cd SkillTurn
```

### 2 · Configure Environment Variables

Copy [.env.example](.env.example) into:
- `backend/.env` (backend secrets & API keys)
- `.env.local` (frontend API URL)

See the [Environment Variables](#-environment-variables) section below for all keys.

### 3 · Backend Setup

```bash
cd backend

# (Recommended) Create and activate a virtual environment
python -m venv venv
# macOS / Linux:
source venv/bin/activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Start the API server
python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

The API runs at **`http://127.0.0.1:8000`** and Swagger UI is at **`http://127.0.0.1:8000/docs`**.

*(Optional)* Check database connectivity with `python backend/check_conn.py`, or seed sample records with `python backend/init_db.py` / `python backend/seed_recruiter_data.py`.

### 4 · Frontend Setup

Open a **new terminal** at the project root (keep the backend running):

```bash
npm install
npm run dev
```

Visit **`http://localhost:3000`** in your browser.

### Demo Accounts (Testing Only)
The `/login` page includes quick demo login buttons for testing:

| Role | Username | Password |
| --- | --- | --- |
| **Student** | `test_student` | `student` |
| **Faculty** | `test_faculty` | `faculty` |
| **Recruiter** | `test_recruiter` | `recruiter` |

*(Remove the demo section before a real public deployment.)*

---

## 🔑 Environment Variables

| Variable | File | Required | Description |
| --- | --- | --- | --- |
| `MONGO_DETAILS` | `backend/.env` | **Yes** | MongoDB Atlas connection string (`MONGO_URL` is also accepted as a fallback) |
| `SECRET_KEY` | `backend/.env` | **Yes** | Strong random secret used to sign JWTs & HMAC-hash OTPs |
| `ALGORITHM` | `backend/.env` | No | JWT algorithm (default: `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `backend/.env` | No | JWT lifetime in minutes (default: `60`) |
| `CORS_ORIGINS` | `backend/.env` | No | Comma-separated allowed frontend origins (default: `http://localhost:3000,http://127.0.0.1:3000`) |
| `GEMINI_API_KEY` | `backend/.env` | Optional | Enables Gemini match embeddings & AI repo feature checks (falls back to local cosine similarity if omitted) |
| `GITHUB_API_KEY` | `backend/.env` | Optional | GitHub token for higher API rate limits & private repo analysis |
| `SMTP_HOST` | `backend/.env` | For OTP | SMTP host (e.g. `smtp.gmail.com`) |
| `SMTP_PORT` | `backend/.env` | For OTP | SMTP port (e.g. `587` for STARTTLS) |
| `SMTP_USER` | `backend/.env` | For OTP | Sender email address |
| `SMTP_PASSWORD` | `backend/.env` | For OTP | 16-character Gmail App Password (requires 2-Step Verification) |
| `SMTP_FROM_NAME` | `backend/.env` | No | Display name for outgoing emails (default: `SkillTurn`) |
| `FRONTEND_URL` | `backend/.env` | No | Frontend base URL (default: `http://localhost:3000`) |
| `NEXT_PUBLIC_API_URL` | `.env.local` | No | Backend base URL used by `src/lib/api.ts` (default: `http://127.0.0.1:8000`) |

> Never commit real `.env` or `.env.local` files — they are excluded by `.gitignore`.

---

## 📁 Project Structure

```text
SkillTurn/
├── src/
│   ├── app/                      # Next.js App Router pages
│   │   ├── add-project/          # Add student project (+ AI repo check)
│   │   ├── add-skill/            # Add student skill
│   │   ├── dashboard/            # Student dashboard
│   │   ├── facultydash/          # Faculty dashboard & approvals
│   │   ├── facultyprofile/       # Faculty profile page
│   │   ├── forgot-password/      # Request 6-digit reset OTP
│   │   ├── forms/                # Faculty & recruiter onboarding forms
│   │   ├── login/                # Login / register + demo accounts
│   │   ├── opportunities/        # Browse & detail view ([id])
│   │   ├── org-sign-up/          # Organization registration
│   │   ├── r-posted_jobs/        # Recruiter posted jobs management
│   │   ├── recruiter_dashboard/  # Recruiter pipeline & candidate review
│   │   ├── recruiterAnalytics/   # Hiring analytics dashboard (Recharts)
│   │   ├── reset-password/       # Verify OTP & update password
│   │   ├── resume/[appId]/       # Generated candidate resume & PDF export
│   │   ├── roles/                # Role selection page
│   │   ├── studentForm/          # Student onboarding form
│   │   ├── studentProfiles/      # Searchable student directory
│   │   ├── globals.css           # Theme tokens & glassmorphism styles
│   │   ├── layout.tsx            # Root layout with navbar & toaster
│   │   ├── page.tsx              # Landing page
│   │   └── providers.tsx         # Theme & Auth providers
│   ├── components/
│   │   ├── layout/               # Navbar & AuthGuard
│   │   ├── ui/                   # Reusable Button, Card, GlassContainer, etc.
│   │   ├── JobFormModal.tsx
│   │   ├── OpportunityActions.tsx
│   │   ├── ResumeModal.tsx
│   │   └── StudentSkillModal.tsx
│   ├── context/AuthContext.tsx   # Auth state & login/register helpers
│   ├── data/opportunities.ts     # Opportunity types & fallback data
│   └── lib/api.ts                # Centralized API base URL helper
├── backend/
│   ├── app.py                    # FastAPI app entry point & CORS config
│   ├── database.py               # MongoDB Atlas client & collections
│   ├── CRUD.py                   # Pydantic models & DB operations
│   ├── login.py                  # JWT auth & rate-limited OTP reset routes
│   ├── register.py               # User registration route
│   ├── student.py                # Student profile, skills, projects, apply & saved jobs
│   ├── faculty.py                # Faculty profile, verification & academic projects
│   ├── recruiter.py              # Recruiter dashboard, status updates, resume & analytics
│   ├── opportunities.py          # Opportunities CRUD & lifecycle routes
│   ├── ai_utils.py               # Gemini embeddings + local cosine fallback
│   ├── github_api.py             # GitHub repo inspection & AI feature scoring
│   ├── email_utils.py            # Gmail SMTP HTML/text OTP email sender
│   ├── requirements.txt          # Python dependencies
│   ├── check_conn.py             # MongoDB ping test
│   ├── init_db.py                # Sample database initializer
│   └── seed_recruiter_data.py    # Recruiter/jobs seed script
├── public/                       # Static assets
├── .env.example                  # Safe environment variable template
├── .gitignore
├── eslint.config.mjs
├── next.config.ts
├── package.json
└── tsconfig.json
```

---

## 📡 API Reference

Key routes (full interactive schema at **`http://127.0.0.1:8000/docs`**):

### Health & Meta
| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Welcome message |
| `GET` | `/health` | Health check |

### Auth & Password Reset
| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/register` | Register a `student`, `faculty`, or `recruiter` (`admin` blocked) |
| `POST` | `/token` | Login with OAuth2 form data (`username`, `password`) → JWT |
| `GET` | `/users/me/` | Get authenticated user profile |
| `POST` | `/forgot-password` | Request 6-digit OTP email (rate-limited, generic `200`) |
| `POST` | `/reset-password` | Verify OTP & update password (supports optional `username`) |

### Opportunities & Companies
| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/opportunities` | List all opportunities |
| `GET` | `/opportunities/{id}` | Get opportunity details |
| `POST` | `/opportunities` | Create opportunity (recruiter / faculty / admin) |
| `PUT` | `/opportunities/{id}` | Edit opportunity (owner / admin) |
| `PATCH` | `/opportunities/{id}/close` | Close opportunity (owner / admin) |
| `DELETE` | `/opportunities/{id}` | Delete opportunity (owner / admin) |
| `GET` / `POST` | `/companies` | List or register companies |

### Student, Faculty & Recruiter
| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` / `POST` | `/student/profile` | Fetch or upsert student profile |
| `GET` | `/student/full-profile` | Profile + skills + projects + AI scores |
| `POST` / `DELETE` | `/student/skills` · `/student/skills/{name}` | Add (single/batch) or remove skills |
| `POST` / `PUT` / `DELETE` | `/student/projects` · `/student/projects/{id}` | Manage student projects |
| `POST` | `/student/projects/{id}/analyze` | Re-run GitHub + AI verification |
| `POST` / `GET` / `DELETE` | `/student/apply` · `/student/applications` | Apply, list, or withdraw applications |
| `POST` / `GET` / `DELETE` | `/student/save-job/{id}` · `/student/saved-jobs` | Bookmark opportunities |
| `GET` | `/students` | Student directory (faculty / recruiter / admin) |
| `GET` / `POST` | `/faculty/profile` | Fetch or upsert faculty profile (academic email required) |
| `GET` | `/faculty/dashboard` · `/faculty/pending-projects` | Institution verification queues |
| `POST` / `PATCH` | `/faculty/verify/skill/...` · `/faculty/verify-project/{id}` | Approve/reject with feedback |
| `GET` / `POST` | `/faculty/opportunities` | Faculty academic projects |
| `POST` | `/recruiter/profile` | Create/update recruiter profile & link company |
| `GET` | `/recruiter/dashboard` | Recruiter jobs, candidates & AI match scores |
| `POST` | `/recruiter/opportunities` | Post a recruiter opportunity |
| `PATCH` | `/recruiter/applications/{app_id}/status` | Update applicant pipeline stage |
| `GET` | `/recruiter/applications/{app_id}/resume-data` | Candidate resume data |
| `GET` | `/recruiter/analytics` | MongoDB aggregation hiring analytics |

---

## 🔧 Troubleshooting

| Issue | Solution |
| --- | --- |
| **Backend fails on import (`MONGO_DETAILS` / `SECRET_KEY` missing)** | Create `backend/.env` from `.env.example` and fill in both required values. |
| **CORS errors (`Failed to fetch`)** | Ensure backend runs on `127.0.0.1:8000`, frontend on `localhost:3000`, and `CORS_ORIGINS` includes your frontend URL. |
| **MongoDB Atlas connection / SSL error** | Check Atlas IP allowlist, ensure `MONGO_DETAILS` is valid, and verify `certifi` is installed. Run `python backend/check_conn.py`. |
| **OTP email not sending** | Confirm `SMTP_USER` and a 16-character Gmail **App Password** (spaces removed) are set in `backend/.env` with 2-Step Verification enabled. |
| **Port already in use** | macOS/Linux: `lsof -ti:8000 \| xargs kill` • Windows: `netstat -ano \| findstr :8000` then `taskkill /PID <pid> /F`. |
| **Invalid Python interpreter in VS Code** | Press `Ctrl+Shift+P` → `Python: Select Interpreter` → choose your venv or Python 3.13 install (not `WindowsApps\python.exe`). |

---

## 🤝 Contributing

1. **Fork** the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a **Pull Request**

---

## 📄 License

This project uses the **MIT License** (note: no `LICENSE` file is currently committed — add one before distributing publicly).
