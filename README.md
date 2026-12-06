# SkillGraph – AI Career Intelligence Platform

SkillGraph is an AI-powered career intelligence platform that analyzes resumes, verifies skills, identifies skill gaps, and recommends career paths based on a user's skills and proficiency levels.

## 1. Key Features

- **Authentication:** User registration, login, and role-based access.
- **Profile Management:** Manage user profile information.
- **Resume Studio:** Upload, parse, and manage resumes.
- **Career Intelligence:** Analyze resume skills and recommend suitable career roles.
- **Skill Verification:** Confirm skills and proficiency levels with user-provided evidence.
- **Skill Gap Analysis:** Identify missing skills and skills below required proficiency.
- **Learning Roadmap:** Generate skill-wise learning plans, learning resources, estimated hours, and progress tracking.
- **My Skill Graph:** Explore relationships between skills and career roles.
- **Graph Neural Network:** Experimental GNN-based career and skill prediction.
- **Admin Dashboard:** Manage users and monitor platform activity.

## 2. Technology Stack

### Frontend
- React 19
- TypeScript
- Vite
- Fluent UI
- React Flow
- Lucide React

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- PyMuPDF
- PyTorch

### Database
- PostgreSQL

## 3. Project Structure

```text
SkillGraph/
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   └── ...
│   ├── uploads/
│   ├── .env
│   ├── database.py
│   └── venv/
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── ...
│   ├── package.json
│   └── ...
└── README.md
```

## 4. Local Development Setup

### Prerequisites

- Python
- Node.js and npm
- PostgreSQL

### Database Configuration

Create a PostgreSQL database named `skillgraph_db`.

Configure the following environment variables in `backend/.env`:

```env
DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=skillgraph_db
JWT_SECRET_KEY=your_secure_secret
```

Do not commit `.env` or expose database credentials and secret keys.

### Start the Backend

Open a terminal:

```powershell
cd C:\Users\Lenovo\Desktop\SkillGraph\backend
.\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

Backend URL: http://127.0.0.1:8001

API documentation: http://127.0.0.1:8001/docs

Health check: http://127.0.0.1:8001/api/health

### Start the Frontend

Open a second terminal:

```powershell
cd C:\Users\Lenovo\Desktop\SkillGraph\frontend
npm install
npm run dev
```

Frontend URL: http://localhost:5173

### Frontend Production Build

Run from the `frontend` directory:

```powershell
npm run build
```

## 5. Career Intelligence Workflow

1. Register and log in.
2. Complete the user profile.
3. Upload a resume.
4. Review extracted skills.
5. Verify skills and proficiency levels.
6. Explore recommended career roles.
7. Review missing skills and proficiency gaps.
8. Generate a learning roadmap.
9. Track learning progress.
10. Explore the interactive skill graph.

## 6. Graph Neural Network

SkillGraph includes a Graph Neural Network (GNN) component for experimental career and skill prediction.

The knowledge graph represents relationships between career roles and skills. The GNN uses graph information to learn patterns and produce predictions.

**Current limitation:** Experimental GNN evaluation and prediction availability depend on sufficient human-reviewed relationship labels. The existing checkpoint is not currently considered production-ready.

## 7. Security

- Password hashing and verification.
- JWT-based authentication.
- Protected API endpoints.
- Role-based administrator authorization.
- User-specific resume and career data access.
- Environment-based secret configuration.

## 8. Project Scope

SkillGraph focuses on resume analysis, skill verification, career recommendations, skill gap analysis, and personalized learning roadmaps.

It is a career intelligence platform, not a job-search or job-listing portal.

## 9. Development Status

Core application modules have been implemented and integrated. Further evaluation and validation of experimental AI components remain subject to data availability and testing.

---

**SkillGraph – Understand Your Skills. Discover Your Career Direction.**
