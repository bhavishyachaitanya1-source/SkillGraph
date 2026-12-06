
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.profile import router as profile_router
from app.database import engine, Base
from app.models.profile import UserProfileDB, SkillDB
from app.models.resume import (
    ResumeDB,
    ResumeSkillDB,
    ResumeDocumentDB
)
from app.models.user import UserDB
from app.models.admin_activity import AdminActivityDB
from app.routes.auth import router as auth_router
from app.routes.resume import router as resume_router
from app.models.learning_progress import LearningProgressDB
from app.routes.learning_progress import router as learning_progress_router
from app.routes.career_intelligence import router as career_intelligence_router
from app.models.skill_verification import UserSkillVerificationDB
from app.routes import skill_verification
from app.routes.admin import router as admin_router
from app.routes.skill_graph import router as skill_graph_router
from app.models.career_skill_relationship import CareerSkillRelationshipDB
from app.models.career_skill_review_history import CareerSkillReviewHistoryDB
from app.routes.career_skill_review import router as career_skill_review_router
from app.routes.gnn import router as gnn_router
from app.models.user_settings import UserSettingsDB
from app.routes.settings import router as settings_router
app = FastAPI(
    title="SkillGraph API",
    description="AI-powered Career Intelligence Platform",
    version="1.0.0"
)

# Register database models and create tables
Base.metadata.create_all(bind=engine)

# Register Profile API
app.include_router(profile_router)

# Register Resume Intelligence API
app.include_router(resume_router)
app.include_router(auth_router)
app.include_router(learning_progress_router)
app.include_router(career_intelligence_router)
app.include_router(skill_verification.router)
app.include_router(admin_router)
app.include_router(skill_graph_router)
app.include_router(career_skill_review_router)
app.include_router(gnn_router)
app.include_router(settings_router)

# Allow communication with the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SkillGraph API",
        "status": "running",
        "platform": "SkillGraph"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SkillGraph Backend",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/api/dashboard")
def dashboard():
    return {
        "platform": "SkillGraph",
        "message": "Your career intelligence workspace is ready",
        "modules": [
            "AI Career Copilot",
            "Skill Intelligence",
            "Career Explorer",
            "Learning Roadmap",
            "Resume Studio"
        ],
        "profile_completed": False
    }
